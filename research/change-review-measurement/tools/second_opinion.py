"""Compare pinned second-opinion models. Consume private stage_eval runs locally."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from statistics import median
import json

from claim_audit import DATA, classify, load
from screen import added, route

MODELS = {
    "opus": ("claude", "claude-opus-5-5", "high"),
    "sonnet": ("claude", "claude-sonnet-5-5", "high"),
    "haiku": ("claude", "claude-haiku-5-5", "high"),
    "sol": ("codex", "gpt-6.2-sol", "medium"),
    "terralow": ("codex", "gpt-6.1-terra", "low"),
    "terra": ("codex", "gpt-6.1-terra", "medium"),
}
SAVED = ("check-A", "base-repeat", "base-current")
TRANSFER = ("051", "052", "056", "069", "076", "101", "119")


def prepare(root, repo):
    """Select fresh cases without consulting their defect list."""
    cases = {c["id"]: c for c in load(root / "dev.json")["cases"] if c.get("split") == "dev"}
    dest = root / "targeted-transfer"
    dest.mkdir(exist_ok=True)
    for suffix in TRANSFER:
        case = "review-" + suffix
        path = root / "tier-transfer/reports" / (case + ".1.json")
        if not path.exists():
            print(case, "pending")
            continue
        data = load(path)
        if data["notes"] or len(data["reviewers"]) != 2 or not data.get("focused") or any(
                r.get("error") for r in data["reviewers"] + [data["focused"]]):
            raise ValueError(f"Inspect incomplete first pass in {case}")
        files = added(repo, cases[case])
        selected = [f for f in data["findings"] if route(f, files)]
        print(case, len(data["findings"]), "total,", len(selected), "eligible")
        if selected:
            data["findings"] = selected
            (dest / path.name).write_text(json.dumps(data, indent=2))


def controls(root, repo):
    """Diagnostic controls only. No candidate from the original positive PR."""
    labels = load(DATA / "labels.json")["cases"]
    reports = DATA / "models/opus-xhigh+codex-6.2/reports"
    cases = {c["id"]: c for c in load(root / "dev.json")["cases"] if c.get("split") == "dev"}
    dest = root / "targeted-controls"
    dest.mkdir(exist_ok=True)
    result = {}
    for path in sorted(reports.glob("*.1.json")):
        case = path.name.split(".")[0]
        if case == "review-070":
            continue
        meta = cases[case]
        files = added(repo, meta)
        report = load(path)
        selected = [f for f in report["findings"] if f.get("focused") and f["file"] in files
                    and f["tier"] in {"ask", "fix"} and f.get("check")]
        if not selected:
            continue
        for f in selected:
            kind, idx = classify(labels[case], f)
            if idx is not None and not meta["defects"][idx].get("required"):
                idx = None
            result["controls/" + case + "/" + f["id"]] = [kind, idx]
        report["findings"] = selected
        (dest / path.name).write_text(json.dumps(report, indent=2))
    (root / "control-labels.json").write_text(json.dumps(result))
    return result


def saved_labels():
    rows = load(DATA.parent / "route-rescue.json")
    current = load(DATA.parent / "live-results.json")["pilot"]
    result = {}
    for group in SAVED:
        for case, fid, label, index, _ in rows[group]:
            if group == "base-current":
                row = next(r for r in current if r["case"] == case and r["ids"] == [fid])
                if row["codex"] != row["claude"] or row.get("codex_index") != row.get("claude_index"):
                    raise ValueError("Unresolved pilot label")
                label, index = row["codex"], row.get("codex_index")
            result["/".join((group, case, fid))] = [label, index]
    return result


def transfer_labels(root):
    from judge_results import collect
    result = {}
    cases = {c["id"]: c for c in load(root / "dev.json")["cases"] if c.get("split") == "dev"}
    opinions = collect(root, "transfer")
    for item in opinions:
        case = item["case"]
        key = "/".join(("transfer", case, item["ids"][0]))
        # Neither judge can grant recall credit or label a disputed claim real alone.
        index = item.get("claude_index")
        defects = cases[case].get("defects", [])
        if (type(index) is not int or index != item.get("codex_index")
                or not 0 <= index < len(defects) or not defects[index].get("required")):
            index = None
        kind = item["claude"] if item["claude"] == item["codex"] else "disputed"
        result[key] = [kind, index]
    return result, opinions


def promoted(tier):
    # The checker can advise Fix. This second opinion only flags for a person.
    if tier not in {"ask", "fix", "withheld", "follow_up", "unanswered"}:
        raise ValueError(tier)
    return tier in {"ask", "fix"}


def decision(tier):
    if tier == "unanswered":
        return "unanswered"
    return "ask" if promoted(tier) else "no_change"


def measure(root, model, repeat, groups, labels):
    decisions = {}
    batches = []
    for group in groups:
        directory = root / f"tier-{model}-{repeat}-{group}" / "runs"
        files = sorted((root / ("targeted-" + group)).glob("*.1.json"))
        if not files or {p.name for p in files} != {p.name for p in directory.glob("*.json")}:
            raise ValueError(f"Missing or unexpected run in {directory}")
        for path in files:
            replay = load(directory / path.name)
            key = group + "/" + replay["case"]
            ids = [f["id"] for f in load(path)["findings"]]
            if (replay["case"] != path.name.split(".")[0] or
                    ids != [fid for b in replay["runs"] for fid in b["asked"]] or
                    set(ids) != replay["placed"].keys()):
                raise ValueError(f"Batch mismatch {key}")
            for b in replay["runs"]:
                if b.get("error"):
                    raise ValueError(f"Failed run {key}")
                if MODELS[model][0] == "claude" and b["cost"]["models"] != [MODELS[model][1]]:
                    raise ValueError(f"Unexpected model {key}")
                batches.append([key, b["ms"], b["cost"].get("usd")])
            for fid, tier in replay["placed"].items():
                decisions[key + "/" + fid] = tier
    if decisions.keys() != labels.keys():
        raise ValueError("Claims and answers differ")
    counts = Counter()
    required = set()
    for key, tier in decisions.items():
        kind, index = labels[key]
        if tier == "unanswered":
            counts["unanswered"] += 1
        if promoted(tier):
            counts["added_ask"] += 1
            if index is not None:
                counts["required_entries"] += 1
                required.add((key.split("/")[1], index))
            else:
                counts[kind] += 1
    usd = [b[2] for b in batches]
    return dict(counts=dict(counts, unique_required=len(required)),
                median_seconds=median(b[1] for b in batches)/1000,
                usd=round(sum(usd), 4) if all(v is not None for v in usd) else None,
                batches=batches, decisions=decisions)


def compare(root, groups, labels):
    runs = {}
    for model in MODELS:
        first, second = [measure(root, model, i, groups, labels) for i in (1, 2)]
        changed = [k for k in labels
                   if decision(first["decisions"][k]) != decision(second["decisions"][k])]
        times = sorted(b[1] for result in (first, second) for b in result["batches"])
        runs[model] = dict(runs=[first, second], changed=changed,
                           median_seconds=round(median(times) / 1000, 3),
                           max_seconds=times[-1] / 1000)
    return dict(labels=labels, models=runs)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--diagnostic", action="store_true")
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--controls", type=Path, metavar="REPO")
    parser.add_argument("--prepare", type=Path, metavar="REPO")
    args = parser.parse_args()
    if args.controls:
        print(len(controls(args.root, args.controls)), "controls")
    elif args.prepare:
        prepare(args.root, args.prepare)
    else:
        results = dict(settings=MODELS, saved=compare(args.root, SAVED, saved_labels()))
        if args.diagnostic:
            labels = load(args.root / "control-labels.json")
            results["controls"] = dict(labels=labels, models={
                name: measure(args.root, name, 1, ["controls"], labels) for name in MODELS
            })
        if args.transfer:
            labels, opinions = transfer_labels(args.root)
            results["transfer"] = compare(args.root, ["transfer"], labels)
            results["judges"] = opinions
            results["fresh_cases"] = {}
            for suffix in TRANSFER:
                case = "review-" + suffix
                review = load(args.root / "tier-transfer/reports" / (case + ".1.json"))
                results["fresh_cases"][case] = dict(
                    findings=len(review["findings"]),
                    follow_ups=sum(f["tier"] == "follow_up" for f in review["findings"]),
                    eligible=sum(key.split("/")[1] == case for key in labels),
                )
        print(json.dumps(results, indent=2))
