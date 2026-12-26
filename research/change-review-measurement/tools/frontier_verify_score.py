"""Rebuild the two paths and score private replies. No model calls or source in the output."""
import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median

from frontier_context import replay as context_replay
from frontier_single import run_single
from frontier_patch_check import calls, examples
from frontier_results import costs, references
from frontier_screen import COVERAGE, packets
from frontier_verify import canonical, jobset, screen_result, tasks, trial

VERDICTS = {"additional", "covered", "unsupported", "uncertain"}


def decision(row, sources):
    label = row["verdict"]
    if label not in VERDICTS or not all(isinstance(row[k], str) for k in ("reason", "test", "file", "quote")):
        raise ValueError("Invalid verification fields")
    if not row["reason"].strip() or (label == "additional") != bool(row["test"].strip()):
        raise ValueError("Missing reason or inconsistent test")
    quote = row["quote"]
    match = (12 <= len(quote.strip()) <= 240 and quote in sources.get(row["file"], ""))
    return dict(verdict=label, exact=match, flagged=label == "additional" and match)


def verdicts(job, record):
    kind, rows = canonical(record["reply"]["result"], job["mapping"])
    return kind, {job["mapping"][r["key"]]: decision(r, job["sources"]) for r in rows}


def summary(rows, refs):
    chosen = {k for k, v in rows.items() if v["flagged"]}
    original = {k: ref["consensus"] for k, ref in refs.items()}
    known = {k for k in refs if original[k] == "residual"}
    return dict(checked=len(rows), flagged=len(chosen),
                raw_additional=sum(r["verdict"] == "additional" for r in rows.values()),
                counts=dict(Counter(original.get(k, "transfer") for k in chosen)),
                missing=sorted(known - chosen), unchecked=sorted(known - rows.keys()),
                unverified=sorted(k for k, r in rows.items() if r["verdict"] == "additional" and not r["exact"]),
                flags=sorted(chosen))


def compare(arms):
    a, b = arms["all"], arms["selected"]
    if not b.keys() <= a.keys():
        raise ValueError("Selection outside full sample")
    return dict(filtered=sorted(k for k in a.keys() - b.keys() if a[k]["flagged"]),
                only_all=sorted(k for k in b if a[k]["flagged"] and not b[k]["flagged"]),
                only_selected=sorted(k for k in b if b[k]["flagged"] and not a[k]["flagged"]))


def collect(blocks, folder, refs):
    stages = {stage: [] for stage in ("screen", "selected", "all", "controls")}
    elapsed = {"all": [], "selected": []}
    formats = {stage: Counter() for stage in stages}
    results, times = {}, {}
    for case, block, order, reverse in tasks(blocks):
        first, calls_by_arm, controls = trial(folder, case, block, order, reverse)
        stages["screen"].append(first)
        fmt, picked = screen_result(first, block["screen"][order])
        formats["screen"][fmt] += 1
        arms = results.setdefault(order, dict(all={}, selected={}, controls={}))
        times[case + "/" + order] = t = dict(all=0, selected=first["seconds"], screen=first["seconds"])
        for arm, (job, record) in calls_by_arm.items():
            stages[arm].append(record)
            kind, scores = verdicts(job, record)
            formats[arm][kind] += 1
            if scores.keys() != (picked if arm == "selected" else block["items"].keys()):
                raise ValueError("Routing error")
            arms[arm].update(scores)
            t[arm] = round(t[arm] + record["seconds"], 3)
        for arm in elapsed:
            elapsed[arm].append(t[arm])
        for key, (job, record) in controls.items():
            stages["controls"].append(record)
            kind, scores = verdicts(job, record)
            formats["controls"][kind] += 1
            if set(scores) != {key}:
                raise ValueError("Wrong control")
            arms["controls"].update(scores)
    by_order = {}
    for order, arms in results.items():
        if len(arms["all"]) != 25 or len(arms["controls"]) != 9:
            raise ValueError("Incomplete order")
        by_order[order] = {arm: summary(arms[arm], refs) for arm in elapsed}
        by_order[order]["changes"] = compare(arms)
        by_order[order]["controls"] = sorted(k for k, v in arms["controls"].items() if v["flagged"])
    paths = {}
    for arm, durations in elapsed.items():
        records = stages[arm] + (stages["screen"] if arm == "selected" else [])
        paths[arm] = dict(**costs(records), median_review_s=round(median(durations), 3),
                          max_review_s=max(durations))
    return dict(stages={k: dict(**costs(v), formats=dict(formats[k])) for k, v in stages.items()},
                paths=paths, by_order=by_order, times=times, results=results)


def score_patches(samples, folder):
    by_model = {}
    for row, job, model, record in calls(samples, folder):
        out = by_model.setdefault(model, dict(records=[], cases={}))
        out["records"].append(record)
        kind, answers = verdicts(job, record)
        result, = answers.values()
        group = out["cases"].setdefault(row["case"], {})
        group[row["secondary"]] = dict(job=row["job"], shape=kind, **result)
    for model, out in by_model.items():
        cases = out["cases"]
        out.update(costs(out.pop("records")))
        out["missed"] = sorted(k for k, v in cases.items() if not v["fail"]["flagged"])
        out["stale"] = sorted(k for k, v in cases.items() if v["pass"]["flagged"])
        out["distinguished"] = sorted(k for k, v in cases.items()
                                      if v["fail"]["flagged"] and v["pass"]["verdict"] in ("covered", "unsupported")
                                      and v["pass"]["exact"])
    return by_model


def context_score(blocks, samples, folder, status_only=False):
    records = []
    variants = {}
    formats = Counter()
    for name, kind, job, record in context_replay(blocks, samples, folder, status_only=status_only):
        shape, rows = verdicts(job, record)
        formats[shape] += 1
        records.append(record)
        entry = variants.setdefault(name, {}).setdefault(kind, dict(files=len(job["sources"]), runs=[]))
        entry["runs"].append(dict(answers=rows, seconds=record["seconds"]))
    return dict(**costs(records), contrasts=variants, formats=dict(formats))


def single_score(blocks, folder, refs):
    calls, formats, results, times = {"all": [], "controls": []}, Counter(), {}, {}
    for case, order, arm, job, record in run_single(blocks, folder):
        shape, rows = verdicts(job, record)
        group = "all" if arm == "all" else "controls"
        if arm == "all":
            times[case + "/" + order] = record["seconds"]
        formats[shape] += 1
        calls[group].append(record)
        results.setdefault(order, dict(all={}, controls={}))[group].update(rows)
    by_order = {}
    for order, arms in results.items():
        if len(arms["all"]) != 25 or len(arms["controls"]) != 9:
            raise ValueError("Incomplete comparison")
        by_order[order] = dict(all=summary(arms["all"], refs),
                               controls=sorted(k for k, v in arms["controls"].items() if v["flagged"]))
    return dict(times=times, by_order=by_order, results=results, formats=dict(formats),
                stages={k: costs(v) for k, v in calls.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("dev", "context", "folder"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    blocks = jobset(args.dev, args.context)
    refs = references(packets(args.dev, args.context, COVERAGE))
    data = collect(blocks, args.folder, refs)
    samples = examples(blocks, args.context)
    data["patches"] = score_patches(samples, args.folder)
    data["context"] = context_score(blocks, samples, args.folder)
    data["status"] = context_score(blocks, samples, args.folder, status_only=True)
    data["single"] = single_score(blocks, args.folder, refs)
    print(json.dumps(data, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
