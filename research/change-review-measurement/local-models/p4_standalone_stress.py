#!/usr/bin/env python3
"""Option 2: P4 standalone-explanation ID-leakage stress test (ranking-replay.json).

Replays the exact 64 findings (51 Ask + 13 Follow-ups, 10 batches) across the 6 PRs
in data/models/opus-xhigh+codex-6.2-run2/reports that originally provoked finding-ID
references (`F<n>`) in Haiku's harm explanations (ranking-replay.md):
  review-053, review-097, review-099, review-103, review-106, review-128

Tests BOTH prompts (2 passes each = 40 sequential calls):
  - baseline   (without the standalone prohibition paragraph — Haiku leaked 5 & 3 IDs)
  - standalone (with the standalone prohibition paragraph — Haiku leaked 0 & 0 IDs)

Note: P4 is a biased, previously studied subset cohort selected for ID-reference errors;
keep strictly separate from fresh harm cohorts (F1/F2) and never treat as unbiased accuracy.
"""
from __future__ import annotations

import argparse
from collections import Counter
import datetime as dt
import json
import os
from pathlib import Path
import sys

LOCAL_DIR = Path(__file__).resolve().parent
ROOT = LOCAL_DIR.parent
if str(LOCAL_DIR) not in sys.path:
    sys.path.insert(0, str(LOCAL_DIR))

import benchmark as bm  # noqa: E402
import harm_cohort_audit as hca  # noqa: E402
import tier_a_harm_eval as ta  # noqa: E402

STANDALONE_PARAGRAPH = (
    "Write each explanation so it stands on its own. Describe the concrete harm and how it occurs, "
    "even if another item overlaps. Never cite or compare another finding or mention finding IDs "
    "in the explanation. Use each supplied key only in the key field. "
    "Keep both `harm` and `because` grounded in a realistic, reachable trigger rather than a hypothetical path."
)


def build_p4_prompt(findings_payload: list[dict], prompt_variant: str) -> str:
    if prompt_variant == "standalone":
        instructions = bm.HARM_INSTRUCTIONS
    elif prompt_variant == "baseline":
        if STANDALONE_PARAGRAPH not in bm.HARM_INSTRUCTIONS:
            raise ValueError("Standalone paragraph marker not found in benchmark.HARM_INSTRUCTIONS")
        instructions = bm.HARM_INSTRUCTIONS.replace(STANDALONE_PARAGRAPH + "\n\n", "")
    else:
        raise ValueError(f"Unknown prompt_variant: {prompt_variant!r}")
    return (
        f"{instructions}\n"
        f"Findings:\n\n```json\n{json.dumps(findings_payload, indent=2)}\n```\n\n"
        f"{bm.HARM_OUTPUT_SCHEMA}"
    )


def load_p4_jobs() -> tuple[list[dict], dict]:
    """Load exact 64 findings / 10 batches matching ranking-replay.json['full']."""
    rr = hca.load_json(ROOT / "ranking-replay.json")["full"]
    expected_keys = set(rr["base1"]["ratings"].keys())
    cases_list = sorted({k.split("/")[0] for k in expected_keys})
    reports_dir = ROOT / "data/models/opus-xhigh+codex-6.2-run2/reports"

    jobs = []
    seen_keys = set()
    tier_by_key = {}
    for cid in cases_list:
        rep = hca.load_json(reports_dir / f"{cid}.1.json")
        rows = [f for f in rep["findings"] if (f.get("check") or {}).get("harmWhy")]
        for b_idx in range(0, len(rows), 8):
            chunk = rows[b_idx : b_idx + 8]
            payload = []
            pairs = []
            keys = []
            for f in chunk:
                fid = f["id"]
                full = f"{cid}/{fid}"
                seen_keys.add(full)
                tier_by_key[full] = f["tier"]
                why = ((f.get("check") or {}).get("why") or "").strip()
                if not why:
                    raise ValueError(f"Missing check.why for P4 {full}")
                payload.append({
                    "key": fid,
                    "title": f["title"],
                    "file": f["file"],
                    "line": f["line"],
                    "scenario": f["failureScenario"],
                    "checked": why,
                })
                pairs.append((fid, fid))
                keys.append(fid)
            jobs.append({
                "id": f"P4__{cid}-b{b_idx // 8}",
                "case": cid,
                "batch_index": b_idx // 8,
                "pairs": pairs,
                "keys": keys,
                "payload": payload,
            })

    if seen_keys != expected_keys or len(jobs) != rr["base1"]["batches"]:
        raise ValueError(
            f"P4 reconstruction mismatch: got {len(seen_keys)} items / {len(jobs)} batches, "
            f"expected {len(expected_keys)} / {rr['base1']['batches']}"
        )
    return jobs, {"rr_full": rr, "tier_by_key": tier_by_key, "cases": cases_list}


def score_p4_pass(records: list[dict], rr_full: dict, tier_by_key: dict[str, str], effort: str) -> dict:
    ratings: dict[str, str] = {}
    usable_batches = 0
    id_refs: list[str] = []
    blank_because: list[str] = []
    dup_keys: list[str] = []
    miss_keys: list[str] = []
    extra_keys: list[str] = []
    nat_mis: list[str] = []
    reason_viol = 0
    tels = []

    for rec in records:
        cid = rec["case"]
        p = rec["parsed"]
        nat = rec["native_parse"]
        tel = rec["telemetry"]
        tels.append(tel)
        if not rec.get("error") and p["usable"]:
            usable_batches += 1
        if effort == "off" and ((tel.get("reasoning_tokens") or 0) > 0 or (tel.get("reasoning_chars") or 0) > 0):
            reason_viol += 1
        for k, fid in rec["pairs"]:
            full = f"{cid}/{fid}"
            ratings[full] = p["ratings"].get(k, "unusable")
            nat_val = nat["ratings"].get(k) if nat["ok"] else None
            if not nat["ok"] or nat_val != p["ratings"].get(k):
                nat_mis.append(full)
        id_refs.extend(f"{cid}/{k}" for k in p["id_reference_keys"])
        blank_because.extend(f"{cid}/{k}" for k in p["blank_because_keys"])
        dup_keys.extend(f"{cid}/{k}" for k in p["duplicate_keys"])
        miss_keys.extend(f"{cid}/{k}" for k in p["missing_keys"])
        extra_keys.extend(f"{cid}/{k}" for k in p["extra_keys"])

    vs_haiku = {}
    for hname, hrun in sorted(rr_full.items()):
        hrat = hrun["ratings"]
        ag = sum(ratings.get(k) == hrat[k] for k in hrat)
        bs = sum(ratings.get(k) == "serious" and hrat[k] == "serious" for k in hrat)
        hs = sum(hrat[k] == "serious" for k in hrat)
        vs_haiku[hname] = {
            "agree": ag,
            "agreement_rate": round(ag / len(hrat), 4),
            "haiku_serious": hs,
            "haiku_serious_retained": bs,
            "haiku_serious_retention_rate": round(bs / hs, 4) if hs else None,
        }

    return {
        "total_batches": len(records),
        "usable_batches": usable_batches,
        "total_findings": len(tier_by_key),
        "answered_findings": sum(v in ("serious", "limited") for v in ratings.values()),
        "marked_serious": sum(v == "serious" for v in ratings.values()),
        "marked_limited": sum(v == "limited" for v in ratings.values()),
        "id_reference_count": len(id_refs),
        "id_reference_findings": sorted(id_refs),
        "blank_because_count": len(blank_because),
        "blank_because_findings": sorted(blank_because),
        "duplicate_keys_count": len(dup_keys),
        "missing_keys_count": len(miss_keys),
        "extra_keys_count": len(extra_keys),
        "native_parse_harms_mismatches": sorted(set(nat_mis)),
        "reasoning_zero_violations": reason_viol,
        "vs_haiku_passes": vs_haiku,
        "telemetry": bm.summarize_telemetry(tels),
        "ratings": dict(sorted(ratings.items())),
    }


def run_p4(
    model_id: str,
    effort: str,
    passes: int,
    endpoint: str,
    required_engine: str | None,
    private_root: Path,
    out_path: Path,
    dry_run: bool = False,
) -> dict:
    bm.assert_allowed_model(model_id)
    bm.assert_local_endpoint(endpoint)
    jobs, meta = load_p4_jobs()

    if dry_run:
        return {
            "dry_run": True,
            "model_id": model_id,
            "effort": effort,
            "passes": passes,
            "cases": meta["cases"],
            "batches_per_pass": len(jobs),
            "findings": len(meta["tier_by_key"]),
            "total_calls_planned": len(jobs) * passes * 2,
        }

    api_key = bm.load_local_api_key()
    client = bm.LocalOmlxClient(
        endpoint=endpoint,
        api_key=api_key,
        expected_model=model_id,
        timeout_s=300.0,
        required_engine=required_engine,
    )
    preflight_start = client.preflight()
    vm_start = bm.read_vm_stat()

    slug = bm.MODEL_SLUGS.get(model_id, model_id.lower())
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    private_dir = private_root / f"p4-standalone-{slug}-{effort}-{stamp}"
    private_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(private_root, 0o700)
    os.chmod(private_dir, 0o700)

    runs: dict[str, dict] = {}
    all_tels = []
    for variant in ("baseline", "standalone"):
        for p_idx in range(1, passes + 1):
            rname = f"{variant}-{p_idx}"
            rdir = private_dir / rname
            rdir.mkdir(parents=True, exist_ok=True)
            recs = []
            for j_idx, job in enumerate(jobs, 1):
                prompt = build_p4_prompt(job["payload"], variant)
                call = client.chat_completion(
                    prompt,
                    reasoning_effort=effort,
                    temperature=0.0,
                    max_tokens=16384,
                )
                content = ta.extract_call_content(call)
                err = call.get("error")
                parsed = bm.parse_harm_response(content, job["keys"])
                native = ta.parse_harms_tempest_native_equiv(content)
                tel = bm.extract_telemetry(call)
                all_tels.append(tel)
                raw_p = rdir / f"{job['id']}.json"
                raw_p.write_text(json.dumps({"job_id": job["id"], "variant": variant, "prompt": prompt, "call": call, "parsed": parsed, "native": native, "tel": tel}, indent=2))
                os.chmod(raw_p, 0o600)
                recs.append({
                    "id": job["id"], "case": job["case"], "pairs": job["pairs"],
                    "error": err, "parsed": parsed, "native_parse": native, "telemetry": tel,
                })
                print(
                    f"  [P4/{rname}] ({j_idx}/{len(jobs)}) {job['id']}: usable={parsed['usable']} "
                    f"id_refs={len(parsed['id_reference_keys'])} dup={len(parsed['duplicate_keys'])} wall={tel['wall_ms']}ms",
                    flush=True,
                )
            runs[rname] = score_p4_pass(recs, meta["rr_full"], meta["tier_by_key"], effort)

    preflight_end = client.preflight()
    vm_end = bm.read_vm_stat()

    def flip_summary(a: str, b: str) -> dict:
        ra, rb = runs[a]["ratings"], runs[b]["ratings"]
        flips = [{"key": k, a: ra[k], b: rb[k]} for k in sorted(ra) if ra[k] != rb[k]]
        return {"flips_count": len(flips), "agreement_rate": round((len(ra) - len(flips)) / len(ra), 4), "flips": flips}

    comparisons = {}
    if passes >= 2:
        comparisons["baseline_repeat"] = flip_summary("baseline-1", "baseline-2")
        comparisons["standalone_repeat"] = flip_summary("standalone-1", "standalone-2")
        comparisons["baseline1_vs_standalone1"] = flip_summary("baseline-1", "standalone-1")
        comparisons["baseline2_vs_standalone2"] = flip_summary("baseline-2", "standalone-2")

    haiku_ref = {
        rn: {
            "id_reference_count": len(rv["references"]),
            "id_reference_findings": rv["references"],
            "marked_serious": sum(v == "serious" for v in rv["ratings"].values()),
            "total_findings": len(rv["ratings"]),
        }
        for rn, rv in sorted(meta["rr_full"].items())
    }

    output = {
        "schema_version": 1,
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": "p4_standalone_id_leakage_stress_test",
        "cohort_note": "Biased 6-PR subset cohort from ranking-replay.json (selected for ID-reference errors); kept strictly separate from fresh cohorts F1/F2.",
        "model_id": model_id,
        "serving_engine_required": required_engine,
        "reasoning_effort": effort,
        "passes_per_variant": passes,
        "private_trace_dir_basename": private_dir.name,
        "preflight_start": preflight_start,
        "preflight_end": preflight_end,
        "vm_stat_start": vm_start,
        "vm_stat_end": vm_end,
        "overall_telemetry": bm.summarize_telemetry(all_tels),
        "haiku_reference": haiku_ref,
        "runs": runs,
        "comparisons": comparisons,
    }

    forbidden = []
    for job in jobs[:4]:
        for row in job["payload"][:4]:
            for fld in ("title", "scenario"):
                val = (row.get(fld) or "").strip()
                if len(val) >= 24:
                    forbidden.append(val[:48])
    hca.verify_no_private_text_leak(output, forbidden)

    out_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="Qwen4-35B-A3B-8bit")
    parser.add_argument("--effort", default="off", choices=["off", "low", "high"])
    parser.add_argument("--passes", type=int, default=2)
    parser.add_argument("--endpoint", default=bm.DEFAULT_ENDPOINT)
    parser.add_argument("--require-engine", default="splash")
    parser.add_argument("--private-root", type=Path, default=bm.DEFAULT_PRIVATE_ROOT)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    res = run_p4(
        model_id=args.model,
        effort=args.effort,
        passes=args.passes,
        endpoint=args.endpoint,
        required_engine=args.require_engine,
        private_root=args.private_root,
        out_path=args.out,
        dry_run=args.dry_run,
    )
    if args.dry_run:
        print(json.dumps(res, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
