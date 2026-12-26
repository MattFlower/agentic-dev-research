"""Matched follow-up. Restore omitted files, leaving pair selection and order alone."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import os

from frontier_patch_check import examples
from frontier_verify import jobset, obtain, packet, screen_result, tasks


def contrasts(blocks, samples, folder):
    for case, block, order, _ in tasks(blocks):
        screen = block["screen"][order]
        first = obtain(folder, case, "screen-" + order, screen, "sonnet", False)
        _, picked = screen_result(first, screen)
        keys = [label for label in screen["mapping"].values() if label in picked]
        if keys:
            small = packet(block, keys)
            large = packet(block, keys, retain=True)
            if small["sources"].keys() < large["sources"].keys():
                yield case + "-" + order, small, large
    # The two matched status patches exercise the same dependency.
    for row, small, _ in samples:
        if row["case"] == "status":
            block = blocks["review-069"]
            edited = dict(block, sources=block["sources"] | small["sources"])
            large = packet(edited, list(small["mapping"].values()), retain=True)
            yield row["job"], small, large


def replay(blocks, samples, folder, run=False, *, status_only=False):
    model = 'sonnet' if status_only else 'opus'
    prefix = 'status-' if status_only else 'context-'
    def one(item):
        i, (name, small, large) = item
        results = []
        for repeat in range(2):
            versions = {"selected": small, "retained": large}
            for kind in list(versions)[::1 if (repeat + i) % 2 == 0 else -1]:
                job = versions[kind]
                result = obtain(folder, prefix + name, kind + str(repeat), job, model, run)
                results.append((name, kind, job, result))
        return results

    jobs = enumerate(contrasts(blocks, samples, folder))
    if status_only:
        jobs = [(i, task) for i, task in jobs if task[0].startswith("job")]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for group in pool.map(one, jobs):
            yield from group


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "check", "status"])
    for arg in ("dev", "context", "folder"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    blocks = jobset(args.dev, args.context)
    samples = examples(blocks, args.context)
    for key, a, b in contrasts(blocks, samples, args.folder):
        print(key, len(a["mapping"]), len(a["sources"]), len(b["sources"]))
    if args.action != "check":
        list(replay(blocks, samples, args.folder, True, status_only=args.action == 'status'))
