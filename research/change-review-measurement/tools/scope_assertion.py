"""Test one extra question with unchanged joint fields, decoder and evidence."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path

from frontier_results import costs
from frontier_verify import VERIFY, jobset, obtain, packet, tasks
from scope_transfer import inputs
from scope_trial import plan, previous, score_packet

QUESTION = ("Which concrete input and observable result in the other account could a passing test "
            "of the lead still miss, even if a single edit could fix both?\n")


def prompt(job):
    anchor = "Reply with one JSON object"
    if not job["prompt"].startswith(VERIFY) or VERIFY.count(anchor) != 1:
        raise ValueError("Unexpected verifier prompt")
    return dict(job, prompt=job["prompt"].replace(anchor, QUESTION + "\n" + anchor, 1))


def jobs(dev, context, repo):
    for case, block, order, _ in tasks(jobset(dev, context)):
        job = packet(block, list(block["screen"][order]["mapping"].values()))
        yield "batches", case, order, prompt(job)
    for category, examples in (("trial", previous(dev, context)), ("transfer", inputs(dev, repo))):
        for name, repeat, _ in plan(examples):
            if not name.startswith("review-"):
                yield category, name, str(repeat), prompt(examples[name])


def compare(dev, context, repo, folder, action):
    examples = list(jobs(dev, context, repo))
    if len(examples) != 72:
        raise ValueError("Changed comparison")
    if action == "check":
        print(len(examples), "packets")
        return

    def one(task):
        category, name, label, job = task
        record = obtain(folder, name, "assertion-" + label, job, "sonnet", action == "run")
        rows = score_packet(record["reply"]["result"], job, "joint")
        return category, name, label, rows, record

    groups = ("batches", "trial", "transfer")
    results = {k: {} for k in groups}
    records = {k: [] for k in groups}
    # Separate the two orders in time. Retain the original item labels only for batches.
    queue = examples[:14:2] + [x for x in examples[14:] if x[2] == "1"]
    queue += examples[1:14:2] + [x for x in examples[14:] if x[2] == "2"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for category, name, label, rows, record in pool.map(one, queue):
            records[category].append(record)
            if category == "batches":
                for key, row in rows.items():
                    results[category].setdefault(key, {})[label] = row
            else:
                row, = rows.values()
                if int(label) != len(results[category].setdefault(name, [])) + 1:
                    raise ValueError("Out-of-order observation")
                results[category][name].append(row)
    if action == "score":
        print(json.dumps(dict(cost={k: costs(v) for k, v in records.items()}, results=results),
                         indent=2, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "run", "score"])
    for arg in ("dev", "context", "repo", "folder"):
        parser.add_argument(arg, type=Path)
    os.umask(0o077)
    compare(**vars(parser.parse_args()))
