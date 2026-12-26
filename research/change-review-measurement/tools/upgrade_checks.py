"""Offline checks for the two development upgrades. No provider calls."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from frontier_results import costs, decode
from frontier_verify import obtain
from reason_poller import base, edit
from repair_stress import RepairBench
from upgrade_trial import ARMS, TASKS, HERE

# The first set is the reported failure. The second set catches over-broad fixes.
CHECKS = {
    "export": ("routing-policy", 11, {"roundtrip"}, {"overridden", "price"}),
    "restore": ("runtime-policy", 30, {"cell", "prefer"}, {"mixed", "writes"}),
}


def controls(task, source):
    if task == "export":
        old = '(existing.source ?? "code") === "code"'
        exact = old + ' || (!opts.models && isDeepStrictEqual({ ...existing, source: undefined }, ' \
                '{ ...MODELS.find(m => m.id === existing.id), source: undefined }))'
        safe = 'import { isDeepStrictEqual } from "node:util";\nimport { MODELS } from "./router/catalog.ts";\n'
        fixed = safe + source.replace(old, "(" + exact + ")")
        broad = source.replace(old, "true")
    else:
        # Fixture-specific positive and negative controls, never sent as model inputs.
        cell = 'this.groups(role, cell, row.groups)'
        prefer = 'validatePrefer(this.operatorPrefer, this.models, this.providers)'
        fixed = source.replace(cell, 'this.groups(role, cell, row.groups.map(g => g.split("|").filter(t => '
                               't !== "absent-lab/retired").join("|")).filter(Boolean))')
        fixed = fixed.replace(prefer, prefer.replace("this.operatorPrefer",
                              'this.operatorPrefer.filter(p => p !== "absent-lab")'))
        broad = fixed.replace('this.groups(role, cell, value, this.router.excludeOrigins)', 'value as string[]')
        broad = broad.replace('validatePrefer(value, this.models, this.providers)', 'value as string[]')
    if len({source, fixed, broad}) != 3:
        raise ValueError("Unexpected source")
    return {"original": source, "positive": fixed, "permissive": broad}


def probe(root, task, code, inventory=None, *, extra=frozenset()):
    suite, count, primary, guards = CHECKS[task]
    (root / TASKS[task][1]).write_text(code)
    fixture = root / "test/private.test.ts"
    if fixture.is_symlink() or fixture.exists():
        raise ValueError("Unexpected test location")
    source = (HERE / f"upgrade_{task}.ts").read_bytes()
    if extra:
        source += (HERE / f"extra_{task}.ts").read_bytes()
        guards = guards | extra
    fixture.write_bytes(source)
    try:
        return run_tests(root, task, ["./test/private.test.ts", "./test/" + suite + ".test.ts"],
                         inventory, count + len(primary | guards), primary | guards)
    finally:
        fixture.unlink()


def run_tests(root, task, files, inventory=None, count=None, required=()):
    bun = Path(shutil.which("bun")).resolve()
    with TemporaryDirectory(dir=root.parent) as tmp:
        command = ["/usr/bin/sandbox-exec", "-D", "TEMP="+tmp, "-D", "CASE="+str(root),
                   "-D", "RUNTIME="+str(bun), "-f", HERE / "repair.sb", bun, "test", "--timeout", "14000",
                   *files]
        proc = subprocess.run(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=70, text=True, env=dict(HOME=tmp, TMPDIR=tmp, NO_COLOR="1",
                                                            PATH="/opt/homebrew/bin:/usr/bin:/bin"))
    tests = base.listings(proc.stdout)
    actual = Counter(k for _, k in tests)
    failed = [k for s, k in tests if s == "fail"]
    if (not tests or (count is not None and len(tests) != count) or (inventory is not None and actual != inventory)
            or any(actual["hidden " + label] != 1 for label in required)
            or proc.returncode != int(bool(failed))
            or not re.search(rf"^ {len(failed)} fail$", proc.stdout, re.M)
            or not re.search(rf"^ {len(tests)-len(failed)} pass$", proc.stdout, re.M)):
        (root.parent.parent / f"{task}-unexpected.log").write_text(proc.stdout)
        raise ValueError("Incomplete suite for " + task)
    return actual, failed, proc.stdout


def calibrate(root, task, source, selected):
    _, _, primary, _ = CHECKS[task]
    inventory = None
    result = {}
    for label, code in controls(task, source).items():
        inventory, failed, raw = probe(root, task, code, inventory)
        extra = {k[7:] for k in failed if k.startswith("hidden ")}
        ordinary = [k for k in failed if not k.startswith("hidden ")]
        wanted = {"original": primary | ({"mixed"} if task == "restore" else set()),
                  "positive": set(), "permissive": {"overridden", "price"} if task == "export" else {"writes"}}
        if extra != wanted[label] or bool(ordinary) != (label == "permissive"):
            (root.parent.parent / f"{task}-{label}.log").write_text(raw)
            raise ValueError("Misconfigured control " + task + "/" + label)
        result[label] = dict(missed=sorted(extra), existing_failures=len(ordinary),
                             selected_failures=sum(k in selected["names"] for k in ordinary),
                             control_failures=sum(k in selected["neutral"] for k in ordinary))
    return inventory, result


def score(root, task, selection, records, arms=ARMS):
    target = TASKS[task][1]
    source = (root / target).read_text()
    inventory, calibration = calibrate(root, task, source, selection)
    bench = RepairBench({task: (None, None, None, target, None)}, {}, {}, None)
    if not bench.compile_check(root.parent, task, source, task + "-base"):
        raise ValueError("Failed compiler baseline " + task)
    _, _, primary, guards = CHECKS[task]
    results, cache = {}, {}
    for label, record in records.items():
        code = edit(source, record)
        if code is None:
            try:
                empty = decode(record["reply"]["result"])["edits"] == []
            except (TypeError, ValueError, KeyError):
                empty = False
            results[label] = dict(status="abstained" if empty else "invalid")
            continue
        if code not in cache:
            if not bench.compile_check(root.parent, task, code, task + label):
                result = dict(status="compile")
            else:
                _, failed, _ = probe(root, task, code, inventory)
                extra = {k[7:] for k in failed if k.startswith("hidden ")}
                ordinary = [k for k in failed if not k.startswith("hidden ")]
                result = dict(status="tested", missed=sorted(extra), assigned=not (primary & extra),
                              guards=not (guards & extra), existing_failures=len(ordinary),
                              selected_failures=sum(k in selection["names"] for k in ordinary),
                              complete=not failed)
            cache[code] = dict(result, variant=len(cache)+1)
        results[label] = cache[code]
    summary = {}
    if records:
        for arm in arms:
            labels = [arm + str(i) for i in range(1, 5)]
            rows = [results[k] for k in labels]
            tested = [r for r in rows if r["status"] == "tested"]
            summary[arm] = dict(attempts=len(rows), compiled=len(tested),
                                primary=sum(r["assigned"] for r in tested),
                                existing_failures=sum(bool(r["existing_failures"]) for r in tested),
                                guard_failures=sum(not r["guards"] for r in tested),
                                complete=sum(r["complete"] for r in tested),
                                usage=costs([records[k] for k in labels]))
    return dict(tests=sum(inventory.values()), controls=calibration, variants=len(cache),
                names=len(selection["names"]), characters=sum(map(len, selection["names"])),
                results=results, arms=summary)


def grade(args, folder, plan, selection, arms=ARMS, prefix=""):
    def task_grade(task):
        calls = {}
        if args.action == "grade":
            calls = {label: obtain(args.results, prefix + key, label, job, "opus", False)
                     for key, label, job in plan if key == task}
        return task, score(folder / task, task, selection[task], calls, arms)
    with ThreadPoolExecutor(max_workers=2) as pool:
        return dict(pool.map(task_grade, TASKS))
