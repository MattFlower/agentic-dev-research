"""Produce release-safe results. Reports, judge rationales and model logs stay private."""
from argparse import ArgumentParser
from pathlib import Path
import json

from claim_audit import DATA, load
from judge_results import collect
from paired_stages import paired, ARMS
from route_rescue import paths


def pilot(root, judges):
    result = {}
    for name in ("base-current", "route-current"):
        findings = []
        for case in ("review-050", "review-070"):
            run = load(root / name / "runs" / (case + ".1.json"))
            if any(batch.get("error") for batch in run["runs"]):
                raise ValueError("Incomplete pilot")
            for batch in run["runs"]:
                findings.extend((case, fid) for fid in batch["asked"])
            for row in judges:
                if row["case"] == case:
                    row[name] = run["placed"].get(row["ids"][0], "unasked")
        result[name] = findings
    if result["base-current"] != result["route-current"]:
        raise ValueError("Unpaired pilot")
    return judges


def summary(root):
    ids = (DATA / "subset.txt").read_text().strip().split(",")
    dev = [c for c in load(root / "dev.json")["cases"]
           if c.get("split") == "dev" and c["id"] in ids]
    assert len(dev) == len(ids) == 17
    repeated = [c for c in dev if c["id"] in
                ("review-044", "review-070", "review-073", "review-103", "review-106")]
    result = {s: paired(s, arms, dev, root) for s, arms in ARMS.items()}
    result["repeat"] = paired("check", ["base-repeat", "route-repeat"], repeated, root,
                              "opus-xhigh+codex-6.2-run2")
    result["pilot"] = pilot(root, collect(root, "current"))
    result["screen"] = collect(root, "screen")
    result["gaps"] = collect(root, "gaps")
    base = load(root / "current/summary.json")["summary"]
    result["pilot_harness"] = {k: base[k] for k in
        ("foundReported", "foundShown", "foundFix", "named", "findings", "requiredDefects")}
    result["targeted"] = {}
    selected = load(DATA.parent / "route-rescue.json")
    for name in ["check-A", "base-repeat", "base-current"]:
        decisions = {}
        for packet in (root / ("narrow-" + name) / "runs").glob("*.json"):
            run = load(packet)
            new_paths = paths(run)
            for fid, tier in run["placed"].items():
                decisions[run["case"] + "/" + fid] = [tier, fid in new_paths]
        expected = {row[0] + "/" + row[1] for row in selected[name]}
        if set(decisions) != expected:
            raise ValueError(f"Missing targeted decisions for {name}")
        result["targeted"][name] = dict(sorted(decisions.items()))
    prices = {}
    arms = [name for names in ARMS.values() for name in names]
    for name in arms + ["base-repeat", "route-repeat", "base-current", "route-current",
                        "recover-first", "recover-repeat", "narrow-check-A",
                        "narrow-base-repeat", "narrow-base-current"]:
        batches = [batch for path in (root / name / "runs").glob("*.json")
                   for batch in load(path)["runs"]]
        prices[name] = {"batches": len(batches),
                        "errors": sum(bool(b.get("error")) for b in batches),
                        "usd": round(sum(b["cost"]["usd"] for b in batches), 2)}
    result["replays"] = prices
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(json.dumps(summary(args.root), indent=2))
