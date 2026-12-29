#!/usr/bin/env python3
"""Offline dev-only cohort audit for expanding Change Review harm ranking evals.

Inventories all locally available dev-only harm inputs, deduplicates at PR and
defect levels, separates previous cohorts from fresh examples, maps automated
executable test harnesses, flags missing ground truth, and predefines paired
comparison and promotion criteria against saved Haiku 5.5 high baselines.

Strict safety & privacy boundaries:
  - Offline local files only; zero model calls, zero network, zero held-out access.
  - Refuses any case with split != "dev" or any report outside verified dev IDs.
  - Output JSON contains only IDs, PR numbers, prompt hashes, file/line metadata,
    enums, counts, deduplicated cluster IDs, and criteria thresholds — never raw
    finding titles, scenarios, prompts, code, or model prose.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DEFAULT_DEV_ROOT = Path("/private/tmp/change-review-dev.WVDLCIlO")
DEFAULT_CTX_ROOT = Path("/private/tmp/context-repair.yXXgMbbR")

# Executable TypeScript test harnesses committed under research/change-review-measurement/tools/
# Explicitly records which case, finding ID (if single-finding), tier, file, and whether the
# harness tests defect existence/repair vs a direct harm-severity rubric outcome.
EXECUTABLE_HARNESSES = (
    {
        "harness": "tools/repair_ci.ts",
        "case": "review-053",
        "finding_id": "F16",
        "source_corpus": "P3_exact_pilot",
        "tier": "ask",
        "file": "src/integrations/ci-classifier.ts",
        "harm_stage_eligible": True,
        "tests_harm_severity_directly": False,
        "note": "Tests CI outage persistence across missing check name on Ask finding F16 (Haiku=limited); subset PR #385, proves defect/repair behavior rather than harm rubric truth.",
    },
    {
        "harness": "tools/repair_status.ts",
        "case": "review-069",
        "finding_id": "F4",
        "source_corpus": "F2a_related_prs_exact",
        "tier": "fix",
        "file": "src/integrations/mcp-status.ts",
        "harm_stage_eligible": False,
        "tests_harm_severity_directly": False,
        "note": "Fix-tier finding (not weighed by harm stage); related PR #394.",
    },
    {
        "harness": "tools/repair_digest.ts",
        "case": "review-069",
        "finding_id": "F3",
        "source_corpus": "F2a_related_prs_exact",
        "tier": "fix",
        "file": "src/cli/digest.ts",
        "harm_stage_eligible": False,
        "tests_harm_severity_directly": False,
        "note": "Fix-tier finding (not weighed by harm stage); related PR #394.",
    },
    {
        "harness": "tools/repair_marker.ts",
        "case": "review-106",
        "finding_id": "F2",
        "source_corpus": "P3_exact_pilot",
        "tier": "fix",
        "file": "src/util/private-output.ts",
        "harm_stage_eligible": False,
        "tests_harm_severity_directly": False,
        "note": "Fix-tier finding (not weighed by harm stage); subset PR #421.",
    },
    {
        "harness": "tools/repair_quota.ts",
        "case": "review-045",
        "finding_id": None,
        "source_corpus": "F1_fresh_prs_exact",
        "tier": "fix",
        "file": "src/router/providers.ts",
        "harm_stage_eligible": False,
        "tests_harm_severity_directly": False,
        "note": "Targets required Fix-tier quota defect (lines 348-353) on fresh PR #379; nearby follow_up F8 is at line 362 (not directly tested for harm rubric).",
    },
    {
        "harness": "tools/repair_excerpt.ts",
        "case": "review-093",
        "finding_id": None,
        "source_corpus": "S1_subset_pr_fresh_review",
        "tier": "fix",
        "file": "src/gates/failures.ts",
        "harm_stage_eligible": False,
        "tests_harm_severity_directly": False,
        "note": "Targets required Fix-tier failure marker/excerpt defect on subset PR #408; Ask findings F9/F10/F14/F15/F16 touch same file (Haiku=limited).",
    },
    {
        "harness": "tools/pair_excerpt.ts",
        "case": "review-093",
        "finding_id": None,
        "source_corpus": "S1_subset_pr_fresh_review",
        "tier": "fix",
        "file": "src/gates/failures.ts",
        "harm_stage_eligible": False,
        "tests_harm_severity_directly": False,
        "note": "Two-stage excerpt capture+presentation test on subset PR #408 (Fix-tier).",
    },
    {
        "harness": "tools/repair_indexes.ts",
        "case": "review-119",
        "finding_id": None,
        "source_corpus": "F1_fresh_prs_exact",
        "tier": "fix_and_ask_same_file",
        "file": "src/db/migrations/20261009T223115-owner-diagnostics.sql",
        "harm_stage_eligible": False,
        "tests_harm_severity_directly": False,
        "note": "Fresh PR #446; verifies migration SQL indexes (performance defect, Fix F2/F3). Ask F4 is at line 1 of the same SQL file (Haiku=serious) but harness checks index query plans, not harm severity.",
    },
    {
        "harness": "tools/repair_compare.ts",
        "case": "accelerate-synthetic",
        "finding_id": None,
        "source_corpus": "non_limitless_control",
        "tier": "n/a",
        "file": "review.mjs",
        "harm_stage_eligible": False,
        "tests_harm_severity_directly": False,
        "note": "Accelerate stage-comparison control harness (not a Limitless dev PR).",
    },
    {
        "harness": "tools/partner_swap.ts",
        "case": "synthetic-pairing-control",
        "finding_id": None,
        "source_corpus": "pairing_control",
        "tier": "n/a",
        "file": "src/gates/failures.ts",
        "harm_stage_eligible": False,
        "tests_harm_severity_directly": False,
        "note": "Executable pairing-swap control (proves separability of paired claims, not harm severity).",
    },
)

# Predefined paired comparison & promotion criteria vs saved Haiku 5.5 high baselines.
# Frozen BEFORE running any new live local model evaluations.
PAIRED_AND_PROMOTION_CRITERIA = {
    "baseline_reference": {
        "model": "claude-haiku-5-5",
        "effort": "high",
        "mode": "cloud_with_readonly_repo_tools",
        "p1_calibration": {
            "cohort": "P1_corrected_ranking",
            "n_findings": 80,
            "n_cases_nonempty": 16,
            "n_prs_nonempty": 14,
            "haiku_self_agreement_rate": 0.8875,  # 71/80 across haiku1 vs haiku2
            "haiku_self_flips": 9,
            "haiku_serious_counts": [32, 29],
            "haiku_agreed_serious_hit": [5, 5],
            "haiku_agreed_serious_top3": [5, 5],
            "haiku_agreed_limited_fp": [4, 2],
            "haiku_median_batch_ms": [27460.5, 27799.5],
        },
        "caveat": (
            "Local direct-HTTP models run text-only (no repo tools) unless wrapped in a "
            "code-reading harness (e.g. pi --offline --tools read,grep,find,ls). Comparisons "
            "must explicitly separate text-only local parity from tool-enabled Haiku parity."
        ),
    },
    "candidate_protocol": {
        "candidates": [
            {
                "id": "qwen4_8bit_splash_off",
                "model_id": "Qwen4-35B-A3B-8bit",
                "serving_engine": "splash",
                "reasoning_effort": "off",
                "temperature": 0.0,
                "max_tokens": 16384,
                "client": "direct_loopback_http",
            },
            {
                "id": "nemochonk_q4_low",
                "model_id": "NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp",
                "serving_engine": "omlx_native",
                "reasoning_effort": "low",
                "temperature": 0.0,
                "max_tokens": 16384,
                "client": "direct_loopback_http",
            },
        ],
        "single_resident_rule": "Strictly loaded_count == 1 verified before/after every request; unload and verify loaded_count == 0 before switching models; restore unloaded state after run.",
        "paired_design": "Identical batch partitions, input keys, prompt text, and finding order across candidate and saved Haiku baseline; run 2 passes per candidate to measure local self-consistency alongside Haiku pairing; report PR-clustered metrics and leave-one-PR-out sensitivity.",
        "exact_vs_reconstructed": "Report exact harmStage batches (F1, F2a, S1, P3) separately from reconstructed batches (F1b, F2b, P1). Never pool previous cohorts (P1-P4) with fresh PR cohorts (F1/F1b) or related-PR cohorts (F2a/F2b).",
    },
    "tier_a_offline_haiku_parity_gate": {
        "purpose": (
            "Immediate offline gate on already-saved Haiku cohorts (F1, F2a, F2b, S1, P3) "
            "before acquiring new independent harm ground truth. Can advance a candidate to "
            "an expanded ground-truth study or reject broken candidates; CANNOT promote to "
            "production replacement on its own because Haiku agreement != independent truth."
        ),
        "hard_contract_gates": {
            "batch_usable_rate_min": 1.0,
            "finding_coverage_rate_min": 1.0,
            "duplicate_or_extra_or_missing_keys_max": 0,
            "native_tempest_parse_harms_mismatch_max": 0,
            "blank_because_max": 0,
            "finding_id_token_leak_max": 0,
            "reasoning_tokens_when_off_max": 0,
            "single_resident_guard_violations_max": 0,
        },
        "paired_agreement_gates_vs_saved_haiku": {
            "exact_cohort_agreement_min": 0.80,
            "haiku_serious_retention_min": 0.85,
            "serious_rate_delta_vs_haiku_max_abs": 0.15,
            "top3_ask_overlap_vs_haiku_min": 0.85,
            "local_repeat_self_agreement_min": 0.90,
            "mcnemar_asymmetry_flag_p": 0.05,
        },
        "operational_gates": {
            "median_batch_latency_s_max": 10.0,
            "p95_batch_latency_s_max": 25.0,
            "truncation_rate_max": 0.0,
        },
    },
    "tier_b_promotion_gate": {
        "purpose": (
            "Required before recommending any local model to replace Haiku 5.5 high for "
            "Stage::Harm in Tempest/Accelerate. Currently BLOCKED by missing independent "
            "harm ground truth outside P1's 2 distinct PRs."
        ),
        "minimum_evidence_requirements": {
            "distinct_fresh_prs_outside_p1_min": 10,
            "distinct_fresh_prs_with_agreed_serious_min": 8,
            "dedup_agreed_serious_positives_outside_p1_min": 15,
            "dedup_agreed_limited_negatives_outside_p1_min": 60,
            "max_share_of_positives_from_any_single_pr": 0.25,
            "ground_truth_sources_allowed": [
                "independent_two_reader_blind_harm_judging_with_code_access",
                "automated_executable_harm_oracles_proving_rubric_outcome",
            ],
            "prohibited_substitutes": [
                "labels_json_defect_existence_alone",
                "single_model_haiku_ratings_as_truth",
                "held_out_split_cases",
                "manual_owner_judging_in_offline_loop",
            ],
        },
        "paired_non_inferiority_gates_vs_haiku": {
            "contract_gates": "All Tier A hard_contract_gates must pass (100% usable, 0 duplicate keys, 0 ID leaks, 0 parse_harms diffs).",
            "agreed_serious_recall_delta_vs_haiku_min": 0.0,  # Zero net missed agreed-serious vs Haiku
            "top3_agreed_serious_delta_vs_haiku_min": 0.0,   # Zero Top-3 serious regressions vs Haiku
            "agreed_limited_fp_rate_delta_vs_haiku_max": 0.02,  # No more than +2pp FP increase (and PR-cluster bootstrap 95% CI upper bound <= +0.05)
            "leave_one_pr_out_stability": "No single PR removal may flip the non-inferiority decision or account for >25% of agreed serious positives.",
            "p95_batch_latency_vs_haiku_ratio_max": 1.0,
        },
    },
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha10(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()[:10]


def norm_tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9_]+", (text or "").lower()))


def parse_pr_number(source: str) -> int:
    m = re.match(r"pr #(\d+)", source or "")
    if not m:
        raise ValueError(f"Could not parse PR number from source pattern: {source!r}")
    return int(m.group(1))


def load_verified_dev_cases(dev_json_path: Path, eval_dev_reports_dir: Path | None = None) -> dict[str, dict]:
    """Load dev.json and enforce 100% dev-split-only safety invariant."""
    raw = load_json(dev_json_path)
    cases_list = raw.get("cases")
    if not isinstance(cases_list, list) or not cases_list:
        raise ValueError(f"Invalid dev.json: missing non-empty cases list at {dev_json_path}")
    non_dev = [c.get("id") for c in cases_list if c.get("split") != "dev"]
    if non_dev:
        raise ValueError(f"Refusing non-dev cases in {dev_json_path}: {non_dev[:5]}")
    cases = {c["id"]: c for c in cases_list}
    if len(cases) != len(cases_list):
        raise ValueError("Duplicate case IDs in dev.json")
    if eval_dev_reports_dir is not None and eval_dev_reports_dir.is_dir():
        eval_ids = {p.name.split(".")[0] for p in eval_dev_reports_dir.glob("*.json")}
        extra = sorted(set(cases) - eval_ids)
        missing = sorted(eval_ids - set(cases))
        if extra or missing:
            raise ValueError(f"dev.json ID mismatch vs eval-dev: extra={extra}, missing={missing}")
    return cases


def build_pr_registry(cases: dict[str, dict], subset_ids: set[str]) -> dict:
    """Group all dev cases into distinct PRs and verify 1:1 PR-to-prompt correspondence."""
    pr_to_cases: dict[int, list[str]] = defaultdict(list)
    prompt_to_cases: dict[str, list[str]] = defaultdict(list)
    case_meta: dict[str, dict] = {}

    for cid, c in sorted(cases.items()):
        pr = parse_pr_number(c["source"])
        ph = sha10(c.get("input", {}).get("prompt", ""))
        pr_to_cases[pr].append(cid)
        prompt_to_cases[ph].append(cid)
        case_meta[cid] = {
            "case_id": cid,
            "pr": pr,
            "prompt_hash": ph,
            "base_short": (c.get("base") or "")[:8],
            "head_short": (c.get("head") or "")[:8],
            "in_subset": cid in subset_ids,
            "required_defect_count": sum(1 for d in c.get("defects", []) if d.get("required")),
            "total_defect_count": len(c.get("defects", [])),
            "required_categories": sorted({d.get("category", "") for d in c.get("defects", []) if d.get("required")}),
            "required_severities": sorted({d.get("severity", "") for d in c.get("defects", []) if d.get("required")}),
        }

    subset_prs = {case_meta[cid]["pr"] for cid in subset_ids if cid in case_meta}
    for cid, meta in case_meta.items():
        if meta["in_subset"]:
            meta["pr_novelty"] = "subset_case"
        elif meta["pr"] in subset_prs:
            meta["pr_novelty"] = "related_revision_on_subset_pr"
        else:
            meta["pr_novelty"] = "fresh_pr"

    # Verify PR <-> prompt bijection
    pr_prompt_counts = {
        pr: len({case_meta[c]["prompt_hash"] for c in cids})
        for pr, cids in pr_to_cases.items()
    }
    pr_to_prompt_bijection = (
        len(pr_to_cases) == len(prompt_to_cases)
        and all(cnt == 1 for cnt in pr_prompt_counts.values())
    )

    # Deduplicate required defects within each PR
    dedup_req_clusters = []
    for pr, cids in sorted(pr_to_cases.items()):
        reqs = []
        for cid in sorted(cids):
            for idx, d in enumerate(cases[cid].get("defects", [])):
                if d.get("required"):
                    reqs.append((cid, idx, d))
        clusters: list[list[tuple[str, int, dict]]] = []
        for cid, idx, d in reqs:
            lo, hi = (d["lines"][0], d["lines"][-1]) if d.get("lines") else (0, 0)
            toks = norm_tokens(d.get("summary", ""))
            placed = False
            for cl in clusters:
                _, _, d0 = cl[0]
                lo0, hi0 = (d0["lines"][0], d0["lines"][-1]) if d0.get("lines") else (0, 0)
                toks0 = norm_tokens(d0.get("summary", ""))
                jacc = len(toks & toks0) / max(1, len(toks | toks0))
                if d["file"] == d0["file"] and ((lo <= hi0 + 15 and lo0 <= hi + 15) or jacc >= 0.35):
                    cl.append((cid, idx, d))
                    placed = True
                    break
            if not placed:
                clusters.append([(cid, idx, d)])
        for cl_i, cl in enumerate(clusters, 1):
            cl_cases = sorted({cid for cid, _, _ in cl})
            pr_nov = "fresh_pr" if pr not in subset_prs else (
                "subset_case" if any(c in subset_ids for c in cl_cases) else "related_revision_only"
            )
            dedup_req_clusters.append({
                "cluster_id": f"PR{pr}-REQ{cl_i}",
                "pr": pr,
                "pr_novelty": pr_nov,
                "cases": cl_cases,
                "raw_defect_instances": len(cl),
                "file": cl[0][2]["file"],
                "line_span": [
                    min(d["lines"][0] for _, _, d in cl if d.get("lines")),
                    max(d["lines"][-1] for _, _, d in cl if d.get("lines")),
                ],
                "categories": sorted({d.get("category", "") for _, _, d in cl}),
                "severities": sorted({d.get("severity", "") for _, _, d in cl}),
            })

    prs_summary = {}
    for pr, cids in sorted(pr_to_cases.items()):
        prs_summary[str(pr)] = {
            "pr": pr,
            "cases": sorted(cids),
            "in_subset_cases": sorted(c for c in cids if c in subset_ids),
            "outside_subset_cases": sorted(c for c in cids if c not in subset_ids),
            "is_fresh_pr": pr not in subset_prs,
            "prompt_hash": case_meta[cids[0]]["prompt_hash"],
            "raw_required_defects": sum(case_meta[c]["required_defect_count"] for c in cids),
            "dedup_required_clusters": sum(1 for cl in dedup_req_clusters if cl["pr"] == pr),
        }

    return {
        "total_dev_cases": len(cases),
        "total_distinct_prs": len(pr_to_cases),
        "total_distinct_prompts": len(prompt_to_cases),
        "pr_to_prompt_bijection": pr_to_prompt_bijection,
        "subset_cases_count": len(subset_ids),
        "subset_prs_count": len(subset_prs),
        "related_revision_cases_count": sum(1 for m in case_meta.values() if m["pr_novelty"] == "related_revision_on_subset_pr"),
        "fresh_prs_count": len(pr_to_cases) - len(subset_prs),
        "fresh_pr_cases_count": sum(1 for m in case_meta.values() if m["pr_novelty"] == "fresh_pr"),
        "required_defects_raw_total": sum(m["required_defect_count"] for m in case_meta.values()),
        "required_defects_dedup_total": len(dedup_req_clusters),
        "required_defects_dedup_by_novelty": dict(Counter(cl["pr_novelty"] for cl in dedup_req_clusters)),
        "cases": case_meta,
        "prs": prs_summary,
        "dedup_required_clusters": dedup_req_clusters,
    }


def inspect_report_corpus(
    corpus_id: str,
    cohort_group: str,
    harm_baseline_provenance: str,
    reports_dir: Path,
    cases: dict[str, dict],
    case_meta: dict[str, dict],
    labels_by_case: dict[str, list[dict]],
    allowed_cases: set[str] | None = None,
    blind_harm: dict[str, dict] | None = None,
) -> tuple[dict, list[dict]]:
    """Inventory all harm-eligible (ask / follow_up) findings in a report directory."""
    if not reports_dir.is_dir():
        return {
            "corpus_id": corpus_id,
            "cohort_group": cohort_group,
            "present": False,
            "harm_baseline_provenance": harm_baseline_provenance,
        }, []

    items: list[dict] = []
    report_cases: set[str] = set()
    nonempty_cases: set[str] = set()
    prs_seen: set[int] = set()
    harm_stage_reports = 0
    harm_stage_batches = 0
    reconstructed_batches = 0

    for path in sorted(reports_dir.glob("*.json")):
        cid = path.name.split(".")[0]
        if cid not in cases:
            raise ValueError(f"Non-dev or unknown case {cid!r} in {reports_dir}")
        if allowed_cases is not None and cid not in allowed_cases:
            continue
        report_cases.add(cid)
        rep = load_json(path)
        hs = rep.get("harmStage")
        hs_map: dict[str, dict] = {}
        if hs and isinstance(hs, dict):
            harm_stage_reports += 1
            batch_ids = set()
            for row in hs.get("inputs", []):
                hs_map[row["findingId"]] = row
                batch_ids.add(row["batch"])
            harm_stage_batches += len(batch_ids)

        ask_fu = [f for f in rep.get("findings", []) if f.get("tier") in ("ask", "follow_up")]
        if ask_fu:
            nonempty_cases.add(cid)
            prs_seen.add(case_meta[cid]["pr"])
            if not hs:
                reconstructed_batches += (len(ask_fu) + 7) // 8

        cdef = cases[cid].get("defects", [])
        req_idxs = {i for i, d in enumerate(cdef) if d.get("required")}
        clabels = labels_by_case.get(cid, [])

        for f in ask_fu:
            fid = f["id"]
            ch = f.get("check") or {}
            harm_val = ch.get("harm")
            if harm_val not in ("serious", "limited"):
                harm_val = None

            # Match labels.json strictly by (file, title)
            lmatches = [l for l in clabels if l["file"] == f["file"] and f["title"] in l.get("titles", [])]
            l_verdict = l_intro = l_sev = l_rec = None
            if len(lmatches) == 1:
                l_verdict = lmatches[0].get("verdict")
                l_intro = lmatches[0].get("introduced")
                l_sev = lmatches[0].get("severity")
                l_rec = lmatches[0].get("recorded")

            # Proximity match to dev.json required defects (file + +/-15 lines)
            prox_req = [
                i for i, d in enumerate(cdef)
                if d.get("required") and d["file"] == f["file"]
                and d.get("lines") and (d["lines"][0] - 15 <= (f.get("line") or 0) <= d["lines"][-1] + 15)
            ]

            blind_verdict = None
            if blind_harm is not None and f"{cid}/{fid}" in blind_harm:
                b = blind_harm[f"{cid}/{fid}"]
                blind_verdict = b["claude"] if b["claude"] == b["codex"] else "split"

            items.append({
                "corpus_id": corpus_id,
                "cohort_group": cohort_group,
                "harm_baseline_provenance": harm_baseline_provenance,
                "case_id": cid,
                "pr": case_meta[cid]["pr"],
                "pr_novelty": case_meta[cid]["pr_novelty"],
                "finding_id": fid,
                "tier": f["tier"],
                "severity": f.get("severity"),
                "corroborated": bool(f.get("corroborated")),
                "file": f["file"],
                "line": int(f.get("line") or 0),
                "cause": ch.get("cause"),
                "reading": ch.get("reading"),
                "saved_harm": harm_val,
                "has_exact_harm_stage": fid in hs_map,
                "exact_batch": hs_map[fid]["batch"] if fid in hs_map else None,
                "exact_input_key": hs_map[fid]["inputKey"] if fid in hs_map else None,
                "blind_harm_verdict": blind_verdict,
                "label_verdict": l_verdict,
                "label_introduced": l_intro,
                "label_severity": l_sev,
                "label_recorded": l_rec,
                "label_is_required": (l_rec in req_idxs) if l_rec is not None else False,
                "prox_required_defect_idxs": prox_req,
                "claim_hash": sha10(f"{f['file']}|{(f.get('title') or '').strip().lower()}"),
            })

    summary = {
        "corpus_id": corpus_id,
        "cohort_group": cohort_group,
        "present": True,
        "harm_baseline_provenance": harm_baseline_provenance,
        "reports_total": len(report_cases),
        "cases_nonempty": len(nonempty_cases),
        "case_ids": sorted(report_cases),
        "nonempty_case_ids": sorted(nonempty_cases),
        "distinct_prs_nonempty": len(prs_seen),
        "pr_numbers_nonempty": sorted(prs_seen),
        "pr_novelty_counts": dict(Counter(x["pr_novelty"] for x in items)),
        "findings_total": len(items),
        "tier_counts": dict(Counter(x["tier"] for x in items)),
        "saved_harm_counts": dict(Counter(x["saved_harm"] or "unrated" for x in items)),
        "exact_harm_stage_reports": harm_stage_reports,
        "exact_harm_stage_batches": harm_stage_batches,
        "reconstructed_batches_if_no_hs": reconstructed_batches,
        "blind_harm_verdict_counts": dict(Counter(x["blind_harm_verdict"] or "missing" for x in items)),
        "labels_json_matched": sum(1 for x in items if x["label_verdict"] is not None),
        "labels_json_required_matched": sum(1 for x in items if x["label_is_required"]),
        "prox_required_matched": sum(1 for x in items if x["prox_required_defect_idxs"]),
    }
    return summary, items


def deduplicate_harm_items(items: list[dict], line_window: int = 15) -> dict:
    """Cluster harm-eligible findings by (pr, file, line_window) to measure defect-level redundancy."""
    by_pr_file: dict[tuple[int, str], list[dict]] = defaultdict(list)
    for item in items:
        by_pr_file[(item["pr"], item["file"])].append(item)

    clusters = []
    for (pr, fpath), group in sorted(by_pr_file.items()):
        group_sorted = sorted(group, key=lambda x: (x["line"], x["case_id"], x["finding_id"]))
        local_clusters: list[list[dict]] = []
        for x in group_sorted:
            if local_clusters and x["line"] - local_clusters[-1][-1]["line"] <= line_window:
                local_clusters[-1].append(x)
            else:
                local_clusters.append([x])
        for idx, cl in enumerate(local_clusters, 1):
            clusters.append({
                "cluster_id": f"PR{pr}:{sha10(fpath)[:6]}:{cl[0]['line']}-{cl[-1]['line']}",
                "pr": pr,
                "file": fpath,
                "line_span": [cl[0]["line"], cl[-1]["line"]],
                "count": len(cl),
                "corpora": sorted({x["corpus_id"] for x in cl}),
                "cases": sorted({x["case_id"] for x in cl}),
                "pr_novelties": sorted({x["pr_novelty"] for x in cl}),
                "tiers": sorted({x["tier"] for x in cl}),
                "saved_harm_counts": dict(Counter(x["saved_harm"] or "unrated" for x in cl)),
                "blind_harm_counts": dict(Counter(x["blind_harm_verdict"] or "missing" for x in cl)),
                "any_prox_required": any(x["prox_required_defect_idxs"] for x in cl),
            })

    return {
        "line_window": line_window,
        "raw_finding_instances": len(items),
        "dedup_defect_clusters": len(clusters),
        "distinct_prs": len({c["pr"] for c in clusters}),
        "clusters_with_multiple_instances": sum(1 for c in clusters if c["count"] > 1),
        "clusters_spanning_multiple_corpora": sum(1 for c in clusters if len(c["corpora"]) > 1),
        "clusters_with_any_saved_serious": sum(1 for c in clusters if c["saved_harm_counts"].get("serious", 0) > 0),
        "clusters_with_any_blind_serious": sum(1 for c in clusters if c["blind_harm_counts"].get("serious", 0) > 0),
        "clusters_with_prox_required": sum(1 for c in clusters if c["any_prox_required"]),
        "clusters": clusters,
    }


def audit_p1_calibration(cr: dict, p1_items: list[dict], local_results: dict[str, Path]) -> dict:
    """Summarize P1's 5 agreed serious positives deduplication, label calibration, and Haiku parity."""
    blind = cr["reconstructed"]["blind"]
    h1 = cr["reconstructed"]["runs"]["haiku1"]["ratings"]
    h2 = cr["reconstructed"]["runs"]["haiku2"]["ratings"]

    agreed_serious_items = [x for x in p1_items if x["blind_harm_verdict"] == "serious"]
    p1_serious_dedup = deduplicate_harm_items(agreed_serious_items, line_window=15)

    # Calibration matrix: blind harm vs labels.json
    label_vs_blind = Counter()
    for x in p1_items:
        b = x["blind_harm_verdict"] or "missing"
        if x["label_verdict"] is None:
            lkey = "unmatched"
        else:
            lkey = f"{x['label_verdict']}|intro={x['label_introduced']}|sev={x['label_severity']}|req={x['label_is_required']}"
        label_vs_blind[f"{b} :: {lkey}"] += 1

    # Haiku self-consistency and saved local models vs Haiku
    both_haiku = [k for k in h1 if h1[k] == h2[k]]
    haiku_flips = [k for k in h1 if h1[k] != h2[k]]
    local_vs_haiku = {}
    for name, rpath in sorted(local_results.items()):
        if not rpath.exists():
            continue
        d = load_json(rpath)
        for run_key in ("harm-off-1", "harm-low-1"):
            if run_key not in d.get("runs", {}):
                continue
            sc = d["runs"][run_key]["score"]
            rat = sc["ratings"]
            ans = [k for k in h1 if rat.get(k) in ("serious", "limited")]
            ans_stable = [k for k in both_haiku if rat.get(k) in ("serious", "limited")]
            local_vs_haiku[f"{name}/{run_key}"] = {
                "total_items": len(h1),
                "answered": len(ans),
                "unanswered_or_unusable": len(h1) - len(ans),
                "marked_serious": sc["marked_serious"],
                "agreed_serious_hit": sc["agreed_serious_hit"],
                "agreed_limited_fp": sc["agreed_limited_fp"],
                "agree_haiku1": sum(rat.get(k) == h1[k] for k in ans),
                "agree_haiku1_rate_of_total": round(sum(rat.get(k) == h1[k] for k in ans) / max(1, len(h1)), 4),
                "agree_haiku1_rate_of_answered": round(sum(rat.get(k) == h1[k] for k in ans) / max(1, len(ans)), 4),
                "agree_haiku2": sum(rat.get(k) == h2[k] for k in ans),
                "agree_haiku2_rate_of_total": round(sum(rat.get(k) == h2[k] for k in ans) / max(1, len(h1)), 4),
                "agree_haiku2_rate_of_answered": round(sum(rat.get(k) == h2[k] for k in ans) / max(1, len(ans)), 4),
                "agree_stable_haiku": sum(rat.get(k) == h1[k] for k in ans_stable),
                "agree_stable_haiku_rate_of_answered": round(sum(rat.get(k) == h1[k] for k in ans_stable) / max(1, len(ans_stable)), 4),
            }

    return {
        "p1_total_ask_findings": len(p1_items),
        "p1_blind_verdict_counts": dict(Counter(x["blind_harm_verdict"] for x in p1_items)),
        "agreed_serious_raw_count": len(agreed_serious_items),
        "agreed_serious_cases": sorted({x["case_id"] for x in agreed_serious_items}),
        "agreed_serious_distinct_prs": sorted({x["pr"] for x in agreed_serious_items}),
        "agreed_serious_dedup_clusters": p1_serious_dedup["dedup_defect_clusters"],
        "agreed_serious_cluster_details": [
            {
                "cluster_id": c["cluster_id"],
                "pr": c["pr"],
                "file": c["file"],
                "line_span": c["line_span"],
                "cases": c["cases"],
                "count": c["count"],
            }
            for c in p1_serious_dedup["clusters"]
        ],
        "haiku1_vs_haiku2_agreement": len(both_haiku),
        "haiku1_vs_haiku2_agreement_rate": round(len(both_haiku) / max(1, len(h1)), 4),
        "haiku1_vs_haiku2_flips": len(haiku_flips),
        "label_vs_blind_calibration": dict(sorted(label_vs_blind.items())),
        "saved_local_vs_haiku_on_p1": local_vs_haiku,
    }


def evaluate_criteria_readiness(
    fresh_haiku_dedup: dict,
    related_haiku_dedup: dict,
    p1_cal: dict,
) -> dict:
    """Explicitly check whether current offline data can satisfy Tier A vs Tier B gates."""
    fresh_blind_serious = fresh_haiku_dedup["clusters_with_any_blind_serious"]
    related_blind_serious = related_haiku_dedup["clusters_with_any_blind_serious"]
    tier_b_req = PAIRED_AND_PROMOTION_CRITERIA["tier_b_promotion_gate"]["minimum_evidence_requirements"]

    return {
        "tier_a_offline_haiku_parity": {
            "ready_to_run_offline": True,
            "fresh_pr_haiku_items_ready": fresh_haiku_dedup["raw_finding_instances"],
            "fresh_pr_haiku_dedup_clusters_ready": fresh_haiku_dedup["dedup_defect_clusters"],
            "fresh_pr_distinct_prs_ready": fresh_haiku_dedup["distinct_prs"],
            "related_pr_haiku_items_ready": related_haiku_dedup["raw_finding_instances"],
            "related_pr_haiku_dedup_clusters_ready": related_haiku_dedup["dedup_defect_clusters"],
            "related_pr_distinct_prs_ready": related_haiku_dedup["distinct_prs"],
            "can_support_production_promotion": False,
            "reason": "Saved Haiku baselines enable paired parity and reliability checks, but zero independent harm ground-truth labels exist outside P1.",
        },
        "tier_b_promotion_gate": {
            "ready_for_promotion_decision": False,
            "status": "BLOCKED_MISSING_GROUND_TRUTH_AND_FRESH_PR_COVERAGE",
            "gaps": {
                "distinct_fresh_prs_with_saved_reports": {
                    "current": fresh_haiku_dedup["distinct_prs"],
                    "required_min": tier_b_req["distinct_fresh_prs_outside_p1_min"],
                    "deficit": max(0, tier_b_req["distinct_fresh_prs_outside_p1_min"] - fresh_haiku_dedup["distinct_prs"]),
                },
                "dedup_agreed_serious_outside_p1": {
                    "current": fresh_blind_serious + related_blind_serious,
                    "required_min": tier_b_req["dedup_agreed_serious_positives_outside_p1_min"],
                    "deficit": tier_b_req["dedup_agreed_serious_positives_outside_p1_min"] - (fresh_blind_serious + related_blind_serious),
                },
                "automated_executable_harm_oracles_on_fresh_prs": {
                    "current": 0,
                    "note": "Committed tools/*.ts harnesses test Fix-tier defect repairs or Ask-tier defect existence (053/F16), not direct harm-severity rubric outcomes on fresh PRs.",
                },
                "p1_concentration_warning": (
                    f"P1's {p1_cal['agreed_serious_raw_count']} agreed serious positives collapse to "
                    f"{len(p1_cal['agreed_serious_distinct_prs'])} distinct PRs ({p1_cal['agreed_serious_distinct_prs']}) "
                    f"and {p1_cal['agreed_serious_dedup_clusters']} file-line defect clusters."
                ),
            },
        },
    }


def verify_no_private_text_leak(payload: dict, forbidden_snippets: list[str]) -> None:
    """Assert exported JSON contains no raw finding titles, scenarios, or prompts."""
    serialized = json.dumps(payload)
    for snippet in forbidden_snippets:
        if len(snippet) >= 24 and snippet in serialized:
            raise AssertionError(f"Privacy leak detected: forbidden snippet of length {len(snippet)} found in audit JSON")


def build_audit(
    repo_root: Path = ROOT,
    dev_root: Path = DEFAULT_DEV_ROOT,
    ctx_root: Path = DEFAULT_CTX_ROOT,
) -> dict:
    data_dir = repo_root / "data"
    subset_ids = set((data_dir / "subset.txt").read_text(encoding="utf-8").strip().split(","))
    cases = load_verified_dev_cases(dev_root / "dev.json", data_dir / "eval-dev/reports")
    labels_by_case = load_json(data_dir / "labels.json")["cases"]
    cr = load_json(repo_root / "corrected-ranking.json")
    blind_p1 = cr["reconstructed"]["blind"]
    eval_grades = {g["id"]: g for g in load_json(data_dir / "eval-dev/summary.json")["grades"]}

    registry = build_pr_registry(cases, subset_ids)
    case_meta = registry["cases"]

    fresh_pr_case_ids = {cid for cid, m in case_meta.items() if m["pr_novelty"] == "fresh_pr"}
    related_case_ids = {cid for cid, m in case_meta.items() if m["pr_novelty"] == "related_revision_on_subset_pr"}
    subset_case_ids = {cid for cid, m in case_meta.items() if m["pr_novelty"] == "subset_case"}

    # Inventory every distinct corpus cleanly (previous vs fresh vs related vs Opus-harm historical)
    corpus_specs = [
        # Previous cohorts (keep strictly distinct!)
        ("P1_corrected_ranking", "previous_harm_cohort", "saved_haiku_5_5_high_2_replays", data_dir / "arms/focused-built/reports", None, blind_p1),
        ("P3_exact_pilot", "previous_harm_cohort", "saved_haiku_5_5_high_prod_and_exact_replay", dev_root / "fresh/reports", None, None),
        # Fresh PRs (ZERO PR overlap with subset.txt) with saved production Haiku 5.5 high baselines
        ("F1_fresh_prs_exact", "fresh_pr_haiku_ready", "saved_haiku_5_5_high_prod_exact_harmStage", ctx_root / "fresh/reports", fresh_pr_case_ids, None),
        ("F1b_fresh_prs_transfer_repeat", "fresh_pr_haiku_ready", "saved_haiku_5_5_high_prod_reconstructed", dev_root / "tier-transfer/reports", fresh_pr_case_ids, None),
        # Related-PR revisions (fresh cases never harm-evaluated, on subset PRs) with saved production Haiku 5.5 high
        ("F2a_related_prs_exact", "related_pr_haiku_ready", "saved_haiku_5_5_high_prod_exact_harmStage", dev_root / "scenarios/new/fresh/reports", related_case_ids, None),
        ("F2b_related_prs_transfer", "related_pr_haiku_ready", "saved_haiku_5_5_high_prod_reconstructed", dev_root / "tier-transfer/reports", related_case_ids, None),
        # Subset-PR fresh review (separate from P1 and separate from fresh PRs)
        ("S1_subset_pr_fresh_review", "subset_pr_fresh_review", "saved_haiku_5_5_high_prod_exact_harmStage", ctx_root / "fresh/reports", subset_case_ids, None),
        # Historical arms without Haiku baselines (excluded from Haiku pairing!)
        ("A_checked_unrated", "historical_non_haiku", "none_unrated", data_dir / "arms/checked/reports", None, None),
    ]

    # Also inventory the 10 data/models/* arms (explicitly tagged as Opus-overridden harm, NOT Haiku!)
    for mdir in sorted((data_dir / "models").iterdir()):
        if mdir.is_dir() and (mdir / "reports").is_dir() and mdir.name != "pinned-smoke":
            corpus_specs.append((
                f"M_{mdir.name}",
                "historical_opus_harm_models",
                "opus_5_5_overridden_via_TEMPEST_REVIEW_CLAUDE_MODEL_not_haiku",
                mdir / "reports",
                None,
                None,
            ))

    corpora_summaries: dict[str, dict] = {}
    items_by_corpus: dict[str, list[dict]] = {}
    for cid_name, group, prov, rdir, allow, blind_map in corpus_specs:
        summ, items = inspect_report_corpus(
            cid_name, group, prov, rdir, cases, case_meta, labels_by_case, allow, blind_map
        )
        corpora_summaries[cid_name] = summ
        items_by_corpus[cid_name] = items

    # Add P2 (legacy data/stages/harm-haiku-high) and P4 (ranking-replay.json) metadata summaries
    p2_runs = sorted((data_dir / "stages/harm-haiku-high/runs").glob("*.json"))
    p2_placed = sum(len(load_json(p).get("placed", {})) for p in p2_runs)
    corpora_summaries["P2_legacy_stage_harm"] = {
        "corpus_id": "P2_legacy_stage_harm",
        "cohort_group": "previous_harm_cohort",
        "present": bool(p2_runs),
        "harm_baseline_provenance": "saved_haiku_5_5_high_legacy_stock_replay",
        "reports_total": len(p2_runs),
        "findings_total": p2_placed,
        "note": "Superseded Dec-6 stock replay (35 P1 Ask + 35 now-withheld; missed 45 restored Ask entries).",
    }

    rr = load_json(repo_root / "ranking-replay.json")
    p4_ratings = rr["full"]["base1"]["ratings"]
    p4_cases = sorted({k.split("/")[0] for k in p4_ratings})
    p4_prs = sorted({case_meta[c]["pr"] for c in p4_cases})
    corpora_summaries["P4_ranking_replay"] = {
        "corpus_id": "P4_ranking_replay",
        "cohort_group": "previous_harm_cohort",
        "present": True,
        "harm_baseline_provenance": "saved_haiku_5_5_high_4_passes_biased_id_ref_selection",
        "reports_total": len(p4_cases),
        "case_ids": p4_cases,
        "distinct_prs_nonempty": len(p4_prs),
        "pr_numbers_nonempty": p4_prs,
        "findings_total": len(p4_ratings),
        "blind_harm_verdict_counts": {"missing": len(p4_ratings)},
        "note": "6 subset PRs selected specifically for ID-reference leakage in opus-xhigh+codex-6.2-run2; useful as standalone-explanation stress test only, NOT unbiased harm accuracy.",
    }

    # Deduplicate offline-ready fresh-PR and related-PR Haiku pools separately
    f1_all = items_by_corpus.get("F1_fresh_prs_exact", []) + items_by_corpus.get("F1b_fresh_prs_transfer_repeat", [])
    f2_all = items_by_corpus.get("F2a_related_prs_exact", []) + items_by_corpus.get("F2b_related_prs_transfer", [])
    s1_all = items_by_corpus.get("S1_subset_pr_fresh_review", [])

    fresh_dedup = deduplicate_harm_items(f1_all)
    related_dedup = deduplicate_harm_items(f2_all)
    subset_fresh_dedup = deduplicate_harm_items(s1_all)
    all_new_haiku_dedup = deduplicate_harm_items(f1_all + f2_all + s1_all)

    # Identify untouched fresh PRs and untouched related-revision cases (no checked/harm report anywhere)
    covered_cases_with_haiku = set()
    for key in ("F1_fresh_prs_exact", "F1b_fresh_prs_transfer_repeat", "F2a_related_prs_exact", "F2b_related_prs_transfer", "S1_subset_pr_fresh_review", "P1_corrected_ranking", "P3_exact_pilot"):
        covered_cases_with_haiku.update(corpora_summaries.get(key, {}).get("case_ids", []))

    untouched_fresh_cases = []
    untouched_related_cases = []
    for cid, meta in sorted(case_meta.items()):
        if cid in covered_cases_with_haiku:
            continue
        eg = eval_grades.get(cid, {})
        entry = {
            "case_id": cid,
            "pr": meta["pr"],
            "pr_novelty": meta["pr_novelty"],
            "required_defect_count": meta["required_defect_count"],
            "required_categories": meta["required_categories"],
            "required_severities": meta["required_severities"],
            "eval_dev_shown": eg.get("shown"),
            "eval_dev_found_reported": eg.get("foundReported"),
            "has_checked_or_harm_report": False,
        }
        if meta["pr_novelty"] == "fresh_pr":
            untouched_fresh_cases.append(entry)
        elif meta["pr_novelty"] == "related_revision_on_subset_pr":
            untouched_related_cases.append(entry)

    local_results = {
        "qwen4_8bit_splash": repo_root / "local-models/results-qwen4-35b-8bit-splash.json",
        "qwen4_oq6h": repo_root / "local-models/results-qwen4-35b-oq6h-mtp.json",
        "nemochonk_q4": repo_root / "local-models/results-nemochonk-q4.json",
    }
    p1_cal = audit_p1_calibration(cr, items_by_corpus["P1_corrected_ranking"], local_results)
    readiness = evaluate_criteria_readiness(fresh_dedup, related_dedup, p1_cal)

    # Summarize historical Opus-harm models cleanly without bloating JSON
    opus_model_corpora = {k: v for k, v in corpora_summaries.items() if v.get("cohort_group") == "historical_opus_harm_models"}
    opus_model_items = [x for k in opus_model_corpora for x in items_by_corpus.get(k, [])]
    opus_model_dedup = deduplicate_harm_items(opus_model_items)

    audit = {
        "schema_version": 1,
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": "offline_dev_only_harm_cohort_audit",
        "safety_assertions": {
            "held_out_accessed": False,
            "live_model_calls": 0,
            "manual_judging": False,
            "all_cases_verified_dev_split": True,
            "raw_private_data_excluded_from_export": True,
        },
        "dev_pr_registry_summary": {
            k: v for k, v in registry.items() if k not in ("cases", "prs", "dedup_required_clusters")
        },
        "p1_previous_cohort_calibration": p1_cal,
        "corpora": {
            k: v for k, v in corpora_summaries.items() if v.get("cohort_group") != "historical_opus_harm_models"
        },
        "historical_opus_harm_models_summary": {
            "provenance_warning": (
                "All 10 arms under data/models/* set TEMPEST_REVIEW_CLAUDE_MODEL=claude-opus-5-5, "
                "which overrides Stage::Harm from Haiku to Opus (settings.rs:91-93). Do NOT use "
                "their check.harm values as Haiku baselines."
            ),
            "arm_count": len(opus_model_corpora),
            "raw_ask_fu_instances": len(opus_model_items),
            "dedup_defect_clusters": opus_model_dedup["dedup_defect_clusters"],
            "distinct_prs": opus_model_dedup["distinct_prs"],
            "all_prs_in_subset": True,
            "blind_harm_labels": 0,
            "arms": {
                k: {
                    "findings_total": v["findings_total"],
                    "tier_counts": v["tier_counts"],
                    "saved_harm_counts": v["saved_harm_counts"],
                    "labels_json_matched": v["labels_json_matched"],
                }
                for k, v in sorted(opus_model_corpora.items())
            },
        },
        "offline_haiku_ready_dedup": {
            "fresh_prs_only_F1_F1b": fresh_dedup,
            "related_prs_only_F2a_F2b": related_dedup,
            "subset_pr_fresh_review_S1": subset_fresh_dedup,
            "combined_non_p1_non_p3_pool": {
                k: v for k, v in all_new_haiku_dedup.items() if k != "clusters"
            },
        },
        "untouched_dev_pool": {
            "untouched_fresh_prs": {
                "distinct_prs": len({x["pr"] for x in untouched_fresh_cases}),
                "cases_count": len(untouched_fresh_cases),
                "defect_bearing_prs": len({x["pr"] for x in untouched_fresh_cases if x["required_defect_count"] > 0}),
                "clean_prs": len({x["pr"] for x in untouched_fresh_cases if x["required_defect_count"] == 0}),
                "required_defects_total": sum(x["required_defect_count"] for x in untouched_fresh_cases),
                "cases": untouched_fresh_cases,
            },
            "untouched_related_revisions": {
                "distinct_prs": len({x["pr"] for x in untouched_related_cases}),
                "cases_count": len(untouched_related_cases),
                "required_defects_total": sum(x["required_defect_count"] for x in untouched_related_cases),
                "cases": untouched_related_cases,
            },
        },
        "executable_label_audit": {
            "committed_ts_harnesses_total": len(EXECUTABLE_HARNESSES),
            "harm_stage_eligible_harnesses": sum(1 for h in EXECUTABLE_HARNESSES if h["harm_stage_eligible"]),
            "direct_harm_severity_oracles": sum(1 for h in EXECUTABLE_HARNESSES if h["tests_harm_severity_directly"]),
            "fresh_pr_harm_oracles": sum(
                1 for h in EXECUTABLE_HARNESSES
                if h["harm_stage_eligible"] and h["tests_harm_severity_directly"] and h["source_corpus"].startswith("F1")
            ),
            "harnesses": list(EXECUTABLE_HARNESSES),
        },
        "dedup_required_defects_fresh_prs": [
            cl for cl in registry["dedup_required_clusters"] if cl["pr_novelty"] == "fresh_pr"
        ],
        "criteria_and_readiness": readiness,
        "predefined_criteria": PAIRED_AND_PROMOTION_CRITERIA,
    }

    # Privacy leak check against sampled raw finding titles/scenarios & request prompts
    forbidden = []
    for c in cases.values():
        p = (c.get("input", {}).get("prompt") or "").strip()
        if len(p) >= 24:
            forbidden.append(p[:48])
    for rdir in (data_dir / "arms/focused-built/reports", ctx_root / "fresh/reports", dev_root / "tier-transfer/reports"):
        if not rdir.is_dir():
            continue
        for rp in sorted(rdir.glob("*.json"))[:5]:
            for f in load_json(rp).get("findings", [])[:5]:
                for field in ("title", "failureScenario"):
                    val = (f.get(field) or "").strip()
                    if len(val) >= 24:
                        forbidden.append(val[:48])
    verify_no_private_text_leak(audit, forbidden)
    return audit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dev-root", type=Path, default=DEFAULT_DEV_ROOT)
    parser.add_argument("--ctx-root", type=Path, default=DEFAULT_CTX_ROOT)
    parser.add_argument("--out", type=Path, default=None, help="Write JSON output to path instead of stdout")
    args = parser.parse_args()

    audit = build_audit(ROOT, args.dev_root, args.ctx_root)
    text = json.dumps(audit, indent=2, sort_keys=True) + "\n"
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
