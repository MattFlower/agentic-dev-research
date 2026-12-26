"""End-to-end offline checks of a Tempest pair_evidence binary on the private pilot."""
import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import subprocess
from tempfile import TemporaryDirectory

from frontier_verify import VERIFY, packet
from pair_evidence import inputs, original, read, selected, verify


def fingerprint(root):
    return {p.relative_to(root): sha256(p.read_bytes()).digest()
            for p in root.rglob("*") if p.is_file()}


def exercise(binary, root, case, block, folder, scratch):
    """Never send the CLI's private output to the console."""
    cid = case["id"]
    counts = Counter()

    sensitive = [block["request"], *block["sources"].values()]
    sensitive.extend(f["failureScenario"] for f in block["report"]["findings"] if f["failureScenario"])

    def invoke(action, label, *args, reject=False, data=root):
        path = scratch / (label + ".json")
        prior = path.read_bytes() if path.exists() else None
        proc = subprocess.run([binary, action, "--eval-dir", data, "--case", cid,
                               "--out", path, *args], cwd=scratch, capture_output=True, timeout=30)
        if any(s.encode() in proc.stdout + proc.stderr for s in sensitive):
            raise ValueError("Private evidence appeared in process output")
        if reject:
            if proc.returncode != 2 or (path.read_bytes() if path.exists() else None) != prior:
                raise ValueError("Invalid replay accepted or crashed: " + label)
            counts["rejected"] += 1
            return
        if proc.returncode or path.is_symlink() or stat.S_IMODE(path.stat().st_mode) != 0o600:
            raise ValueError("Check private output for " + label)
        return read(path)

    export = invoke("extract", "export")
    if (export["sources"] != block["sources"] or export["request"] != block["request"]
            or len(export["pairs"]) != len(block["items"])
            or len(export["pendingAsks"]) != sum(f["tier"] == "ask" for f in block["report"]["findings"])):
        raise ValueError("Inconsistent extraction")
    asks = {f["id"]: original(f) for f in block["report"]["findings"] if f["tier"] == "ask"}
    if {r["findingId"]: original(r) for r in export["pendingAsks"]} != asks:
        raise ValueError("Pending context drift")
    exported = {p["findingId"]: p for p in export["pairs"]}
    if exported.keys() != block["items"].keys():
        raise ValueError("Wrong final finding IDs")
    for pair in export["pairs"]:
        fid = pair["findingId"]
        if ({role: original(pair[role]) for role in ("lead", "other")} != block["items"][fid]
                or pair["eligibility"]["isResearchCandidate"] != (fid in block["candidates"])):
            raise ValueError("Account or eligibility drift")
    counts.update(reviews=1, pairs=len(export["pairs"]), pending=len(export["pendingAsks"]))
    # The chosen folder is user-owned. Refusing unsafe output must never change its mode.
    shared = scratch / "shared"
    shared.mkdir()
    shared.chmod(0o750)
    invoke("extract", "shared/new", reject=True)
    if stat.S_IMODE(shared.stat().st_mode) != 0o750:
        raise ValueError("Changed permissions on an existing directory")
    if not block["items"]:
        invoke("export-verifier", "no-job", reject=True)
        counts["empty"] += 1
        return counts

    _, orders = verify(block, folder, cid, False)
    ids = sorted(block["items"], key=lambda k: int(k[1:]))
    for order, sequence in zip(orders, (ids, ids[::-1]), strict=True):
        name = order["name"]
        job = invoke("export-verifier", name, "--finding-ids", ",".join(sequence))
        planned = packet(block, sequence, retain=True)
        if (job["payload"] != json.loads(planned["prompt"].removeprefix(VERIFY))
                or not job["prompt"].startswith(VERIFY)
                or json.loads(job["prompt"][len(VERIFY):]) != job["payload"]):
            raise ValueError("Job differs from the research verifier")
        if job["mapping"] != planned["mapping"]:
            raise ValueError("Wrong order")
        counts["matchedPayloads"] += 1
        # Exercise the importer with an explicit replay, separate from original call records.
        # Never mark this envelope as an actual provider response to a new prompt.
        rows = [order["answers"][fid] for fid in sequence]
        result = {k: job[k] for k in ("schemaVersion", "verifierContractVersion", "caseId",
                                     "repeat", "reportId", "snapshotDigest", "jobDigest")}
        result.update(runLabel="offline-replay", reply=dict(answers=rows))
        saved = scratch / (name + "-result.json")
        saved.write_text(json.dumps(result))
        flags = ["--job", scratch / (name + ".json"), "--verifier-result", saved]
        ingested = invoke("ingest-verifier", name + "-scored", *flags)
        if ingested["pendingAsks"] != export["pendingAsks"]:
            raise ValueError("Lost Ask first context")
        if sorted(p["findingId"] for p in ingested["pairs"]) != sorted(exported):
            raise ValueError("Lost assigned finding")
        for pair in ingested["pairs"]:
            fid = pair["findingId"]
            evidence = pair["secondaryEvidence"]
            expected = order["answers"][fid]
            if (any(evidence[k] != expected[k] for k in ("verdict", "test", "reason", "quote", "file"))
                    or pair["comparisonArms"]["markedForStudy"] or not evidence["quoteVerified"]
                    or not all(pair[k] == v for k, v in exported[fid].items())):
                raise ValueError("Covered evidence changed the assignment")
        counts["ingested"] += 1
        # A planted answer only exercises routing. It is never counted as a genuine proposed test.
        positive = dict(rows[0], verdict="additional", test="synthetic test", reason="synthetic reason")
        saved.write_text(json.dumps(result | dict(reply=dict(answers=[positive, *rows[1:]]))))
        planted = invoke("ingest-verifier", name + "-planted", *flags)
        selected_pair, = [p for p in planted["pairs"] if p["comparisonArms"]["markedForStudy"]]
        arms = selected_pair["comparisonArms"]
        overlays = [arms[k] for k in ("leadOnly", "leadPlusTest", "leadPlusTestAndReason")]
        if (selected_pair["findingId"] != sequence[0] or
                [(x.get("additionalTest"), x.get("additionalReason")) for x in overlays] !=
                [(None, None), (positive["test"], None), (positive["test"], positive["reason"])]):
            raise ValueError("Comparison text or key drift")
        counts["plantedRoutes"] += 1
        for kind, change in [
            ("stale", dict(jobDigest="0" * 64)),
            ("wrong-snapshot", dict(snapshotDigest="0" * 64)),
            ("duplicate", dict(reply=dict(answers=[rows[0]] * len(rows)))),
            ("missing", dict(reply=dict(answers=rows[:-1]))),
            ("misquoted", dict(reply=dict(answers=[dict(rows[0], quote="Nonexistent source fragment"),
                                                 *rows[1:]]))),
        ]:
            saved.write_text(json.dumps(result | change))
            invoke("ingest-verifier", name + "-" + kind, *flags, reject=True)
        repeated = json.dumps(result).replace('"verdict":', '"verdict": "additional", "verdict":', 1)
        saved.write_text(repeated)
        invoke("ingest-verifier", name + "-repeated-field", *flags, reject=True)
        raw = json.dumps(result["reply"]).replace('"verdict":', '"verdict": "additional", "verdict":', 1)
        envelope = {k: v for k, v in result.items() if k != "reply"}
        saved.write_text(json.dumps(dict(envelope, rawReply=raw)))
        invoke("ingest-verifier", name + "-raw-repeated-field", *flags, reject=True)
        saved.write_text(json.dumps(result))
        changed = deepcopy(block["report"])
        next(f for f in changed["findings"] if f["tier"] == "ask")["title"] += " (changed)"
        alt = scratch / (name + "-altered")
        for key, doc in [(f"reports/{cid}.1.json", changed),
                         (f"captures/{cid}.1.json", block["capture"])]:
            target = alt / key
            target.parent.mkdir(mode=0o700, parents=True)
            target.write_text(json.dumps(doc))
        snap = Path("data/change-reviews") / (changed["id"] + ".snapshot.json")
        (alt / snap).parent.mkdir(mode=0o700, parents=True)
        (alt / snap).write_bytes((root / snap).read_bytes())
        invoke("extract", name + "-altered-extract", data=alt)
        invoke("ingest-verifier", name + "-changed-ask", *flags, data=alt, reject=True)
        (scratch / (name + "-existing.json")).write_text("keep original")
        invoke("extract", name + "-existing", reject=True)
    return counts


def audit(binary, cases, root, repo, folder):
    os.umask(0o077)
    before = fingerprint(root)
    totals = Counter()
    try:
        for case in selected(cases):
            block = inputs(case, root, repo)
            with TemporaryDirectory(dir=folder) as tmp:
                totals.update(exercise(binary, root, case, block, folder, Path(tmp)))
    finally:
        if fingerprint(root) != before:
            raise ValueError("Replay changed original evaluation artifacts")
    return dict(totals, originalFilesUnchanged=len(before))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("binary", "cases", "root", "repo", "folder"):
        parser.add_argument(arg, type=Path)
    print(json.dumps(audit(**vars(parser.parse_args())), indent=2, sort_keys=True))
