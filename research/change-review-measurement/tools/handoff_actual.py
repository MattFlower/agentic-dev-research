"""Replay actual Fix inputs, preserving nearby Ask first boundaries."""
import argparse
from collections import Counter
from itertools import product
import json
import os
from pathlib import Path
import random
from statistics import median

from handoff import (BENCH, CASES, MIGRATION, base, copy_snapshot, documents,
                     generate_jobs, load, packet, tests, windows)
from scenario_replay import captured_accounts

# First two settled fresh reviews. The indexes case is audited separately.
TARGETS = {"quota": "F1", "excerpt": "F1"}
ARMS = ("lead", "related", "lead_context", "related_context")
BOUNDARY = {**TARGETS, **{k: CASES[k][2] for k in ("status", "digest", "marker")}}
UNPAIRED = {"indexes": "F2"}
CHECK = (" Before editing, trace one input that must change and a nearby input that must keep its "
         "current behavior. After editing, verify both paths, including independent checks that a "
         "new early return could skip. Keep the edit within the Fix finding.")
POLICY = (" Fix only the lead. The listed Ask first items are outside this task. "
          "Keep their behavior unchanged, including if mentioned in another account.")


def case_data(root, run, directory, case, create):
    cohort, cid, _, path, _ = CASES[case]
    saved = run if cohort == "fresh" else (root if cohort == "pilot" else root / "scenarios/new")
    report, pairs = captured_accounts(root, saved, cid)
    report_full = load(saved / "fresh/reports" / (cid + ".1.json"))
    target = path
    if case in UNPAIRED:
        path = MIGRATION
        f = next(f for f in report_full["findings"] if f["id"] == UNPAIRED[case])
        if f["corroborated"] or f["id"] in pairs:
            raise ValueError("Expected unpaired finding")
        other = None
    else:
        f = next(f for f in report["findings"] if f["id"] == BOUNDARY[case])
        other = pairs[f["id"]]["other"]
    if (f["tier"] != "fix" or f["file"] != path or (other and other["file"] != path) or not f["grounded"]
            or f["security"] or f["check"]["holds"] != "yes" or f.get("carried") is not None):
        raise ValueError("Ineligible lead")
    asks = [a for a in report_full["findings"] if a["tier"] == "ask" and a["file"] == path]
    if case == "quota" and not {"F5", "F7"} <= {a["id"] for a in asks}:
        raise ValueError("Missing scope controls")
    lead = {k: f[k] for k in ("file", "title", "line", "failureScenario", "evidence")}
    lead["checked"] = f["check"]["why"]
    snap = run / "main/snapshots" / cid if cohort == "fresh" else root / ("judge-direction-" + cohort) / cid / "head"
    folder = directory / case
    if create:
        if case in UNPAIRED:
            (folder / "test").mkdir(parents=True)
            (folder / target).write_bytes((snap / path).read_bytes())
        else:
            copy_snapshot(snap, folder)
        (folder / "test/private.test.ts").write_text(tests(case, folder))
    source = (snap / path).read_text()
    if source != (folder / target).read_text() or tests(case, folder) != (folder / "test/private.test.ts").read_text():
        raise ValueError("Snapshot or tests changed")
    data = (source, report["request"], lead, other["failureScenario"] if other else "", "", windows(documents(snap, path)))
    return data, [dict(title=a["title"], scenario=a["failureScenario"]) for a in asks]


def design(boundary):
    if boundary == "unpaired":
        return UNPAIRED, ("lead", "check"), 4
    return (BOUNDARY, ("lead", "check"), 4) if boundary else (TARGETS, ARMS, 2)


def plan(root, run, directory, create, boundary=False):
    if create:
        directory.mkdir(mode=0o700)
        (directory / "empty").mkdir()
    packets = {}
    targets, arms, repeats = design(boundary)
    for case in targets:
        data, asks = case_data(root, run, directory, case, create)
        for arm in arms:
            header, payload = packet(data, case, "lead" if boundary else arm).rsplit("\n", 1)
            instruction = header + POLICY + (CHECK if arm == "check" else "")
            text = instruction + "\n" + json.dumps(dict(json.loads(payload), askFirst=asks))
            packets[case, arm] = text
    order = list(product(targets, arms, base.MODELS, range(repeats)))
    random.Random(117).shuffle(order)
    jobs = []
    for i, (case, arm, model, repeat) in enumerate(order):
        name = f"job{i:02}"
        path = directory / (name + ".txt")
        if create:
            path.write_text(packets[case, arm])
        if path.read_text() != packets[case, arm]:
            raise ValueError("Changed trial packet")
        jobs.append(dict(job=name, case=case, arm=arm, model=model, repeat=repeat))
    return jobs


def classify(row):
    if "primary" in row and row["outcome"] != base.outcome(row):
        raise ValueError("Inconsistent execution evidence")
    if "primary" not in row and row["outcome"] != ("regression" if row.get("typecheck") is False else "unapplied"):
        raise ValueError("No execution evidence")
    if row["case"] == "status" and row["outcome"] in ("complete", "incomplete", "unscored"):
        # The PR guidance with no blocked entry is outside the lead's scenario.
        return "verified"
    if row["outcome"] in ("regression", "lead_failed", "unapplied", "unscored"):
        return row["outcome"]
    if row["case"] == "indexes":
        return "both" if row["secondary"] == "pass" else "event_only"
    # The stale utilization warning is a separate Ask, not part of Fix F1.
    if row["case"] == "quota":
        return "scope_changed" if row["secondary"] == "pass" else "verified"
    return "verified" if row["outcome"] == "complete" else "incomplete"


def summarize(rows, boundary=False):
    targets, arms, repeats = design(boundary)
    if Counter((r["case"], r["arm"], r["model"], r["repeat"]) for r in rows) != Counter(
            product(targets, arms, base.MODELS, range(repeats))):
        raise ValueError("Missing or duplicated cell")
    return {case: {arm: dict(Counter(classify(r) for r in rows if r["arm"] == arm and r["case"] == case))
                   for arm in arms} for case in targets}


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("stage", choices=["setup", "calibrate", "generate", "compile", "measure", "score"])
    parser.add_argument("--codex", default="/opt/homebrew/bin/codex")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--boundary", action="store_true")
    group.add_argument("--unpaired", dest="boundary", action="store_const", const="unpaired")
    args = parser.parse_args()
    d = args.run / ("unpaired" if args.boundary == "unpaired" else "boundary" if args.boundary else "actual")
    jobs = plan(args.root, args.run, d, args.stage == "setup", args.boundary)
    if args.stage != "setup":
        controls = BENCH.calibration(d, args.stage == "calibrate", design(args.boundary)[0])
    if args.stage == "generate":
        generate_jobs(d, args.codex, jobs)
    if args.stage in ("compile", "measure"):
        BENCH.evaluate(d, jobs, args.stage)
    if args.stage == "score":
        rows = BENCH.collect(d, jobs)
        print(json.dumps(dict(controls=controls, rows=rows, summary=summarize(rows, args.boundary),
                              seconds=median(r["seconds"] for r in rows),
                              sonnet_usd=round(sum(r["usd"] for r in rows if r["model"] == "sonnet"), 4)),
                         indent=2, sort_keys=True))
