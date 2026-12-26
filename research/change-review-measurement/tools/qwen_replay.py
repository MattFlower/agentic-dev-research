"""Offline, paired comparison of two private Qwen4 stage replays."""
import argparse
import json
from pathlib import Path
from statistics import median


MODELS = ("Qwen4-35B-A3B-oQ6h-mtp", "Qwen4-35B-A3B-8bit")
RUNS = {"postcheck-off-exploratory-schema-reminder": 16}
for effort in ("off", "low"):
    for order in ("orig", "perm"):
        RUNS[f"pairing-unmerged-{order}-{effort}"] = 7
    RUNS[f"harm-{effort}-1"] = 18
    RUNS[f"pairing-{effort}-1"] = 16
    for repeat in (1, 2):
        RUNS[f"postcheck-{effort}-{repeat}"] = 16


def read_run(path, model):
    rows = {}
    for file in sorted(path.glob("*.json")):
        item = json.loads(file.read_text())
        response = item["call"].get("response")
        if item["call_id"] != file.stem or not item["prompt"].strip():
            raise ValueError("Wrong call ID or empty prompt")
        if response and response["model"] != model:
            raise ValueError("Unexpected model")
        if not response and item["parsed"]["usable"]:
            raise ValueError("Missing response scored as usable")
        rows[file.stem] = item
    return rows


def timings(rows):
    seconds = [r["call"]["wall_ms"] / 1000 for r in rows.values()]
    return dict(usable=sum(r["parsed"]["usable"] for r in rows.values()),
                total_s=round(sum(seconds), 2), median_s=round(median(seconds), 2))


def matched(a, b, size):
    if a.keys() != b.keys() or len(a) != size:
        raise ValueError("Incomplete or different cohorts")
    if any(a[k]["prompt"] != b[k]["prompt"] for k in a):
        raise ValueError("Prompt changed")
    wins = sum(b[k]["call"]["wall_ms"] < a[k]["call"]["wall_ms"] for k in a)
    return dict(calls=size, faster_8bit=wins, oq6h=timings(a), splash=timings(b))


def ratings(rows, batches):
    values = {}
    for case, groups in batches.items():
        for i, pairs in enumerate(groups):
            parsed = rows[f"{case}-b{i}"]["parsed"]
            if not parsed["usable"]:
                continue
            answers = parsed["ratings"]
            if set(answers) != {k for k, _ in pairs} or set(answers.values()) - {"limited", "serious"}:
                raise ValueError("Invalid harm batch")
            for key, fid in pairs:
                values[case + "/" + fid] = answers[key]
    return values


def harm_delta(a, b, reference):
    """Compare top-three membership only on reports fully answered by both."""
    common = a.keys() & b.keys()
    changed = {k for k in common if a[k] != b[k]}
    visible = []
    for case, groups in reference["batches"].items():
        ordered = [case + "/" + fid for group in groups for _, fid in group]
        if ordered and common.issuperset(ordered):
            visible.append([set(sorted(ordered, key=lambda k: run[k] != "serious")[:3])
                            for run in (a, b)])
    return dict(shared=len(common), changed=len(changed),
                agreed_changed=sum(len(set(reference["blind"][k].values())) == 1 for k in changed),
                complete_reports=len(visible), changed_reports=sum(x != y for x, y in visible),
                replaced_top_three=sum(len(x - y) for x, y in visible))


def followups(raw, root, ref):
    """Validate the saved controls and export only counts and timings."""
    result = {}
    for arm in ("direct", "codex", "instructions"):
        directory = root / ("instructions" if arm == "instructions" else "paired")
        runs = json.loads((directory / f"{arm}.json").read_text())["runs"]
        summary = {}
        for name in ("harm-off-1", "pairing-unmerged-orig-off", "pairing-unmerged-perm-off",
                     "postcheck-off-1"):
            rows = read_run(directory / arm / name, MODELS[1])
            matched(read_run(raw / name, MODELS[1]), rows, RUNS[name])
            calls = [r["call"] for r in rows.values()]
            usage = [c["response"]["usage"] for c in calls]
            harness = [c["harness"] for c in calls]
            score = runs[name]["score"]
            stats = timings(rows)
            stats.update(tool_requests=sum(h.get("tool_request", False) for h in harness),
                         median_tools=median(h["tools"] for h in harness),
                         input_tokens=sum(u["input_tokens"] for u in usage),
                         cached_tokens=sum(u["input_tokens_details"]["cached_tokens"] for u in usage),
                         server_s=round(sum(h["server_ms"] for h in harness) / 1000, 2))
            if name.startswith("harm"):
                values = ratings(rows, ref["batches"])
                stats["strict_ratings"] = len(values)
                for label in ("serious", "limited"):
                    group = [v for k, v in values.items() if set(ref["blind"][k].values()) == {label}]
                    stats[f"answered_{label}"] = len(group)
                    stats[f"called_serious_among_{label}"] = group.count("serious")
            elif name.startswith("pairing"):
                stats.update(shared=score["agreement_vs_recorded"]["shared"],
                             extra=score["agreement_vs_recorded"]["only_local"],
                             rejected=score["rejected_edges"])
            else:
                stats.update(conflicts=score["known_conflicts_hit"], decisions=score["decisions"])
            summary[name] = stats
        result[arm] = summary
    for mode, name in (("schema", "postcheck-off-1"),
                       ("both", "postcheck-off-exploratory-schema-reminder")):
        constrained = json.loads((root / mode / "schema.json").read_text())
        rows = read_run(root / mode / "postcheck-off-schema", MODELS[1])
        matched(read_run(raw / name, MODELS[1]), rows, 16)
        score = constrained["score"]
        result[mode] = dict(**timings(rows), conflicts=score["known_conflicts_hit"],
                            decisions=score["decisions"], same_line=score["same_line_fix_ask_links"],
                            rejected=score["rejected_edges"])
    prior = read_run(raw / "harm-low-1", MODELS[1])
    failed = {k: r for k, r in prior.items()
              if r["call"]["response"]["choices"][0]["finish_reason"] == "length"}
    retry = read_run(root / "budget", MODELS[1])
    matched(failed, retry, len(failed))
    off = read_run(raw / "harm-off-1", MODELS[1])
    recovered = [(k, fid, rating) for k, row in retry.items() if row["parsed"]["usable"]
                 for fid, rating in row["parsed"]["ratings"].items()]
    same = sum(off[k]["parsed"]["ratings"][fid] == rating for k, fid, rating in recovered)
    result["budget"] = dict(**timings(retry), calls=len(retry), recovered=len(recovered),
                            agree_with_off=same, batches=[
        dict(thinking=r["call"]["response"]["usage"]["completion_tokens_details"]["reasoning_tokens"],
             finish=r["call"]["response"]["choices"][0]["finish_reason"],
             ratings=len(r["parsed"]["ratings"])) for r in retry.values()])
    return result


def compare(roots, extra=None):
    ref = json.loads((Path(__file__).resolve().parents[1] / "corrected-ranking.json")
                     .read_text())["reconstructed"]
    results = {}
    for name, count in RUNS.items():
        rows = [read_run(root / name, model) for root, model in zip(roots, MODELS, strict=True)]
        result = matched(*rows, count)
        if name.startswith("harm-"):
            a, b = [ratings(group, ref["batches"]) for group in rows]
            result["harm"] = harm_delta(a, b, ref)
            result["haiku_to_8bit"] = {k: harm_delta(v["ratings"], b, ref)
                                       for k, v in ref["runs"].items() if k.startswith("haiku")}
        results[name] = result
    if extra:
        results["followups"] = followups(roots[1], extra, ref)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("oq6h", type=Path)
    parser.add_argument("splash", type=Path)
    parser.add_argument("--followups", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare((args.oq6h, args.splash), args.followups), indent=2, sort_keys=True))
