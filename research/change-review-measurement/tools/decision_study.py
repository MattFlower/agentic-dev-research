"""Score blind dev assessments locally. Export classifications, never finding text."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from statistics import median

from claim_audit import DATA, classify, load
from prepare_judging import claim, joint_packets, repair_packets
from tier_conflicts import reason, reports, tokens


ID_TOKEN = re.compile(r"\bF[0-9]+\b", re.I)


def standalone_reason(text):
    """Strict preview. Keep ranking and claim, omit a potentially stale explanation."""
    return None if ID_TOKEN.search(text) else text


def preview_finding(finding):
    check = finding.get("check", {})
    text = check.get("harmWhy", "")
    if standalone_reason(text) is not None:
        return finding
    return dict(finding, check=dict(check, harmWhy=""))


def reference_preview():
    counts = defaultdict(Counter)
    for _, _, findings in reports():
        for f in findings:
            check = f.get("check", {})
            text = check.get("harmWhy")
            if text:
                group = counts[f["tier"]]
                group["entries"] += 1
                group["serious"] += check["harm"] == "serious"
                if not preview_finding(f)["check"]["harmWhy"]:
                    group["omitted"] += 1
                    group["serious_omitted"] += check["harm"] == "serious"
    return dict(counts)


def answers(path, expected, allowed, intent=False):
    return validate(load(path)["answers"], expected, allowed, intent)


def validate(data, expected, allowed, intent=False):
    if sorted(a["key"] for a in data) != sorted(expected):
        raise ValueError("Missing, extra or duplicate key")
    for a in data:
        if a["verdict"] not in allowed or not a.get("why", "").strip():
            raise ValueError("Invalid decision")
        if intent and a.get("action") not in {"fix", "ask", "leave", "unknown"}:
            raise ValueError("Invalid action")
    return {a["key"]: a for a in data}


def joint_outcomes(root):
    directory = root / "judge-joint"
    jobs, mapping = joint_packets()
    if mapping != load(directory / "keys.json"):
        raise ValueError("Joint identities differ")
    decisions, cost = {}, 0
    for path in sorted(directory.glob("review-*.txt")):
        case = path.name.split(".")[0]
        packet = json.loads(path.read_text().splitlines()[-1])["items"]
        allowed = {"fix", "ask", "leave", "separate", "unknown"}
        first = load(path.with_suffix(".claude.out"))
        cost += first["total_cost_usd"]
        retry = path.with_suffix(".retry.out")
        if retry.exists():
            supplement = load(retry)
            cost += supplement["total_cost_usd"]
            raw = []
            for response in (first, supplement):
                if response["is_error"] or "claude-opus-5-5" not in response["modelUsage"]:
                    raise ValueError("Failed joint response")
                text = response["result"]
                raw.extend(json.loads(text[text.index("{"):text.rindex("}")+1])["answers"])
            claude = validate(raw, packet, allowed)
        else:
            claude = answers(path.with_suffix(".claude.json"), packet, allowed)
        pair = [claude, answers(path.with_suffix(".codex.json"), packet, allowed)]
        for key, value in packet.items():
            if (case, key) in decisions or value != jobs[case][key]:
                raise ValueError("Unexpected joint comparison")
            decisions[case, key] = [a[key]["verdict"] for a in pair]
    if decisions.keys() != {(c, k) for c in jobs for k in jobs[c]}:
        raise ValueError("Incomplete joint comparison")
    return decisions, round(cost, 4)


def collect(root, study):
    directory = root / ("judge-" + study)
    mapping = load(directory / "keys.json")
    intent = study == "intent"
    if not intent:
        if mapping != repair_packets()[1] or mapping != load(root / "judge-text/keys.json"):
            raise ValueError("Pair identities differ")
        joint, joint_cost = joint_outcomes(root)
    labels = load(DATA / "labels.json")["cases"]
    items = {(arm, case, f["id"]): f for arm, case, fs in reports() for f in fs}
    rows, costs, times = [], [], []
    seen = set()
    for path in sorted(directory.glob("review-*.txt")):
        case = path.name.split(".")[0]
        packet = json.loads(path.read_text().splitlines()[-1])["items"]
        allowed = ({"direct", "related", "contrary", "absent", "unknown"} if intent else
                   {"same", "partial", "distinct", "invalid", "unknown"})
        judges = [answers(path.with_suffix("." + m + ".json"), packet, allowed, intent)
                  for m in ("claude", "codex")]
        costs.append(load(path.with_suffix(".claude.out"))["total_cost_usd"])
        if not intent:
            predictions = []
            for order in ("forward", "reverse"):
                p = root / "judge-text" / (path.stem + "." + order + ".json")
                text = json.loads(p.with_suffix(".txt").read_text().splitlines()[-1])["items"]
                expected = packet if order == "forward" else {k: v[::-1] for k, v in packet.items()}
                if text != expected:
                    raise ValueError("Prediction pairs differ from judge inputs")
                predictions.append(answers(p, packet, allowed - {"invalid"}))
                times.append(load(p)["seconds"])
        for key in packet:
            if (case, key) in seen:
                raise ValueError("Duplicate packet")
            seen.add((case, key))
            arm, left, right = mapping[case][key]
            a = items[arm, case, left]
            row = dict(case=case, key=key, arm=arm, left=left,
                       claude=judges[0][key]["verdict"], codex=judges[1][key]["verdict"])
            if intent:
                check = a["check"]
                quote, src = (("passage", "passageSource") if reason(a) == "reading" else
                              ("quote", "source"))
                if packet[key] != dict(claim(a), citation=check[quote], source=check[src]):
                    raise ValueError("Mismatched citation packet")
                row.update(group=right, claude_action=judges[0][key]["action"],
                           codex_action=judges[1][key]["action"], historical=classify(labels[case], a)[0])
            else:
                b = items[arm, case, right]
                if packet[key] != [claim(a), claim(b)]:
                    raise ValueError("Mismatched claim packet")
                x, y = tokens(a), tokens(b)
                group = ("same_tier" if a["tier"] == b["tier"] else
                         "exact" if a["line"] == b["line"] else "near")
                row.update(right=right, group=group, forward=predictions[0][key]["verdict"],
                           reverse=predictions[1][key]["verdict"],
                           title=len(x & y) >= 3 and 2 * len(x & y) >= min(len(x), len(y)))
                if group == "exact":
                    fix, ask = (a, b) if a["tier"] == "fix" else (b, a)
                    ca, co = joint[case, key]
                    row.update(claude_joint=ca, codex_joint=co, reason=reason(ask),
                               fix_checked=bool(fix.get("check")), fix_id=fix["id"],
                               historical_fix=classify(labels[case], fix)[0])
            rows.append(row)
    if not seen or seen != {(c, k) for c, m in mapping.items() for k in m}:
        raise ValueError("Incomplete packet coverage")
    result = dict(rows=rows, claude_usd=round(sum(costs), 4), packets=len(costs))
    if times:
        result["text_median_seconds"] = median(times)
        result["joint_claude_usd"] = joint_cost
    return result


def consensus(row, suffix=""):
    a, b = (row[j + suffix] for j in ("claude", "codex"))
    return a if a == b else "disputed"


def summarize(rows):
    groups = defaultdict(Counter)
    for r in rows:
        counts = groups[r["group"]]
        verdict = consensus(r)
        counts["pairs" if "forward" in r else "entries"] += 1
        counts[verdict] += 1
        if "forward" in r:
            if r["group"] == "exact":
                counts["joint_" + verdict + "_" + consensus(r, "_joint")] += 1
            if r["forward"] != r["reverse"]:
                counts["changed_verdict"] += 1
            if (r["forward"] == "same") != (r["reverse"] == "same"):
                counts["changed_match"] += 1
            for rule, selected in [("title", r["title"]), ("forward", r["forward"] == "same"),
                                   ("reverse", r["reverse"] == "same"),
                                   ("twice", r["forward"] == r["reverse"] == "same")]:
                if selected:
                    counts[rule + "_" + verdict] += 1
        else:
            counts["action_" + consensus(r, "_action")] += 1
    return {k: dict(v) for k, v in sorted(groups.items())}


def ranking(root, full=False):
    output = {}
    expected = None
    prefix = "fullharm-" if full else "harm-"
    names = ("base", "standalone", "standalone2", "base2") if full else (
        "base1", "standalone1", "standalone2", "base2")
    for name in names:
        batches, ratings, refs, cost = [], {}, [], 0
        for path in sorted((root / (prefix + name) / "runs").glob("*.json")):
            run = load(path)
            case = run["case"]
            for batch in run["runs"]:
                if batch.get("error") or batch["cost"]["models"] != ["claude-haiku-5-5"]:
                    raise ValueError(f"Failed or unexpected model in {path}")
                cost += batch["cost"]["usd"]
                batches.append((case, batch["asked"]))
                text = json.loads(batch["printed"])["result"]
                rows = json.loads(text[text.index("{"):text.rindex("}")+1])["findings"]
                if sorted(r["key"] for r in rows) != sorted(batch["asked"]):
                    raise ValueError(f"Incomplete harm batch in {path}")
                for r in rows:
                    key = case + "/" + r["key"]
                    if key in ratings or not r["because"].strip():
                        raise ValueError(f"Duplicate or missing explanation {key}")
                    ratings[key] = run["placed"][r["key"]]
                    if standalone_reason(r["because"]) is None:
                        refs.append(key)
        if len(ratings) != (64 if full else 43) or set(ratings.values()) - {"serious", "limited"}:
            raise ValueError(f"Unexpected rating coverage in {name}")
        if len({c for c, _ in batches}) != 6 or (expected is not None and expected != batches):
            raise ValueError(f"Different or missing batches in {name}")
        expected = batches
        key = name + "1" if name in {"base", "standalone"} else name
        output[key] = dict(batches=len(batches), ratings=ratings, references=refs,
                           claude_usd=round(cost, 4))
    cases = {case for case, _ in expected}
    ranked = {case + "/" + f["id"] for arm, case, fs in reports()
              if arm == "opus-xhigh+codex-6.2-run2" and case in cases
              for f in fs if f.get("check", {}).get("harmWhy")}
    if not ratings.keys() <= ranked or (full and ratings.keys() != ranked):
        raise ValueError("Wrong ranked cohort")
    return output


def differences(runs):
    """Compare ratings by finding, including within-prompt variation."""
    def count(left, right):
        a, b = runs[left]["ratings"], runs[right]["ratings"]
        if not a or a.keys() != b.keys():
            raise ValueError("Incomparable rating inputs")
        return sum(value != b[key] for key, value in a.items())
    return dict(base_repeats=count("base1", "base2"),
                standalone_repeats=count("standalone1", "standalone2"),
                first_comparison=count("base1", "standalone1"),
                second_comparison=count("base2", "standalone2"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("study", choices=["repairs", "intent", "ranking"])
    args = parser.parse_args()
    if args.study == "ranking":
        result = dict(stock=ranking(args.root), full=ranking(args.root, full=True),
                      historical=reference_preview())
        result["differences"] = {key: differences(result[key]) for key in ("stock", "full")}
    else:
        result = collect(args.root, args.study)
        result["summary"] = summarize(result["rows"])
    print(json.dumps(result, indent=2, sort_keys=True))
