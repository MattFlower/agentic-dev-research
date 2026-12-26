"""Offline audit of the capture helper on disposable copies of the 15 dev reviews."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from expanded_pairs import read, replay, summarize, visible, PREFIXES
from repair_context import HERE, saved_cases


def reviewed_repo(repo, target, head, expected):
    """Reconstruct the reviewed tree, with the original clone as read-only object storage."""
    def git(root, *args, data=None):
        return subprocess.check_output(["git", "-C", root, *args], input=data, timeout=30)

    if not all(re.fullmatch(r"[a-f0-9]{40}", key) for key in (head, expected)):
        raise ValueError("Missing revision")
    target.mkdir()
    git(target, "init", "-q")
    objects = git(repo, "rev-parse", "--path-format=absolute", "--git-path", "objects")
    if len(objects.splitlines()) != 1:
        raise ValueError("Unexpected object store")
    (target / ".git/objects/info/alternates").write_bytes(objects)
    entries = git(repo, "ls-tree", "-z", head).split(b"\0")
    tree = b"".join(e + b"\0" for e in entries if e and e.partition(b"\t")[2] != b"evals")
    if git(target, "mktree", "-z", data=tree).decode().strip() != expected:
        raise ValueError("Different reviewed tree")
    git(target, "read-tree", expected)


def check_files(before, after, expected):
    old, new = before["files"], after["files"]
    if (dict(after, files=old) != before or new.keys() - old.keys() != expected.keys()
            or any(new.get(path) != row for path, row in old.items())):
        raise ValueError("Original snapshot changed or unexpected files added")
    for path, content in expected.items():
        if new[path] != dict(content=content, truncated=False):
            raise ValueError("Wrong source bytes")


def exercise(case, args, work):
    cid = case["id"]
    filename = cid + ".1.json"
    src = args.archive / "fresh"
    report = read(src / "reports" / filename)
    if not re.fullmatch(r"cr-[a-z0-9-]+", report["id"]):
        raise ValueError("Unsafe review ID")
    key = Path("data/change-reviews") / (report["id"] + ".snapshot.json")
    capture = Path("captures") / filename
    facts = Path("reports") / filename
    dest = work / "fresh"
    before = read(src / key)
    pairs, _, _ = visible(report, read(src / capture))
    wanted = {v["file"] for pair in pairs.values() for v in pair.values()} - before["files"].keys()
    repo = work / "repo"
    reviewed_repo(args.repo, repo, case["head"], report["reviewedTree"])
    expected = {}
    for path in sorted(wanted):
        if (not path.startswith(PREFIXES) or any(p in ("", ".", "..", ".git") for p in path.split("/"))):
            raise ValueError("Unexpected file")
        expected[path] = subprocess.check_output(
            ["git", "-C", repo, "cat-file", "blob", report["reviewedTree"] + ":" + path]).decode()
        # No checkout. Plant a conflicting working copy only for each missing path.
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text("unreviewed working copy\n")
    for rel in [key, capture, facts]:
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / rel, dest / rel)
    if args.driver:
        output = work / "augmented.json"
        subprocess.run([args.driver, repo, dest / facts, dest / capture, dest / key, output],
                       check=True, stdout=subprocess.DEVNULL, timeout=60)
        check_files(before, read(output), expected)
        output.replace(dest / key)
        if any((dest / rel).read_bytes() != (src / rel).read_bytes() for rel in (capture, facts)):
            raise ValueError("Report or capture changed")
    answers = work / "answers"
    answers.mkdir()
    for path in (args.archive / "answers").glob(cid + "-*.json"):
        shutil.copyfile(path, answers / path.name)
    opts = argparse.Namespace(run=work, repo=args.repo, binary=args.binary, action="grade", supplement=False)
    with TemporaryDirectory(dir=work) as scratch:
        result, calls, _, _ = replay(case, opts, Path(scratch))
    return dict(result, kind=case["kind"]), len(calls), len(wanted)


def audit(args):
    cases = saved_cases(args.archive)
    planned = read(HERE / "expanded-pairs.json")["reviews"]
    recovered = read(HERE / "expanded-supplement.json")["reviews"]
    if args.driver:
        planned = [*recovered, *planned[1:]]
    def hashes():
        return {p: sha256(p.read_bytes()).digest() for pattern in
                ("fresh/reports/*.json", "fresh/captures/*.json", "fresh/data/change-reviews/*.snapshot.json",
                 "cases.json", "answers/*.json") for p in args.archive.glob(pattern)}
    baseline = hashes()
    rows, calls, missing = [], 0, 0
    for case, expected in zip(cases, planned, strict=True):
        with TemporaryDirectory(dir=args.scratch) as tmp:
            row, imported, count = exercise(case, args, Path(tmp))
            if row != expected:
                raise ValueError("Unexpected result for " + case["id"])
            rows.append(row)
            calls += imported
            missing += count
    if hashes() != baseline:
        raise ValueError("Private inputs changed")
    return dict(totals=summarize(rows), saved_replies=calls, originally_missing_files=missing,
                unchanged_inputs=len(baseline), augmented=args.driver is not None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "binary", "archive", "scratch"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--driver", type=Path)
    options = parser.parse_args()
    os.umask(0o077)
    for path in (options.archive, options.scratch):
        if not path.is_dir() or path != path.resolve() or path.stat().st_mode & 0o077:
            raise ValueError("Use private absolute directories")
    print(json.dumps(audit(options), sort_keys=True, indent=2))
