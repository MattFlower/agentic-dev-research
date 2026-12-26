"""Locate existing failures and test surviving repairs against additional examples. No model calls."""
import argparse
from collections import Counter
import json
import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from assertion_trial import design
from expanded_pairs import read
from frontier_verify import obtain
from reason_poller import edit
from upgrade_trial import DOC, TASKS, fingerprint, prepare
from upgrade_checks import CHECKS, controls, probe, run_tests

EXTRA = {"export": {"effort", "cache"}, "restore": {"middle", "retired", "invalid"}}


def standalone(args, folder, task, target, path, plan, prefix, results):
    """Choose the suite from the original ranking. Never insert a fixture here."""
    suite = folder / path
    if not path.startswith("test/") or not suite.is_file() or suite.resolve() != suite:
        raise ValueError("Unexpected test path")
    files = ["./" + path]
    source = (folder / target).read_text()
    inventory, failed, _ = run_tests(folder, task, files)
    if failed:
        raise ValueError("Selected file already fails on the reviewed source")
    observed, cache = {}, {}
    for key, label, job in plan:
        if key != task or results[label]["status"] != "tested":
            continue
        record = obtain(args.results, prefix + task, label, job, "opus", False)
        code = edit(source, record)
        if code is None:
            raise ValueError("Missing previously tested edit")
        if code not in cache:
            (folder / target).write_text(code)
            _, failures, _ = run_tests(folder, task, files, inventory)
            cache[code] = len(failures)
        observed[label] = cache[code]
    if set(observed) != {k for k, r in results.items() if r["status"] == "tested"}:
        raise ValueError("Incomplete recheck")
    return dict(tests=sum(inventory.values()), baseline_failures=len(failed),
                variants=len(cache), failures=observed)


def check(args, study):
    with TemporaryDirectory(dir=args.results) as directory:
        root = Path(directory)
        if study == "upgrade":
            plan, selection = prepare(args, root)
            prefix, identity = "", fingerprint(plan)
        else:
            plan, selection, lengths = design(args, root)
            prefix, identity = "snippet-", dict(fingerprint(plan), characters=lengths)
        if identity != read(DOC / (study + "-plan.json")):
            raise ValueError("Changed inputs")
        rows = read(DOC / (study + "-results.json"))
        result = {}
        for task, (_, target, _, _) in TASKS.items():
            folder = root / task
            if args.standalone:
                result[task] = standalone(args, folder, task, target, selection[task]["first_file"],
                                          plan, prefix, rows[task]["results"])
                continue
            source = (folder / target).read_text()
            extra = EXTRA[task]
            inventory = None
            for label, code in controls(task, source).items():
                inventory, failed, _ = probe(folder, task, code, inventory, extra=extra)
                missed = {name[7:] for name in failed if name.startswith("hidden ")} & extra
                expected = {("export", "permissive"): extra, ("restore", "original"): {"middle"}}
                if missed != expected.get((task, label), set()) or (label == "positive" and failed):
                    raise ValueError(f"Calibration failed for {task} {label}: {sorted(missed)}")
            tested = {k: r for k, r in rows[task]["results"].items() if r["status"] == "tested"}
            suite = CHECKS[task][0]
            lines, survivors, cache = Counter(), {}, {}
            for key, label, job in plan:
                if key != task or label not in tested:
                    continue
                row = tested.pop(label)
                record = obtain(args.results, prefix + task, label, job, "opus", False)
                code = edit(source, record)
                if code is None:
                    raise ValueError("Missing previously tested edit")
                if code not in cache:
                    _, failed, raw = probe(folder, task, code, inventory, extra=extra)
                    ordinary = [name for name in failed if not name.startswith("hidden ")]
                    missed = {name[7:] for name in failed if name.startswith("hidden ")}
                    frames = set(re.findall(re.escape(suite + ".test.ts:") + r"(\d+):", raw))
                    if len(ordinary) > 1 or (ordinary and len(frames) != 1):
                        raise ValueError("Ambiguous test failure location")
                    cache[code] = (len(ordinary), missed, next(iter(frames)) if ordinary else None)
                count, missed, line = cache[code]
                if count != row["existing_failures"] or missed - extra != set(row["missed"]):
                    raise ValueError("Earlier result failed to reproduce")
                if line:
                    lines[line] += 1
                if row["complete"]:
                    survivors[label] = sorted(missed & extra)
            if tested:
                raise ValueError("Incomplete recheck")
            result[task] = dict(failure_lines=dict(lines), additional_failures=survivors)
        return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "binary", "run", "deps", "original", "followup"):
        p.add_argument(name, type=Path)
    p.add_argument("--standalone", action="store_true", help="Only run the first ranked file")
    args = p.parse_args()
    os.umask(0o077)
    for root in (args.run, args.deps, args.original, args.followup):
        if root.resolve() != root or not root.is_dir() or root.stat().st_mode & 0o077:
            raise ValueError("Use absolute private directories")
    args.action = "grade"
    data = {}
    for study, args.results in (("upgrade", args.original), ("assertion", args.followup)):
        data[study] = check(args, study)
    print(json.dumps(data, indent=2, sort_keys=True))
