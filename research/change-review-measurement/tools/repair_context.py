"""Test whether existing test names and an extra scenario complement each other."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from random import Random
import re
from tempfile import TemporaryDirectory

from assignment_wait import HERE, design, fingerprint, fixture, grade, obtain
from expanded_pairs import IDS, read
from frontier_results import costs

ARMS = ("lead", "names", "test", "both")


def saved_cases(run):
    cases = read(run / "cases.json")["cases"]
    if ([c["id"] for c in cases] != ["review-" + n for n in IDS]
            or not all(c["split"] == "dev" and c["repo"] == "MattFlower/limitless"
                       and c["snapshot"] and re.fullmatch("[0-9a-f]{40}", c["head"]) for c in cases)):
        raise ValueError("Wrong development selection")
    return cases


def titles(pipeline, *, printed=False):
    """Pinned snapshot uses literal test names and one-dimensional test.each tables."""
    group = pipeline[pipeline.index('describe("routing bounded slot waits"'):pipeline.index('describe("audit allowances')]
    pattern = r'^  test(?:\.each\((\[[^\n]*?\])(?: as const)?\))?\(\s*("[^"\n]+"),'
    rows = re.findall(pattern, group, re.M)
    names = []
    for args, raw in rows:
        name = json.loads(raw)
        if name.count("%s") != bool(args):
            raise ValueError("Unexpected interpolation")
        if args:
            # This Bun version prints the literal "%ss" twice for the numeric
            # budget table. The frozen prompts expand both values from source.
            for value in json.loads(args):
                literal = printed and "%ss" in name and isinstance(value, int)
                names.append(name if literal else name.replace("%s", str(value)))
        else:
            names.append(name)
    if len(rows) != 16 or len(names) != 33 or (not printed and len(set(names)) != 33):
        raise ValueError("Expected all original routing checks")
    return names


def jobs(original, names):
    selected = {(key, arm): j for key, arm, j in original}
    plan = []
    for key in ("wait0", "wait1"):
        for i in ("1", "2"):
            block = []
            for arm in ARMS:
                base = "test" if arm in ("test", "both") else "lead"
                job = selected[key, base + i]
                if arm in ("names", "both"):
                    prompt = job["prompt"]
                    pos = prompt.index('{"request": ')
                    data = json.loads(prompt[pos:])
                    data["reviewContext"]["existingTestNames"] = names
                    job = dict(prompt=prompt[:pos] + json.dumps(data))
                block.append((key, arm + i, job))
            Random("test-names/" + key + i).shuffle(block)
            plan.extend(block)
    return plan


def summarize(records, results):
    summary = {}
    for arm in ARMS:
        keys = [f"wait{i}-{arm}{j}" for i in (0, 1) for j in (1, 2)]
        rows = [results[key] for key in keys]
        tested = [r for r in rows if r["status"] == "tested"]
        summary[arm] = dict(
            usage=costs([records[key] for key in keys]),
            tested=len(tested),
            unique_tested=len({r["variant"] for r in tested}),
            existing_pass=sum(r["existing_failures"] == 0 for r in tested),
            **{k: sum(r[k] for r in tested) for k in ("spent", "admitted", "changed", "preference", "complete")},
        )
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "run", "grade"))
    parser.add_argument("--transfer", action="store_true", help="Add two offline inactive-cell probes")
    for name in ("repo", "binary", "run", "context", "results"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.transfer and args.action != "grade":
        parser.error("Transfer checks are offline only")
    os.umask(0o077)
    for root in (args.results, args.run):
        if root.resolve() != root or not root.is_dir() or root.stat().st_mode & 0o077:
            raise ValueError("Use private absolute directories")
    with TemporaryDirectory(dir=args.results) as tmp:
        block, evidence, root, source = fixture(args, Path(tmp), selected=saved_cases(args.run))
        original = design(block, evidence, root, source)
        if fingerprint(original) != json.loads((HERE / "assignment-wait-plan.json").read_text()):
            raise ValueError("Original inputs changed")
        pipeline = (root / "test/pipeline.test.ts").read_text()
        names = titles(pipeline)
        plan = jobs(original, names)
        if args.action == "plan":
            print(json.dumps(fingerprint(plan), indent=2, sort_keys=True))
            return
        if fingerprint(plan) != json.loads((HERE / "repair-context-plan.json").read_text()):
            raise ValueError("Plan changed")

        def one(item):
            key, arm, job = item
            return key + "-" + arm, obtain(args.results, key, arm, job, "opus", args.action == "run")

        with ThreadPoolExecutor(max_workers=3) as pool:
            records = dict(pool.map(one, plan))
        if args.action == "grade":
            result = grade(root, source, records, preference=True, expected_names=titles(pipeline, printed=True),
                           transfer=args.transfer)
            result["arms"] = summarize(records, result["results"])
            print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
