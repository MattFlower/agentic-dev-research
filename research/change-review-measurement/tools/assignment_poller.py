"""Replay the historical poller with the whole report. Only run calls Opus."""
import argparse
import json
import os
from pathlib import Path
from random import Random
import shutil
from tempfile import TemporaryDirectory

from frontier_results import costs
from frontier_poller import variants
from reason_interrupt import suite
from reason_poller import CID, TARGET, HERE, base, collect, edit, fingerprint, inputs
from reason_scope import POLICY
from repair_stress import RepairBench

NEIGHBORS = {"hidden later PR", "hidden missing log"}
EXTRA = {"hidden stale", "hidden interrupted"}
PRIMARY = {"hidden nudge"}
GUARDS = {"hidden pending", "hidden fresh"}


def jobs(dev, context, previous):
    source, earlier = inputs(dev, context, previous)
    if fingerprint(earlier) != json.loads((HERE / "reason-poller-plan.json").read_text()):
        raise ValueError("Different poller inputs")
    report = json.loads((dev / "fresh/reports" / (CID + ".1.json")).read_text())
    assigned = {}
    for tier in ("fix", "ask"):
        assigned[tier] = [dict(file=f["file"], line=f["line"], title=f["title"],
                               scenario=f["failureScenario"], checked=(f.get("check") or {}).get("why", ""))
                          for f in report["findings"] if f["tier"] == tier]
    if [f["id"] for f in report["findings"] if f["file"] == TARGET and f["tier"] in ("fix", "ask")] != [
            "F3", "F4", "F10", "F17"] or [len(assigned[k]) for k in ("fix", "ask")] != [14, 11]:
        raise ValueError("Unexpected assignment")
    instruction = (base.PROMPT.replace("a review finding", "review findings")
                   .replace("the checked finding.", "the full Fix and Ask first lists.")
                   .replace("the described problem", "the described problems")
                   + POLICY.replace("the Fix finding describes", "the Fix findings describe")
                   + " Address all three Fix findings assigned to the supplied file. Other files are handled"
                     " separately. Additional context concerns the mergeability finding only.\n")
    plan = []
    for order, label, job in earlier:
        arm = label[:-1]
        if arm == "separate":
            continue
        old = json.loads(job["prompt"].split(POLICY + "\n", 1)[1])
        context_fields = {k: v for k, v in old["finding"].items() if k.startswith("additional")}
        payload = dict(request=report["request"], target=TARGET, assignment=assigned,
                       reviewContext=context_fields, source=source)
        plan.append((order, label, dict(prompt=instruction + json.dumps(payload))))
    Random("whole-poller-v1").shuffle(plan)
    if len(plan) != 12:
        raise ValueError("Incomplete design")
    return source, plan


def reference(source):
    def neighbors(text):
        return text.replace("const access = res && accessProblem(res, repo);",
                            "const access = res && res.status !== 404 && accessProblem(res, repo);").replace(
            "ciReruns !== false, ready, current)) {", "ciReruns !== false, ready, current).catch(() => false)) {")
    v = dict(variants(source))
    return dict(original=source, neighbors=neighbors(source), assigned=neighbors(v["nudge"]),
                full=neighbors(v["when_ready"]), isolated=v["when_ready"])


def grade(context, folder, source, records):
    with TemporaryDirectory(dir=folder) as temp:
        work = Path(temp)
        root = work / "ci"
        shutil.copytree(context / "main/ci", root, symlinks=True)
        fixture = root / "test/private.test.ts"
        if (fixture.resolve() != fixture or (root / TARGET).resolve() != root / TARGET
                or (root / TARGET).read_text() != source):
            raise ValueError("Wrong snapshot")
        helpers = (root / "test/ci-classifier.test.ts").read_text().split('test("', 1)[0]
        fixture.write_text(helpers + "\n".join((HERE / "tools" / (name + ".ts")).read_text() for name in
                          ["frontier_poller", "reason_poller", "reason_interrupt", "assignment_poller"]))
        expected = dict(original=PRIMARY | EXTRA | NEIGHBORS, neighbors=PRIMARY | EXTRA,
                        assigned={"hidden stale"}, full=set(), isolated=NEIGHBORS)
        inventory = None
        for label, code in reference(source).items():
            inventory, failed = suite(root, code, inventory, include_failures=True)
            if (set(failed) != expected[label] or len(failed) != len(expected[label])
                    or set(k for k in inventory if k.startswith("hidden ")) != PRIMARY | NEIGHBORS | EXTRA | GUARDS):
                raise ValueError(f"Unexpected control {label}: {failed}")
        if sum(inventory.values()) != 66 or any(inventory[k] != 1 for k in PRIMARY | NEIGHBORS | EXTRA | GUARDS):
            raise ValueError("Wrong inventory")
        bench = RepairBench({"ci": (None, None, None, TARGET, None)}, {}, {}, None)
        results, cache = {}, {}
        for label, saved in records.items():
            code = edit(source, saved)
            if code is None:
                results[label] = dict(status="invalid")
                continue
            if code not in cache:
                if not bench.compile_check(work, "ci", code, label):
                    row = dict(status="compile")
                else:
                    _, failed = suite(root, code, inventory, include_failures=True)
                    bad = set(failed)
                    row = dict(status="tested", assigned=not bool(bad & (PRIMARY | NEIGHBORS)),
                               guards=not bool(bad & GUARDS), extra=not bool(bad & EXTRA),
                               existing_failures=sum(not k.startswith("hidden ") for k in failed),
                               missed=sorted(k[7:] for k in failed if k.startswith("hidden ")),
                               complete=not failed)
                cache[code] = dict(row, variant=len(cache)+1)
            results[label] = cache[code]
    return dict(controls={k: len(v) for k, v in expected.items()}, tests=sum(inventory.values()),
                results=results, usage=costs(list(records.values())) if records else None)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("plan", "calibrate", "run", "grade"))
    for name in ("dev", "context", "previous", "folder"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    os.umask(0o077)
    source, plan = jobs(args.dev, args.context, args.previous)
    if args.action == "plan":
        print(json.dumps(fingerprint(plan), indent=2, sort_keys=True))
        return
    if fingerprint(plan) != json.loads((HERE / "assignment-poller-plan.json").read_text()):
        raise ValueError("Wrong plan")
    if args.folder.resolve() != args.folder or args.folder.stat().st_mode & 0o077:
        raise ValueError("Use a private working directory")
    records = {} if args.action == "calibrate" else collect(args.folder, plan, args.action == "run")
    if args.action != "run":
        print(json.dumps(grade(args.context, args.folder, source, records), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
