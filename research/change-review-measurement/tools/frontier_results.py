"""Score complete, saved frontier trials. No inference or network access."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
from statistics import median

from frontier_diagnostics import replay
from frontier_pairing import ARMS, cohort, read_call, targeted
from frontier_screen import COVERAGE, HERE, MODELS, packets, transfer


def decode(text):
    def unique(entries):
        if len(dict(entries)) != len(entries):
            raise ValueError("Repeated JSON key")
        return dict(entries)
    text = text.strip()
    fence = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, flags=re.DOTALL)
    return json.loads(fence[1] if fence else text, object_pairs_hook=unique)


def costs(calls):
    return dict(calls=len(calls), cli=sorted({r["version"] for r in calls}),
                estimated_usd=round(sum(r["reply"]["total_cost_usd"] for r in calls), 4),
                median_s=round(median(r["seconds"] for r in calls), 3),
                total_s=round(sum(r["seconds"] for r in calls), 3))


def indices(reply, job):
    pairs, rows = set(), []
    for p in decode(reply)["pairs"]:
        a, b = p["a"], p["b"]
        if not re.fullmatch("A[1-9][0-9]*", a) or not re.fullmatch("B[1-9][0-9]*", b):
            raise ValueError("Inspect noncanonical reply before scoring")
        pairs.add((job["map_a"][a], job["map_b"][b]))
        rows.append((int(a[1:])-1, int(b[1:])-1))
    if any(len({p[i] for p in pairs}) != len(rows) for i in (0, 1)):
        raise ValueError("Reused reviewer slot")
    return pairs, rows


def references(streams):
    refs = {}
    saved = json.loads((HERE / "scenario-replay.json").read_text())
    for group in ("pilot", "new"):
        refs.update(saved[group]["entries"])
    pairs = {k: v for s in streams.values() for k, v in s["forward"]["pairs"].items()}
    if pairs.keys() != refs.keys() or any(p[k] != refs[f][k] for f, p in pairs.items()
                                         for k in ("lead", "pair")):
        raise ValueError("Historical judgments do not match the paired leads")
    return refs


def side(job, label):
    return job["rows_" + label[0].lower()][int(label[1:])-1]


def check_switch(job, a, b, refs):
    old = dict(job["recorded_pairs"])[a]
    fid, = [k for k, account in job["pairs"].items() if account["ids"] == [a, old]]
    lead, = [f for f in job["findings"] if f["id"] == fid]
    chosen, = [f for f in job["findings"] if all(f[k] == side(job, b)[k] for k in
                                               ("title", "file", "line", "failureScenario"))]
    key = job["case"] + "/" + fid
    ref = refs[key]
    if not (ref["lead"] == a and ref["pair"] == [a, old]
            and lead["severity"] == chosen["severity"] == "major"
            and lead["tier"] == chosen["tier"] == "fix"
            and lead["grounded"] and not chosen["grounded"]
            and not chosen["corroborated"] and b in job["map_b"].values()
            and side(job, b)["focused"] and not side(job, old)["focused"]
            and all(side(job, old)[k] == side(job, b)[k] for k in ("file", "line"))
            and len(side(job, b)["failureScenario"].encode()) >
            len(side(job, a)["failureScenario"].encode())):
        raise ValueError("New kind of change requires inspection")
    return dict(finding=key, lead=a, old=old, new=b, other=chosen["id"],
                original_consensus=ref["consensus"])


def pair_score(cases, refs, folder, export):
    trials, native, changes, calls = {}, [], [], []
    alternatives = set()
    for case, jobs in cases.items():
        orig = jobs["O"]
        swaps = dict(targeted(orig))
        alternatives.update((case, arm[1:-1]) for arm in swaps)
        jobs = dict(jobs, **swaps)
        orig_pairs = set(map(tuple, orig["recorded_pairs"]))
        result = trials[case] = {"recorded": orig_pairs}
        for arm, job in jobs.items():
            for repeat in ("1", "2"):
                name = arm + repeat
                call = read_call(folder / f"{case}-{name}.json", job)
                calls.append(call)
                reply = call["reply"]["result"]
                observed, rows = indices(reply, job)
                result[name] = observed
                if dict(observed).keys() != dict(orig_pairs).keys():
                    raise ValueError("New or omitted A requires analysis")
                changed = []
                for a, b in sorted(observed - orig_pairs):
                    change = check_switch(job, a, b, refs)
                    changes.append(dict(arm=name, **change))
                    changed.append(next((i, j) for i, j in rows if
                                        (job["map_a"][f"A{i+1}"], job["map_b"][f"B{j+1}"]) == (a, b)))
                native.append(dict(prompt=job["prompt"], reply=reply, indices=rows, changes=changed,
                                   a=[side(job, x) for x in job["map_a"].values()],
                                   b=[side(job, x) for x in job["map_b"].values()]))
    if len(native) != 50:
        raise ValueError("Incomplete trial")
    if export:
        os.umask(0o077)
        if folder.stat().st_mode & 0o077:
            raise ValueError("Expected private folder")
        with (folder / "packets.json").open("x") as out:
            json.dump(native, out)
    def compare(x, y):
        groups = list(trials.values())
        shared = sum(len(r[x] & r[y]) for r in groups)
        union = sum(len(r[x] | r[y]) for r in groups)
        return dict(shared=shared, union=union, jaccard=round(shared/union, 4),
                    exact=sum(r[x] == r[y] for r in groups))
    lost = [k for k, ref in refs.items() if ref["consensus"] == "residual"
            and all(tuple(ref["pair"]) in pairs for pairs in trials[k.split("/")[0]].values())]
    swaps = [(r[s+"1"], r[s+"2"]) for r in trials.values()
             for s in [key[:-1] for key in r if key.startswith("S") and key.endswith("1")]]
    return dict(**costs(calls), comparisons={x+"_"+y: compare(x, y) for x, y in
                [("recorded", arm) for arm in ARMS] + [("O1", "O2"), ("P1", "P2"), ("O1", "P1"), ("O2", "P2")]},
                accepted=sum(len(p["indices"]) for p in native), same_line=len(alternatives),
                targeted_repeats_equal=sum(a == b for a, b in swaps), switches=changes,
                unchanged_residuals=sorted(lost))


def selections(reply, mapping):
    answers = decode(reply)["answers"]
    by_key = {d["key"]: d for d in answers}
    if (len(answers) != len(mapping) or by_key.keys() != mapping.keys()
            or any(type(d["inspect"]) is not bool or not isinstance(d["reason"], str)
                   or not d["reason"].strip() for d in answers)):
        raise ValueError("Missing, duplicate or malformed screen answer")
    return {mapping[k] for k, d in by_key.items() if d["inspect"]}


def screen_calls(streams, folder):
    for model, cmd in MODELS.items():
        calls, selected = [], {"forward": set(), "reverse": set()}
        for case, jobs in streams.items():
            for order, job in jobs.items():
                r = read_call(folder / f"{case}-{model}-{order}.json", job, cmd)
                calls.append(r)
                selected[order].update(selections(r["reply"]["result"], job["mapping"]))
        yield model, costs(calls), selected


def tally(selected, labels):
    return dict(inspect=len(selected), by_consensus=dict(Counter(labels[k] for k in selected)),
                skipped_residuals=sorted(k for k in labels if labels[k] == "residual" and k not in selected),
                keys=sorted(selected))


def screen_score(streams, refs, folder):
    labels = {k: v["consensus"] for k, v in refs.items()}
    fix = {k: labels[k] for k, v in refs.items() if v["saved_tier"] == "fix"}
    result = {"reference": dict(Counter(labels.values())), "fix": dict(Counter(fix.values()))}
    for model, info, selected in screen_calls(streams, folder):
        by_order = {o: tally(s, labels) for o, s in selected.items()}
        result[model] = dict(**info, **by_order,
            fix={o: tally(s & fix.keys(), fix) for o, s in selected.items()},
            differing=sorted(selected["forward"] ^ selected["reverse"]),
            passed=all(s["inspect"]*2 <= len(labels) and not s["skipped_residuals"]
                       for s in by_order.values()))
    return result


def transfer_score(streams, folder):
    return {model: dict(**info, **{o: sorted(s) for o, s in selected.items()})
            for model, info, selected in screen_calls(streams, folder)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["dev", "context", "folder"]:
        parser.add_argument(name, type=Path)
    parser.add_argument("--export-native", action="store_true")
    args = parser.parse_args()
    streams = packets(args.dev, args.context)
    refs = references(streams)
    result = pair_score(cohort(args.dev, args.context), refs, args.folder, args.export_native)
    coverage = packets(args.dev, args.context, COVERAGE)
    result = dict(pairing=result, diagnostics=replay(args.context),
                  transfer=transfer_score(transfer(args.dev, args.context), args.folder / "transfer"),
                  screen=screen_score(streams, refs, args.folder),
                  coverage=screen_score(coverage, refs, args.folder / "coverage"))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
