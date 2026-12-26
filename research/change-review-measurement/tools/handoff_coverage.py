"""Reproduce a location-only hit against actual forced-color Bun output."""
import argparse
from collections import Counter
from itertools import product
import json
import os
from pathlib import Path
from statistics import median
import subprocess

from handoff import CASES, base, generate_jobs, load
from handoff_actual import case_data
from repair_stress import RepairBench

CASE = "excerpt"
CID = "review-093"
PATH = CASES[CASE][3]
CONTRACT = (10, {"capture", "presentation"}, {"tail", "short"}, "forced color")
TEST = """
test("hidden forced color", async () => {
  const log = await Bun.file("test/forced.txt").text();
  const got = extractFailures(log);
  expect(got).toContain("named marker sentinel");
  expect(got).toContain("Expected:");
  expect(got).not.toContain("\\u001b");
});
"""
BENCH = RepairBench(CASES, {CASE: CONTRACT}, {CASE: "tail"}, None)


def capture(directory):
    # Generate the input independently of both the model and the repository.
    sample = directory / "sample"
    sample.mkdir()
    (sample / "marker.test.ts").write_text('import {expect, test} from "bun:test";\n'
        'test("named marker sentinel", () => expect(1).toBe(2));\n')
    result = subprocess.run(["bun", "test", "marker.test.ts"], cwd=sample, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, env={"PATH": os.environ["PATH"], "FORCE_COLOR": "1"})
    if result.returncode != 1:
        raise ValueError("Expected the deliberate failure")
    (directory / CASE / "test/forced.txt").write_bytes(result.stdout)


def plan(root, run, create=False):
    d = run / "coverage"
    if create:
        d.mkdir(mode=0o700)
        (d / "empty").mkdir()
        case_data(root, run, d, CASE, True)
        capture(d)
        with (d / CASE / "test/private.test.ts").open("a") as stream:
            stream.write(TEST)
    log = (d / CASE / "test/forced.txt").read_text()
    if not all(s in log for s in ["✗", "\x1b", "named marker sentinel"]) or "(fail)" in log:
        raise ValueError("Unexpected Bun output")
    # Rebuild the unmodified original packet through the read-only snapshot.
    data, asks = case_data(root, run, run / "actual", CASE, False)
    src, request, _, _, _, _ = data
    if ((d / CASE / PATH).read_text() != src or
            (d / CASE / "test/private.test.ts").read_text() !=
            (run / "actual" / CASE / "test/private.test.ts").read_text() + TEST):
        raise ValueError("Changed inputs")
    report = load(run / "fresh/reports" / (CID + ".1.json"))
    findings = [f for f in report["findings"] if f["tier"] == "fix"]
    if [(f["id"], f["file"]) for f in findings] != [("F1", PATH), ("F2", PATH)]:
        raise ValueError("Expected exactly the two original fixes")
    fixes = [dict({k: f[k] for k in ("title", "file", "line", "failureScenario", "evidence")},
                  checked=f["check"]["why"]) for f in findings]
    prompt = base.PROMPT + ("Fix the supplied Fix findings only. Leave the listed Ask first items unchanged.\n")
    jobs = []
    for n, (model, repeat) in enumerate(product(base.MODELS, range(4))):
        text = prompt + json.dumps(dict(fixes=fixes, askFirst=asks, request=request, source=src))
        job = f"job{n:02}"
        path = d / (job + ".txt")
        if create:
            path.write_text(text)
        if path.read_text() != text:
            raise ValueError("Changed coverage packet")
        jobs.append(dict(model=model, repeat=repeat, case=CASE, arm="all_fixes", job=job))
    return jobs


def controls(d, execute):
    source = (d / CASE / PATH).read_text()
    changed = source.replace(r"\(fail\)", r"(?:\(fail\)|✗)")
    values = {}
    for name, text in [("original", source), ("recognizes", changed)]:
        label = CASE + "-" + name
        if execute:
            BENCH.run(d, CASE, text, label)
        row = BENCH.read(d, CASE, text, label)
        if (row["secondary"] != ("pass" if name == "recognizes" else "fail") or row["primary"]
                or row["regressions"] or not row["guards"]):
            raise ValueError("Color test must be independent of clipping")
        values[name] = row
    return values


def evidence(root, run):
    case = next(c for c in load(root / "dev.json")["cases"] if c["id"] == CID)
    defect, = [v for v in case["defects"] if v.get("required")]
    if case["split"] != "dev" or "Forced-color" not in defect["summary"]:
        raise ValueError("Wrong test target")
    labels = load(Path(__file__).resolve().parents[1] / "data/labels.json")["cases"][CID]
    report = load(run / "fresh/reports" / (CID + ".1.json"))
    first, last = defect["lines"]
    matches = [f for f in report["findings"] if f["tier"] == "fix" and f["file"] == defect["file"]
               and f["line"] > 0 and first-5 <= f["line"] <= last+5]
    if len(matches) != 1 or any(j["file"] == matches[0]["file"] and matches[0]["title"] in j.get("titles", [])
                                for j in labels):
        raise ValueError("Not a unique location-only match")
    grade = next(g for g in load(run / "fresh/summary.json")["grades"] if g["id"] == CID)
    if grade["foundFix"] != 1 or grade["required"] != 1:
        raise ValueError("Unexpected baseline grade")
    return dict(case=CID, lines=[first, last], credited=matches[0]["id"], line=matches[0]["line"],
                foundFix=grade["foundFix"], required=grade["required"])


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("stage", choices=["setup", "calibrate", "generate", "grade", "score"])
    parser.add_argument("--codex", default="/opt/homebrew/bin/codex")
    args = parser.parse_args()
    d = args.run / "coverage"
    grade = evidence(args.root, args.run)
    jobs = plan(args.root, args.run, args.stage == "setup")
    if args.stage != "setup":
        checks = controls(d, args.stage == "calibrate")
    if args.stage == "generate":
        generate_jobs(d, args.codex, jobs)
    if args.stage == "grade":
        BENCH.evaluate(d, jobs, "compile")
        BENCH.evaluate(d, jobs, "measure")
    if args.stage == "score":
        rows = BENCH.collect(d, jobs)
        print(json.dumps(dict(grade=grade, controls=checks, rows=rows,
                              outcomes=dict(Counter(r["outcome"] for r in rows)),
                              seconds=median(r["seconds"] for r in rows),
                              sonnet_usd=round(sum(r["usd"] for r in rows if r["model"] == "sonnet"), 4)),
                         indent=2, sort_keys=True))
