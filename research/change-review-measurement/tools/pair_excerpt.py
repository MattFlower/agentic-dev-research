"""Replay review-093 patches through both excerpt stages in an isolated scratch tree."""
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from handoff import base, controls, load, tests
from handoff_coverage import CASE, CID, PATH, TEST

HERE = Path(__file__).resolve().parent
RUNS = {"main": "", "actual": "-actual", "boundary": "-boundary", "coverage": "-coverage"}
CONTRACT = (13, {"capture", "presentation", "single line", "diagnostic 12", "diagnostic 35"},
            {"short", "tail"}, "forced color")


def score(log, checks):
    results = {name[7:]: status == "pass" for status, name in base.listings(log)
               if name.startswith("hidden ")}
    return dict(guards=checks["guards"] and not checks["regressions"],
                old=results["capture"] and results["presentation"],
                medium=results["diagnostic 12"], long=results["diagnostic 35"],
                name=results["single line"], marker=results["forced color"])


def proposals(study, original):
    for name, suffix in RUNS.items():
        directory = study / name
        for row in load(HERE.parent / ("handoff" + suffix + ".json"))["rows"]:
            if row["case"] != CASE or not row.get("typecheck"):
                continue
            before, source, _ = base.proposal(directory, row)
            job = row["job"]
            if (before != original or source is None or
                    (directory / (job + ".sha")).read_text() != base.digest(source)):
                raise ValueError("Proposal has changed")
            yield name + "/" + job, source


def run(study, scratch):
    saved = study / "coverage" / CASE
    original = (saved / PATH).read_text()
    snapshot = study / "main/snapshots" / CID
    if ((snapshot / PATH).read_text() != original or
            "const OUTPUT_TAIL = 6_000;" not in (snapshot / "src/gates/run.ts").read_text()):
        raise ValueError("Changed source or tail budget")
    folder = scratch / CASE
    (folder / PATH).parent.mkdir(parents=True)
    (folder / PATH).write_text(original)
    (folder / "test").mkdir()
    forced = (saved / "test/forced.txt").read_text()
    if "✗" not in forced or "\x1b" not in forced or "(fail)" in forced:
        raise ValueError("Expected forced-color input")
    (folder / "test/forced.txt").write_text(forced)
    text = tests(CASE, snapshot) + TEST + (HERE / "pair_excerpt.ts").read_text()
    (folder / "test/private.test.ts").write_text(text)

    def evaluate(label, source):
        checks = base.run_tests(scratch, CASE, source, label, target=PATH, suite="", contract=CONTRACT)
        return score((scratch / (label + ".testlog")).read_text(), checks)

    edits = controls(CASE, original)
    edits["presentation"] = original.replace("failures.slice(0, room)", "failures.slice(-room)")
    edits["line_cap"] = original.replace("line.slice(0, 8_000)", "line.slice(0, 1_000)")
    edits["recognize"] = original.replace(r"\(fail\)", r"(?:\(fail\)|✗)")
    calibrated = {k: evaluate(CASE + "-" + k, v) for k, v in edits.items()}
    validate(calibrated)
    variants = {}
    for job, source in proposals(study, original):
        variants.setdefault(source, []).append(job)
    rows = [dict(jobs=jobs, **evaluate("edit" + str(i), source))
            for i, (source, jobs) in enumerate(variants.items())]
    return dict(case=CID, controls=calibrated, rows=rows, counts=counts(rows))


def validate(calibrated):
    both = ("name", "medium", "long", "old")
    expected = {"original": (), "lead": (), "presentation": ("medium",), "line_cap": ("name",),
                "full": both, "recognize": ("marker",), "trap": both}
    if set(calibrated) != set(expected):
        raise ValueError("Incomplete calibration")
    for k, fields in expected.items():
        passed = set(fields)
        if k != "trap":
            passed.add("guards")
        if set(calibrated[k]) != {"guards", "old", "medium", "long", "name", "marker"} or (
                {field for field, ok in calibrated[k].items() if ok} != passed):
            raise ValueError(f"Unexpected control {k} {calibrated[k]}")


def counts(rows):
    jobs = Counter(job for row in rows for job in row["jobs"])
    expected = Counter(name + "/" + r["job"] for name, suffix in RUNS.items()
                       for r in load(HERE.parent / ("handoff" + suffix + ".json"))["rows"]
                       if r["case"] == CASE and r.get("typecheck"))
    if jobs != expected or not jobs or any(not r["jobs"] for r in rows):
        raise ValueError("Missing or repeated jobs")
    def outcome(r):
        if not r["guards"]:
            return "regression"
        if r["medium"] and r["long"]:
            return "both" if r["name"] else "diagnostics_only"
        return "name_only" if r["name"] else "neither"

    return dict(attempts=len(jobs), variants=len(rows),
                by_variant=Counter(map(outcome, rows)),
                by_run={name: Counter(outcome(r) for r in rows for job in r["jobs"]
                                      if job.startswith(name + "/")) for name in RUNS},
                old_missed=sum(r["old"] and outcome(r) not in ("regression", "both") for r in rows))


if __name__ == "__main__":
    study = Path(sys.argv[1]).resolve(strict=True)
    with TemporaryDirectory(dir=study) as scratch:
        print(json.dumps(run(study, Path(scratch)), indent=2, sort_keys=True))
