#!/usr/bin/env python3
"""Tier A offline local-only paired harm evaluation against saved Haiku 5.5 high baselines.

Evaluates a single resident local MLX model (via loopback oMLX) across the six
strictly separated saved-Haiku dev cohorts identified in harm-cohort-audit.json:
  Exact harmStage cohorts:
    - F1_fresh_prs_exact            (2 fresh PRs: review-045, review-119; 11 items / 2 batches)
    - F2a_related_prs_exact         (2 related PRs: review-052, review-069; 17 items / 3 batches)
    - S1_subset_pr_fresh_review     (1 subset PR: review-093; 15 items / 2 batches)
    - P3_exact_pilot                (2 previous pilot PRs: review-053, review-106; 17 items / 3 batches)
  Reconstructed cohorts (no harmStage metadata):
    - F1b_fresh_prs_transfer_repeat (1 fresh PR repeat: review-119; 11 items / 2 batches)
    - F2b_related_prs_transfer      (6 related PRs: 051, 052, 056, 069, 076, 101; 47 items / 8 batches)

Safety & methodology guardrails:
  - Strictly dev-only: verifies dev.json split == "dev" and refuses unknown cases.
  - Strictly single-resident loopback-only: reuses benchmark.py LocalOmlxClient
    (empty ProxyHandler, _NoRedirectHandler, pre-flight loaded_count == 1 +
    exact model allowlist + optional --require-engine before/after every call).
  - Never pools previous cohorts (P3) with fresh PRs (F1/F1b) or related PRs (F2a/F2b),
    and reports exact vs reconstructed cohorts separately.
  - Stores all raw prompts, replies, and reasoning strictly in a private 0o700
    directory outside git. Exported JSON contains only IDs, PR numbers, enums,
    counts, metrics, timings, memory snapshots, and gate evaluations.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import datetime as dt
import json
import math
import os
from pathlib import Path
import sys

LOCAL_DIR = Path(__file__).resolve().parent
ROOT = LOCAL_DIR.parent
if str(LOCAL_DIR) not in sys.path:
    sys.path.insert(0, str(LOCAL_DIR))

import benchmark as bm  # noqa: E402
import harm_cohort_audit as hca  # noqa: E402

SEV_RANK = {"blocker": 0, "major": 1, "minor": 2, "nit": 3}

DEFAULT_COHORTS = (
    "F1_fresh_prs_exact",
    "F2a_related_prs_exact",
    "S1_subset_pr_fresh_review",
    "P3_exact_pilot",
    "F1b_fresh_prs_transfer_repeat",
    "F2b_related_prs_transfer",
)


def cohort_specs(dev_root: Path, ctx_root: Path) -> dict[str, dict]:
    return {
        "F1_fresh_prs_exact": {
            "cohort_group": "fresh_pr_haiku_ready",
            "mode": "exact",
            "reports_dir": ctx_root / "fresh/reports",
            "cases": ("review-045", "review-119"),
        },
        "F2a_related_prs_exact": {
            "cohort_group": "related_pr_haiku_ready",
            "mode": "exact",
            "reports_dir": dev_root / "scenarios/new/fresh/reports",
            "cases": ("review-052", "review-069"),
        },
        "S1_subset_pr_fresh_review": {
            "cohort_group": "subset_pr_fresh_review",
            "mode": "exact",
            "reports_dir": ctx_root / "fresh/reports",
            "cases": ("review-093",),
        },
        "P3_exact_pilot": {
            "cohort_group": "previous_harm_cohort",
            "mode": "exact",
            "reports_dir": dev_root / "fresh/reports",
            "cases": ("review-053", "review-106"),
        },
        "F1b_fresh_prs_transfer_repeat": {
            "cohort_group": "fresh_pr_haiku_ready",
            "mode": "reconstructed",
            "reports_dir": dev_root / "tier-transfer/reports",
            "cases": ("review-119",),
        },
        "F2b_related_prs_transfer": {
            "cohort_group": "related_pr_haiku_ready",
            "mode": "reconstructed",
            "reports_dir": dev_root / "tier-transfer/reports",
            "cases": ("review-051", "review-052", "review-056", "review-069", "review-076", "review-101"),
        },
    }


def load_cohort_jobs(
    cohort_id: str,
    spec: dict,
    cases: dict[str, dict],
    case_meta: dict[str, dict],
) -> tuple[list[dict], dict]:
    """Build exact or reconstructed harm-ranking batch jobs for one cohort."""
    rdir = spec["reports_dir"]
    exact = spec["mode"] == "exact"
    jobs: list[dict] = []
    meta_items: dict[str, dict] = {}
    ask_tie_orders: dict[str, list[dict]] = {}

    for cid in sorted(spec["cases"]):
        if cid not in cases:
            raise ValueError(f"Refusing non-dev/unknown case {cid!r} in cohort {cohort_id}")
        rpath = rdir / f"{cid}.1.json"
        if not rpath.exists():
            raise FileNotFoundError(f"Missing dev report {rpath} for cohort {cohort_id}")
        rep = hca.load_json(rpath)
        by_id = {f["id"]: f for f in rep.get("findings", [])}

        # Deterministic Tempest non-harm tie order for Ask findings
        asks = [f for f in rep.get("findings", []) if f.get("tier") == "ask"]
        asks_sorted = sorted(
            asks,
            key=lambda f: (
                not bool(f.get("corroborated")),
                SEV_RANK.get(f.get("severity", "nit"), 99),
                not bool(f.get("grounded")),
                f.get("file", ""),
                int(f.get("line") or 0),
                f.get("id", ""),
            ),
        )
        ask_tie_orders[cid] = [
            {"key": f"{cid}/{f['id']}", "finding_id": f["id"], "haiku_harm": (f.get("check") or {}).get("harm")}
            for f in asks_sorted
        ]

        if exact:
            hs = rep.get("harmStage")
            if not hs or hs.get("failedBatches"):
                raise ValueError(f"Expected complete harmStage in {rpath}")
            by_batch: dict[int, list[tuple[str, str]]] = defaultdict(list)
            for row in hs.get("inputs", []):
                if not row.get("answered"):
                    raise ValueError(f"Unanswered production harmStage row in {rpath}: {row}")
                by_batch[int(row["batch"])].append((row["inputKey"], row["findingId"]))
            batches = [by_batch[b] for b in sorted(by_batch)]
        else:
            rows = [f for f in rep.get("findings", []) if f.get("tier") in ("ask", "follow_up")]
            batches = [[(f["id"], f["id"]) for f in rows[i : i + 8]] for i in range(0, len(rows), 8)]

        for b_idx, pairs in enumerate(batches):
            payload = []
            keys = []
            for key, fid in pairs:
                f = by_id[fid]
                ch = f.get("check") or {}
                why = (ch.get("why") or "").strip()
                haiku_harm = ch.get("harm")
                if not why:
                    raise ValueError(f"Missing check.why for {cohort_id}/{cid}/{fid}")
                if haiku_harm not in ("serious", "limited"):
                    raise ValueError(f"Missing/invalid saved Haiku harm for {cohort_id}/{cid}/{fid}: {haiku_harm!r}")
                payload.append({
                    "key": key,
                    "title": f["title"],
                    "file": f["file"],
                    "line": f["line"],
                    "scenario": f["failureScenario"],
                    "checked": why,
                })
                keys.append(key)
                meta_items[f"{cid}/{fid}"] = {
                    "cohort_id": cohort_id,
                    "case_id": cid,
                    "pr": case_meta[cid]["pr"],
                    "pr_novelty": case_meta[cid]["pr_novelty"],
                    "finding_id": fid,
                    "input_key": key,
                    "batch_index": b_idx,
                    "tier": f["tier"],
                    "severity": f.get("severity"),
                    "corroborated": bool(f.get("corroborated")),
                    "file": f["file"],
                    "line": int(f.get("line") or 0),
                    "haiku_harm": haiku_harm,
                }
            jobs.append({
                "id": f"{cohort_id}__{cid}-b{b_idx}",
                "cohort_id": cohort_id,
                "case": cid,
                "pr": case_meta[cid]["pr"],
                "batch_index": b_idx,
                "mode": spec["mode"],
                "pairs": pairs,
                "keys": keys,
                "prompt": bm.build_harm_prompt(payload),
            })

    cohort_info = {
        "cohort_id": cohort_id,
        "cohort_group": spec["cohort_group"],
        "mode": spec["mode"],
        "cases": sorted(spec["cases"]),
        "distinct_prs": sorted({case_meta[c]["pr"] for c in spec["cases"]}),
        "total_batches": len(jobs),
        "total_items": len(meta_items),
        "items": meta_items,
        "ask_tie_orders": ask_tie_orders,
    }
    return jobs, cohort_info


def exact_mcnemar_two_sided(b: int, c: int) -> float:
    """Exact two-sided McNemar binomial p-value for discordant counts (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # P(X <= k) under Bin(n, 0.5), doubled and capped at 1.0
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2**n)
    return round(min(1.0, 2.0 * tail), 6)


def parse_harms_tempest_native_equiv(content: str | None) -> dict:
    """Python replica of Tempest mod.rs::parse_harms (last-write-wins key map, strip nulls)."""
    obj, mode, err = bm.extract_json_object(content)
    if obj is None:
        return {"ok": False, "error": err, "ratings": {}, "entry_count": 0}
    rows = obj.get("findings")
    if not isinstance(rows, list):
        return {"ok": False, "error": "Missing or non-list 'findings'", "ratings": {}, "entry_count": 0}
    ratings = {}
    for row in rows:
        if not isinstance(row, dict):
            return {"ok": False, "error": "Non-object entry in findings", "ratings": {}, "entry_count": len(rows)}
        k = row.get("key")
        h = row.get("harm")
        if not isinstance(k, str) or h not in ("serious", "limited"):
            return {"ok": False, "error": f"Invalid native HarmAnswer key={k!r} harm={h!r}", "ratings": {}, "entry_count": len(rows)}
        # Tempest applies answers in order, so later duplicate overwrites earlier
        ratings[k] = h
    return {"ok": True, "error": None, "ratings": ratings, "entry_count": len(rows)}


def compute_top3_ask_overlap(
    ratings: dict[str, str],
    ask_tie_orders: dict[str, list[dict]],
) -> dict:
    """Compare Top-3 Ask-first slots between local ratings and saved Haiku ratings."""
    haiku_slots = 0
    local_slots = 0
    shared_slots = 0
    exact_cases = 0
    nonempty_ask_cases = 0
    per_case = {}

    for cid, ordered in sorted(ask_tie_orders.items()):
        if not ordered:
            continue
        nonempty_ask_cases += 1
        haiku_top3 = [
            x["key"] for x in sorted(ordered, key=lambda x: x["haiku_harm"] != "serious")[:3]
        ]
        # Unusable ratings stay unpromoted (treated as non-serious)
        local_top3 = [
            x["key"] for x in sorted(ordered, key=lambda x: ratings.get(x["key"]) != "serious")[:3]
        ]
        hs, ls = set(haiku_top3), set(local_top3)
        inter = hs & ls
        haiku_slots += len(hs)
        local_slots += len(ls)
        shared_slots += len(inter)
        if hs == ls:
            exact_cases += 1
        per_case[cid] = {
            "ask_count": len(ordered),
            "haiku_top3": haiku_top3,
            "local_top3": local_top3,
            "shared": len(inter),
            "exact_set_match": hs == ls,
        }

    union = haiku_slots + local_slots - shared_slots
    return {
        "nonempty_ask_cases": nonempty_ask_cases,
        "exact_top3_cases": exact_cases,
        "haiku_top3_slots": haiku_slots,
        "shared_top3_slots": shared_slots,
        "top3_recall_vs_haiku": round(shared_slots / haiku_slots, 4) if haiku_slots else 1.0,
        "top3_jaccard_vs_haiku": round(shared_slots / union, 4) if union else 1.0,
        "per_case": per_case,
    }


def score_cohort_pass(
    batch_records: list[dict],
    cohort_info: dict,
    reasoning_expected_zero: bool = True,
) -> dict:
    """Score one pass of one cohort against saved Haiku 5.5 high baseline."""
    items = cohort_info["items"]
    ratings: dict[str, str] = {}
    reaches: dict[str, str] = {}
    native_mismatches: list[str] = []
    unusable_batches: list[str] = []
    parse_errors: dict[str, str] = {}
    extraction_modes = Counter()
    missing_findings: list[str] = []
    duplicate_findings: list[str] = []
    extra_findings: list[str] = []
    invalid_harm_findings: list[str] = []
    invalid_reach_findings: list[str] = []
    blank_because_findings: list[str] = []
    id_reference_findings: list[str] = []
    reasoning_violations: list[str] = []
    truncated_batches: list[str] = []

    for rec in batch_records:
        cid = rec["case"]
        parsed = rec["parsed"]
        native = rec["native_parse"]
        tel = rec["telemetry"]
        extraction_modes[parsed["extraction_mode"]] += 1

        if tel.get("finish_reason") == "length":
            truncated_batches.append(rec["id"])
        if reasoning_expected_zero:
            rtok = tel.get("reasoning_tokens") or 0
            rchars = tel.get("reasoning_chars") or 0
            if rtok > 0 or rchars > 0:
                reasoning_violations.append(rec["id"])

        if rec.get("http_error") or not parsed["usable"]:
            unusable_batches.append(rec["id"])
            parse_errors[rec["id"]] = rec.get("http_error") or parsed["error"]

        key_to_fid = dict(rec["pairs"])
        for k, fid in rec["pairs"]:
            full = f"{cid}/{fid}"
            if k in parsed["ratings"]:
                ratings[full] = parsed["ratings"][k]
            else:
                ratings[full] = "unusable"
            if k in parsed["reaches"]:
                reaches[full] = parsed["reaches"][k]

            # Native Tempest parse_harms parity check per key
            nat_val = native["ratings"].get(k) if native["ok"] else None
            strict_val = parsed["ratings"].get(k)
            if not native["ok"] or nat_val != strict_val:
                native_mismatches.append(full)

        for k in parsed["missing_keys"]:
            missing_findings.append(f"{cid}/{key_to_fid.get(k, k)}")
        for k in parsed["duplicate_keys"]:
            duplicate_findings.append(f"{cid}/{key_to_fid.get(k, k)}")
        for k in parsed["extra_keys"]:
            extra_findings.append(f"{cid}/{k}")
        for k in parsed["invalid_harm_keys"]:
            invalid_harm_findings.append(f"{cid}/{key_to_fid.get(k, k)}")
        for k in parsed["invalid_reach_keys"]:
            invalid_reach_findings.append(f"{cid}/{key_to_fid.get(k, k)}")
        for k in parsed["blank_because_keys"]:
            blank_because_findings.append(f"{cid}/{key_to_fid.get(k, k)}")
        for k in parsed["id_reference_keys"]:
            id_reference_findings.append(f"{cid}/{key_to_fid.get(k, k)}")

    # Confusion matrix vs saved Haiku 5.5 high
    total = len(items)
    answered = sum(v in ("serious", "limited") for v in ratings.values())
    unusable_n = total - answered
    both_ser = both_lim = h_ser_l_lim = h_lim_l_ser = 0
    haiku_ser = local_ser = 0
    disagreements = []
    by_tier = {}

    for tier in ("ask", "follow_up"):
        t_keys = [k for k, m in items.items() if m["tier"] == tier]
        if not t_keys:
            continue
        t_agree = sum(ratings[k] == items[k]["haiku_harm"] for k in t_keys)
        t_h_ser = sum(items[k]["haiku_harm"] == "serious" for k in t_keys)
        t_l_ser = sum(ratings[k] == "serious" for k in t_keys)
        t_ret = sum(items[k]["haiku_harm"] == "serious" and ratings[k] == "serious" for k in t_keys)
        by_tier[tier] = {
            "total": len(t_keys),
            "agree_with_haiku": t_agree,
            "agreement_rate": round(t_agree / len(t_keys), 4),
            "haiku_serious": t_h_ser,
            "local_serious": t_l_ser,
            "haiku_serious_retained": t_ret,
            "haiku_serious_retention_rate": round(t_ret / t_h_ser, 4) if t_h_ser else None,
        }

    for k, m in sorted(items.items()):
        hv = m["haiku_harm"]
        lv = ratings[k]
        if hv == "serious":
            haiku_ser += 1
        if lv == "serious":
            local_ser += 1
        if hv == "serious" and lv == "serious":
            both_ser += 1
        elif hv == "limited" and lv == "limited":
            both_lim += 1
        elif hv == "serious" and lv == "limited":
            h_ser_l_lim += 1
            disagreements.append({"key": k, "pr": m["pr"], "tier": m["tier"], "haiku": hv, "local": lv})
        elif hv == "limited" and lv == "serious":
            h_lim_l_ser += 1
            disagreements.append({"key": k, "pr": m["pr"], "tier": m["tier"], "haiku": hv, "local": lv})
        else:
            disagreements.append({"key": k, "pr": m["pr"], "tier": m["tier"], "haiku": hv, "local": lv})

    agree = both_ser + both_lim
    agree_rate = round(agree / total, 4) if total else 1.0
    haiku_ser_ret = round(both_ser / haiku_ser, 4) if haiku_ser else None
    haiku_ser_rate = round(haiku_ser / total, 4) if total else 0.0
    local_ser_rate = round(local_ser / total, 4) if total else 0.0
    ser_rate_delta = round(local_ser_rate - haiku_ser_rate, 4)
    mcnemar_p = exact_mcnemar_two_sided(h_ser_l_lim, h_lim_l_ser)

    # PR-level breakdown & leave-one-PR-out sensitivity
    by_pr: dict[str, dict] = {}
    prs = sorted({m["pr"] for m in items.values()})
    for pr in prs:
        pkeys = [k for k, m in items.items() if m["pr"] == pr]
        pagree = sum(ratings[k] == items[k]["haiku_harm"] for k in pkeys)
        phser = sum(items[k]["haiku_harm"] == "serious" for k in pkeys)
        plser = sum(ratings[k] == "serious" for k in pkeys)
        pret = sum(items[k]["haiku_harm"] == "serious" and ratings[k] == "serious" for k in pkeys)
        by_pr[str(pr)] = {
            "total": len(pkeys),
            "agree": pagree,
            "agreement_rate": round(pagree / len(pkeys), 4),
            "haiku_serious": phser,
            "local_serious": plser,
            "haiku_serious_retained": pret,
        }

    top3 = compute_top3_ask_overlap(ratings, cohort_info["ask_tie_orders"])
    tel_summary = bm.summarize_telemetry([r["telemetry"] for r in batch_records])

    return {
        "cohort_id": cohort_info["cohort_id"],
        "cohort_group": cohort_info["cohort_group"],
        "mode": cohort_info["mode"],
        "cases": cohort_info["cases"],
        "distinct_prs": cohort_info["distinct_prs"],
        "total_batches": len(batch_records),
        "usable_batches": len(batch_records) - len(unusable_batches),
        "unusable_batches": unusable_batches,
        "parse_errors": parse_errors,
        "extraction_modes": dict(extraction_modes),
        "total_findings": total,
        "answered_findings": answered,
        "unusable_findings": unusable_n,
        "haiku_serious": haiku_ser,
        "local_serious": local_ser,
        "haiku_serious_rate": haiku_ser_rate,
        "local_serious_rate": local_ser_rate,
        "serious_rate_delta_vs_haiku": ser_rate_delta,
        "confusion_vs_haiku": {
            "both_serious": both_ser,
            "both_limited": both_lim,
            "haiku_serious_local_limited": h_ser_l_lim,
            "haiku_limited_local_serious": h_lim_l_ser,
            "unusable": unusable_n,
        },
        "agreement_with_haiku": agree,
        "agreement_rate_vs_haiku": agree_rate,
        "haiku_serious_retained": both_ser,
        "haiku_serious_retention_rate": haiku_ser_ret,
        "mcnemar_two_sided_p": mcnemar_p,
        "by_tier": by_tier,
        "by_pr": by_pr,
        "top3_ask_vs_haiku": top3,
        "automated_checks": {
            "missing_findings": sorted(missing_findings),
            "duplicate_findings": sorted(duplicate_findings),
            "extra_findings": sorted(extra_findings),
            "invalid_harm_findings": sorted(invalid_harm_findings),
            "invalid_reach_findings": sorted(invalid_reach_findings),
            "blank_because_findings": sorted(blank_because_findings),
            "id_reference_findings": sorted(id_reference_findings),
            "native_parse_harms_mismatches": sorted(set(native_mismatches)),
            "reasoning_zero_violations": sorted(reasoning_violations),
            "truncated_batches": sorted(truncated_batches),
        },
        "disagreements_vs_haiku": disagreements,
        "telemetry": tel_summary,
        "ratings": dict(sorted(ratings.items())),
        "reaches": dict(sorted(reaches.items())),
    }


def compute_repeat_stability(pass1: dict, pass2: dict) -> dict:
    r1 = pass1["ratings"]
    r2 = pass2["ratings"]
    keys = sorted(set(r1) | set(r2))
    flips = [
        {"key": k, "pass1": r1.get(k), "pass2": r2.get(k)}
        for k in keys
        if r1.get(k) != r2.get(k)
    ]
    same = len(keys) - len(flips)
    return {
        "total_items": len(keys),
        "identical_ratings": same,
        "flips_count": len(flips),
        "self_agreement_rate": round(same / len(keys), 4) if keys else 1.0,
        "flips": flips,
    }


def aggregate_cohort_group(pass_scores: list[dict], repeat_stabilities: list[dict]) -> dict:
    """Aggregate metrics across a slice of cohorts (e.g., exact_non_p3 or all_non_p3) without merging P3."""
    total_batches = sum(s["total_batches"] for s in pass_scores)
    usable_batches = sum(s["usable_batches"] for s in pass_scores)
    total_findings = sum(s["total_findings"] for s in pass_scores)
    answered_findings = sum(s["answered_findings"] for s in pass_scores)
    both_ser = sum(s["confusion_vs_haiku"]["both_serious"] for s in pass_scores)
    both_lim = sum(s["confusion_vs_haiku"]["both_limited"] for s in pass_scores)
    h_ser_l_lim = sum(s["confusion_vs_haiku"]["haiku_serious_local_limited"] for s in pass_scores)
    h_lim_l_ser = sum(s["confusion_vs_haiku"]["haiku_limited_local_serious"] for s in pass_scores)
    haiku_ser = sum(s["haiku_serious"] for s in pass_scores)
    local_ser = sum(s["local_serious"] for s in pass_scores)
    haiku_top3_slots = sum(s["top3_ask_vs_haiku"]["haiku_top3_slots"] for s in pass_scores)
    shared_top3_slots = sum(s["top3_ask_vs_haiku"]["shared_top3_slots"] for s in pass_scores)

    dup_cnt = sum(len(s["automated_checks"]["duplicate_findings"]) for s in pass_scores)
    miss_cnt = sum(len(s["automated_checks"]["missing_findings"]) for s in pass_scores)
    extra_cnt = sum(len(s["automated_checks"]["extra_findings"]) for s in pass_scores)
    inv_harm_cnt = sum(len(s["automated_checks"]["invalid_harm_findings"]) for s in pass_scores)
    blank_cnt = sum(len(s["automated_checks"]["blank_because_findings"]) for s in pass_scores)
    id_ref_cnt = sum(len(s["automated_checks"]["id_reference_findings"]) for s in pass_scores)
    native_cnt = sum(len(s["automated_checks"]["native_parse_harms_mismatches"]) for s in pass_scores)
    reason_cnt = sum(len(s["automated_checks"]["reasoning_zero_violations"]) for s in pass_scores)
    trunc_cnt = sum(len(s["automated_checks"]["truncated_batches"]) for s in pass_scores)

    # Leave-one-PR-out agreement range across all PRs in this slice
    pr_totals: dict[int, list[int]] = defaultdict(lambda: [0, 0, 0, 0])  # [n, agree, h_ser, h_ser_ret]
    for s in pass_scores:
        for pr_str, pv in s["by_pr"].items():
            pr = int(pr_str)
            pr_totals[pr][0] += pv["total"]
            pr_totals[pr][1] += pv["agree"]
            pr_totals[pr][2] += pv["haiku_serious"]
            pr_totals[pr][3] += pv["haiku_serious_retained"]
    lopo = {}
    if len(pr_totals) > 1:
        for drop_pr in sorted(pr_totals):
            rem_n = total_findings - pr_totals[drop_pr][0]
            rem_ag = (both_ser + both_lim) - pr_totals[drop_pr][1]
            rem_hs = haiku_ser - pr_totals[drop_pr][2]
            rem_ret = both_ser - pr_totals[drop_pr][3]
            lopo[f"without_PR_{drop_pr}"] = {
                "remaining_findings": rem_n,
                "agreement_rate": round(rem_ag / rem_n, 4) if rem_n else None,
                "haiku_serious_retention_rate": round(rem_ret / rem_hs, 4) if rem_hs else None,
            }

    rep_items = sum(r["total_items"] for r in repeat_stabilities)
    rep_same = sum(r["identical_ratings"] for r in repeat_stabilities)

    agree = both_ser + both_lim
    return {
        "cohorts": [s["cohort_id"] for s in pass_scores],
        "distinct_prs": sorted(pr_totals.keys()),
        "total_batches": total_batches,
        "usable_batches": usable_batches,
        "batch_usable_rate": round(usable_batches / total_batches, 4) if total_batches else 1.0,
        "total_findings": total_findings,
        "answered_findings": answered_findings,
        "finding_coverage_rate": round(answered_findings / total_findings, 4) if total_findings else 1.0,
        "haiku_serious": haiku_ser,
        "local_serious": local_ser,
        "serious_rate_delta_vs_haiku": round((local_ser - haiku_ser) / total_findings, 4) if total_findings else 0.0,
        "agreement_rate_vs_haiku": round(agree / total_findings, 4) if total_findings else 1.0,
        "haiku_serious_retention_rate": round(both_ser / haiku_ser, 4) if haiku_ser else None,
        "confusion_vs_haiku": {
            "both_serious": both_ser,
            "both_limited": both_lim,
            "haiku_serious_local_limited": h_ser_l_lim,
            "haiku_limited_local_serious": h_lim_l_ser,
        },
        "mcnemar_two_sided_p": exact_mcnemar_two_sided(h_ser_l_lim, h_lim_l_ser),
        "top3_ask_recall_vs_haiku": round(shared_top3_slots / haiku_top3_slots, 4) if haiku_top3_slots else 1.0,
        "repeat_self_agreement_rate": round(rep_same / rep_items, 4) if rep_items else None,
        "contract_violations": {
            "missing_keys": miss_cnt,
            "duplicate_keys": dup_cnt,
            "extra_keys": extra_cnt,
            "invalid_harm": inv_harm_cnt,
            "blank_because": blank_cnt,
            "id_references": id_ref_cnt,
            "native_parse_harms_mismatches": native_cnt,
            "reasoning_zero_violations": reason_cnt,
            "truncated_batches": trunc_cnt,
        },
        "leave_one_pr_out": lopo,
    }


def evaluate_tier_a_gates(
    exact_agg: dict,
    all_agg: dict,
    all_pass_telemetry: dict,
    guard_violations: int = 0,
) -> dict:
    """Evaluate predefined Tier A gates from harm_cohort_audit.PAIRED_AND_PROMOTION_CRITERIA."""
    g = hca.PAIRED_AND_PROMOTION_CRITERIA["tier_a_offline_haiku_parity_gate"]
    hc = g["hard_contract_gates"]
    pa = g["paired_agreement_gates_vs_saved_haiku"]
    op = g["operational_gates"]

    cv = all_agg["contract_violations"]
    contract_checks = {
        "batch_usable_rate": {
            "observed": all_agg["batch_usable_rate"],
            "threshold_min": hc["batch_usable_rate_min"],
            "pass": all_agg["batch_usable_rate"] >= hc["batch_usable_rate_min"],
        },
        "finding_coverage_rate": {
            "observed": all_agg["finding_coverage_rate"],
            "threshold_min": hc["finding_coverage_rate_min"],
            "pass": all_agg["finding_coverage_rate"] >= hc["finding_coverage_rate_min"],
        },
        "duplicate_or_extra_or_missing_keys": {
            "observed": cv["duplicate_keys"] + cv["extra_keys"] + cv["missing_keys"],
            "threshold_max": hc["duplicate_or_extra_or_missing_keys_max"],
            "pass": (cv["duplicate_keys"] + cv["extra_keys"] + cv["missing_keys"]) <= hc["duplicate_or_extra_or_missing_keys_max"],
        },
        "native_tempest_parse_harms_mismatch": {
            "observed": cv["native_parse_harms_mismatches"],
            "threshold_max": hc["native_tempest_parse_harms_mismatch_max"],
            "pass": cv["native_parse_harms_mismatches"] <= hc["native_tempest_parse_harms_mismatch_max"],
        },
        "blank_because": {
            "observed": cv["blank_because"],
            "threshold_max": hc["blank_because_max"],
            "pass": cv["blank_because"] <= hc["blank_because_max"],
        },
        "finding_id_token_leak": {
            "observed": cv["id_references"],
            "threshold_max": hc["finding_id_token_leak_max"],
            "pass": cv["id_references"] <= hc["finding_id_token_leak_max"],
        },
        "reasoning_tokens_when_off": {
            "observed": cv["reasoning_zero_violations"],
            "threshold_max": hc["reasoning_tokens_when_off_max"],
            "pass": cv["reasoning_zero_violations"] <= hc["reasoning_tokens_when_off_max"],
        },
        "single_resident_guard_violations": {
            "observed": guard_violations,
            "threshold_max": hc["single_resident_guard_violations_max"],
            "pass": guard_violations <= hc["single_resident_guard_violations_max"],
        },
    }

    paired_checks = {
        "exact_cohort_agreement": {
            "observed": exact_agg["agreement_rate_vs_haiku"],
            "threshold_min": pa["exact_cohort_agreement_min"],
            "pass": exact_agg["agreement_rate_vs_haiku"] >= pa["exact_cohort_agreement_min"],
        },
        "haiku_serious_retention_exact": {
            "observed": exact_agg["haiku_serious_retention_rate"],
            "threshold_min": pa["haiku_serious_retention_min"],
            "pass": (exact_agg["haiku_serious_retention_rate"] or 0.0) >= pa["haiku_serious_retention_min"],
        },
        "haiku_serious_retention_all": {
            "observed": all_agg["haiku_serious_retention_rate"],
            "threshold_min": pa["haiku_serious_retention_min"],
            "pass": (all_agg["haiku_serious_retention_rate"] or 0.0) >= pa["haiku_serious_retention_min"],
        },
        "serious_rate_delta_vs_haiku_abs_all": {
            "observed": abs(all_agg["serious_rate_delta_vs_haiku"]),
            "threshold_max": pa["serious_rate_delta_vs_haiku_max_abs"],
            "pass": abs(all_agg["serious_rate_delta_vs_haiku"]) <= pa["serious_rate_delta_vs_haiku_max_abs"],
        },
        "top3_ask_overlap_vs_haiku_all": {
            "observed": all_agg["top3_ask_recall_vs_haiku"],
            "threshold_min": pa["top3_ask_overlap_vs_haiku_min"],
            "pass": all_agg["top3_ask_recall_vs_haiku"] >= pa["top3_ask_overlap_vs_haiku_min"],
        },
        "local_repeat_self_agreement": {
            "observed": all_agg["repeat_self_agreement_rate"],
            "threshold_min": pa["local_repeat_self_agreement_min"],
            "pass": (all_agg["repeat_self_agreement_rate"] or 0.0) >= pa["local_repeat_self_agreement_min"],
        },
        "mcnemar_asymmetry_p_all": {
            "observed": all_agg["mcnemar_two_sided_p"],
            "flag_below_p": pa["mcnemar_asymmetry_flag_p"],
            "flagged_asymmetric": all_agg["mcnemar_two_sided_p"] < pa["mcnemar_asymmetry_flag_p"],
        },
    }

    med_s = all_pass_telemetry.get("median_wall_s")
    p95_s = all_pass_telemetry.get("p95_wall_s")
    trunc_rate = round(cv["truncated_batches"] / max(1, all_agg["total_batches"]), 4)
    operational_checks = {
        "median_batch_latency_s": {
            "observed": med_s,
            "threshold_max": op["median_batch_latency_s_max"],
            "pass": med_s is not None and med_s <= op["median_batch_latency_s_max"],
        },
        "p95_batch_latency_s": {
            "observed": p95_s,
            "threshold_max": op["p95_batch_latency_s_max"],
            "pass": p95_s is not None and p95_s <= op["p95_batch_latency_s_max"],
        },
        "truncation_rate": {
            "observed": trunc_rate,
            "threshold_max": op["truncation_rate_max"],
            "pass": trunc_rate <= op["truncation_rate_max"],
        },
    }

    all_contract_pass = all(v["pass"] for v in contract_checks.values())
    all_paired_pass = all(v["pass"] for v in paired_checks.values() if "pass" in v)
    all_op_pass = all(v["pass"] for v in operational_checks.values())

    return {
        "hard_contract_gates": contract_checks,
        "paired_agreement_gates": paired_checks,
        "operational_gates": operational_checks,
        "all_hard_contract_pass": all_contract_pass,
        "all_paired_agreement_pass": all_paired_pass,
        "all_operational_pass": all_op_pass,
        "tier_a_overall_pass": all_contract_pass and all_paired_pass and all_op_pass,
        "tier_b_promotion_status": "BLOCKED_MISSING_GROUND_TRUTH_AND_FRESH_PR_COVERAGE",
    }


def extract_call_content(call: dict) -> str | None:
    """Extract assistant message content from LocalOmlxClient.chat_completion() dict."""
    if isinstance(call.get("content"), str):
        return call["content"]
    resp = call.get("response") or {}
    choices = resp.get("choices") or []
    if not choices:
        return None
    msg = (choices[0] or {}).get("message") or {}
    content = msg.get("content")
    return content if isinstance(content, str) else None


def run_single_pass(
    client: bm.LocalOmlxClient,
    cohort_jobs: list[dict],
    cohort_info: dict,
    pass_name: str,
    effort: str,
    temperature: float,
    max_tokens: int,
    private_dir: Path,
) -> tuple[dict, list[dict]]:
    """Run one sequential pass over a single cohort's batches and persist private traces."""
    pass_dir = private_dir / pass_name / cohort_info["cohort_id"]
    pass_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(private_dir, 0o700)

    records = []
    for idx, job in enumerate(cohort_jobs, 1):
        call = client.chat_completion(
            job["prompt"],
            reasoning_effort=effort,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        content = extract_call_content(call)
        http_err = call.get("error") or call.get("http_error")
        parsed = bm.parse_harm_response(content, job["keys"])
        native = parse_harms_tempest_native_equiv(content)
        tel = bm.extract_telemetry(call)

        # Save complete raw prompt/response strictly outside git
        raw_path = pass_dir / f"{job['id']}.json"
        raw_path.write_text(
            json.dumps({
                "job_id": job["id"],
                "cohort_id": job["cohort_id"],
                "case": job["case"],
                "pr": job["pr"],
                "pairs": job["pairs"],
                "prompt": job["prompt"],
                "call": call,
                "parsed": parsed,
                "native_parse": native,
                "telemetry": tel,
            }, indent=2),
            encoding="utf-8",
        )
        os.chmod(raw_path, 0o600)

        records.append({
            "id": job["id"],
            "case": job["case"],
            "pr": job["pr"],
            "pairs": job["pairs"],
            "http_error": http_err,
            "parsed": parsed,
            "native_parse": native,
            "telemetry": tel,
        })
        print(
            f"  [{pass_name}] {cohort_info['cohort_id']} ({idx}/{len(cohort_jobs)}) {job['id']}: "
            f"usable={parsed['usable']} native_ok={native['ok']} "
            f"wall={tel['wall_ms']}ms rtok={tel['reasoning_tokens']} dup={len(parsed['duplicate_keys'])}",
            flush=True,
        )

    score = score_cohort_pass(records, cohort_info, reasoning_expected_zero=(effort == "off"))
    return score, records


def regrade_saved_pass(
    cohort_jobs: list[dict],
    cohort_info: dict,
    pass_name: str,
    effort: str,
    private_dir: Path,
) -> tuple[dict, list[dict]]:
    """Deterministically re-score saved private traces offline without model calls."""
    pass_dir = private_dir / pass_name / cohort_info["cohort_id"]
    records = []
    for job in cohort_jobs:
        raw_path = pass_dir / f"{job['id']}.json"
        saved = hca.load_json(raw_path)
        if saved.get("prompt") != job["prompt"] or [tuple(p) for p in saved.get("pairs", [])] != list(job["pairs"]):
            raise ValueError(f"Saved trace mismatch for {raw_path}")
        call = saved["call"]
        content = extract_call_content(call)
        http_err = call.get("error") or call.get("http_error")
        parsed = bm.parse_harm_response(content, job["keys"])
        native = parse_harms_tempest_native_equiv(content)
        tel = bm.extract_telemetry(call)
        records.append({
            "id": job["id"],
            "case": job["case"],
            "pr": job["pr"],
            "pairs": job["pairs"],
            "http_error": http_err,
            "parsed": parsed,
            "native_parse": native,
            "telemetry": tel,
        })
    score = score_cohort_pass(records, cohort_info, reasoning_expected_zero=(effort == "off"))
    return score, records


def run_eval(
    model_id: str,
    effort: str,
    passes: int,
    cohorts: tuple[str, ...],
    endpoint: str,
    required_engine: str | None,
    temperature: float,
    max_tokens: int,
    dev_root: Path,
    ctx_root: Path,
    private_root: Path,
    out_path: Path,
    dry_run: bool = False,
    regrade_dir: Path | None = None,
) -> dict:
    bm.assert_allowed_model(model_id)
    bm.assert_local_endpoint(endpoint)

    data_dir = ROOT / "data"
    subset_ids = set((data_dir / "subset.txt").read_text(encoding="utf-8").strip().split(","))
    cases = hca.load_verified_dev_cases(dev_root / "dev.json", data_dir / "eval-dev/reports")
    registry = hca.build_pr_registry(cases, subset_ids)
    case_meta = registry["cases"]

    specs = cohort_specs(dev_root, ctx_root)
    loaded_cohorts: dict[str, tuple[list[dict], dict]] = {}
    for cid in cohorts:
        if cid not in specs:
            raise ValueError(f"Unknown cohort {cid!r}")
        loaded_cohorts[cid] = load_cohort_jobs(cid, specs[cid], cases, case_meta)

    if dry_run:
        plan = {
            "dry_run": True,
            "model_id": model_id,
            "effort": effort,
            "required_engine": required_engine,
            "passes": passes,
            "cohorts": {
                cid: {
                    "cohort_group": info["cohort_group"],
                    "mode": info["mode"],
                    "cases": info["cases"],
                    "distinct_prs": info["distinct_prs"],
                    "total_batches": info["total_batches"],
                    "total_items": info["total_items"],
                }
                for cid, (_, info) in loaded_cohorts.items()
            },
            "total_calls_planned": sum(len(jobs) for jobs, _ in loaded_cohorts.values()) * passes,
        }
        return plan

    if regrade_dir is not None:
        prior = hca.load_json(out_path) if out_path.exists() else {}
        private_dir = regrade_dir
        preflight_start = prior.get("preflight_start")
        preflight_end = prior.get("preflight_end")
        vm_start = prior.get("vm_stat_start")
        vm_end = prior.get("vm_stat_end")
        probe_summary = prior.get("synthetic_probe")
        pass_results: dict[str, dict[str, dict]] = {}
        all_tels: list[dict] = []
        for p_idx in range(1, passes + 1):
            pname = f"pass-{p_idx}"
            pass_results[pname] = {}
            for cid in cohorts:
                jobs, info = loaded_cohorts[cid]
                score, recs = regrade_saved_pass(jobs, info, pname, effort, private_dir)
                pass_results[pname][cid] = score
                all_tels.extend(r["telemetry"] for r in recs)
    else:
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

        # Synthetic zero-reasoning pre-check (no dev data)
        probe_call = client.chat_completion(
            'Reply with one JSON object and nothing else: {"ok": true}',
            reasoning_effort=effort,
            temperature=0.0,
            max_tokens=128,
        )
        probe_tel = bm.extract_telemetry(probe_call)
        if effort == "off" and ((probe_tel.get("reasoning_tokens") or 0) > 0 or (probe_tel.get("reasoning_chars") or 0) > 0):
            raise RuntimeError(
                f"Aborting: synthetic probe emitted reasoning with effort='off': "
                f"rtok={probe_tel.get('reasoning_tokens')}, rchars={probe_tel.get('reasoning_chars')}"
            )
        probe_summary = {
            "http_error": probe_call.get("error") or probe_call.get("http_error"),
            "reasoning_tokens": probe_tel.get("reasoning_tokens"),
            "reasoning_chars": probe_tel.get("reasoning_chars"),
            "wall_ms": probe_tel.get("wall_ms"),
            "gen_tok_s": probe_tel.get("generation_tps"),
        }

        slug = bm.MODEL_SLUGS.get(model_id, model_id.lower())
        stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        private_dir = private_root / f"tier-a-harm-{slug}-{effort}-{stamp}"
        private_dir.mkdir(parents=True, exist_ok=True)
        os.chmod(private_root, 0o700)
        os.chmod(private_dir, 0o700)

        pass_results = {}
        all_tels = []
        for p_idx in range(1, passes + 1):
            pname = f"pass-{p_idx}"
            pass_results[pname] = {}
            for cid in cohorts:
                jobs, info = loaded_cohorts[cid]
                score, recs = run_single_pass(
                    client, jobs, info, pname, effort, temperature, max_tokens, private_dir
                )
                pass_results[pname][cid] = score
                all_tels.extend(r["telemetry"] for r in recs)

        preflight_end = client.preflight()
        vm_end = bm.read_vm_stat()

    # Repeat stability per cohort (pass-1 vs pass-2)
    repeat_by_cohort: dict[str, dict] = {}
    if passes >= 2:
        for cid in cohorts:
            repeat_by_cohort[cid] = compute_repeat_stability(
                pass_results["pass-1"][cid], pass_results["pass-2"][cid]
            )

    # Strictly separated aggregates (pass-1 primary + pass-2 repeat):
    # - fresh_prs_exact (F1)
    # - all_exact_non_p3 (F1 + F2a + S1)
    # - all_exact_with_p3 (F1 + F2a + S1 + P3)
    # - all_reconstructed_fresh_and_related (F1b + F2b)
    # - all_non_p3 (F1 + F2a + S1 + F1b + F2b)
    # - all_tier_a (all 6 cohorts)
    def build_slice_agg(pname: str, cids: list[str]) -> dict:
        present = [c for c in cids if c in pass_results[pname]]
        scores = [pass_results[pname][c] for c in present]
        reps = [repeat_by_cohort[c] for c in present if c in repeat_by_cohort]
        return aggregate_cohort_group(scores, reps)

    aggregates_by_pass = {}
    for pname in pass_results:
        aggregates_by_pass[pname] = {
            "fresh_prs_exact_F1": build_slice_agg(pname, ["F1_fresh_prs_exact"]),
            "fresh_prs_all_F1_F1b": build_slice_agg(pname, ["F1_fresh_prs_exact", "F1b_fresh_prs_transfer_repeat"]),
            "related_prs_exact_F2a": build_slice_agg(pname, ["F2a_related_prs_exact"]),
            "related_prs_all_F2a_F2b": build_slice_agg(pname, ["F2a_related_prs_exact", "F2b_related_prs_transfer"]),
            "exact_non_p3_F1_F2a_S1": build_slice_agg(pname, ["F1_fresh_prs_exact", "F2a_related_prs_exact", "S1_subset_pr_fresh_review"]),
            "exact_all_F1_F2a_S1_P3": build_slice_agg(pname, ["F1_fresh_prs_exact", "F2a_related_prs_exact", "S1_subset_pr_fresh_review", "P3_exact_pilot"]),
            "reconstructed_F1b_F2b": build_slice_agg(pname, ["F1b_fresh_prs_transfer_repeat", "F2b_related_prs_transfer"]),
            "previous_pilot_P3": build_slice_agg(pname, ["P3_exact_pilot"]),
            "all_non_p3": build_slice_agg(pname, ["F1_fresh_prs_exact", "F2a_related_prs_exact", "S1_subset_pr_fresh_review", "F1b_fresh_prs_transfer_repeat", "F2b_related_prs_transfer"]),
            "all_tier_a_6_cohorts": build_slice_agg(pname, list(cohorts)),
        }

    overall_tel = bm.summarize_telemetry(all_tels)
    gate_eval = {
        pname: evaluate_tier_a_gates(
            aggregates_by_pass[pname]["exact_all_F1_F2a_S1_P3"],
            aggregates_by_pass[pname]["all_tier_a_6_cohorts"],
            overall_tel,
            guard_violations=0,
        )
        for pname in pass_results
    }

    output = {
        "schema_version": 1,
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": "tier_a_offline_harm_eval_vs_saved_haiku",
        "model_id": model_id,
        "serving_engine_required": required_engine,
        "reasoning_effort": effort,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "passes": passes,
        "endpoint": endpoint,
        "private_trace_dir_basename": private_dir.name,
        "synthetic_probe": probe_summary,
        "preflight_start": preflight_start,
        "preflight_end": preflight_end,
        "vm_stat_start": vm_start,
        "vm_stat_end": vm_end,
        "overall_telemetry": overall_tel,
        "passes_by_cohort": pass_results,
        "repeat_stability_by_cohort": repeat_by_cohort,
        "aggregates_by_pass": aggregates_by_pass,
        "tier_a_gate_evaluation": gate_eval,
    }

    # Privacy leak check against all prompts/titles/scenarios in evaluated cohorts
    forbidden = []
    for cid in cohorts:
        spec = specs[cid]
        for case_id in spec["cases"]:
            rep = hca.load_json(spec["reports_dir"] / f"{case_id}.1.json")
            for f in rep.get("findings", [])[:8]:
                for field in ("title", "failureScenario"):
                    val = (f.get(field) or "").strip()
                    if len(val) >= 24:
                        forbidden.append(val[:48])
    hca.verify_no_private_text_leak(output, forbidden)

    out_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Exact allowlisted local oMLX model ID")
    parser.add_argument("--effort", default="off", choices=["off", "low", "high"])
    parser.add_argument("--passes", type=int, default=2)
    parser.add_argument("--cohorts", nargs="+", default=list(DEFAULT_COHORTS))
    parser.add_argument("--endpoint", default=bm.DEFAULT_ENDPOINT)
    parser.add_argument("--require-engine", default=None)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=16384)
    parser.add_argument("--dev-root", type=Path, default=hca.DEFAULT_DEV_ROOT)
    parser.add_argument("--ctx-root", type=Path, default=hca.DEFAULT_CTX_ROOT)
    parser.add_argument("--private-root", type=Path, default=bm.DEFAULT_PRIVATE_ROOT)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--regrade-dir", type=Path, default=None, help="Re-score saved private traces offline")
    args = parser.parse_args()

    res = run_eval(
        model_id=args.model,
        effort=args.effort,
        passes=args.passes,
        cohorts=tuple(args.cohorts),
        endpoint=args.endpoint,
        required_engine=args.require_engine,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        dev_root=args.dev_root,
        ctx_root=args.ctx_root,
        private_root=args.private_root,
        out_path=args.out,
        dry_run=args.dry_run,
        regrade_dir=args.regrade_dir,
    )
    if args.dry_run:
        print(json.dumps(res, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
