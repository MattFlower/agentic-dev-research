"""Check Tempest's dev pair exports independently. Only 'verify' contacts a provider."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess

from frontier_results import costs, decode
from frontier_verify import canonical, obtain, packet
from frontier_verify_score import decision

CASES = ("review-050", "review-111", "review-115")
FIELDS = ("title", "file", "line", "failureScenario")


def read(path):
    return decode(path.read_text())


def selected(path):
    cases = read(path)["cases"]
    if (any(c["split"] != "dev" or c["repo"] != "MattFlower/limitless" for c in cases)
            or len({c["id"] for c in cases}) != len(cases)):
        raise ValueError("Expected unambiguous development cases")
    by_id = {c["id"]: c for c in cases}
    result = [by_id[k] for k in CASES]
    if len({" ".join(c["input"]["prompt"].casefold().split()) for c in result}) != len(CASES):
        raise ValueError("Repeated request")
    return result


def original(side):
    return {k: side[k] for k in FIELDS}


def visible(report, capture):
    findings = {f["id"]: f for f in report["findings"]}
    if len(findings) != len(report["findings"]):
        raise ValueError("Repeated finding")
    items, candidates, remapped = {}, set(), 0
    used = [set(), set()]
    for p in capture["acceptedPairs"]:
        fid = p["findingId"]
        f = findings[fid]
        if not f["corroborated"] or f["tier"] != p["finalTier"]:
            raise ValueError("Pair does not match settled finding")
        sides = [p["sideA"], p["sideB"]]
        for i, s in enumerate(sides):
            slot = s["slot"]
            if (s["reviewer"] != i or slot != p["slot" + "AB"[i]] or slot in used[i]
                    or not 0 <= slot < capture["reviewerFindingCounts"][i]):
                raise ValueError("Inconsistent paired slots")
            used[i].add(slot)
        lead = p["leadReviewer"]
        if lead not in (0, 1) or original(sides[lead]) != original(f):
            raise ValueError("Wrong lead")
        if f["tier"] == "withheld":
            continue
        if fid in items or f["tier"] not in {"fix", "ask", "follow_up"}:
            raise ValueError("Invalid visible pair")
        items[fid] = dict(lead=original(sides[lead]), other=original(sides[1-lead]))
        remapped += p["preSortId"] != fid
        if (f["tier"] == "fix" and f["grounded"] and not f["security"]
                and (f.get("check") or {}).get("holds") == "yes"
                and sides[0]["file"] == sides[1]["file"]):
            candidates.add(fid)
    if items.keys() != {k for k, f in findings.items() if f["corroborated"] and f["tier"] != "withheld"}:
        raise ValueError("Missing visible pair")
    return items, candidates, remapped


def inputs(case, root, repo, *, prefixes=("src/", "test/")):
    cid = case["id"]
    name = cid + ".1.json"
    report = read(root / "reports" / name)
    capture = read(root / "captures" / name)
    if (capture["schemaVersion"] != 1 or capture["split"] != "dev"
            or capture["caseId"] != cid or capture["repeat"] != 1
            or report["request"] != case["input"]["prompt"]
            or report["round"]["number"] != 1 or not report["round"].get("fullBecause")
            or report["notes"] or capture["pairingMode"] not in {"model", "skipped"}
            or [(r["agent"], r["model"], r["effort"]) for r in report["reviewers"]]
            != [("Claude", "claude-opus-5-5", "high"), ("Codex", "gpt-6.2-astra", "medium")]
            or any(r.get("error") for r in [*report["reviewers"], report["focused"]])
            or not re.fullmatch(r"cr-[a-z0-9-]+", report["id"])
            or not re.fullmatch("[a-f0-9]{40}", case["head"])):
        raise ValueError("Unexpected review scope or model")
    snap = read(root / "data/change-reviews" / (report["id"] + ".snapshot.json"))
    if (capture["reportId"] != report["id"] or snap["reviewId"] != report["id"]
            or any(report[k] != snap[k] or report[k] != capture[k] for k in ("base", "head"))):
        raise ValueError("Wrong snapshot or capture")
    items, candidates, remapped = visible(report, capture)
    sources = {}
    for path in sorted({s["file"] for pair in items.values() for s in pair.values()}):
        row = snap["files"][path]
        if row["truncated"] or not row["content"] or not path.startswith(prefixes):
            raise ValueError("Incomplete snapshot")
        # Scratch review commit IDs differ from the original case. Check the actual bytes.
        code = subprocess.check_output(["git", "-C", repo, "cat-file", "blob", case["head"] + ":" + path])
        if code != row["content"].encode():
            raise ValueError("Source differs from the pinned development head")
        sources[path] = row["content"]
    return dict(request=report["request"], items=items, sources=sources, controls={},
                candidates=candidates, remapped=remapped, report=report, capture=capture)


def crossed(block):
    """Control only. Swap two non-leads while retaining both assigned Fix leads."""
    if (block["candidates"] != {"F1", "F2"} or block["items"].keys() != block["candidates"]
            or len(block["sources"]) != 1):
        raise ValueError("Control requires the original two eligible pairs")
    a, b = (block["items"][fid] for fid in ("F1", "F2"))
    if (a["lead"]["line"] == b["lead"]["line"]
            or any(x["lead"]["line"] != x["other"]["line"] for x in (a, b))):
        raise ValueError("Control requires distinct, originally aligned lines")
    return dict(block, items={"F1": dict(a, other=b["other"]), "F2": dict(b, other=a["other"])})


def verify(block, folder, cid, run):
    records, orders = [], []
    ids = sorted(block["items"], key=lambda fid: int(fid[1:]))
    if ids:
        for order, keys in (("forward", ids), ("reverse", ids[::-1])):
            job = packet(block, keys, retain=True)
            record = obtain(folder, cid, order, job, "sonnet", run)
            records.append(record)
            shape, rows = canonical(record["reply"]["result"], job["mapping"])
            if any(set(row) != {"key", "test", "reason", "file", "quote", "verdict"} for row in rows):
                raise ValueError("Unexpected verifier fields")
            answers = {job["mapping"][r["key"]]: r for r in rows}
            checks = {fid: decision(row, job["sources"]) for fid, row in answers.items()}
            orders.append(dict(name=order, shape=shape, answers=answers, checks=checks,
                               fenced=record["reply"]["result"].strip().startswith(chr(96) * 3)))
    return records, orders


def stats(block, orders):
    n = len(block["items"])
    if [o["name"] for o in orders] != (["forward", "reverse"] if n else []):
        raise ValueError("Incomplete replay")
    if any(o["checks"].keys() != block["items"].keys() for o in orders):
        raise ValueError("Inconsistent answers")
    hits = [sum(o["checks"][k]["flagged"] for o in orders) for k in block["candidates"]]
    return dict(accepted=len(block["capture"]["acceptedPairs"]), visible=n,
                ask=sum(x["tier"] == "ask" for x in block["report"]["findings"]),
                remapped=block["remapped"], candidates=len(hits), both=hits.count(2),
                once=hits.count(1), orders=[
                    dict(name=o["name"], shape=o["shape"], fenced=o["fenced"],
                         exact=sum(x["exact"] for x in o["checks"].values()),
                         verdicts=dict(Counter(x["verdict"] for x in o["checks"].values())))
                    for o in orders])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["verify", "grade"])
    parser.add_argument("--control", action="store_true", help="Separate synthetic cross-pairing trial")
    parser.add_argument("cases", type=Path)
    parser.add_argument("repo", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    if not args.out.is_dir() or args.out.resolve() != args.out or args.out.stat().st_mode & 0o077:
        raise ValueError("Use a private absolute directory")
    blocks = {c["id"]: inputs(c, args.root, args.repo) for c in selected(args.cases)}
    if args.control:
        blocks = {"crossed": crossed(blocks[CASES[0]])}
    calls, results = [], {}
    for cid, block in blocks.items():
        records, orders = verify(block, args.out, cid, args.action == "verify")
        calls.extend(records)
        results[cid] = stats(block, orders)
    if args.action == "grade":
        print(json.dumps(dict(control=args.control, reviews=list(results.values()), verifier=costs(calls) if calls
                              else {"calls": 0}), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
