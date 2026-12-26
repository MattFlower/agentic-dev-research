"""Recalculate the tables from decision-only exports without using models or private inputs."""
from collections import Counter
import json
from pathlib import Path

from scope_stats import assertion_groups, tally

HERE = Path(__file__).resolve().parents[1]


def saved(study):
    return json.loads((HERE / (study + ".json")).read_text())


def matched(rows):
    """A match needs an exact affirmative on partial AND a supported negative on complete."""
    counts = {}
    for key, partial in rows.items():
        if key.endswith("-partial"):
            name = key.removesuffix("-partial")
            full = rows[name + "-complete"]
            counts[name] = sum(x["flagged"] and y["exact"] and y.get("verdict") in ("unsupported", "covered")
                               for x, y in zip(partial, full, strict=True))
    return counts


def summarize(rows):
    counts = {}
    pairs = matched(rows)
    for label in ("both", "partial", "complete", "same", "trap"):
        items = [item for k, pair in rows.items() if k.endswith("-" + label) for item in pair]
        if len(items) != 2 * len(pairs) or len(pairs) != 6:
            raise ValueError("Incomplete case set")
        counts[label] = tally(items)
    return counts, pairs


def totals(rows, arms, repeated):
    groups = {arm: Counter() for arm in arms}
    for inputs in rows.values():
        for arm in arms:
            for suffix in ("1", "2") if repeated else ("",):
                group = inputs[arm + suffix]
                for row in group if isinstance(group, list) else [group]:
                    groups[arm][row["outcome"]] += 1
    return groups


def main():
    original = saved("confirm-verify")["results"]
    present = saved("confirm-present")["results"]
    if original.keys() != present["new"].keys():
        raise ValueError("Changed cohort")
    for arm in ("original", "question", "present"):
        rows = present["new"] if arm == "present" else {k: v[arm] for k, v in original.items()}
        print(arm, *summarize(rows))
    print("Changed flags", sum(
        a["flagged"] != b["flagged"] for v in original.values()
        for a, b in zip(v["original"], v["question"], strict=True)))
    baseline = {k: saved("scope-" + k)["results"] for k in ("batches", "transfer", "trial")}
    groups, pairs = assertion_groups(present, baseline)
    for key, items in sorted(groups.items()):
        print(*key, tally(items))
    print("Earlier matched repairs", dict(pairs))
    for name, arms in (("repair", ("lead", "partner")), ("handoff", ("lead", "original", "question")),
                       ("evidence", ("test", "reason", "quote"))):
        rows = saved("confirm-" + name)["results"]
        print(name, totals(rows, arms, name == "evidence"))
    ci = saved("confirm-ci")["results"]
    checks = Counter()
    for label, row in ci.items():
        arm = label.split("-")[-1]
        group = arm[:-1] if arm[-1].isdigit() else "first"
        if not row["guards"] or not row["primary"] or row["regressions"]:
            raise ValueError("Changed CI guard or lead")
        checks[group, row["secondary"]] += 1
    print("Other check registered", checks)
    calls = []
    for name in ("verify", "present", "repair", "handoff", "evidence"):
        cost = saved("confirm-" + name)["cost"]
        calls.extend([cost] if "calls" in cost else cost.values())
    print(sum(x["calls"] for x in calls), "calls", round(sum(x["estimated_usd"] for x in calls), 4))


if __name__ == "__main__":
    main()
