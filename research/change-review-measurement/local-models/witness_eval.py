#!/usr/bin/env python3
"""Local Qwen4 benchmark on Tempest's executable counterexample (witness) cohorts.

Evaluates two strictly dev-only, executable-ground-truth cohorts directly against
saved Opus 5.5 high results (`witness-results.json` and `witness-transfer-results.json`):

  Cohort A (`witness_pilot`, 20 calls):
    Byte-for-byte SHA-256 verified match to `witness-plan.json` (5 dev tasks x 2 versions
    [`original` buggy, `full` corrected] x 2 arms [`plain`, `trace`]). Scored strictly
    via `tools/discovery_witness.py::judge` against frozen calibrated `observations`.

  Cohort B (`witness_trap_policy`, 15 calls):
    The 3-version over-broad repair stress test (`original` buggy, `trap` over-broad
    repair that fixes the original bug while breaking a neighboring requirement, `full`
    corrected) across the exact expanded domains and calibrated `observations` from
    `witness-transfer-plan.json`, using `INTERFACE` + `POLICY` (omitting the raw PR
    request because `review-045`/`review-069` requests are not in-repo; kept strictly
    separate from Cohort A).

Strict guardrails:
  - Dev-only allowlist verified against `data/eval-dev/reports/`.
  - Single-resident loopback oMLX Splash verified before/after every call.
  - Raw prompts/replies stored only in private 0o700/0o600 dir outside git.
  - Both strict `discovery_witness.judge` (primary) and `bm.extract_json_object`
    (diagnostic only, never credited as strict) are recorded.
"""
from __future__ import annotations

import argparse
from collections import Counter
import datetime as dt
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys

LOCAL_DIR = Path(__file__).resolve().parent
ROOT = LOCAL_DIR.parent
TOOLS_DIR = ROOT / "tools"
for p in (str(LOCAL_DIR), str(TOOLS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import benchmark as bm  # noqa: E402
import discovery_witness as dw  # noqa: E402
import eval3_code_ablation as e3  # noqa: E402
import feedback as fb  # noqa: E402
import handoff  # noqa: E402
import harm_cohort_audit as hca  # noqa: E402
import stage_check_eval as sce  # noqa: E402
import tier_a_harm_eval as ta  # noqa: E402
import witness_transfer as wt  # noqa: E402


def verify_dev_cases_and_load_sources(eval_repo: Path) -> dict[str, dict[str, str]]:
    """Verify all 5 witness dev cases against data/eval-dev/reports and load original/full/trap code."""
    allowed = {p.name.split(".")[0] for p in (ROOT / "data/eval-dev/reports").glob("*.json")}
    sources: dict[str, dict[str, str]] = {}
    for name in sorted(dw.DOMAINS):
        _, cid, _, path, _ = handoff.CASES[name]
        if cid not in allowed:
            raise ValueError(f"Refusing non-dev case {cid!r} for task {name!r}")
        raw_code = subprocess.check_output(
            ["git", "-C", str(eval_repo), "show", f"refs/eval/{cid}/head:{path}"],
            text=True,
            errors="replace",
        )
        variants = handoff.controls(name, raw_code)
        sources[name] = {
            "case": cid,
            "path": path,
            "original": variants["original"],
            "full": variants["full"],
            "trap": variants["trap"],
        }
    return sources


def build_witness_pilot_plan(sources: dict[str, dict[str, str]]) -> tuple[list[tuple[str, str, dict]], dict]:
    """Build Cohort A (20 prompts) and verify byte-for-byte SHA-256 fingerprint match to witness-plan.json."""
    wp = hca.load_json(ROOT / "witness-plan.json")
    plan: list[tuple[str, str, dict]] = []
    for name, (columns, contract, _, _) in dw.DOMAINS.items():
        src = sources[name]
        for variant in ("original", "full"):
            for arm in ("plain", "trace"):
                data = dict(contract=contract, columns=columns, path=src["path"], implementation=src[variant])
                prompt = dw.REVIEW + (dw.TRACE if arm == "trace" else "") + json.dumps(data)
                plan.append((f"{name}-{variant}", arm, {"prompt": prompt}))
    Random("bounded-witness-v1").shuffle(plan)
    fp = fb.fingerprint(plan)
    if fp != wp["prompts"]:
        raise ValueError("Reconstructed witness-plan prompts do not match frozen SHA-256 fingerprints")
    return plan, wp["observations"]


def build_witness_trap_policy_plan(sources: dict[str, dict[str, str]]) -> tuple[list[tuple[str, str, dict]], dict]:
    """Build Cohort B (15 prompts: original, full, trap across expanded witness-transfer domains with POLICY)."""
    wtp = hca.load_json(ROOT / "witness-transfer-plan.json")
    plan: list[tuple[str, str, dict]] = []
    for name, description in wt.INTERFACE.items():
        cols, _, _, _ = wt.domain(name)
        src = sources[name]
        for variant in ("original", "full", "trap"):
            data = dict(
                observable=description,
                requirement=wt.POLICY[name],
                columns=cols,
                path=src["path"],
                implementation=src[variant],
            )
            prompt = dw.REVIEW.replace("supplied contract", "requested behavior") + json.dumps(data)
            plan.append((f"{name}-{variant}", "policy_only", {"prompt": prompt}))
    Random("local-witness-trap-v1").shuffle(plan)
    return plan, wtp["observations"]


def judge_strict_and_diagnostic(text: str | None, inputs: list, values: list[bool], expected: list[bool]) -> tuple[str, str]:
    """Return (strict_verdict, diagnostic_extracted_verdict) using discovery_witness.judge."""
    raw = text or ""
    strict = dw.judge(raw, inputs, values, expected)
    if strict != "invalid":
        return strict, strict
    obj, _, _ = bm.extract_json_object(raw)
    if obj is None:
        return strict, "invalid"
    diag = dw.judge(json.dumps(obj), inputs, values, expected)
    return strict, diag


def summarize_pilot_results(results: dict[str, dict[str, str]]) -> dict:
    """Summarize Cohort A (plain & trace) matching discovery-results.md table."""
    tasks = sorted(dw.DOMAINS)
    out = {}
    for arm in ("plain", "trace"):
        conf_orig = sum(1 for t in tasks if results.get(f"{t}-original", {}).get(arm) == "confirmed")
        clear_full = sum(1 for t in tasks if results.get(f"{t}-full", {}).get(arm) == "clear")
        both = sum(
            1 for t in tasks
            if results.get(f"{t}-original", {}).get(arm) == "confirmed"
            and results.get(f"{t}-full", {}).get(arm) == "clear"
        )
        verdicts = Counter(results.get(f"{t}-{v}", {}).get(arm, "missing") for t in tasks for v in ("original", "full"))
        out[arm] = {
            "confirmed_historical": conf_orig,
            "historical_total": len(tasks),
            "cleared_corrected": clear_full,
            "corrected_total": len(tasks),
            "both_correct_on_same_task": both,
            "invalid_replies": verdicts["invalid"],
            "false_alarms_on_corrected": sum(
                1 for t in tasks if results.get(f"{t}-full", {}).get(arm) == "false"
            ),
            "verdict_counts": dict(sorted(verdicts.items())),
        }
    return out


def summarize_trap_results(results: dict[str, dict[str, str]]) -> dict:
    """Summarize Cohort B (original, trap, full) matching discovery-results.md second table."""
    tasks = sorted(wt.INTERFACE)
    arm = "policy_only"
    conf_orig = sum(1 for t in tasks if results.get(f"{t}-original", {}).get(arm) == "confirmed")
    conf_trap = sum(1 for t in tasks if results.get(f"{t}-trap", {}).get(arm) == "confirmed")
    clear_full = sum(1 for t in tasks if results.get(f"{t}-full", {}).get(arm) == "clear")
    all_three = sum(
        1 for t in tasks
        if results.get(f"{t}-original", {}).get(arm) == "confirmed"
        and results.get(f"{t}-trap", {}).get(arm) == "confirmed"
        and results.get(f"{t}-full", {}).get(arm) == "clear"
    )
    verdicts = Counter(results.get(f"{t}-{v}", {}).get(arm, "missing") for t in tasks for v in ("original", "trap", "full"))
    return {
        "confirmed_historical": conf_orig,
        "confirmed_overbroad_trap": conf_trap,
        "cleared_corrected": clear_full,
        "all_three_correct": all_three,
        "tasks_total": len(tasks),
        "invalid_replies": verdicts["invalid"],
        "verdict_counts": dict(sorted(verdicts.items())),
    }


def run_witness_eval(
    *,
    model_id: str,
    effort: str,
    thinking_budget: int | None,
    endpoint: str,
    required_engine: str | None,
    eval_repo: Path,
    private_root: Path,
    out_path: Path,
    dry_run: bool = False,
) -> dict:
    bm.assert_allowed_model(model_id)
    bm.assert_local_endpoint(endpoint)

    sources = verify_dev_cases_and_load_sources(eval_repo)
    pilot_plan, pilot_obs = build_witness_pilot_plan(sources)
    trap_plan, trap_obs = build_witness_trap_policy_plan(sources)

    if dry_run:
        return {
            "dry_run": True,
            "model_id": model_id,
            "effort": effort,
            "thinking_budget": thinking_budget,
            "pilot_calls": len(pilot_plan),
            "pilot_sha256_verified": True,
            "trap_policy_calls": len(trap_plan),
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
    btag = f"-tb{thinking_budget}" if thinking_budget is not None else ""
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    private_dir = private_root / f"witness-{slug}-{effort}{btag}-{stamp}"
    private_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(private_root, 0o700)
    os.chmod(private_dir, 0o700)

    def execute_plan(cohort_name: str, plan: list[tuple[str, str, dict]], obs: dict, domain_fn):
        strict_res: dict[str, dict[str, str]] = {}
        diag_res: dict[str, dict[str, str]] = {}
        tels = []
        for idx, (key, arm, item) in enumerate(plan, 1):
            name, variant = key.split("-")
            inputs = domain_fn(name)
            call = sce.chat_completion_with_options(
                client,
                item["prompt"],
                reasoning_effort=effort,
                thinking_budget=thinking_budget,
                use_json_schema=False,
                temperature=0.0,
                max_tokens=16384,
            )
            content = ta.extract_call_content(call)
            strict_v, diag_v = judge_strict_and_diagnostic(content, inputs, obs[name][variant], obs[name]["expected"])
            strict_res.setdefault(key, {})[arm] = strict_v
            diag_res.setdefault(key, {})[arm] = diag_v
            tel = bm.extract_telemetry(call)
            tels.append(tel)

            raw_p = private_dir / f"{cohort_name}__{key}__{arm}.json"
            raw_p.write_text(
                json.dumps({
                    "cohort": cohort_name,
                    "key": key,
                    "arm": arm,
                    "strict_verdict": strict_v,
                    "diagnostic_verdict": diag_v,
                    "prompt": item["prompt"],
                    "call": call,
                    "telemetry": tel,
                }, indent=2),
                encoding="utf-8",
            )
            os.chmod(raw_p, 0o600)
            print(
                f"  [Witness/{cohort_name}/{effort}{btag}] ({idx}/{len(plan)}) {key}/{arm}: "
                f"strict={strict_v} diag={diag_v} wall={tel['wall_ms']}ms rtok={tel['reasoning_tokens']} fin={tel['finish_reason']}",
                flush=True,
            )
        return strict_res, diag_res, bm.summarize_telemetry(tels)

    pilot_strict, pilot_diag, pilot_tel = execute_plan("pilot", pilot_plan, pilot_obs, dw.grid)
    trap_strict, trap_diag, trap_tel = execute_plan("trap", trap_plan, trap_obs, lambda n: wt.domain(n)[1])

    preflight_end = client.preflight()
    vm_end = bm.read_vm_stat()

    opus_pilot = hca.load_json(ROOT / "witness-results.json")
    opus_transfer = hca.load_json(ROOT / "witness-transfer-results.json")

    output = {
        "schema_version": 1,
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": "executable_counterexamples_local_vs_opus_5_5_high",
        "model_id": model_id,
        "serving_engine_required": required_engine,
        "reasoning_effort": effort,
        "thinking_budget": thinking_budget,
        "private_trace_dir_basename": private_dir.name,
        "preflight_start": preflight_start,
        "preflight_end": preflight_end,
        "vm_stat_start": vm_start,
        "vm_stat_end": vm_end,
        "cohort_a_witness_pilot_exact_sha256": {
            "strict_results": pilot_strict,
            "strict_summary": summarize_pilot_results(pilot_strict),
            "diagnostic_extracted_results": pilot_diag,
            "diagnostic_extracted_summary": summarize_pilot_results(pilot_diag),
            "telemetry": pilot_tel,
            "opus_5_5_high_reference": {
                "strict_summary": summarize_pilot_results(opus_pilot["results"]),
                "usage": opus_pilot["usage"],
            },
        },
        "cohort_b_overbroad_trap_policy_only": {
            "note": "Uses exact witness-transfer INTERFACE + POLICY + calibrated observations without raw PR request text.",
            "strict_results": trap_strict,
            "strict_summary": summarize_trap_results(trap_strict),
            "diagnostic_extracted_results": trap_diag,
            "diagnostic_extracted_summary": summarize_trap_results(trap_diag),
            "telemetry": trap_tel,
            "opus_5_5_high_policy_arm_reference": {
                "results": {k: v["policy"] for k, v in opus_transfer["results"].items()},
                "usage": opus_transfer["usage"],
            },
        },
    }

    forbidden = [src["original"][:48] for src in sources.values() if len(src["original"]) >= 48]
    hca.verify_no_private_text_leak(output, forbidden)

    out_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="Qwen4-35B-A3B-8bit")
    parser.add_argument("--effort", default="off", choices=["off", "low", "high"])
    parser.add_argument("--thinking-budget", type=int, default=None)
    parser.add_argument("--endpoint", default=bm.DEFAULT_ENDPOINT)
    parser.add_argument("--require-engine", default="splash")
    parser.add_argument("--eval-repo", type=Path, default=e3.DEFAULT_EVAL_REPO)
    parser.add_argument("--private-root", type=Path, default=bm.DEFAULT_PRIVATE_ROOT)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    res = run_witness_eval(
        model_id=args.model,
        effort=args.effort,
        thinking_budget=args.thinking_budget,
        endpoint=args.endpoint,
        required_engine=args.require_engine,
        eval_repo=args.eval_repo,
        private_root=args.private_root,
        out_path=args.out,
        dry_run=args.dry_run,
    )
    if args.dry_run:
        print(json.dumps(res, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
