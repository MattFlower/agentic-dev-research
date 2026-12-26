"""Count potential uses of a handoff on the seven archived reviews. No provider calls."""
from collections import Counter
import json
from pathlib import Path
import sys

from frontier_verify import GROUPS, jobset, obtain, packet, tasks
from scenario_replay import captured_accounts
from scope_trial import score_packet


def measure(dev, context, previous):
    blocks = jobset(dev, context)
    findings = {}
    for cid, b in blocks.items():
        cohort, = [group for group, nums in GROUPS.items() if cid[-3:] in nums]
        root = {"pilot": dev, "new": dev / "scenarios/new", "fresh": context}[cohort]
        report, pairs = captured_accounts(dev, root, cid)
        full = json.loads((root / "fresh/reports" / (cid + ".1.json")).read_text())
        ask_files = {x["file"] for x in full["findings"] if x["tier"] == "ask"}
        for key in b["items"]:
            f, = [x for x in report["findings"] if x["id"] == key.split("/")[1]]
            same = pairs[f["id"]]["other"]["file"] == f["file"]
            findings[key] = dict(tier=f["tier"], security=f["security"], same_file=same,
                                 has_ask=f["file"] in ask_files, checked=f["check"]["holds"] == "yes",
                                 grounded=f["grounded"], orders={})
    frozen = json.loads(Path(__file__).resolve().parents[1].joinpath("scope-batches.json").read_text())["results"]
    for cid, block, order, _ in tasks(blocks):
        job = packet(block, list(block["screen"][order]["mapping"].values()))
        reply = obtain(previous, cid, "single0-" + order, job, "sonnet", False)
        for key, row in score_packet(reply["reply"]["result"], job, "joint").items():
            if frozen[key]["joint"][order] != row:
                raise ValueError("Earlier baseline changed")
            findings[key]["orders"][order] = row["flagged"]
    if findings.keys() != frozen.keys() or any(len(x["orders"]) != 2 for x in findings.values()):
        raise ValueError("Wrong comparison")
    return findings


def counts(rows):
    out = Counter()
    for row in rows.values():
        out["all"] += 1
        if row["tier"] != "fix":
            continue
        out["fix"] += 1
        if row["security"] or not (row["checked"] and row["grounded"] and row["same_file"]):
            continue
        out["candidate"] += 1
        if not all(row["orders"].values()):
            continue
        out["both"] += 1
        if not row["has_ask"]:
            out["no_same_file_ask"] += 1
    return dict(out)


if __name__ == "__main__":
    rows = measure(*map(Path, sys.argv[1:]))
    print(json.dumps(dict(counts=counts(rows), results=rows), sort_keys=True, indent=2))
