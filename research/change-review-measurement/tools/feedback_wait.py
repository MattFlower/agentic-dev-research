"""Transfer retries to real scheduling regressions, including silent failures in the denominator."""
import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random
import re
from tempfile import TemporaryDirectory

from assignment_wait import TARGET, design, fixture, grade
from feedback import ARMS, DOC, collect_calls, fingerprint, obtain, private, read, retry
from feedback_grade import summarize
from frontier_results import costs
from reason_poller import edit
from repair_context import jobs, saved_cases, titles
from selected_tests import parse
from selection_audit import matches
from upgrade_checks import run_tests


def existing(root, source, inventory):
    # Same 33-test group as the scheduling scorecard. No private examples.
    pipeline = (root / "test/pipeline.test.ts").read_text()
    helpers = pipeline[:pipeline.index('describe("local factory clones"')]
    helpers = helpers.replace("repoDir = await makeRepo();", "repoDir = home;")
    group = pipeline[pipeline.index('describe("routing bounded slot waits"'):pipeline.index('describe("audit allowances')]
    (root / TARGET).write_text(source)
    test = root / "test/group.test.ts"
    if test.exists() or test.is_symlink():
        raise ValueError("Unexpected path")
    try:
        test.write_text(helpers + group)
        _, failed, raw = run_tests(root, "wait", ["./test/group.test.ts"], inventory, count=33)
        return [s.removeprefix("routing bounded slot waits > ") for s in failed], raw
    finally:
        test.unlink()


def diagnostic(raw, name, path):
    # Restrict evidence to the literal target mismatch or explicit test timeout.
    prefix = "(fail) routing bounded slot waits > " + name
    before, separator, after = raw.partition(prefix)
    if not separator:
        raise ValueError("Unrecognized test")
    if "this test timed out" in after.split("\n", 2)[1]:
        return dict(name=name, path=path, result="test timed out")
    expected, actual = re.findall(r'^Expected: "([a-z]+/m)"\nReceived: "([a-z]+/m)"$', before, re.M)[-1]
    return dict(name=name, path=path, expected=expected, actual=actual)


def make(args, folder):
    block, evidence, root, original = fixture(args, folder, selected=saved_cases(args.run))
    pipeline = (root / "test/pipeline.test.ts").read_text()
    original_jobs = design(block, evidence, root, original)
    prior = jobs(original_jobs, titles(pipeline))
    if fingerprint(prior) != read(DOC / "repair-context-plan.json"):
        raise ValueError("Parent changed")
    tests = [r for r in parse(root, args.context / "main/ci", families=True)
             if r["path"] == "test/pipeline.test.ts" and "routing bounded slot waits" in r["groups"]]
    inventory = Counter("routing bounded slot waits > " + n for n in titles(pipeline, printed=True))
    if existing(root, original, inventory)[0]:
        raise ValueError("Baseline red")
    earlier = read(DOC / "repair-context-transfer.json")["results"]
    classes, seen, blocks = Counter(), {}, []
    for key, arm, job in prior:
        code = edit(original, obtain(args.saved, key, arm, job, "opus", False))
        row = earlier[key + "-" + arm]
        if code is None:
            raise ValueError("Invalid previous result")
        if code in seen:
            if seen[code] != row:
                raise ValueError("Inconsistent scores")
            continue
        seen[code] = row
        failed, raw = existing(root, code, inventory)
        if len(failed) != row["existing_failures"]:
            raise ValueError("Existing tests changed")
        if not failed:
            classes["complete" if row["complete"] else "silent"] += 1
            continue
        classes["caught"] += 1
        case = "wait" + str(classes["caught"])
        (args.out / (case + ".diagnostic")).write_text(raw)
        details, bodies = [], []
        for name in failed:
            test, = [r for r in tests if matches(r, name)]
            details.append(diagnostic(raw, name, test["path"]))
            bodies.append(test["body"])
        if not arm.startswith("test"):
            raise ValueError("Review context differs")
        blocks.append([(case, condition, retry(job["prompt"], original, code, details, bodies, condition))
                       for condition in ARMS])
    if classes != {"silent": 5, "caught": 3, "complete": 4}:
        raise ValueError("Changed cohort")
    plan = [r for b in blocks for r in b]
    Random("wait-feedback-1").shuffle(plan)
    return plan, dict(classes)


def evaluate(args, folder, plan, calls, usage=costs):
    _, _, root, source = fixture(args, folder, selected=saved_cases(args.run))
    pipeline = (root / "test/pipeline.test.ts").read_text()
    labels = {k+"-"+a: calls[k,a] for k, a, _ in plan}
    sources = {k+"-"+a: json.loads(j["prompt"][j["prompt"].index('{"request": '):])["source"]
               for k, a, j in plan}
    result = grade(root, source, labels, preference=True, expected_names=titles(pipeline, printed=True),
                   transfer=True, sources=sources, usage=usage)
    rows = {}
    for k, a, _ in plan:
        row = result["results"][k+"-"+a]
        if row["status"] == "tested":
            row.update(existing=not row["existing_failures"], primary=row["spent"] and row["admitted"],
                       guards=row["changed"] and row["preference"], extended=row["complete"])
            row["complete"] = row["existing"] and row["primary"] and row["guards"]
        rows.setdefault(k, {})[a] = row
    return dict(summarize(rows), tests=result["tests"], total=usage(list(calls.values())))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("plan", "run", "grade"))
    for name in ("repo", "binary", "run", "context", "saved", "out"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    private(args.run, args.context, args.saved, args.out)
    with TemporaryDirectory(dir=args.out) as tmp:
        if args.action == "plan":
            plan, counts = make(args, Path(tmp))
            with (args.out / "private.json").open("x") as f:
                json.dump(plan, f)
            result = dict(fingerprint(plan), cohort=counts)
        else:
            plan = read(args.out / "private.json")
            if fingerprint(plan) != {k:v for k,v in read(DOC / "feedback-wait-plan.json").items() if k != "cohort"}:
                raise ValueError("Changed plan")
            calls = collect_calls(args.out, plan, args.action == "run", jobs=2)
            if args.action == "run":
                raise SystemExit
            result = evaluate(args, Path(tmp), plan, calls)
        print(json.dumps(result, indent=2, sort_keys=True))
