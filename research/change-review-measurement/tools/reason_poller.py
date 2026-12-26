"""Actual paired Fix, original Sonnet checks, Opus proposals and archived fake-client tests."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from random import Random
import shutil
from tempfile import TemporaryDirectory

from frontier_poller import variants
from frontier_results import costs
from frontier_verify import jobset, obtain, packet
from handoff import CASES, base
from reason_grade import edit
from reason_scope import ARMS, render
from reason_transfer import HERE, fingerprint, read_suggestion
from repair_stress import RepairBench
from scenario_replay import captured_accounts

TARGET = "src/integrations/github-poller.ts"
CID = "review-053"


def inputs(dev, context, previous):
    data, pairs = captured_accounts(dev, dev, CID)
    block = jobset(dev, context)[CID]
    source = block["sources"][TARGET]
    lead, = [f for f in data["findings"] if f["id"] == "F4"]
    full = json.loads((dev / "fresh/reports" / (CID + ".1.json")).read_text())
    asks = [a for a in full["findings"] if a["tier"] == "ask" and a["file"] == TARGET]
    if (lead["tier"] != "fix" or not lead["grounded"] or lead["security"] or lead["check"]["holds"] != "yes"
            or lead["file"] != TARGET or pairs["F4"]["other"]["file"] != TARGET
            or [x["id"] for x in asks] != ["F17"]):
        raise ValueError("Changed review")
    finding = {k: lead[k] for k in ("file", "title", "line", "failureScenario", "evidence")}
    finding["checked"] = lead["check"]["why"]
    pending = [dict(title=x["title"], scenario=x["failureScenario"]) for x in asks]
    jobs = []
    for order in ("forward", "reverse"):
        check = packet(block, list(block["screen"][order]["mapping"].values()))
        reply = obtain(previous, CID, "single0-" + order, check, "sonnet", False)
        _, suggestion = read_suggestion(check, reply["reply"]["result"], CID + "/F4")
        for arm in ARMS:
            job = render("poller", (source, block["request"], finding), pending, suggestion, arm)
            jobs.append((order, arm, job))
    Random("poller-scope-v1").shuffle(jobs)
    return source, [(order, arm + str(i), job) for i in (1, 2)
                    for order, arm, job in (jobs if i == 1 else reversed(jobs))]


def collect(folder, plan, paid):
    def one(task):
        order, arm, job = task
        return order + "-" + arm, obtain(folder, "poller-" + order, arm, job, "opus", paid)
    with ThreadPoolExecutor(max_workers=3) as pool:
        return dict(pool.map(one, plan))


def grade(source, records, context, folder):
    contract = (62, {"nudge"}, {"fresh", "pending"}, "stale")
    suite = dict(CASES, ci=("pilot", CID, "F4", TARGET, "ci-classifier"))
    bench = RepairBench(suite, {"ci": contract}, {"ci": "fresh"}, None)
    with TemporaryDirectory(dir=folder) as tmp:
        work = Path(tmp)
        scratch = work / "ci"
        shutil.copytree(context / "main/ci", scratch, symlinks=True)
        fixture = scratch / "test/private.test.ts"
        if fixture.resolve() != fixture or (scratch / TARGET).read_text() != source:
            raise ValueError("Wrong archived source")
        helpers = (scratch / "test/ci-classifier.test.ts").read_text().split('test("', 1)[0]
        fixture.write_text(helpers + (HERE / "tools/frontier_poller.ts").read_text() +
                           (HERE / "tools/reason_poller.ts").read_text())
        def test(label, code):
            bench.run(work, "ci", code, label)
            row = bench.read(work, "ci", code, label)
            failures = [n for status, n in base.listings((work / (label + ".testlog")).read_text())
                        if status == "fail"]
            return dict(nudge=row["primary"], stale=row["secondary"] == "pass",
                        new_warning="hidden fresh" not in failures, paused_reads="hidden pending" not in failures,
                        regressions=row["regressions"])
        controls = {name: test("ci-" + name, text) for name, text in variants(source)}
        for name, r in controls.items():
            if (not r["new_warning"] or not r["paused_reads"] or r["regressions"] or
                    r["nudge"] != (name != "original") or r["stale"] != (name in ("when_ready", "always_continue"))):
                raise ValueError(f"Control drift: {name} {r}")
        results, cache = {}, {}
        for label, record in records.items():
            candidate = edit(source, record)
            if candidate is None:
                results[label] = dict(outcome="invalid")
                continue
            if candidate not in cache:
                if not bench.compile_check(work, "ci", candidate, label):
                    row = dict(outcome="compile")
                else:
                    row = test(label, candidate)
                    if not row["new_warning"] or not row["paused_reads"] or row["regressions"]:
                        row["outcome"] = "regression"
                    elif not row["nudge"]:
                        row["outcome"] = "unfixed"
                    else:
                        row["outcome"] = "complete" if row["stale"] else "lead_only"
                cache[candidate] = dict(row, variant=len(cache)+1)
            results[label] = cache[candidate]
    return dict(controls=controls, results=results, cost=costs(list(records.values())) if records else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "run", "grade", "calibrate"))
    for arg in ("dev", "context", "previous", "folder"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    source, plan = inputs(args.dev, args.context, args.previous)
    if args.action == "plan":
        print(json.dumps(fingerprint(plan), indent=2, sort_keys=True))
    elif fingerprint(plan) != json.loads((HERE / "reason-poller-plan.json").read_text()):
        raise ValueError("Changed inputs")
    else:
        records = {} if args.action == "calibrate" else collect(args.folder, plan, args.action == "run")
        if args.action != "run":
            print(json.dumps(grade(source, records, args.context, args.folder), indent=2, sort_keys=True))
