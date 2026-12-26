"""Exploratory offline retrieval audit for the verified paired findings."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

from expanded_pairs import read, visible
from repair_context import saved_cases, titles


def closest(path, changed):
    parts = PurePosixPath(path).with_suffix("").parts
    if not parts or parts[0] != "src" or any(p == ".." for p in parts):
        return None
    for stem in reversed(parts[1:]):
        candidate = "test/" + stem + ".test.ts"
        if candidate in changed:
            return candidate
    return None


def busiest(source, patch):
    """Rank only top-level literal describe blocks with a conventional closing line."""
    groups = {}
    start = None
    for i, line in enumerate(source.splitlines(), 1):
        if re.match(r"""^describe\(["'`]""", line):
            start = i
        elif start and line.rstrip() == "});":
            groups[start] = i
            start = None
    votes = Counter()
    for begin, length in re.findall(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", patch, re.M):
        first = int(begin)
        stop = first + int(length or 1)
        for line, end in groups.items():
            overlap = min(stop, end + 1) - max(first, line)
            if overlap > 0:
                votes[line] += overlap
    best = votes.most_common(2)
    if not best:
        return "no_group", None
    if len(best) > 1 and best[0][1] == best[1][1]:
        return "tie", None
    return "selected", best[0][0]


def audit(run, repo):
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args], timeout=30).decode()

    totals, requests = Counter(), Counter()
    matched = []
    for c in saved_cases(run):
        if not re.fullmatch("[a-f0-9]{40}", c["base"]):
            raise ValueError("Expected a full base revision")
        name = c["id"] + ".1.json"
        report = read(run / "fresh/reports" / name)
        capture = read(run / "fresh/captures" / name)
        if (capture["caseId"] != c["id"] or capture["split"] != "dev"
                or capture["reportId"] != report["id"] or report["request"] != c["input"]["prompt"]):
            raise ValueError("Mixed captures")
        items, eligible, _ = visible(report, capture)
        if not eligible:
            continue
        revs = [c["base"], c["head"]]
        changed = set(git("diff", "--name-only", *revs, "--", "test").splitlines())
        selected = 0
        for fid in eligible:
            test = closest(items[fid]["lead"]["file"], changed)
            if test is None:
                totals["no_file"] += 1
                continue
            src = git("cat-file", "blob", c["head"] + ":" + test)
            patch = git("diff", "--no-ext-diff", "--no-textconv", "--no-color", "--unified=0",
                        *revs, "--", ":(literal)" + test)
            status, line = busiest(src, patch)
            totals[status] += 1
            selected += line is not None
            if c["id"] == "review-044" and fid == "F2":
                expected = 'describe("routing bounded slot waits"'
                matched.append(test == "test/pipeline.test.ts" and line is not None
                               and src.splitlines()[line - 1].startswith(expected) and len(titles(src)) == 33)
        requests["any" if selected else "none"] += 1
    return dict(eligible=sum(totals.values()), pairs=dict(totals), requests=dict(requests),
                reproduced_group=matched == [True])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("repo", type=Path)
    args = p.parse_args()
    print(json.dumps(audit(args.run, args.repo), indent=2, sort_keys=True))
