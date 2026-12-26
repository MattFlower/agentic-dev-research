"""Compare individual verification decisions against executable outcomes for saved edits."""
import argparse
import json
import os
from pathlib import Path
from random import Random
import shutil
from tempfile import TemporaryDirectory

from frontier_screen import HERE, MODELS
from frontier_verify import jobset, obtain, packet
from handoff import BENCH, CASES, base, tests

CASES_TO_CHECK = ("ci", "status", "quota", "indexes", "excerpt")


def matched(rows, case):
    """Match generator first, then prefer the same instruction. Break ties by saved job id."""
    options = [r for r in rows if r["case"] == case and r["typecheck"] and r["guards"]
               and r["primary"] and not r["regressions"] and r["arm"].startswith(("lead", "related"))]
    candidates = [(x, y) for x in options for y in options if x["model"] == y["model"]
                  and x["outcome"] == "incomplete" and y["outcome"] == "complete"
                  and x["secondary"] == "fail" and y["secondary"] == "pass"]
    if not candidates:
        raise ValueError("No matched pair")
    return min(candidates, key=lambda t: (t[0]["arm"] != t[1]["arm"], t[0]["job"], t[1]["job"]))


def examples(blocks, context):
    rows = json.loads((HERE / "handoff.json").read_text())["rows"]
    directory = context / "main"
    output = []
    for case in CASES_TO_CHECK:
        _, cid, fid, path, _ = CASES[case]
        key = cid + "/" + fid if fid else case + "/supported"
        block = blocks[cid]
        file, = packet(block, [key])["sources"]
        if (directory / case / "test/private.test.ts").read_text() != tests(case, directory / case):
            raise ValueError("Changed tests")
        for row in matched(rows, case):
            original, edit, _ = base.proposal(directory, row)
            if (original != block["sources"][file] or original != (directory / case / path).read_text()
                    or not edit or edit == original):
                raise ValueError("Invalid patch input")
            result = BENCH.read(directory, case, edit, row["job"])
            if any(result[k] != row[k] for k in result):
                raise ValueError("Saved executable results differ")
            updated = dict(block, sources={file: edit})
            output.append((row, packet(updated, [key]), edit))
    Random(2802).shuffle(output)
    return output


def retest(examples, context, folder):
    """Use a fresh copy of each fixture and the existing offline macOS test sandbox."""
    directory = context / "main"
    with TemporaryDirectory(dir=folder) as tmp:
        root = Path(tmp)
        for case in CASES_TO_CHECK:
            shutil.copytree(directory / case, root / case, symlinks=True)
            source = (root / case / CASES[case][3]).read_text()
            BENCH.run(root, case, source, case + "-original")
            base.validate_control("original", BENCH.read(root, case, source, case + "-original"))
        for row, _, edit in examples:
            case, job = row["case"], row["job"]
            BENCH.run(root, case, edit, job)
            result = BENCH.read(root, case, edit, job)
            if any(result[k] != row[k] for k in result):
                raise ValueError("Fresh execution disagrees with archived results")
            print(case, job, result["secondary"])


def calls(examples, folder, run=False):
    for i, (row, job, _) in enumerate(examples):
        for model in list(MODELS)[::1 if i % 2 == 0 else -1]:
            record = obtain(folder, row["job"], model, job, model, run)
            yield row, job, model, record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "retest", "run"])
    for name in ("dev", "context", "folder"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    samples = examples(jobset(args.dev, args.context), args.context)
    if args.action == "run":
        list(calls(samples, args.folder, True))
    elif args.action == "retest":
        retest(samples, args.context, args.folder)
    else:
        for row, _, _ in samples:
            print(row["job"], row["case"], row["model"], row["arm"], row["secondary"])


if __name__ == "__main__":
    main()
