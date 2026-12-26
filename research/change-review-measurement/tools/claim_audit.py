"""Audit saved reviews and stage replays by named claim only, on the dev subset."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
SHOWN = {"ask", "fix"}


def load(path):
    return json.loads(path.read_text())


def classify(labels, finding):
    matches = set()
    for label in labels:
        if label["file"] != finding["file"] or finding["title"] not in label.get("titles", []):
            continue
        kind = label["verdict"]
        if kind == "real" and not label.get("introduced", True):
            kind = "older"
        matches.add((kind, label.get("recorded")))
    return next(iter(matches)) if len(matches) == 1 else ("unknown", None)


def audit(cases, labels, reports, stage=None, runs=None):
    counts = defaultdict(Counter)
    seen = defaultdict(set)
    failures = unanswered = batches = 0
    incomplete = []
    dollars = 0
    details = {}
    for case in cases:
        key = case["id"]
        filename = key + ".1.json"
        report = load(reports / filename)
        reviewers = report.get("reviewers", [])
        if (len(reviewers) != 2 or any(r.get("error") for r in reviewers)
                or (report.get("focused") or {}).get("error") or report.get("notes")):
            incomplete.append(key)
        findings = report["findings"]
        if len({f["id"] for f in findings}) != len(findings):
            raise ValueError("Duplicate finding ID in " + key)
        required = {i for i, d in enumerate(case.get("defects", [])) if d.get("required")}
        placed = {}
        if stage:
            replay = load(runs / filename)
            assert replay["case"] == key
            placed = replay["placed"]
            asked = [i for batch in replay["runs"] for i in batch["asked"]]
            assert len(asked) == len(set(asked)) and set(asked) == set(placed)
            assert set(asked) <= {f["id"] for f in findings}
            for batch in replay["runs"]:
                batches += 1
                failures += bool(batch.get("error"))
                dollars += batch.get("cost", {}).get("usd") or 0
        for f in findings:
            if stage and f["id"] not in placed:
                continue
            tier = placed.get(f["id"], f["tier"])
            if stage == "reading":
                tier = {"one": "fix", "open": "ask"}.get(tier, "unanswered")
            unanswered += tier == "unanswered"
            kind, index = classify(labels[key], f)
            counts[tier][kind] += 1
            details[key + "/" + f["id"]] = [tier, kind, index if index in required else None]
            if index in required:
                seen["reported"].add((key, index))
                if tier in SHOWN:
                    seen["shown"].add((key, index))
                if tier == "fix":
                    seen["fix"].add((key, index))
    return dict(cases=len(cases), review_warnings=incomplete, batches=batches, failed=failures, unanswered=unanswered,
                reported_usd=round(dollars, 2), tiers=counts,
                required={k: len(seen[k]) for k in ("reported", "shown", "fix")}, details=details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    parser.add_argument("reports", type=Path)
    parser.add_argument("--stage", choices=["check", "reading"])
    parser.add_argument("--runs", type=Path)
    parser.add_argument("--ids", default=(DATA / "subset.txt").read_text().strip())
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if bool(args.stage) != bool(args.runs):
        parser.error("specify both --runs and --stage for replay")
    ids = set(args.ids.split(","))
    cases = [c for c in load(args.cases)["cases"] if c.get("split") == "dev" and c["id"] in ids]
    if {c["id"] for c in cases} != ids:
        parser.error("all requested IDs must be dev cases")
    result = audit(cases, load(DATA / "labels.json")["cases"], args.reports, args.stage, args.runs)
    if not args.details:
        del result["details"]
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
