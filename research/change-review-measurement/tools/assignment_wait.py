"""Exploratory behavioral checks for the recovered development pair. Only run calls a model."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from expanded_pairs import obtain, replay, select
from frontier_results import costs
from reason_poller import HERE, base, edit, fingerprint
from repair_stress import RepairBench

TARGET = "src/pipeline/context.ts"


def fixture(args, work, *, selected=None):
    case = (select(args.dev, args.repo) if selected is None else selected)[0]
    if case["id"] != "review-044" or case["split"] != "dev" or case["repo"] != "MattFlower/limitless":
        raise ValueError("Unexpected development request")
    args.supplement = True
    _, _, block, pairs = replay(case, args, work)
    if set(pairs) != {"F2"} or block["items"]["F2"]["lead"]["file"] != TARGET:
        raise ValueError("Unexpected recovered evidence")
    path = work / "case"
    path.mkdir()
    with (work / "source.tar").open("xb") as out:
        subprocess.run(["git", "-C", args.repo, "archive", case["head"], "src", "test", "scripts",
                        "integrations", "ui", "routing", "package.json", "bun.lock", "bunfig.toml",
                        "tsconfig.json"], stdout=out, check=True)
    subprocess.run(["tar", "-xf", work / "source.tar", "-C", path], check=True)
    source = block["sources"][TARGET]
    deps = args.context / "main/ci"
    if ((path / TARGET).read_text() != source or (path / TARGET).resolve() != path / TARGET
            or (path / "bun.lock").read_bytes() != (deps / "bun.lock").read_bytes()):
        raise ValueError("Wrong code or dependencies")
    shutil.copytree(deps / "node_modules", path / "node_modules", symlinks=True)
    return block, pairs["F2"], path, source


def references(source):
    # Fixture-specific controls, never supplied to the model. Only the synthetic
    # triage edit is ignored. Related implement edits still have to reroute.
    tag = "const revision = router.policyRevision;"
    marked = source.replace(tag, tag + "\n      const before = JSON.stringify(router.getPolicy().triage);")
    old = "if (revision.aborted) {"
    new = "if (revision.aborted && before === JSON.stringify(router.getPolicy().triage)) {"
    before, last, after = marked.rpartition(old)
    if not last or before.count(old) != 2:
        raise ValueError("Changed revision guards")
    wait = before.replace("busy.clear();", "if (before === JSON.stringify(router.getPolicy().triage)) busy.clear();")
    return dict(original=source, wait=wait + old + after, admitted=before + new + after,
                both=wait + new + after, unsafe=wait + "if (false) {" + after)


def probe(root, code, inventory, hidden):
    (root / TARGET).write_text(code)
    bun = Path(shutil.which("bun")).resolve()
    with TemporaryDirectory(dir=root.parent) as tmp:
        cmd = ["/usr/bin/sandbox-exec", "-D", "TEMP=" + tmp, "-D", "CASE=" + str(root),
               "-D", "RUNTIME=" + str(bun), "-f", HERE / "tools/repair.sb", bun, "test", "./test/private.test.ts"]
        result = subprocess.run(cmd, cwd=root, env=dict(HOME=tmp, TMPDIR=tmp, NO_COLOR="1", PATH=os.defpath),
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=90)
    tests = base.listings(result.stdout)
    actual = Counter(k for _, k in tests)
    failed = [k.removeprefix("routing bounded slot waits > ") for s, k in tests if s == "fail"]
    if (len(tests) != 33 + len(hidden) or (inventory is not None and inventory != actual)
            or any(actual["routing bounded slot waits > hidden " + name] != 1
                   for name in hidden)
            or result.returncode != int(bool(failed))
            or not re.search(rf"^ {len(failed)} fail$", result.stdout, re.M)
            or not re.search(rf"^ {len(tests)-len(failed)} pass$", result.stdout, re.M)):
        (root.parent.parent / "unexpected.log").write_text(result.stdout)
        raise ValueError(f"Unexpected wait suite: {len(tests)} tests, exit {result.returncode}")
    return actual, failed


def grade(root, source, records, preference=False, *, expected_names=None, transfer=False, sources=None, usage=costs):
    pipeline = (root / "test/pipeline.test.ts").read_text()
    helpers = pipeline[:pipeline.index('describe("local factory clones"')]
    helpers = helpers.replace("repoDir = await makeRepo();", "repoDir = home;")
    group = pipeline[pipeline.index('describe("routing bounded slot waits"'):pipeline.index('describe("audit allowances')]
    before, end, _ = group.rpartition("});")
    hidden = ["spent", "admitted", "changed"] + (["preference"] if preference else [])
    if transfer:
        hidden.extend(["inactive", "sequence"])
    extra = "const admissionChecks = " + json.dumps(hidden[1:]) + ";\n"
    extra += (HERE / "tools/assignment_wait.ts").read_text()
    private = root / "test/private.test.ts"
    if private.exists() or private.resolve() != private or not end:
        raise ValueError("Bad test location")
    private.write_text(helpers + before + extra + "\n});\n")
    expected = dict(original={"hidden spent", "hidden admitted"}, wait={"hidden admitted"},
                    admitted={"hidden spent"}, both=set(), unsafe={"hidden changed", "a live edit during implementer persistence revalidates before the model call"})
    if preference:
        expected["unsafe"].add("hidden preference")
    controls = references(source)
    if transfer:
        # The original "both" control is deliberately specific to a triage edit.
        # Add a fixture control for the inactive cell and require the second
        # edit to the active cell to override that exception.
        for name in ("original", "wait", "admitted", "both"):
            expected[name].add("hidden inactive")
        expected["unsafe"].add("hidden sequence")
        at = "JSON.stringify(router.getPolicy().triage)"
        other = "router.getPolicy().implement?.large"
        active = "router.getPolicy().implement?.small"
        controls["selective"] = controls["both"].replace(
            at, f"JSON.stringify([router.getPolicy().triage, {active} ? undefined : {other}])")
        expected["selective"] = set()
    inventory = None
    for name, code in controls.items():
        inventory, failed = probe(root, code, inventory, hidden)
        if set(failed) != expected[name] or len(failed) != len(expected[name]):
            raise ValueError(f"Unexpected control {name}: {failed}")
    if expected_names is not None:
        all_names = [*expected_names, *("hidden " + name for name in hidden)]
        if inventory != Counter("routing bounded slot waits > " + name for name in all_names):
            raise ValueError("Names differ from executed routing checks")
    bench = RepairBench({"case": (None, None, None, TARGET, None)}, {}, {}, None)
    results, cache = {}, {}
    private.unlink()
    if not bench.compile_check(root.parent, "case", source, "baseline"):
        raise ValueError("Compiler baseline failed")
    for label, record in records.items():
        code = edit(source if sources is None else sources[label], record)
        if code is None:
            results[label] = dict(status="invalid")
            continue
        if code not in cache:
            if not bench.compile_check(root.parent, "case", code, label):
                result = dict(status="compile")
            else:
                private.write_text(helpers + before + extra + "\n});\n")
                try:
                    _, failed = probe(root, code, inventory, hidden)
                finally:
                    private.unlink()
                for name in failed:
                    if not name.startswith("hidden "):
                        print(label, name, file=sys.stderr, flush=True)
                result = dict(status="tested", spent="hidden spent" not in failed,
                              admitted="hidden admitted" not in failed, changed="hidden changed" not in failed,
                              existing_failures=sum(not k.startswith("hidden ") for k in failed),
                              complete=not failed)
                if preference:
                    result["preference"] = "hidden preference" not in failed
                if transfer:
                    for name in ("inactive", "sequence"):
                        result[name] = "hidden " + name not in failed
            cache[code] = dict(result, variant=len(cache)+1)
        results[label] = cache[code]
    return dict(tests=sum(inventory.values()), controls={k: len(v) for k, v in expected.items()},
                results=results, usage=usage(list(records.values())) if records else None)


def design(block, evidence, root, source):
    from random import Random
    from reason_scope import POLICY
    assignment = [dict(file=f["file"], line=f["line"], title=f["title"], tier=f["tier"],
                       scenario=f["failureScenario"], checked=(f.get("check") or {}).get("why", ""))
                  for f in block["report"]["findings"] if f["tier"] in ("fix", "ask")]
    if [f["tier"] for f in assignment if f["file"] == TARGET] != ["fix"]:
        raise ValueError("Changed assignment")
    support = {k: (root / k).read_text() for k in ("src/router/router.ts", "src/router/runtime-policy.ts")}
    prompt = (base.PROMPT + POLICY + " Address only the Fix assigned to the target file. The other Fix"
              " findings are assigned separately. Read-only files describe the APIs you can use.\n")
    jobs = []
    for index, suggestion in enumerate(evidence):
        for arm in ("lead", "test", "reason"):
            extra = {}
            if arm != "lead":
                extra["additionalCheck"] = suggestion["test"]
            if arm == "reason":
                extra["additionalReason"] = suggestion["reason"]
            data = dict(request=block["request"], target=TARGET, assignment=assignment,
                        reviewContext=extra, readOnly=support, source=source)
            for repeat in (1, 2):
                jobs.append((f"wait{index}", arm + str(repeat), dict(prompt=prompt + json.dumps(data))))
    Random("wait-assign-v1").shuffle(jobs)
    return jobs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("calibrate", "plan", "run", "grade"))
    p.add_argument("--preference", action="store_true", help="Add the post-hoc provider preference guard")
    for key in ("dev", "repo", "binary", "run", "context"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    if args.preference and args.action not in ("grade", "calibrate"):
        p.error("The preference check only applies to offline grading")
    os.umask(0o077)
    if args.run.resolve() != args.run or args.run.stat().st_mode & 0o077:
        raise ValueError("Expected a private working directory")
    out = args.run / "wait"
    out.mkdir(exist_ok=True, mode=0o700)
    with TemporaryDirectory(dir=args.run) as d:
        block, evidence, root, source = fixture(args, Path(d))
        plan = design(block, evidence, root, source)
        if args.action == "plan":
            print(json.dumps(fingerprint(plan), sort_keys=True, indent=2))
            return
        if fingerprint(plan) != json.loads((HERE / "assignment-wait-plan.json").read_text()):
            raise ValueError("Different repair jobs")
        records = {}
        if args.action in ("run", "grade"):
            def one(item):
                name, arm, job = item
                return name + "-" + arm, obtain(out, name, arm, job, "opus", args.action == "run")
            with ThreadPoolExecutor(max_workers=3) as pool:
                records = dict(pool.map(one, plan))
        if args.action != "run":
            print(json.dumps(grade(root, source, records, args.preference), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
