#!/usr/bin/env python3
"""Direct-Splash local-only Change Review harm benchmark runner (port 8000).

Evaluates a model served directly by standalone `splash serve` on loopback
(e.g., http://127.0.0.1:8000) across the exact same P1 (80 blind-labeled Ask),
Tier A (118 saved-Haiku items across 6 separated cohorts), and P4 (64 standalone
ID-leakage stress items) cohorts as the oMLX runners.

Strict single-resident & local-only safety guardrails:
  - Loopback-only Splash endpoint (127.0.0.1 / localhost / ::1), empty ProxyHandler,
    HTTP 3xx redirects refused (_NoRedirectHandler).
  - Before AND after EVERY request:
      1. Queries oMLX (127.0.0.1:8989/v1/models/status) and asserts loaded_count == 0
         and is_loading == False for all oMLX models (prevents dual residency).
      2. Queries Splash (127.0.0.1:8000/v1/models) and asserts exactly 1 model is
         served matching the expected model ID.
  - Concurrency strictly 1; raw prompts/replies stored only in private 0o700 dir
    outside git; privacy leak check enforced on all exported JSONs.
"""
from __future__ import annotations

import argparse
from collections import Counter
import datetime as dt
import json
import os
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.request

LOCAL_DIR = Path(__file__).resolve().parent
ROOT = LOCAL_DIR.parent
if str(LOCAL_DIR) not in sys.path:
    sys.path.insert(0, str(LOCAL_DIR))

import benchmark as bm  # noqa: E402
import harm_cohort_audit as hca  # noqa: E402
import p4_standalone_stress as p4s  # noqa: E402
import tier_a_harm_eval as ta  # noqa: E402

DEFAULT_SPLASH_ENDPOINT = "http://127.0.0.1:8000"
DEFAULT_OMLX_ENDPOINT = "http://127.0.0.1:8989"

ALLOWED_DIRECT_SPLASH_MODELS = frozenset({
    "meta-models/Muse-Glimmer-1.5-30B-GGUF:INT4-Q4_K",
    "meta-models/Muse-Glimmer-1.5-30B-GGUF",
    "Muse-Glimmer-1.5-30B-GGUF:INT4-Q4_K",
    "Muse-Glimmer-1.5-30B-GGUF",
    "Duckets/Muse-Glimmer-1.5-30B-Splash",
    "Muse-Glimmer-1.5-30B-Splash",
})

THINK_TAG_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)


def verify_omlx_unloaded(status: dict) -> dict:
    """Assert oMLX has zero loaded and zero loading models."""
    models = status.get("models")
    if not isinstance(models, list):
        raise RuntimeError("Invalid oMLX /v1/models/status payload")
    loaded = [m["id"] for m in models if m.get("loaded")]
    loading = [m["id"] for m in models if m.get("is_loading")]
    loaded_count = status.get("loaded_count")
    if loaded_count != 0 or loaded or loading:
        raise RuntimeError(
            f"Refusing direct-Splash inference while oMLX has active/loading models: "
            f"loaded_count={loaded_count!r}, loaded={loaded!r}, loading={loading!r}"
        )
    return {
        "omlx_loaded_count": 0,
        "omlx_current_model_memory_bytes": status.get("current_model_memory", 0),
    }


def verify_splash_sole_model(models_payload: dict, expected_model: str) -> dict:
    """Assert direct Splash /v1/models serves solely expected_model."""
    data = models_payload.get("data")
    if not isinstance(data, list) or len(data) != 1:
        ids = [m.get("id") for m in data] if isinstance(data, list) else None
        raise RuntimeError(
            f"Refusing direct-Splash inference: expected sole model {expected_model!r}, observed {ids!r}"
        )
    served = data[0].get("id")
    if served != expected_model:
        raise RuntimeError(
            f"Refusing direct-Splash inference: expected model {expected_model!r}, observed {served!r}"
        )
    return {"splash_served_model": served, "splash_model_count": 1}


class DirectSplashClient:
    """Loopback-only sequential client for standalone `splash serve` with dual-server guard."""

    def __init__(
        self,
        splash_endpoint: str,
        expected_model: str,
        *,
        omlx_endpoint: str = DEFAULT_OMLX_ENDPOINT,
        omlx_api_key: str | None = None,
        splash_api_key: str | None = None,
        timeout_s: float = 300.0,
        extra_allowlist: set[str] | None = None,
    ):
        self.endpoint = bm.assert_local_endpoint(splash_endpoint)
        self.omlx_endpoint = bm.assert_local_endpoint(omlx_endpoint)
        allowed = set(ALLOWED_DIRECT_SPLASH_MODELS) | (extra_allowlist or set())
        if expected_model not in allowed:
            raise ValueError(
                f"Model {expected_model!r} is not in direct-Splash allowlist {sorted(allowed)}"
            )
        self.expected_model = expected_model
        self._omlx_api_key = omlx_api_key
        self._splash_api_key = splash_api_key
        self.timeout_s = timeout_s
        self._opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}),
            bm._NoRedirectHandler(),
        )

    def _get_json(self, url: str, api_key: str | None = None, timeout_s: float = 10.0) -> dict:
        headers = {}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        req = urllib.request.Request(url, headers=headers)
        with self._opener.open(req, timeout=timeout_s) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _post_json(self, url: str, payload: dict, api_key: str | None = None, timeout_s: float | None = None) -> dict:
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        with self._opener.open(req, timeout=timeout_s or self.timeout_s) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def preflight(self) -> dict:
        omlx_st = self._get_json(f"{self.omlx_endpoint}/v1/models/status", api_key=self._omlx_api_key, timeout_s=10.0)
        omlx_snap = verify_omlx_unloaded(omlx_st)
        splash_models = self._get_json(f"{self.endpoint}/v1/models", api_key=self._splash_api_key, timeout_s=10.0)
        splash_snap = verify_splash_sole_model(splash_models, self.expected_model)
        return {
            **omlx_snap,
            **splash_snap,
            "vm_stat": bm.read_vm_stat(),
        }

    def chat_completion(
        self,
        prompt: str,
        *,
        reasoning_effort: str | None = None,
        enable_thinking: bool | None = None,
        temperature: float = 0.0,
        max_tokens: int = 16384,
    ) -> dict:
        mem_before = self.preflight()
        payload: dict = {
            "model": self.expected_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if reasoning_effort is not None:
            payload["reasoning_effort"] = reasoning_effort
        if enable_thinking is not None:
            payload["chat_template_kwargs"] = {"enable_thinking": enable_thinking}

        t0 = time.monotonic()
        error = None
        response = None
        try:
            response = self._post_json(f"{self.endpoint}/v1/chat/completions", payload, api_key=self._splash_api_key)
        except RuntimeError:
            raise
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:400]
            error = f"HTTPError {exc.code}: {body}"
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
        wall_ms = round((time.monotonic() - t0) * 1000.0, 2)
        mem_after = self.preflight()
        if response is not None and response.get("model") and response.get("model") != self.expected_model:
            raise RuntimeError(
                f"Splash response model mismatch: expected {self.expected_model!r}, got {response.get('model')!r}"
            )
        return {
            "wall_ms": wall_ms,
            "error": error,
            "response": response,
            "mem_before": mem_before,
            "mem_after": mem_after,
        }


def extract_splash_telemetry(call: dict) -> dict:
    """Extract normalized telemetry from a direct-Splash chat_completion call."""
    tel = bm.extract_telemetry(call)
    resp = call.get("response") or {}
    choices = resp.get("choices") or [{}]
    msg = (choices[0] or {}).get("message") or {}
    content = msg.get("content") or ""
    # Some servers use `reasoning` instead of `reasoning_content`
    rtext = msg.get("reasoning_content") or msg.get("reasoning") or ""
    if isinstance(rtext, str) and len(rtext) > (tel.get("reasoning_chars") or 0):
        tel["reasoning_chars"] = len(rtext)
    think_matches = THINK_TAG_RE.findall(content) if isinstance(content, str) else []
    tel["think_tag_detected"] = bool(think_matches)
    tel["think_tag_chars"] = sum(len(m) for m in think_matches)
    # Fallback generation_tps estimate if Splash omits oMLX-specific usage timing keys
    if tel.get("generation_tps") is None and isinstance(tel.get("completion_tokens"), int) and tel["wall_ms"] > 0:
        tel["approx_end_to_end_tps"] = round(tel["completion_tokens"] / (tel["wall_ms"] / 1000.0), 2)
    return tel


def run_probe(client: DirectSplashClient) -> dict:
    """Run synthetic zero-data probes across reasoning controls to inspect model behavior."""
    preflight = client.preflight()
    probe_prompt = 'Reply with one JSON object and nothing else: {"ok": true, "value": 42}'
    configs = [
        ("effort_off", {"reasoning_effort": "off", "enable_thinking": None}),
        ("effort_low", {"reasoning_effort": "low", "enable_thinking": None}),
        ("effort_high", {"reasoning_effort": "high", "enable_thinking": None}),
        ("effort_xhigh", {"reasoning_effort": "xhigh", "enable_thinking": None}),
        ("default_omitted", {"reasoning_effort": None, "enable_thinking": None}),
    ]
    results = {}
    for name, kwargs in configs:
        call = client.chat_completion(probe_prompt, temperature=0.0, max_tokens=2048, **kwargs)
        content = ta.extract_call_content(call)
        obj, mode, err = bm.extract_json_object(content)
        tel = extract_splash_telemetry(call)
        results[name] = {
            "error": call.get("error"),
            "json_ok": obj == {"ok": True, "value": 42},
            "extraction_mode": mode,
            "parse_error": err,
            "wall_ms": tel["wall_ms"],
            "finish_reason": tel["finish_reason"],
            "prompt_tokens": tel["prompt_tokens"],
            "completion_tokens": tel["completion_tokens"],
            "reasoning_tokens": tel["reasoning_tokens"],
            "reasoning_chars": tel["reasoning_chars"],
            "think_tag_detected": tel["think_tag_detected"],
            "think_tag_chars": tel["think_tag_chars"],
            "generation_tps": tel["generation_tps"],
            "approx_end_to_end_tps": tel.get("approx_end_to_end_tps"),
        }
    return {"preflight": preflight, "probes": results}


def run_p1(
    client: DirectSplashClient,
    slug: str,
    effort: str,
    enable_thinking: bool | None,
    passes: int,
    private_root: Path,
    out_path: Path,
) -> dict:
    jobs, cr, serious_defects = bm.load_harm_inputs()
    preflight_start = client.preflight()
    vm_start = bm.read_vm_stat()

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    private_dir = private_root / f"p1-harm-{slug}-{effort}-{stamp}"
    private_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(private_root, 0o700)
    os.chmod(private_dir, 0o700)

    h1 = cr["runs"]["haiku1"]["ratings"]
    h2 = cr["runs"]["haiku2"]["ratings"]
    both_h = [k for k in h1 if h1[k] == h2[k]]

    runs = {}
    all_tels = []
    for p_idx in range(1, passes + 1):
        pname = f"harm-{effort}-{p_idx}"
        pdir = private_dir / pname
        pdir.mkdir(parents=True, exist_ok=True)
        records = []
        tels = []
        nat_mis = []
        reason_viol = 0
        for j_idx, job in enumerate(jobs, 1):
            call_kwargs = {
                "reasoning_effort": effort,
                "temperature": 0.0,
                "max_tokens": 16384,
            }
            if enable_thinking is not None:
                call_kwargs["enable_thinking"] = enable_thinking
            call = client.chat_completion(job["prompt"], **call_kwargs)
            content = ta.extract_call_content(call)
            parsed = bm.parse_harm_response(content, job["keys"])
            native = ta.parse_harms_tempest_native_equiv(content)
            tel = extract_splash_telemetry(call)
            tels.append(tel)
            all_tels.append(tel)
            if effort == "off" and ((tel.get("reasoning_tokens") or 0) > 0 or (tel.get("reasoning_chars") or 0) > 0 or tel.get("think_tag_detected")):
                reason_viol += 1
            for k, fid in job["pairs"]:
                nat_val = native["ratings"].get(k) if native["ok"] else None
                if not native["ok"] or nat_val != parsed["ratings"].get(k):
                    nat_mis.append(f"{job['case']}/{fid}")

            raw_p = pdir / f"{job['id']}.json"
            raw_p.write_text(json.dumps({"job_id": job["id"], "prompt": job["prompt"], "call": call, "parsed": parsed, "native": native, "tel": tel}, indent=2))
            os.chmod(raw_p, 0o600)
            records.append({
                "id": job["id"],
                "case": job["case"],
                "pairs": job["pairs"],
                "http_error": call.get("error"),
                "parsed": parsed,
            })
            print(
                f"  [P1/{pname}] ({j_idx}/{len(jobs)}) {job['id']}: usable={parsed['usable']} "
                f"wall={tel['wall_ms']}ms rtok={tel['reasoning_tokens']} rchars={tel['reasoning_chars']} dup={len(parsed['duplicate_keys'])}",
                flush=True,
            )
        scored = bm.score_harm_run(records, cr, serious_defects)
        rat = scored["ratings"]
        ans = [k for k in h1 if rat.get(k) in ("serious", "limited")]
        ans_stable = [k for k in both_h if rat.get(k) in ("serious", "limited")]
        runs[pname] = {
            "score": scored,
            "native_parse_harms_mismatches": sorted(set(nat_mis)),
            "reasoning_zero_violations": reason_viol,
            "vs_haiku_p1": {
                "answered": len(ans),
                "agree_haiku1": sum(rat[k] == h1[k] for k in ans),
                "agree_haiku1_rate_of_total": round(sum(rat[k] == h1[k] for k in ans) / len(h1), 4),
                "agree_haiku2": sum(rat[k] == h2[k] for k in ans),
                "agree_haiku2_rate_of_total": round(sum(rat[k] == h2[k] for k in ans) / len(h2), 4),
                "agree_stable_haiku": sum(rat[k] == h1[k] for k in ans_stable),
                "agree_stable_haiku_rate_of_answered": round(sum(rat[k] == h1[k] for k in ans_stable) / max(1, len(ans_stable)), 4),
            },
            "telemetry": bm.summarize_telemetry(tels),
        }

    repeat = None
    if passes >= 2:
        r1 = runs[f"harm-{effort}-1"]["score"]["ratings"]
        r2 = runs[f"harm-{effort}-2"]["score"]["ratings"]
        flips = [{"key": k, "pass1": r1[k], "pass2": r2[k]} for k in sorted(r1) if r1[k] != r2[k]]
        repeat = {"total_items": len(r1), "identical": len(r1) - len(flips), "flips_count": len(flips), "self_agreement_rate": round((len(r1) - len(flips)) / len(r1), 4), "flips": flips}

    preflight_end = client.preflight()
    vm_end = bm.read_vm_stat()
    output = {
        "schema_version": 1,
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": "p1_corrected_ranking_direct_splash",
        "model_id": client.expected_model,
        "endpoint": client.endpoint,
        "reasoning_effort": effort,
        "enable_thinking": enable_thinking,
        "passes": passes,
        "private_trace_dir_basename": private_dir.name,
        "preflight_start": preflight_start,
        "preflight_end": preflight_end,
        "vm_stat_start": vm_start,
        "vm_stat_end": vm_end,
        "overall_telemetry": bm.summarize_telemetry(all_tels),
        "runs": runs,
        "repeat_stability": repeat,
    }
    # Privacy check
    forbidden = []
    for cid in sorted(cr["batches"])[:5]:
        rep = hca.load_json(ROOT / "data/arms/focused-built/reports" / f"{cid}.1.json")
        for f in rep["findings"][:5]:
            for fld in ("title", "failureScenario"):
                v = (f.get(fld) or "").strip()
                if len(v) >= 24:
                    forbidden.append(v[:48])
    hca.verify_no_private_text_leak(output, forbidden)
    out_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def run_tier_a(
    client: DirectSplashClient,
    slug: str,
    effort: str,
    enable_thinking: bool | None,
    passes: int,
    private_root: Path,
    out_path: Path,
) -> dict:
    data_dir = ROOT / "data"
    subset_ids = set((data_dir / "subset.txt").read_text(encoding="utf-8").strip().split(","))
    cases = hca.load_verified_dev_cases(hca.DEFAULT_DEV_ROOT / "dev.json", data_dir / "eval-dev/reports")
    reg = hca.build_pr_registry(cases, subset_ids)
    specs = ta.cohort_specs(hca.DEFAULT_DEV_ROOT, hca.DEFAULT_CTX_ROOT)
    cohorts = ta.DEFAULT_COHORTS
    loaded_cohorts = {cid: ta.load_cohort_jobs(cid, specs[cid], cases, reg["cases"]) for cid in cohorts}

    preflight_start = client.preflight()
    vm_start = bm.read_vm_stat()
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    private_dir = private_root / f"tier-a-harm-{slug}-{effort}-{stamp}"
    private_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(private_root, 0o700)
    os.chmod(private_dir, 0o700)

    pass_results: dict[str, dict[str, dict]] = {}
    all_tels: list[dict] = []
    for p_idx in range(1, passes + 1):
        pname = f"pass-{p_idx}"
        pass_results[pname] = {}
        for cid in cohorts:
            jobs, info = loaded_cohorts[cid]
            pdir = private_dir / pname / cid
            pdir.mkdir(parents=True, exist_ok=True)
            recs = []
            for idx, job in enumerate(jobs, 1):
                call = client.chat_completion(
                    job["prompt"],
                    reasoning_effort=effort,
                    enable_thinking=enable_thinking,
                    temperature=0.0,
                    max_tokens=16384,
                )
                content = ta.extract_call_content(call)
                parsed = bm.parse_harm_response(content, job["keys"])
                native = ta.parse_harms_tempest_native_equiv(content)
                tel = extract_splash_telemetry(call)
                if tel.get("think_tag_detected"):
                    tel["reasoning_chars"] = max(tel.get("reasoning_chars") or 0, tel.get("think_tag_chars") or 0)
                all_tels.append(tel)
                raw_p = pdir / f"{job['id']}.json"
                raw_p.write_text(json.dumps({"job_id": job["id"], "cohort_id": cid, "pairs": job["pairs"], "prompt": job["prompt"], "call": call, "parsed": parsed, "native": native, "tel": tel}, indent=2))
                os.chmod(raw_p, 0o600)
                recs.append({
                    "id": job["id"],
                    "case": job["case"],
                    "pr": job["pr"],
                    "pairs": job["pairs"],
                    "http_error": call.get("error"),
                    "parsed": parsed,
                    "native_parse": native,
                    "telemetry": tel,
                })
                print(
                    f"  [TierA/{pname}] {cid} ({idx}/{len(jobs)}) {job['id']}: usable={parsed['usable']} "
                    f"wall={tel['wall_ms']}ms rtok={tel['reasoning_tokens']} rchars={tel['reasoning_chars']} dup={len(parsed['duplicate_keys'])}",
                    flush=True,
                )
            pass_results[pname][cid] = ta.score_cohort_pass(recs, info, reasoning_expected_zero=(effort == "off"))

    preflight_end = client.preflight()
    vm_end = bm.read_vm_stat()
    repeat_by_cohort = (
        {cid: ta.compute_repeat_stability(pass_results["pass-1"][cid], pass_results["pass-2"][cid]) for cid in cohorts}
        if passes >= 2
        else {}
    )

    def build_slice_agg(pname: str, cids: list[str]) -> dict:
        scores = [pass_results[pname][c] for c in cids if c in pass_results[pname]]
        reps = [repeat_by_cohort[c] for c in cids if c in repeat_by_cohort]
        return ta.aggregate_cohort_group(scores, reps)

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
        pname: ta.evaluate_tier_a_gates(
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
        "scope": "tier_a_offline_harm_eval_vs_saved_haiku_direct_splash",
        "model_id": client.expected_model,
        "endpoint": client.endpoint,
        "reasoning_effort": effort,
        "enable_thinking": enable_thinking,
        "passes": passes,
        "private_trace_dir_basename": private_dir.name,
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

    forbidden = []
    for cid in cohorts:
        for case_id in specs[cid]["cases"]:
            rep = hca.load_json(specs[cid]["reports_dir"] / f"{case_id}.1.json")
            for f in rep.get("findings", [])[:6]:
                for fld in ("title", "failureScenario"):
                    v = (f.get(fld) or "").strip()
                    if len(v) >= 24:
                        forbidden.append(v[:48])
    hca.verify_no_private_text_leak(output, forbidden)
    out_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def run_p4(
    client: DirectSplashClient,
    slug: str,
    effort: str,
    enable_thinking: bool | None,
    passes: int,
    private_root: Path,
    out_path: Path,
) -> dict:
    jobs, meta = p4s.load_p4_jobs()
    preflight_start = client.preflight()
    vm_start = bm.read_vm_stat()
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    private_dir = private_root / f"p4-standalone-{slug}-{effort}-{stamp}"
    private_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(private_root, 0o700)
    os.chmod(private_dir, 0o700)

    runs = {}
    all_tels = []
    for variant in ("baseline", "standalone"):
        for p_idx in range(1, passes + 1):
            rname = f"{variant}-{p_idx}"
            rdir = private_dir / rname
            rdir.mkdir(parents=True, exist_ok=True)
            recs = []
            for j_idx, job in enumerate(jobs, 1):
                prompt = p4s.build_p4_prompt(job["payload"], variant)
                call = client.chat_completion(
                    prompt,
                    reasoning_effort=effort,
                    enable_thinking=enable_thinking,
                    temperature=0.0,
                    max_tokens=16384,
                )
                content = ta.extract_call_content(call)
                parsed = bm.parse_harm_response(content, job["keys"])
                native = ta.parse_harms_tempest_native_equiv(content)
                tel = extract_splash_telemetry(call)
                if tel.get("think_tag_detected"):
                    tel["reasoning_chars"] = max(tel.get("reasoning_chars") or 0, tel.get("think_tag_chars") or 0)
                all_tels.append(tel)
                raw_p = rdir / f"{job['id']}.json"
                raw_p.write_text(json.dumps({"job_id": job["id"], "variant": variant, "prompt": prompt, "call": call, "parsed": parsed, "native": native, "tel": tel}, indent=2))
                os.chmod(raw_p, 0o600)
                recs.append({
                    "id": job["id"],
                    "case": job["case"],
                    "pairs": job["pairs"],
                    "error": call.get("error"),
                    "parsed": parsed,
                    "native_parse": native,
                    "telemetry": tel,
                })
                print(
                    f"  [P4/{rname}] ({j_idx}/{len(jobs)}) {job['id']}: usable={parsed['usable']} "
                    f"id_refs={len(parsed['id_reference_keys'])} dup={len(parsed['duplicate_keys'])} wall={tel['wall_ms']}ms",
                    flush=True,
                )
            runs[rname] = p4s.score_p4_pass(recs, meta["rr_full"], meta["tier_by_key"], effort)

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
        "scope": "p4_standalone_id_leakage_stress_test_direct_splash",
        "model_id": client.expected_model,
        "endpoint": client.endpoint,
        "reasoning_effort": effort,
        "enable_thinking": enable_thinking,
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
                v = (row.get(fld) or "").strip()
                if len(v) >= 24:
                    forbidden.append(v[:48])
    hca.verify_no_private_text_leak(output, forbidden)
    out_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", required=True, choices=["probe", "p1", "tier-a", "p4", "all"])
    parser.add_argument("--backend", default="direct-splash", choices=["direct-splash", "omlx"])
    parser.add_argument("--model", required=True, help="Exact model ID served by Splash /v1/models or oMLX")
    parser.add_argument("--slug", default="muse-glimmer-1.5-q4k")
    parser.add_argument("--effort", default="off", choices=["off", "low", "medium", "high", "xhigh", "max"])
    parser.add_argument("--enable-thinking", default=None, choices=["true", "false"])
    parser.add_argument("--passes", type=int, default=2)
    parser.add_argument("--timeout", type=float, default=600.0)
    parser.add_argument("--endpoint", default=DEFAULT_SPLASH_ENDPOINT)
    parser.add_argument("--omlx-endpoint", default=DEFAULT_OMLX_ENDPOINT)
    parser.add_argument("--private-root", type=Path, default=bm.DEFAULT_PRIVATE_ROOT)
    parser.add_argument("--out-dir", type=Path, default=LOCAL_DIR)
    args = parser.parse_args()

    omlx_key = bm.load_local_api_key()
    if args.backend == "omlx":
        client = bm.LocalOmlxClient(
            endpoint=args.omlx_endpoint,
            api_key=omlx_key,
            expected_model=args.model,
            timeout_s=args.timeout,
        )
    else:
        client = DirectSplashClient(
            splash_endpoint=args.endpoint,
            expected_model=args.model,
            omlx_endpoint=args.omlx_endpoint,
            omlx_api_key=omlx_key,
            timeout_s=args.timeout,
            extra_allowlist={args.model} if "Muse-Glimmer-1.5" in args.model else None,
        )
    en_think = None if args.enable_thinking is None else (args.enable_thinking == "true")

    if args.mode == "probe":
        print(json.dumps(run_probe(client), indent=2, sort_keys=True))
        return 0
    if args.mode in ("p1", "all"):
        run_p1(client, args.slug, args.effort, en_think, args.passes, args.private_root, args.out_dir / f"results-p1-{args.slug}-{args.effort}.json")
    if args.mode in ("tier-a", "all"):
        run_tier_a(client, args.slug, args.effort, en_think, args.passes, args.private_root, args.out_dir / f"results-tier-a-{args.slug}-{args.effort}.json")
    if args.mode in ("p4", "all"):
        run_p4(client, args.slug, args.effort, en_think, args.passes, args.private_root, args.out_dir / f"results-p4-standalone-{args.slug}-{args.effort}.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
