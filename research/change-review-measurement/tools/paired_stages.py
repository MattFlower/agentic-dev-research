"""Compare check and reading runs without publishing model transcripts or private code."""
import argparse
import json
from collections import Counter
from pathlib import Path

from claim_audit import DATA, audit, load

ARMS = {
    "check": ["check-A", "check-B", "route-live", "intent-live"],
    "reading": ["reading-A", "reading-B", "blind-live", "blind-repeat", "scope-live"],
}


def summarize(details):
    counts = Counter()
    required = set()
    shown = set()
    for key, (tier, kind, match) in details.items():
        counts[tier] += 1
        if tier == "fix":
            counts["fix_" + kind] += 1
        if match is not None:
            defect = (key.split("/")[0], match)
            if tier == "fix":
                required.add(defect)
            if tier in {"fix", "ask"}:
                shown.add(defect)
    return dict(counts, required_fix=len(required), required_shown=len(shown))


def paired(stage, arms, cases, root, source="opus-xhigh+codex-6.2"):
    labels = load(DATA / "labels.json")["cases"]
    reports = DATA / "models" / source / "reports"
    results = {}
    inputs = None
    for arm in arms:
        runs = root / arm / "runs"
        this_input = {}
        for c in cases:
            key = c["id"]
            batches = load(runs / (key + ".1.json"))["runs"]
            this_input[key] = [b["asked"] for b in batches]
            if stage == "check":
                saved = load(reports / (key + ".1.json"))["findings"]
                expected = [f["id"] for f in saved if f.get("check")]
                if expected != [i for b in batches for i in b["asked"]]:
                    raise ValueError(f"Wrong source for {key} in {arm}")
            for batch in batches:
                if batch["cost"]["models"] != ["claude-opus-5-5"]:
                    raise ValueError(f"Check failed or model drifted in {arm}/{key}")
        if inputs is not None and inputs != this_input:
            raise ValueError("Mismatched batches")
        inputs = this_input
        results[arm] = audit(cases, labels, reports, stage, runs)
    keys = sorted(results[arms[0]]["details"])
    # Comparison uses only questions answered by all arms.
    rows = {}
    for key in keys:
        _, kind, match = results[arms[0]]["details"][key]
        rows[key] = [kind, match] + [results[arm]["details"][key][0] for arm in arms]
    common = {key: row for key, row in rows.items() if "unanswered" not in row[2:]}
    summary = {}
    for name, result in results.items():
        answers = {k: result["details"][k] for k in common}
        other = {k: v for k, v in answers.items() if not k.startswith("review-070/")}
        summary[name] = dict(batches=result["batches"], failed=result["failed"],
                             unanswered=result["unanswered"], usd=result["reported_usd"],
                             common=summarize(answers), excluding070=summarize(other))
    changes = {}
    for i, left in enumerate(arms):
        for j, right in enumerate(arms[i+1:], i+1):
            changes[left+" vs "+right] = dict(Counter(
                f"{row[2+i]} to {row[2+j]} {row[0]}" for row in common.values()
                if row[2+i] != row[2+j]))
    return dict(columns=["label", "required_index"] + arms, summary=summary,
                common_n=len(common), transitions=changes, rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="run directory containing dev.json and the named arms")
    parser.add_argument("--ids", default=(DATA / "subset.txt").read_text().strip())
    parser.add_argument("--stage", choices=list(ARMS))
    args = parser.parse_args()
    ids = set(args.ids.split(","))
    cases = [c for c in load(args.root / "dev.json")["cases"]
             if c.get("split") == "dev" and c["id"] in ids]
    if ids != {c["id"] for c in cases} or len(ids) != len(cases):
        parser.error("invalid dev subset")
    print(json.dumps({s: paired(s, arms, cases, args.root) for s, arms in ARMS.items()
                      if args.stage is None or s == args.stage}, indent=2))
