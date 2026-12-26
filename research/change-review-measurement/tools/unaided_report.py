"""Summarize the unaided trial without any claim text. No provider calls.

usage: unaided_report.py STUDY > ../unaided-results.json
"""
from collections import Counter
import json
from pathlib import Path
import sys

from unaided_checks import CHECKS
from unaided_trial import answer, read

SHOWN = ("fix", "ask", "follow_up")
TUNED = {"057b", "080b"}  # in the 17 cases used to choose Change Review's settings


def placement(findings, ids):
    """Where the claims that describe a defect ended up. The best tier counts."""
    rows = [findings[i] for i in ids]
    tiers = [f["tier"] for f in rows]
    best = next((t for t in (*SHOWN, "withheld") if t in tiers), "missed")
    return dict(tier=best, claims=len(rows), reviewers=sorted({r for f in rows for r in f["reviewers"]}),
                focused_only=bool(rows) and all(f.get("focused") for f in rows),
                withheld_as=sorted({f["withheldAs"] for f in rows if f.get("withheldAs")}) if best == "withheld" else [],
                checked=any(f.get("check") for f in rows))


def summarize(study, number):
    cohort = {r["name"]: r for r in read(study / "cohort.json")}
    marks, seen = read(study / f"grade-{number}.json"), read(study / f"readers-{number}.json")
    reviews = {n: {f["id"]: f for f in read(p)["findings"]} for n, r in cohort.items()
               if (p := study / "reviews" / str(number) / (r["id"] + ".json")).exists()}
    checks, used = {}, {n: set() for n in reviews}
    for name, check in CHECKS.items():
        row = dict(request=check.request, tuned=check.defective in TUNED, arms={})
        for label, arms in marks["checks"][name].items():
            for arm, entry in arms.items():
                row["arms"].setdefault(label, {})[arm] = dict(results=dict(Counter(entry["results"])), credit=entry["credit"])
        for snap, models in seen[name].items():
            agreed = set.intersection(*map(set, models.values()))
            row.setdefault("readers", {})[snap] = dict(
                same=len({tuple(v) for v in models.values()}) == 1, **placement(reviews[snap], sorted(agreed)))
            used[snap].update(*models.values())
        checks[name] = row
    for path in (study / "replies" / str(number)).glob("*-unaided-*.json"):
        name, label = path.stem.split("-")[:2]
        snap = dict(defective=CHECKS[name].defective, corrected=CHECKS[name].corrected).get(label, label)
        used[snap].add((answer(read(path)["reply"]) or {}).get("claim"))
    claims = {n: dict(kind=cohort[n]["kind"], claims=len(f), tiers=dict(Counter(v["tier"] for v in f.values())),
                      represented=len(used[n] & set(f)),
                      withheld_minor=sum(v.get("withheldAs") == "minor" for v in f.values()),
                      withheld_minor_unchecked=sum(v.get("withheldAs") == "minor" and not v.get("check") for v in f.values()),
                      withheld_minor_corroborated=sum(v.get("withheldAs") == "minor" and v["corroborated"] for v in f.values()))
              for n, f in sorted(reviews.items())}
    return dict(fingerprint=marks["fingerprint"], usage=marks["usage"], reads_outside=marks["reads_outside"],
                checks=checks, reviews=claims)


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    truth = read(folder / "calibration.json")
    out = dict(calibration={n: dict(inputs=v["inputs"], violations=v["violations"]) for n, v in truth.items()})
    for i, label in ((1, "first"), (2, "second")):
        if (folder / f"grade-{i}.json").exists():
            out[label] = summarize(folder, i)
    print(json.dumps(out, indent=1, sort_keys=True))
