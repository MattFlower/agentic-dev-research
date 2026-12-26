"""Post-discovery check of a present-failure requirement on both archived cohorts."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path

from confirm import prepare, schedule
from frontier_results import costs
from frontier_verify import obtain
from scope_assertion import QUESTION, jobs
from scope_trial import score_packet

NOW = ("Only return additional if that test would FAIL against the supplied source as it stands. "
       "Explain its actual result now. A useful test that already passes, or that would fail only "
       "after a hypothetical edit, is not a current failure.\n")


def present(job):
    marker = QUESTION + "\nReply with one JSON object"
    if not job["prompt"].startswith("Audit a second account") or marker not in job["prompt"]:
        raise ValueError("Not an assertion packet")
    return dict(job, prompt=job["prompt"].replace(marker, QUESTION + NOW + "\nReply with one JSON object", 1))


def inputs(dev, context, repo):
    examples = prepare(dev, repo)
    for key, repeat, arms in schedule(examples, "verify"):
        yield "new", key, str(repeat), present(dict(arms)["question"])
    for study, key, label, job in jobs(dev, context, repo):
        yield study, key, label, present(job)


def evaluate(dev, context, repo, folder, action):
    plan = list(inputs(dev, context, repo))
    if len(plan) != 132 or len({(key, label) for _, key, label, _ in plan}) != len(plan):
        raise ValueError("Changed inventory")
    if action == "check":
        print(len(plan), "inputs")
        return

    def one(task):
        study, key, label, job = task
        saved = obtain(folder, key, "present-" + label, job, "sonnet", action == "run")
        return study, key, label, score_packet(saved["reply"]["result"], job, "joint"), saved

    results = {name: {} for name in ("new", "trial", "batches", "transfer")}
    calls = {name: [] for name in results}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for study, key, label, rows, saved in pool.map(one, plan):
            calls[study].append(saved)
            if study == "batches":
                for item, row in rows.items():
                    results[study].setdefault(item, {})[label] = row
            else:
                row, = rows.values()
                pair = results[study].setdefault(key, [])
                if len(pair) + 1 != int(label):
                    raise ValueError("Missing repeat")
                pair.append(row)
    if action == "score":
        print(json.dumps(dict(cost={k: costs(v) for k, v in calls.items()}, results=results),
                         sort_keys=True, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run", "score"))
    for field in ("dev", "context", "repo", "folder"):
        parser.add_argument(field, type=Path)
    os.umask(0o077)
    evaluate(**vars(parser.parse_args()))
