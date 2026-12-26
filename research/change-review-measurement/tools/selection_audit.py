"""Offline selector comparison. Coverage of known failures is separate from nomination counts."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from expanded_pairs import read, visible
from repair_context import saved_cases
from selected_tests import features, parse, rank, select
from upgrade_checks import CHECKS, controls, probe
from upgrade_trial import TASKS, snapshot


def matches(row, title):
    if not row.get("each"):
        return row["title"] == title
    # A template is evidence of family membership only, never a rendered argument or assertion.
    pattern = re.sub("%[sijdfo]", ".+?", re.escape(row["title"]))
    return bool(re.fullmatch(pattern, title))


def coverage(ranked, path, failed):
    chosen = select(ranked)
    top = ranked[0][1]["path"]
    in_file = [r for _, r in ranked if r["path"] == top]
    def hits(rows):
        return sum(any(r["path"] == path and matches(r, title) for r in rows) for title in failed)
    return dict(failing_checks=len(failed), names=hits(chosen), file=hits(in_file),
                tests_in_file=len(in_file), top_file=top == path)


def measure(args):
    by_case = {v[0]: k for k, v in TASKS.items()}
    totals = Counter()
    groups = {}
    for case in saved_cases(args.run):
        cid = case["id"]
        n = cid[-3:]
        name = cid + ".1.json"
        report = read(args.run / "fresh/reports" / name)
        cap = read(args.run / "fresh/captures" / name)
        if (report["id"] != cap["reportId"] or cap["caseId"] != cid or cap["split"] != "dev"
                or report["request"] != case["input"]["prompt"] or not re.fullmatch("[0-9a-f]{40}", case["base"])):
            raise ValueError("Wrong case")
        pairs, eligible, _ = visible(report, cap)
        if not eligible:
            continue
        changed = set(subprocess.check_output(["git", "-C", args.repo, "diff", "--name-only", case["base"],
                                               case["head"], "--", "test"], text=True).splitlines())
        task = by_case.get(n)
        with TemporaryDirectory(dir=args.scratch) as d:
            root = Path(d) / (task or "case")
            if task:
                snapshot(args.repo, case, root, args.deps, install=True)
            else:
                root.mkdir()
                with (root.parent / "tests.tar").open("xb") as f:
                    subprocess.run(["git", "-C", args.repo, "archive", case["head"], "test"], stdout=f, check=True)
                subprocess.run(["tar", "-xf", root.parent / "tests.tar", "-C", root], check=True)
            literal = features(parse(root, args.deps))
            expanded = features(parse(root, args.deps, families=True))
            for fid in sorted(eligible):
                lead = pairs[fid]["lead"]
                chosen = select(rank(literal, lead["file"], [lead], changed))
                totals["eligible"] += 1
                totals["any"] += bool(chosen)
                totals["changed"] += any(r["path"] in changed for r in chosen)
                totals["unchanged"] += any(r["path"] not in changed for r in chosen)
                imports = {r["path"] for r, _, _, _, deps in literal[0] if lead["file"] in deps}
                totals["direct_import"] += any(r["path"] in imports for r in chosen)
            if task:
                _, target, ids, _ = TASKS[task]
                path = "test/" + CHECKS[task][0] + ".test.ts"
                code = controls(task, (root / target).read_text())["permissive"]
                _, bad, _ = probe(root, task, code)
                failed = [key for key in bad if not key.startswith("hidden ")]
            elif n == "044":
                task, ids, path = "scheduling", ["F2"], "test/pipeline.test.ts"
                target = pairs["F2"]["lead"]["file"]
                failed = sorted({line.split(" ", 1)[1] for line in args.failures.read_text().splitlines()
                                 if re.match(r"wait[01]-(?:reason|test)[12] ", line)})
            else:
                continue
            if len(failed) != {"export": 1, "restore": 18, "scheduling": 2}[task]:
                raise ValueError("Changed failures")
            leads = [pairs[i]["lead"] for i in ids]
            groups[task] = {label: coverage(rank(rows, target, leads, changed), path, failed)
                            for label, rows in (("literal", literal), ("with_templates", expanded))}
    return dict(nominations=totals, checks=groups)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "run", "deps", "scratch", "failures"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    os.umask(0o077)
    if args.scratch.resolve() != args.scratch or args.scratch.stat().st_mode & 0o077:
        raise ValueError("Expected a private folder")
    print(json.dumps(measure(args), indent=2, sort_keys=True))
