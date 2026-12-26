"""Find possible Fix/Ask conflicts in the saved dev reports. Never merge findings."""
from collections import Counter
import itertools
import json

from claim_audit import DATA, classify, load
from screen import tokens


def candidates(items, max_distance=0):
    """Keep ambiguous matches for inspection, including corroborated findings."""
    fixes = [f for f in items if f["tier"] == "fix"]
    asks = [f for f in items if f["tier"] == "ask"]
    for fix, ask in itertools.product(fixes, asks):
        if not fix["file"] or not fix["line"] or fix["line"] <= 0:
            continue
        if fix["file"] != ask["file"] or not ask["line"] or ask["line"] <= 0:
            continue
        if abs(fix["line"] - ask["line"]) > max_distance:
            continue
        if bool(fix.get("focused")) == bool(ask.get("focused")):
            continue
        if not all("Codex" in f["reviewers"] for f in (fix, ask)):
            continue
        yield fix, ask


def reason(ask):
    check = ask.get("check", {})
    if check.get("cause") == "new_path":
        return "new_path"
    if check.get("intent") == "stated":
        return "stated_intent"
    if check.get("reading") == "open":
        return "reading"
    if "not on a line the change wrote" in ask["why"]:
        return "location"
    return "other"


def reports():
    arms = sorted(set(load(DATA.parent / "offline-screen.json")) - {"reading"})
    cases = sorted(set((DATA / "subset.txt").read_text().strip().split(",")))
    for arm, case in itertools.product(arms, cases):
        report = load(DATA / "models" / arm / "reports" / (case + ".1.json"))
        yield arm, case, report["findings"]


def label_coverage():
    labels = load(DATA / "labels.json")["cases"]
    counts = Counter()
    for _, case, items in reports():
        for fix, ask in candidates(items):
            (a, i), (b, j) = (classify(labels[case], f) for f in (fix, ask))
            if "unknown" in (a, b):
                counts["unknown"] += 1
            else:
                counts["same_verdict" if a == b else "different_verdict"] += 1
            if i is not None and i == j:
                counts["shared_recorded_index"] += 1
    return dict(counts)


def scan():
    rows = []
    seen = set()
    for arm, case, items in reports():
        seen.add((arm, case))
        pairs = list(candidates(items))
        degree = Counter(f["id"] for pair in pairs for f in pair)
        for fix, ask in pairs:
            x, y = tokens(fix), tokens(ask)
            shared = len(x & y)
            rows.append(dict(arm=arm, case=case, fix=fix["id"], ask=ask["id"],
                             reason=reason(ask), shared_tokens=shared,
                             corroborated=any(f.get("corroborated") for f in (fix, ask)),
                             title_match=shared >= 3 and 2 * shared >= min(len(x), len(y)),
                             unique_at_line=degree[fix["id"]] == degree[ask["id"]] == 1))
    return dict(reports=len(seen), cases=len({case for _, case in seen}),
                label_coverage=label_coverage(),
                reports_with_pairs=len({(r["arm"], r["case"]) for r in rows}),
                cases_with_pairs=len({r["case"] for r in rows}),
                pairs=len(rows), reasons=dict(Counter(r["reason"] for r in rows)),
                title_matches=sum(r["title_match"] for r in rows),
                with_corroboration=sum(r["corroborated"] for r in rows),
                unique_at_line=sum(r["unique_at_line"] for r in rows), rows=rows)


if __name__ == "__main__":
    print(json.dumps(scan(), indent=2))
