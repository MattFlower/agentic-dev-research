"""Offline screens only. No model calls or writes to the case repository."""
import argparse
import itertools
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

import claim_audit as audit

DATA, load = audit.DATA, audit.load


def added(repo, case):
    for sha in (case["base"], case["head"]):
        if not re.fullmatch("[a-f0-9]{7,40}", sha):
            raise ValueError("bad revision")
    result = subprocess.check_output(
        ["git", "-C", repo, "diff", "--no-ext-diff", "-M", "--diff-filter=A",
         "--name-only", "-z", case["base"], case["head"], "--"])
    return set(result.decode().split("\0")) - {""}


def route(f, new):
    check = f.get("check", {})
    return (f["tier"] == "follow_up" and f.get("focused") and f["file"] in new
            and check.get("holds") == "yes" and check.get("cause") == "before"
            and check.get("intent") != "stated")


def recovery(f):
    return (f.get("withheldAs") == "minor" and f.get("trigger") == "unusual"
            and f.get("grounded") and f["consequence"] in
            {"compat_break", "lost_work", "silent_failure", "wrong_result", "crash"}
            and re.search(r"\b(restart|resum|interrup|checkpoint|retry|recover|rollback)",
                          f["title"], re.I))


def tokens(f):
    return set(re.findall(r"[a-z0-9_]{4,}", f["title"].lower())) - set(
        "that from with when after into before this still does than".split())


def overlaps(a, b):
    if (a["tier"] != b["tier"] or a["tier"] not in audit.SHOWN or
            a["file"] != b["file"] or a["line"] != b["line"] or not a["line"] or
            bool(a.get("focused")) == bool(b.get("focused"))):
        return False
    x, y = tokens(a), tokens(b)
    return len(x & y) >= 3 and 2 * len(x & y) >= min(len(x), len(y))


def groups(items):
    # Group for display only. Retain both originals and do not infer corroboration.
    pairs = [(a, b) for a, b in itertools.combinations(items, 2) if overlaps(a, b)]
    degree = Counter(f["id"] for pair in pairs for f in pair)
    for a, b in pairs:
        unique = degree[a["id"]] == degree[b["id"]] == 1
        yield a, b, unique


def screen(cases, labels, arm, new):
    records = {"route": [], "recovery": [], "overlaps": [], "unchecked_fix": []}
    for case in cases:
        key = case["id"]
        items = load(DATA / "models" / arm / "reports" / (key + ".1.json"))["findings"]
        required = {i for i, d in enumerate(case.get("defects", [])) if d.get("required")}
        shown = {audit.classify(labels[key], f)[1] for f in items if f["tier"] in audit.SHOWN}
        for f in items:
            kind, index = audit.classify(labels[key], f)
            record = [key, f["id"], kind, index if index in required - shown else None]
            if f["tier"] == "fix" and not f.get("check"):
                records["unchecked_fix"].append([key, f["id"], kind, index])
            if route(f, new[key]):
                records["route"].append(record)
            if recovery(f):
                records["recovery"].append(record)
        for a, b, unique in groups(items):
            records["overlaps"].append([key, a["id"], b["id"], a["tier"], unique])
    return records


def reading(cases, labels):
    # Same claims, independent invocations of the same reading question.
    stage = DATA / "stages"
    answer = {}
    for name in ["high", "xhigh-1", "xhigh-2"]:
        run = audit.audit(cases, labels, DATA / "arms/focused-built/reports", "reading",
                          stage / ("reading-opus-" + name) / "runs")
        if run["failed"] or run["unanswered"]:
            raise ValueError("partial replay")
        answer[name] = run["details"]
    out = {}
    for left, right in itertools.combinations(answer, 2):
        a, b = answer[left], answer[right]
        assert a.keys() == b.keys()
        moves = Counter()
        for key, (tier, kind, recorded) in a.items():
            if tier != b[key][0]:
                moves[(tier + " to " + b[key][0]) + " " +
                      ("required" if recorded is not None else kind)] += 1
        out[left + " vs " + right] = {"n": len(a), "changes": moves}
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    ids = set((DATA / "subset.txt").read_text().strip().split(","))
    cases = [c for c in load(args.cases)["cases"] if c.get("split") == "dev" and c["id"] in ids]
    assert len(cases) == len(ids) == len({c["id"] for c in cases})
    labels = load(DATA / "labels.json")["cases"]
    new = {c["id"]: added(args.repo, c) for c in cases}
    result = {"reading": reading(cases, labels)}
    for model in ["6.2", "6.3"]:
        for repeat in ["", "-run2"]:
            arm = "opus-xhigh+codex-" + model + repeat
            result[arm] = screen(cases, labels, arm, new)
            report = audit.audit(cases, labels, DATA / "models" / arm / "reports")
            result[arm]["named_required"] = report["required"]
            result[arm]["named_tiers"] = report["tiers"]
            result[arm]["warnings"] = report["review_warnings"]
    for arm in ["opus-high+codex-6.3", "fable-xhigh+codex-6.3", "codex-6.3+gemini-4-carbon-high"]:
        result[arm] = {"overlaps": screen(cases, labels, arm, new)["overlaps"]}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
