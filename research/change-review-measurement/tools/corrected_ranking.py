"""Compare only complete runs with identical report, key, batch and ID inputs."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from statistics import median

from claim_audit import DATA, load
from decision_study import standalone_reason, validate, consensus
from prepare_judging import harm_packets, HARM_PROMPT

ARMS = ["haiku1", "haiku2", "sonnet1", "opus1", "opus2"]
FOCUSED = DATA / "arms/focused-built/reports"


def blind(root, mode, jobs, keys, allowed, prompt):
    folder = root / ("judge-" + mode)
    if load(folder / "keys.json") != keys:
        raise ValueError("Wrong judge inputs")
    definitions = load(root / "dev.json")["cases"]
    if any(c["split"] != "dev" for c in definitions):
        raise ValueError("Use only dev definitions")
    cases = {c["id"]: c for c in definitions}
    results, cost = {}, 0
    for path in sorted(folder.glob("review-*.txt")):
        case = path.name.split(".")[0]
        packet = json.loads(path.read_text().splitlines()[-1])
        if (not path.read_text().startswith(prompt) or packet["request"] != cases[case]["input"]["prompt"]
                or set(packet) != {"items", "request"}):
            raise ValueError("Wrong blind packet")
        readers = {}
        for model in ("claude", "codex"):
            answer = load(path.with_suffix("." + model + ".json"))
            readers[model] = validate(answer["answers"], packet["items"], allowed)
        response = load(path.with_suffix(".claude.out"))
        if response["is_error"] or set(response["modelUsage"]) != {"claude-opus-5-5"}:
            raise ValueError("Unexpected Claude model")
        if "model: gpt-6.2-astra" not in path.with_suffix(".codex.log").read_text()[:600]:
            raise ValueError("Unexpected Codex model")
        cost += response["total_cost_usd"]
        for k, item in packet["items"].items():
            if (case, k) in results or item != jobs[case][k]:
                raise ValueError("Changed or duplicate judge item")
            results[case, k] = {m: r[k]["verdict"] for m, r in readers.items()}
    if set(results) != {(case, k) for case, items in jobs.items() for k in items}:
        raise ValueError("Missing judge items")
    return results, round(cost, 4)


def check_run(run, case, mode, expected):
    if (run["case"] != case or run["report"] != case + ".1" or run["stage"] != "harm"
            or run["mode"] != mode or run.get("mismatches")):
        raise ValueError("Wrong replay")
    if run.get("expected_ids", []) != expected or set(run["placed"]) != set(expected):
        raise ValueError("Wrong placements")
    groups = []
    for batch in run["runs"]:
        asked = batch["asked"]
        ids = batch.get("findingIds") or asked
        if (batch.get("error") or not asked or len(ids) != len(asked) or
                (mode == "reconstructed" and asked != ids)):
            raise ValueError("Invalid batch")
        groups.append(list(zip(asked, ids)))
    if ([fid for group in groups for _, fid in group] != expected
            or len({k for group in groups for k, _ in group}) != len(expected)
            or len(set(expected)) != len(expected)):
        raise ValueError("Missing, duplicate or reordered input")
    return groups


def ratings(root, name, expected, mode):
    folder = root / name / "runs"
    paths = sorted(folder.glob("*.json"))
    if {p.name for p in paths} != {c + ".1.json" for c in expected}:
        raise ValueError("Wrong report set " + name)
    model = "claude-" + name.rstrip("12") + "-5-5"
    values, batches, durations, references, cost = {}, {}, [], [], 0
    for p in paths:
        case = p.name.split(".")[0]
        run = load(p)
        groups = check_run(run, case, mode, expected[case])
        batches[case] = groups
        for batch, group in zip(run["runs"], groups, strict=True):
            response = json.loads(batch["printed"])
            if (batch["cost"]["models"] != [model] or response["is_error"]
                    or set(response["modelUsage"]) != {model}):
                raise ValueError("Unexpected model or failed answer in " + name)
            text = response["result"]
            rows = json.loads(text[text.index("{"):text.rindex("}")+1])["findings"]
            mapping = dict(group)
            if sorted(r["key"] for r in rows) != sorted(mapping):
                raise ValueError("Answer keys differ")
            for row in rows:
                fid = mapping[row["key"]]
                label = row["harm"]
                if label not in {"serious", "limited"} or label != run["placed"][fid]:
                    raise ValueError("Changed or missing rating")
                key = case + "/" + fid
                values[key] = label
                if not row.get("because", "").strip() or not standalone_reason(row["because"]):
                    references.append(key)
            cost += batch["cost"]["usd"]
            durations.append(batch["ms"])
    stats = dict(usd=round(cost, 4), batches=len(durations), median_batch_ms=median(durations),
                 missing_or_reference=references, serious=list(values.values()).count("serious"))
    return values, batches, stats


def matrix(values, truth, keys):
    return dict(Counter(truth[k] + " as " + values[k] for k in keys))


def leading(values, ordered, n=3):
    # The archived Ask list already has the non-harm tie order. Stable partition.
    shown = []
    for ids in ordered.values():
        shown.extend(sorted(ids, key=lambda k: values[k] != "serious")[:n])
    return set(shown)


def top(values, ordered, truth, n=3):
    return sum(truth[k] == "serious" for k in leading(values, ordered, n))


def exact_replays(root):
    from pairing_after_check import PILOT
    expected, recorded, original = {}, {}, {}
    for case in PILOT:
        report = load(root / "fresh/reports" / (case + ".1.json"))
        harm = report["harmStage"]
        if harm.get("failedBatches") or not all(row["answered"] for row in harm["inputs"]):
            raise ValueError("Partial production ranking")
        index = {f["id"]: f for f in report["findings"]}
        expected[case], recorded[case] = [], []
        for row in harm["inputs"]:
            fid = row["findingId"]
            if row["batch"] == len(recorded[case]):
                recorded[case].append([])
            recorded[case][row["batch"]].append((row["inputKey"], fid))
            expected[case].append(fid)
            original[case + "/" + fid] = index[fid]["check"]["harm"]
    results = {}
    for name in ("haiku1", "sonnet1", "opus1"):
        values, groups, stats = ratings(root / "exact", name, expected, "exact")
        if recorded != groups:
            raise ValueError("Exact inputs differ from the original review")
        changed = [k for k in sorted(values) if values[k] != original[k]]
        results[name] = dict(stats, ratings=values, changed=changed)
    return dict(batches=recorded, original=original, runs=results)


def cohort():
    expected, shared = {}, set()
    for path in sorted(FOCUSED.glob("*.1.json")):
        case = path.name.split(".")[0]
        rows = [f for f in load(path)["findings"] if f["tier"] in {"ask", "follow_up"}]
        # Check the tie order against Tempest's order_cmp before using a stable partition.
        order = [(not f["corroborated"], ("blocker", "major", "minor", "nit").index(f["severity"]),
                  not f["grounded"], f["file"], f["line"]) for f in rows]
        if order != sorted(order) or any(f["tier"] != "ask" for f in rows):
            raise ValueError("Changed archive or non-harm sort order")
        expected[case] = [f["id"] for f in rows]
        old = load(DATA / "stages/harm-opus-xhigh-1/runs" / path.name)
        shared.update(case + "/" + fid for fid in expected[case] if fid in old["placed"])
    return expected, shared


def assess(root, names=ARMS):
    expected, shared = cohort()
    jobs, keys = harm_packets()
    judges, cost = blind(root, "harm", jobs, keys, {"serious", "limited", "invalid", "unknown"}, HARM_PROMPT)
    labels = {c + "/" + keys[c][k]: row for (c, k), row in judges.items()}
    truth = {key: consensus(r) for key, r in labels.items()}
    ordered = {case: [case + "/" + i for i in ids] for case, ids in expected.items()}
    if set(truth) != {k for group in ordered.values() for k in group}:
        raise ValueError("Different judge set")
    groups = {"shared": shared, "restored": set(truth) - shared}
    output = dict(blind=labels, judge_usd=cost, groups={g: sorted(v) for g, v in groups.items()},
                  top3_without_harm=top(dict.fromkeys(truth, "limited"), ordered, truth), runs={})
    runs = {}
    for name in names:
        values, batches, stats = ratings(root, name, expected, "reconstructed")
        if batches != output.setdefault("batches", batches):
            raise ValueError("Batch mismatch")
        runs[name] = values
        output["runs"][name] = dict(stats, ratings=values, top3=top(values, ordered, truth),
                                    by_reader={reader: matrix(values, {k: row[reader] for k, row in labels.items()}, truth)
                                               for reader in ("claude", "codex")},
                                    by_group={g: matrix(values, truth, v) for g, v in groups.items()})
    shown = {name: leading(values, ordered) for name, values in runs.items()}
    output["top3_changes"] = {
        key: dict(verdict=truth[key], shown_in=[name for name, keys in shown.items() if key in keys])
        for key in truth if 0 < sum(key in keys for keys in shown.values()) < len(runs)
    }
    output["differences"] = {a + "/" + b: {g: sum(runs[a][i] != runs[b][i] for i in v)
                            for g, v in groups.items()} for a, b in combinations(names, 2)}
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(json.dumps(dict(reconstructed=assess(args.root), exact=exact_replays(args.root)),
                     indent=2, sort_keys=True))
