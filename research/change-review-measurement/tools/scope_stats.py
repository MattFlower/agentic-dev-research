"""Summarize the decision-only exports offline. Count unanswered items in every denominator."""
from collections import Counter, defaultdict
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def patch_hits(results, arm, field):
    counts = Counter()
    for name, arms in results.items():
        if not name.endswith("-fail"):
            continue
        corrected = results[name.removesuffix("fail") + "pass"][arm]
        hits = 0
        for before, after in zip(arms[arm], corrected, strict=True):
            if arm == "joint":
                negative = after.get("verdict") in ("unsupported", "covered")
            else:
                negative = after.get("behavior") == "absent" and after["consistent"]
            if before.get(field) and after["exact"] and negative:
                hits += 1
        counts[name] = hits
    return counts


def tally(rows):
    counts = Counter()
    for row in rows:
        counts["items"] += 1
        counts["flags"] += row["flagged"]
        if row["shape"] == "invalid":
            counts["invalid"] += 1
            counts["trailing"] += int(row.get("trailing_text", False))
            continue
        if not row["exact"]:
            counts["unverified"] += 1
        if "verdict" in row:
            counts[row["verdict"]] += 1
        else:
            counts["traced"] += row["traced"]
            counts[row["behavior"] + "/" + row["scope"]] += 1
            if not row["consistent"]:
                counts["inconsistent"] += 1
    return {key: value for key, value in counts.items() if value or key == "flags"}


def group(study, name, item):
    if study == "batches":
        return item["reference"]
    if name.startswith("review-"):
        return "selected"
    if name.startswith("trap-"):
        return "trap"
    return name.split("-")[-1]


def assertion_groups(results, baseline):
    """Compare on exactly the baseline jobs and labels with the same two observations."""
    groups = defaultdict(list)
    versions = {}
    for study in ("batches", "trial", "transfer"):
        original = baseline[study]
        if study == "trial":
            original = {k: x for k, x in original.items() if not k.startswith("review-")}
        if results[study].keys() != original.keys():
            raise ValueError("Different assertion cohort")
        for key, rows in results[study].items():
            expected = original[key]["joint"]
            if study == "batches":
                if rows.keys() != expected.keys():
                    raise ValueError("Different batch order labels")
                rows = list(rows.values())
            elif len(rows) != 2:
                raise ValueError("Missing repeat")
            if study == "trial":
                versions[key] = {"joint": rows}
            groups[study, group(study, key, original[key])].extend(rows)
    return groups, patch_hits(versions, "joint", "flagged")


def main():
    baseline = {}
    for study in ("trial", "transfer", "reminder", "visible", "batches"):
        data = json.loads((HERE / f"scope-{study}.json").read_text())
        baseline[study] = data["results"]
        print(study, data["cost"])
        groups = defaultdict(list)
        for name, item in data["results"].items():
            label = group(study, name, item)
            for arm, pair in (item if isinstance(item, dict) else {"split": item}).items():
                if arm == "reference":
                    continue
                if len(pair) != 2:
                    raise ValueError("Expected both observations")
                groups[label, arm].extend(pair.values() if isinstance(pair, dict) else pair)
        for key, rows in sorted(groups.items()):
            print(*key, tally(rows))
        if study == "trial":
            for arm, field in (("joint", "flagged"), ("split", "flagged"), ("split", "traced")):
                print(arm, field, dict(patch_hits(data["results"], arm, field)))

    data = json.loads((HERE / "scope-assertion.json").read_text())
    print("assertion", data["cost"])
    groups, hits = assertion_groups(data["results"], baseline)
    for key, rows in sorted(groups.items()):
        print(*key, tally(rows))
    print("assertion distinguished", dict(hits))


if __name__ == "__main__":
    main()
