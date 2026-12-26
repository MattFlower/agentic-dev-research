"""Single-stage Sonnet comparison on the exact saved all-pair and control packets."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path

from frontier_verify import jobset, obtain, tasks, trial


def run_single(blocks, folder, run=False):
    def one(task):
        case, _, order, _ = task
        _, arms, controls = trial(folder, *task)
        out = []
        for index, (name, (job, _)) in enumerate([("all", arms["all"]), *controls.items()]):
            record = obtain(folder, case, f"single{index}-{order}", job, "sonnet", run)
            out.append((case, order, name, job, record))
        return out

    plan = list(tasks(blocks))
    with ThreadPoolExecutor(max_workers=2) as pool:
        for group in pool.map(one, plan[::2] + plan[1::2]):
            yield from group


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "check"])
    for arg in ("dev", "context", "folder"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    blocks = jobset(args.dev, args.context)
    print(len(list(run_single(blocks, args.folder, args.action == "run"))), "verified packets")
