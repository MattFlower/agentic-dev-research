"""Offline sensitivity analysis on paired dev inputs and an independent parser check."""
import argparse
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from handoff import base, load, tests
from handoff_coverage import CASE, CID, PATH

HERE = Path(__file__).resolve().parent
GROUPS = {"pilot": ["053", "106"], "new": ["052", "069"], "fresh": ["045", "093", "119"]}


def slots(pairs, a, b):
    result = dict(pairs)
    if (len(pairs) != len(result) or len(pairs) != len(set(result.values()))
            or not result.keys() <= a.keys() or not set(result.values()) <= b.keys()):
        raise ValueError("Expected one-to-one pairs within the original reviewer lists")
    return result


def collisions(rows, key):
    f = rows[key]
    return sorted(k for k, g in rows.items() if g["focused"] != f["focused"]
                  and g["file"] == f["file"] and g["line"] == f["line"] and f["line"] > 0)


def audit(root, study, results, effort="low"):
    sources = dict(pilot=root, new=root / "scenarios/new", fresh=study)
    cases = {"review-" + num: sources[group] for group in GROUPS for num in GROUPS[group]}
    dev = load(root / "dev.json")["cases"]
    if any(c["split"] != "dev" for c in dev) or not cases.keys() <= {c["id"] for c in dev}:
        raise ValueError("Expected dev only")
    runs = load(results)["runs"]
    pair_runs = [runs[f"pairing-unmerged-{order}-{effort}"] for order in ("orig", "perm")]
    for run, order in zip(pair_runs, ("original", "permuted")):
        if run["settings"]["reasoning_effort"] != effort or run["order"] != order:
            raise ValueError("Mislabeled reasoning effort or order")
    scores = [run["score"]["per_case"] for run in pair_runs]
    if any(set(v) != set(cases) for v in scores):
        raise ValueError("Different cohorts")
    totals, changes = Counter(), []
    for cid, directory in sorted(cases.items()):
        raw = load(directory / "lists" / (cid + ".1.json"))
        a, b = [{side + str(i): f for i, f in enumerate(items, 1)}
                for side, items in zip("AB", raw["rows"], strict=True)]
        recorded = slots([("A" + str(i+1), "B" + str(j+1)) for i, j in raw["pairs"]], a, b)
        first, second = [slots(s[cid]["local_pairs"], a, b) for s in scores]
        for s in scores:
            row = s[cid]
            if (not row["usable"] or row["rejected_edges"] or row["len_a"] != len(a)
                    or row["len_b"] != len(b) or slots(row["recorded_pairs"], a, b) != recorded):
                raise ValueError("Incomplete or incompatible pairing results")
        for key in sorted(set(first) | set(second) | set(recorded)):
            old, p, q = recorded.get(key), first.get(key), second.get(key)
            alternatives = collisions(b, old) if old else []
            if old:
                group = "same_line_alternative" if alternatives else "no_alternative"
                totals[group] += 1
                if p != q:
                    totals[group + "_changed"] += 1
            if old == p == q:
                continue
            changes.append(dict(case=cid, a=key, recorded=old, original=p, permuted=q,
                                other_pass_same_line=alternatives))
    return dict(counts=dict(totals), changes=changes)


def both_orders(result):
    """Separate stable reference matches from missed matches and new links."""
    totals = result["counts"]
    groups = ("same_line_alternative", "no_alternative")
    summary = {g: Counter(stable_reference=totals.get(g, 0)) for g in groups}
    extras = Counter(both=0, original_only=0, permuted_only=0)
    for change in result["changes"]:
        ref, first, second = (change[k] for k in ("recorded", "original", "permuted"))
        if ref is not None:
            group = groups[0] if change["other_pass_same_line"] else groups[1]
            if first == second == ref:
                raise ValueError("Unchanged match in discrepancy list")
            if ref in (first, second):
                category = "one_order"
            elif first == second:
                category = "stable_miss" if first is None else "stable_other"
            else:
                category = "neither_different"
            summary[group]["stable_reference"] -= 1
            summary[group][category] += 1
        new_first = first if first != ref else None
        new_second = second if second != ref else None
        if new_first and new_first == new_second:
            extras["both"] += 1
        else:
            extras["original_only"] += int(bool(new_first))
            extras["permuted_only"] += int(bool(new_second))
    return dict(reference=summary, extra_links=extras)


def variants(source):
    # Interventions isolate mechanisms. None defines what TAP results the user wants.
    def number(s):
        return s.replace(r"ok(?:\s|$)", r"ok\s+\d+(?:\s|$)")

    def todo(s):
        anchor = "if (failure) {"
        return s.replace(anchor, r"if (failure && !/^not ok\s+\d+.*#\s*TODO\b/i.test(text)) {")

    def recap(s):
        anchor = "for (const line of output.split(/\\r?\\n/)) excerpts.observe(line);"
        return s.replace(anchor, r"""for (const line of output.split(/\r?\n/)) {
    if (/^\d+ tests? failed:$/.test(line)) break;
    excerpts.observe(line);
  }""")

    edits = dict(original=source, numbered=number(source), todo=todo(source), recap=recap(source),
                 combined=recap(todo(number(source))))
    if len(set(edits.values())) != len(edits):
        raise ValueError("Control anchors changed")
    return edits


def parser_probe(study, scratch):
    snap = study / "main/snapshots" / CID
    source = (snap / PATH).read_text()
    if source != (study / "coverage" / CASE / PATH).read_text():
        raise ValueError("Source drift")
    folder = scratch / CASE
    (folder / PATH).parent.mkdir(parents=True)
    (folder / PATH).write_text(source)
    (folder / "test").mkdir()
    prefix, marker, _ = tests(CASE, snap).partition("// The first five tests")
    if not marker:
        raise ValueError("Original test inventory changed")
    (folder / "test/private.test.ts").write_text(prefix + (HERE / "partner_swap.ts").read_text())
    rows = {}
    for label, edit in variants(source).items():
        tag = CASE + "-" + label
        checks = base.run_tests(scratch, CASE, edit, tag, target=PATH, suite="",
                                contract=(9, {"prose", "recap"}, {"numbered"}, "todo"))
        if checks["regressions"] or not checks["guards"]:
            raise ValueError("Guard failed")
        log = (scratch / (tag + ".testlog")).read_text()
        rows[label] = {name[7:]: status for status, name in base.listings(log)
                       if name.startswith("hidden ")}
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("root", "study", "results"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--effort", choices=["low", "off"], default="low")
    parser.add_argument("--compare-orders", action="store_true",
                        help="Summarize saved runs without executing the parser controls")
    args = parser.parse_args()
    result = audit(args.root, args.study, args.results, args.effort)
    if args.compare_orders:
        result["both_orders"] = both_orders(result)
    else:
        with TemporaryDirectory(dir=args.study.resolve()) as tmp:
            result["controls"] = parser_probe(args.study, Path(tmp))
    print(json.dumps(result, indent=2, sort_keys=True))
