"""Native paired-evidence replay. Only verify calls Sonnet on isolated dev data."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from frontier_results import costs, decode
from frontier_verify import VERIFY, obtain, packet
from pair_evidence import inputs, original, read, visible
from recover_pair_sources import recovered_root

IDS = "044 046 056 058 076 079 080 087 096 097 098 113 121 127 128".split()
PRIOR = "045 052 053 069 093 106 119 050 111 115".split()
ORDERS = ("forward", "reverse")
PREFIXES = ("src/", "scripts/", "ui/", "test/", "docs/", "routing/", "integrations/")


def select(path, repo):
    cases = read(path)["cases"]
    if (len(cases) != 49 or len({c["id"] for c in cases}) != len(cases)
            or any(c["split"] != "dev" or c["repo"] != "MattFlower/limitless" for c in cases)):
        raise ValueError("Expected the private development split")
    by_id = {c["id"]: c for c in cases}
    def request(c):
        return " ".join(c["input"]["prompt"].casefold().split())
    seen = {request(by_id["review-" + n]) for n in PRIOR}
    picked = []
    for cid in sorted(by_id):
        c = by_id[cid]
        if request(c) in seen:
            continue
        files = subprocess.check_output(["git", "-C", repo, "diff", "--name-only", c["base"], c["head"], "--"],
                                        text=True).splitlines()
        if any(p.startswith(("src/", "scripts/", "ui/")) for p in files) and any(p.startswith("test/") for p in files):
            picked.append(c)
            seen.add(request(c))
    if [c["id"] for c in picked] != ["review-" + n for n in IDS] or not all(c["snapshot"] for c in picked):
        raise ValueError("Selection differs from the plan")
    return picked


def native(binary, root, cid, scratch, action, name, *args):
    path = scratch / (name + ".json")
    proc = subprocess.run([binary, action, "--eval-dir", root, "--case", cid, "--out", path, *args],
                          capture_output=True, cwd=scratch, timeout=45)
    if proc.returncode == 2 and not path.exists() and action == "ingest-verifier":
        return None
    if proc.returncode or path.is_symlink() or path.stat().st_mode & 0o077:
        raise ValueError("Invalid native output for " + action)
    return read(path)


def prompt_for(job, block, keys):
    expected = packet(block, keys, retain=True)
    if (job["payload"] != json.loads(expected["prompt"].removeprefix(VERIFY))
            or job["mapping"] != expected["mapping"] or not job["prompt"].startswith(VERIFY)
            or decode(job["prompt"][len(VERIFY):]) != job["payload"]):
        raise ValueError("Native verifier inputs differ from the saved accounts")
    return job["prompt"]


def normalized(text):
    reply = decode(text)
    if (not isinstance(reply, dict) or set(reply) != {"answers"}
            or not isinstance(reply["answers"], list)):
        raise ValueError("Unexpected verifier shape")
    return reply


def accepted(ingested, block, job, saved):
    if ingested is None:
        return None
    rows = {r["findingId"]: r for r in ingested["pairs"]}
    if len(rows) != len(ingested["pairs"]) or rows.keys() != block["items"].keys():
        raise ValueError("Finding IDs changed")
    answers = {}
    for result in saved["reply"]["answers"]:
        fid = job["mapping"][result["key"]]
        p = rows[fid]
        evidence = p["secondaryEvidence"]
        mark = result["verdict"] == "additional" and fid in block["candidates"]
        if (any(evidence[k] != result[k] for k in ("verdict", "test", "reason", "file", "quote"))
                or p["comparisonArms"]["markedForStudy"] != mark
                or (mark and not evidence["quoteVerified"])):
            raise ValueError("Evidence drift")
        answers[fid] = evidence
    if answers.keys() != rows.keys():
        raise ValueError("Missing evidence")
    return answers


def candidate_votes(candidates, replies):
    if len(replies) != 2 or any(r is None for r in replies):
        return None
    return {fid: sum(r[fid]["verdict"] == "additional" and r[fid]["quoteVerified"]
                     for r in replies) for fid in sorted(candidates)}


def replay(case, args, scratch):
    cid = case["id"]
    root = args.run / "fresh"
    report = read(root / "reports" / (cid + ".1.json"))
    capture = read(root / "captures" / (cid + ".1.json"))
    supplemental = getattr(args, "supplement", False)
    if (report["notes"] or not report.get("focused") or any(r.get("error") for r in
            [*report["reviewers"], report["focused"]])):
        return (None if supplemental else dict(status="incomplete_review")), [], None, {}
    try:
        block = inputs(case, root, args.repo, prefixes=PREFIXES)
    except KeyError:
        # A secondary account may point to an unchanged file the report never saved.
        # Keep native refusals in the primary count. The separate supplement
        # only reads regular blobs after proving the entire reviewed tree.
        items, candidates, remapped = visible(report, capture)
        snap = read(root / "data/change-reviews" / (report["id"] + ".snapshot.json"))
        missing = {r["file"] for pair in items.values() for r in pair.values()} - snap["files"].keys()
        dest = scratch / "unexpected.json"
        refused = subprocess.run([args.binary, "extract", "--eval-dir", root, "--case", cid,
                                  "--out", dest], capture_output=True, timeout=45)
        if (not missing or refused.returncode != 2 or dest.exists()
                or b"missing from snapshot" not in refused.stderr):
            raise
        if not supplemental:
            return dict(accepted=len(capture["acceptedPairs"]), visible=len(items), remapped=remapped,
                        eligible=len(candidates), pending=sum(f["tier"] == "ask" for f in report["findings"]),
                        status="missing_source", missing=len(missing)), [], None, {}
        root = recovered_root(args.repo, case, root, scratch, missing, PREFIXES)
        block = inputs(case, root, args.repo, prefixes=PREFIXES)
    else:
        if supplemental:
            return None, [], None, {}
    export = native(args.binary, root, cid, scratch, "extract", "extracted")
    pending = {r["id"]: original(r) for r in block["report"]["findings"] if r["tier"] == "ask"}
    if ({r["findingId"]: original(r) for r in export["pendingAsks"]} != pending
            or export["sources"] != block["sources"] or export["request"] != block["request"]
            or {r["findingId"] for r in export["pairs"] if r["eligibility"]["isResearchCandidate"]}
            != block["candidates"] or {r["findingId"]: {role: original(r[role]) for role in ("lead", "other")}
                                       for r in export["pairs"]} != block["items"]):
        raise ValueError("Native export differs from review")
    count = dict(accepted=len(block["capture"]["acceptedPairs"]), visible=len(block["items"]),
                 eligible=len(block["candidates"]), pending=len(pending), remapped=block["remapped"])
    records, replies, orders = [], [], []
    ids = sorted(block["items"], key=lambda f: int(f[1:]))
    if not ids:
        return dict(count, status="empty"), records, block, {}
    for name, keys in zip(ORDERS, (ids, ids[::-1]), strict=True):
        job = native(args.binary, root, cid, scratch, "export-verifier", name, "--finding-ids", ",".join(keys))
        prompt = prompt_for(job, block, keys)
        record = obtain(args.run / "answers", cid, name, dict(prompt=prompt), "sonnet", args.action == "verify")
        records.append(record)
        raw = record["reply"]["result"]
        row = dict(order=name, fenced=raw.strip().startswith(chr(96) * 3))
        orders.append(row)
        try:
            payload = normalized(raw)
        except ValueError:
            row.update(status="format")
            replies.append(None)
            continue
        saved = {k: job[k] for k in ("schemaVersion", "verifierContractVersion", "caseId", "repeat",
                                    "reportId", "snapshotDigest", "jobDigest")}
        saved.update(reply=payload, runLabel=name, model=record["command"][3])
        path = scratch / (name + "-saved.json")
        path.write_text(json.dumps(saved))
        scored = native(args.binary, root, cid, scratch, "ingest-verifier", name + "-scored",
                        "--job", scratch / (name + ".json"), "--verifier-result", path)
        response = accepted(scored, block, job, saved)
        replies.append(response)
        if response is None:
            row.update(status="rejected")
        else:
            row.update(status="accepted", verdicts=dict(Counter(r["verdict"] for r in response.values())))
    votes = candidate_votes(block["candidates"], replies)
    if votes is None:
        return dict(count, orders=orders, status="incomplete"), records, block, {}
    both = {fid: [r[fid] for r in replies] for fid in votes if votes[fid] == 2}
    return dict(count, orders=orders, status="complete", both=len(both),
                once=list(votes.values()).count(1)), records, block, both


def run(args):
    cases = select(args.dev, args.repo)
    if cases != read(args.run / "cases.json")["cases"]:
        raise ValueError("Wrong case file")
    if args.ready:
        cases = [c for c in cases if (args.run / "fresh/reports" / (c["id"] + ".1.json")).exists()]
    def one(c):
        with TemporaryDirectory(dir=args.run) as tmp:
            row, records, block, both = replay(c, args, Path(tmp))
            return (dict(row, kind=c["kind"]) if row else None), records
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(one, cases))
    calls = [r for _, records in results for r in records]
    rows = [row for row, _ in results if row]
    return dict(supplement=args.supplement, reviews=rows, totals=summarize(rows),
                verifier=costs(calls) if calls else {"calls": 0})


def summarize(rows):
    known = [r for r in rows if "visible" in r]
    complete = [r for r in known if r["status"] in ("complete", "empty")]
    totals = {k: sum(r[k] for r in known) for k in ("accepted", "visible", "eligible", "pending", "remapped")}
    totals.update(requests=len(rows), statuses=dict(Counter(r["status"] for r in rows)),
                  measured_requests=len(complete), measured_eligible=sum(r["eligible"] for r in complete),
                  measured_visible=sum(r["visible"] for r in complete),
                  flagged_requests=sum(bool(r.get("both")) for r in complete),
                  flagged_both=sum(r.get("both", 0) for r in complete),
                  flagged_once=sum(r.get("once", 0) for r in complete))
    return totals


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("select", "verify", "grade"))
    p.add_argument("--supplement", action="store_true")
    p.add_argument("--ready", action="store_true")
    for field in ("dev", "repo", "binary", "run"):
        p.add_argument(field, type=Path)
    args = p.parse_args()
    os.umask(0o077)
    if args.run.resolve() != args.run or args.run.stat().st_mode & 0o077:
        raise ValueError("Use a private absolute directory")
    if args.action == "select":
        with (args.run / "cases.json").open("x") as out:
            json.dump(dict(read(args.dev), cases=select(args.dev, args.repo)), out)
        raise SystemExit(0)
    (args.run / "answers").mkdir(exist_ok=True, mode=0o700)
    result = run(args)
    if args.action == "grade":
        print(json.dumps(result, indent=2, sort_keys=True))
