"""Follow-up using one automatically selected test body. Only run calls a model."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from upgrade_trial import DOC, TASKS, fingerprint, obtain, prepare, saved_cases
from selected_tests import features, parse, rank, select
from upgrade_checks import grade
from expanded_pairs import read
import subprocess

ARMS = ("names", "body", "contrast")


def excerpts(ranked):
    selected = select(ranked)
    best = selected[0]
    excluded = {row["path"] for row in selected}
    pool = [row for _, row in ranked[len(ranked)*3//4:] if row["path"] not in excluded]
    size = len(best["body"])
    other = min(pool, key=lambda r: (abs(len(r["body"]) - size), r["path"], r["title"]))
    if not 0 < size <= 6000 or abs(len(other["body"]) - size) > size * .05:
        raise ValueError("No matched test body")
    return best, other


def design(args, folder):
    old, selected = prepare(args, folder)
    if fingerprint(old) != read(DOC / "upgrade-plan.json"):
        raise ValueError("Original plan drift")
    cases = {c["id"][-3:]: c for c in saved_cases(args.run)}
    jobs, lengths = {}, {}
    for task, (n, target, ids, _) in TASKS.items():
        c = cases[n]
        job, = [j for t, k, j in old if t == task and k == "names1"]
        pos = job["prompt"].index('{"request": ')
        data = json.loads(job["prompt"][pos:])
        report = read(args.run / "fresh/reports" / (c["id"] + ".1.json"))
        leads = [f for f in report["findings"] if f["id"] in ids]
        changed = set(subprocess.check_output(["git", "-C", args.repo, "diff", "--name-only", c["base"],
                                               c["head"], "--", "test"], text=True).splitlines())
        ranked = rank(features(parse(folder / task, args.deps)), target, leads, changed)
        best, other = excerpts(ranked)
        if best["title"] != data["reviewContext"]["existingTestNames"][0]:
            raise ValueError("Unexpected first test")
        jobs[task, "names"] = job
        lengths[task] = {}
        for arm, item in (("body", best), ("contrast", other)):
            payload = dict(data, reviewContext=dict(data["reviewContext"], existingTest=item["body"]))
            jobs[task, arm] = dict(prompt=job["prompt"][:pos] + json.dumps(payload))
            lengths[task][arm] = len(item["body"])
    plan = []
    for rep in range(1, 5):
        block = [(task, arm + str(rep), work) for (task, arm), work in jobs.items()]
        Random("test-body-v1-" + str(rep)).shuffle(block)
        plan.extend(block)
    return plan, selected, lengths


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("plan", "run", "grade"))
    for arg in ("repo", "binary", "run", "deps", "results"):
        p.add_argument(arg, type=Path)
    args = p.parse_args()
    os.umask(0o077)
    for root in (args.results, args.run, args.deps):
        if root.resolve() != root or not root.is_dir() or root.stat().st_mode & 0o077:
            raise ValueError("Use absolute private directories")
    with TemporaryDirectory(dir=args.results) as folder:
        plan, selected, lengths = design(args, Path(folder))
        identity = dict(fingerprint(plan), characters=lengths)
        if args.action == "plan":
            print(json.dumps(identity, indent=2, sort_keys=True))
            return
        if identity != read(DOC / "assertion-plan.json"):
            raise ValueError("Different trial")
        if args.action == "run":
            def one(item):
                task, label, job = item
                obtain(args.results, "snippet-" + task, label, job, "opus", True)
            with ThreadPoolExecutor(max_workers=3) as pool:
                list(pool.map(one, plan))
        else:
            result = grade(args, Path(folder), plan, selected, ARMS, prefix="snippet-")
            print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
