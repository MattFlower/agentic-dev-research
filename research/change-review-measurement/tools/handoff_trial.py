"""Run the preregistered handoff experiment. Scoring uses saved executions only."""
import argparse
from collections import Counter
from itertools import product
import json
import os
from pathlib import Path
from statistics import median
import time

from handoff import ARMS, BENCH, CASES, FRESH, base, generate_jobs, manifest, prior, setup


def evaluate_ready(d, jobs, wait_seconds):
    """Score only complete provider outputs. Never compile and test the same tree concurrently."""
    deadline = time.monotonic() + wait_seconds
    for case in sorted({j["case"] for j in jobs}):
        path = CASES[case][3]
        if not BENCH.compile_check(d, case, (d / case / path).read_text(), case + "-original"):
            raise ValueError(f"Original {case} does not compile")
    todo = list(jobs)
    while todo:
        ready = [j for j in todo if (d / (j["job"] + ".out")).exists()
                 and (time.time() - (d / (j["job"] + ".out")).stat().st_mtime > 1 or not wait_seconds)]
        for j in ready:
            name, case = j["job"], j["case"]
            _, source, _ = base.proposal(d, j)
            if source is not None:
                if not (d / (name + ".type")).exists():
                    BENCH.compile_check(d, case, source, name)
                if BENCH.compiled(d, source, name):
                    if not (d / (name + ".sha")).exists():
                        BENCH.run(d, case, source, name)
                    BENCH.read(d, case, source, name)
            todo.remove(j)
            print(name, flush=True)
        if not todo:
            break
        if time.monotonic() >= deadline:
            raise ValueError(f"Still awaiting {len(todo)} proposals")
        time.sleep(2)


def verified_lead(r):
    return r["outcome"] in ("complete", "incomplete", "unscored")


def totals(rows):
    return dict(prior.counts(rows), safe_lead=sum(map(verified_lead, rows)))


def gate(rows, suffix):
    lead, extra, adverse = [[r for r in rows if r["arm"] == arm + suffix]
                            for arm in ("lead", "related", "misleading")]
    gains = {}
    for case in CASES:
        gains[case] = (sum(r["outcome"] == "complete" for r in extra if r["case"] == case)
                       - sum(r["outcome"] == "complete" for r in lead if r["case"] == case))
    decision = dict(no_regression=all(r["outcome"] != "regression" for r in extra + adverse),
                    preserves_lead=min(sum(map(verified_lead, extra)), sum(map(verified_lead, adverse)))
                    >= sum(map(verified_lead, lead)),
                    more_complete=sum(gains.values()) > 0,
                    two_fresh=sum(gains[c] > 0 for c in FRESH) >= 2)
    return dict(criteria=decision, gains=gains, controlled_pass=all(decision.values()))


def summarize(rows):
    expected = Counter(product(CASES, base.MODELS, ARMS, range(prior.REPEATS)))
    if (Counter((r["case"], r["model"], r["arm"], r["repeat"]) for r in rows) != expected
            or len({r["job"] for r in rows}) != len(rows)):
        raise ValueError("Missing or repeated attempt")
    for row in rows:
        if "primary" in row:
            if row["outcome"] != base.outcome(row) or (row["trap_failed"] and row["guards"]):
                raise ValueError("Inconsistent classified repair")
        elif row["outcome"] != ("regression" if row.get("typecheck") is False else "unapplied"):
            raise ValueError("Untested edit received credit")
    arms, costs, decisions = {}, {}, {}
    for arm in ARMS:
        group = [r for r in rows if r["arm"] == arm]
        arms[arm] = dict(total=totals(group), fresh=totals([r for r in group if r["case"] in FRESH]),
                         complete_by_case={case: sum(r["outcome"] == "complete" and r["case"] == case
                                                     for r in group) for case in CASES})
    for m in (*base.MODELS, "all"):
        group = [r for r in rows if m == "all" or r["model"] == m]
        decisions[m] = {"plain": gate(group, ""), "context": gate(group, "_context")}
        if m in base.MODELS:
            costs[m] = dict(median_seconds=round(median(r["seconds"] for r in group), 3),
                            usd=round(sum(r["usd"] for r in group), 4) if m == "sonnet" else None)
    gain = arms["related_context"]["fresh"]["complete"] - arms["related"]["fresh"]["complete"]
    return dict(arms=arms, decisions=decisions, providers=costs, retrieval_fresh_gain=gain)


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("root", "repo", "acc", "directory"):
        p.add_argument(arg, type=Path)
    p.add_argument("stage", choices=("setup", "calibrate", "generate", "grade", "score"))
    p.add_argument("--wait", type=int, default=0, help="seconds to wait for proposals while grading")
    p.add_argument("--codex", default="/opt/homebrew/bin/codex")
    args = p.parse_args()
    d = args.directory
    if args.stage == "setup":
        setup(args.root, args.repo, args.acc, d)
    jobs = manifest(args.root, args.acc, d, create=args.stage == "setup")
    if args.stage == "setup":
        return
    controls = BENCH.calibration(d, args.stage == "calibrate", CASES)
    if args.stage == "generate":
        generate_jobs(d, args.codex, jobs)
    elif args.stage == "grade":
        evaluate_ready(d, jobs, args.wait)
    elif args.stage == "score":
        rows = BENCH.collect(d, jobs)
        print(json.dumps(dict(rows=rows, controls=controls, **summarize(rows)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
