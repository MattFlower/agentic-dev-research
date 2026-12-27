"""Replay how Change Review orders what it shows. Reads saved reviews only. No provider calls.

usage: order_replay.py STUDY EVAL > ../order-results.json
STUDY is the unaided study's folder. EVAL holds the older saved reviews and labels.json.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import median
import sys

from coverage_report import review_reading, reviews
from coverage_trial import cases
from unaided_trial import answer, read

TIERS = ("fix", "ask", "follow_up")
POLICIES = ("current", "agreement before harm", "agreed group first")
SEVERITY = ("blocker", "major", "minor", "nit")
# Claude and Codex together, as Change Review ships. The first two use its present Codex model.
OLDER = ("opus-xhigh+codex-6.2", "opus-xhigh+codex-6.2-run2", "opus-high+codex-6.3", "opus-xhigh+codex-6.3", "opus-xhigh+codex-6.3-run2")


def key(policy):
    def of(f):
        harm = f["tier"] != "fix" and (f.get("check") or {}).get("harm") == "serious"
        tier, agreed = TIERS.index(f["tier"]), f["corroborated"]
        first = {"current": (tier, not harm, not agreed), "agreement before harm": (tier, not agreed, not harm),
                 # One group across Fix and Ask first. Follow-ups are not the change's, so they stay last.
                 "agreed group first": (tier == 2, not agreed, tier, not harm)}[policy]
        return (*first, SEVERITY.index(f["severity"]), not f["grounded"], f["file"], f["line"])
    return of


def shown(findings):
    return [f for f in findings if f["tier"] in TIERS]


def positions(findings, targets, policy):
    order = [f["id"] for f in sorted(shown(findings), key=key(policy))]
    return {t: order.index(t) + 1 for t in targets if t in order}


def compare(rows):
    """rows: (group, findings, target ids). One target is a claim that matters."""
    out = dict(reviews=len(rows), reproduced=0, shown=0, agreed=0, targets=0, agreed_targets=0, policies={}, by_group={})
    places, groups = {p: [] for p in POLICIES}, {p: defaultdict(Counter) for p in POLICIES[1:]}
    for group, findings, targets in rows:
        listed = shown(findings)
        out["reproduced"] += [f["id"] for f in sorted(listed, key=key("current"))] == [f["id"] for f in listed]
        out["shown"] += len(listed)
        out["agreed"] += sum(f["corroborated"] for f in listed)
        where = {p: positions(findings, targets, p) for p in places}
        for t in where["current"]:
            out["targets"] += 1
            out["agreed_targets"] += next(f["corroborated"] for f in listed if f["id"] == t)
            a = where["current"][t]
            for policy in POLICIES:
                b = where[policy][t]
                places[policy].append((b, len(listed)))
                if policy != "current":
                    groups[policy][group]["earlier" if b < a else "later" if b > a else "same"] += 1
    for policy, seen in places.items():
        out["policies"][policy] = dict(median=median(p for p, _ in seen) if seen else None,
                                       **{f"first_{k}": sum(p <= k for p, _ in seen) for k in (3, 5, 10)})
    out["shuffled"] = {f"first_{k}": round(sum(min(1, k / n) for _, n in places["current"]), 1) for k in (3, 5, 10)}
    out["by_group"] = {p: {g: dict(c) for g, c in sorted(v.items())} for p, v in groups.items()}
    return out


def known(study):
    """Must-fix defects both readers matched, as the earliest listed claim for each defect."""
    first, second = cases(study, "dev"), cases(study, "new")
    marks = defaultdict(set)
    for number in ("1", "2"):
        for snaps in read(study / f"readers-{number}.json").values():
            for snap, models in snaps.items():
                if snap == "076b" and len(snaps) > 1:
                    continue
                marks[number, snap].add(frozenset(set.intersection(*map(set, models.values()))))
    said = defaultdict(list)
    for path, _, _, keys, name in review_reading(study):
        obj = answer(read(path)["reply"])
        for k, d in keys.items():
            said[name, d].append(set(obj[k]))
    for (name, _), v in said.items():
        marks["new", name].add(frozenset(set.intersection(*v)))
    fresh, sets = reviews(study), dict(first=[], confirm=[])
    for (which, snap), groups in marks.items():
        findings = fresh[snap] if which == "new" else read(study / "reviews" / which / (first[snap]["id"] + ".json"))["findings"]
        order = [f["id"] for f in shown(findings)]
        targets = {min((i for i in ids if i in order), key=order.index) for ids in groups if set(ids) & set(order)}
        group = second[snap]["source"] if which == "new" else first[snap]["case"]
        sets["confirm" if which == "new" else "first"].append((group, findings, targets))
    return sets


def judged(folder, arm, only_new):
    """Findings two judges called a blocker or major defect of the change, on the 17 older cases."""
    labels, rows, count = read(folder / "labels.json")["cases"], [], Counter()
    for path in sorted((folder / "models" / arm / "reports").glob("*.json")):
        case, findings, targets = path.name.split(".")[0], read(path)["findings"], set()
        titles = {t: j for j in labels.get(case, []) for t in j.get("titles", [])}
        for f in shown(findings):
            j = titles.get(f["title"])
            count["judged" if j else "unjudged"] += 1
            serious = bool(j) and j["verdict"] == "real" and j.get("severity") in ("blocker", "major") and j.get("introduced", True)
            if serious and not (only_new and j.get("recorded") is not None):
                targets.add(f["id"])
        rows.append((case, findings, targets))
    return dict(compare(rows), findings=dict(count))


if __name__ == "__main__":
    study, folder = (Path(p).resolve() for p in sys.argv[1:3])
    out = {name: compare(rows) for name, rows in known(study).items()}
    out["older"] = {arm: dict(all=judged(folder, arm, False), not_on_the_known_list=judged(folder, arm, True)) for arm in OLDER}
    print(json.dumps(out, indent=1, sort_keys=True))
