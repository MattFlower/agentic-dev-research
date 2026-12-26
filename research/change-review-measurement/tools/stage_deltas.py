"""PR-clustered paired deltas on saved stage summaries. Identical draws for all arms."""
import json
from collections import Counter
from random import Random

from claim_audit import DATA, load


def one_case(rows, positions):
    totals = Counter()
    for pos in positions:
        fixes = set()
        visible = set()
        for row in rows:
            kind, match, tier = row[0], row[1], row[pos]
            if tier == "fix":
                totals[kind] += 1
                if match is not None:
                    fixes.add(match)
            if tier == "ask":
                totals["ask"] += 1
            if tier in ("ask", "fix") and match is not None:
                visible.add(match)
        totals["required_fix"] += len(fixes)
        totals["required_shown"] += len(visible)
    return {k: v / len(positions) for k, v in totals.items()}


def compare(stage, baseline, trial, ids, draws=10000):
    positions = lambda names: [stage["columns"].index(name) for name in names]
    diffs = []
    metrics = ["required_fix", "required_shown", "real", "debatable", "older", "not_real", "ask"]
    for case in ids:
        rows = [r for k, r in stage["rows"].items()
                if k.startswith(case + "/") and "unanswered" not in r[2:]]
        left = one_case(rows, positions(baseline))
        right = one_case(rows, positions(trial))
        diffs.append([right.get(k, 0) - left.get(k, 0) for k in metrics])
    rng = Random(20261217)
    samples = [rng.choices(diffs, k=len(ids)) for _ in range(draws)]
    result = {}
    for i, k in enumerate(metrics):
        values = sorted(sum(row[i] for row in sample) for sample in samples)
        total = sum(row[i] for row in diffs)
        result[k] = [total, values[int(.025*draws)], values[int(.975*draws)-1]]
    return result


if __name__ == "__main__":
    data = load(DATA.parent / "live-results.json")
    ids = (DATA / "subset.txt").read_text().strip().split(",")
    print(json.dumps({
        "route": compare(data["check"], ["check-A", "check-B"], ["route-live"], ids),
        "intent": compare(data["check"], ["check-A", "check-B"], ["intent-live"], ids),
        "blind": compare(data["reading"], ["reading-A", "reading-B"],
                         ["blind-live", "blind-repeat"], ids),
        "scope": compare(data["reading"], ["reading-A", "reading-B"], ["scope-live"], ids),
    }, indent=2))
