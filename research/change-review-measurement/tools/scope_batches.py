"""Replay seven complete Sonnet verification batches in both orders. Reuse the joint baseline."""
import argparse
import json
import os
from pathlib import Path

from frontier_results import costs, references
from frontier_screen import COVERAGE, packets
from frontier_verify import jobset, obtain, packet, tasks
from scope_trial import render, score_packet


def replay(dev, context, previous, folder, action):
    refs = references(packets(dev, context, COVERAGE))
    records = dict(joint=[], split=[])
    results = {}
    for case, block, order, _ in tasks(jobset(dev, context)):
        job = packet(block, list(block["screen"][order]["mapping"].values()))
        baseline = obtain(previous, case, "single0-" + order, job, "sonnet", False)
        if action == "check":
            continue
        split = render(job, "split")
        trial = obtain(folder, case, "batch-" + order, split, "sonnet", action == "run")
        for arm, item, record in (("joint", job, baseline), ("split", split, trial)):
            records[arm].append(record)
            rows = score_packet(record["reply"]["result"], item, arm)
            for key, row in rows.items():
                label = refs[key]["consensus"] if key in refs else "transfer"
                result = results.setdefault(key, dict(reference=label, joint={}, split={}))
                result[arm][order] = row
    if action == "check":
        return
    if len(results) != 25 or any(len(r[a]) != 2 for r in results.values() for a in records):
        raise ValueError("Missing comparison")
    return dict(cost={k: costs(v) for k, v in records.items()}, results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "check", "score"])
    for arg in ("dev", "context", "previous", "folder"):
        parser.add_argument(arg, type=Path)
    os.umask(0o077)
    data = replay(**vars(parser.parse_args()))
    if data:
        print(json.dumps(data, indent=2, sort_keys=True))
