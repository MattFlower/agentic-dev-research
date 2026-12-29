#!/usr/bin/env python3
"""Apples-to-apples evaluation runner for a LAN Basalt server (e.g. Qwen4-35B-A3B-MXFP8).

Reuses the exact prompt construction, deterministic placement rules, and scoring
of stage_check_eval.py (Stage::Check, 40 batches / 258 findings) and
direct_splash_harm_eval.py (P1 Harm, 18 batches / 80 findings) so speed and
quality compare directly against local Mac oMLX Splash baselines and Opus 5.5 high.

Security / privacy:
- API key is read exclusively from an environment variable (never hardcoded or
  persisted into traces or exported JSON).
- HTTP redirects are refused.
- Raw traces are written privately (0o700 / 0o600) outside git.
- verify_no_private_text_leak runs before writing any exported JSON.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import shutil
import statistics
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

import benchmark as bm
import direct_splash_harm_eval as dse
import eval3_code_ablation as e3
import harm_cohort_audit as hca
import stage_check_eval as sce
import tier_a_harm_eval as ta

ROOT = bm.ROOT


def assert_basalt_endpoint(endpoint: str) -> None:
    parsed = urllib.parse.urlparse(endpoint)
    if parsed.scheme != "http" or not parsed.hostname:
        raise ValueError(f"Refusing invalid Basalt endpoint {endpoint!r}; expected http://<host>:<port>")
    if parsed.username or parsed.password:
        raise ValueError("Refusing credentials embedded in endpoint URL")


class BasaltClient:
    """Minimal no-redirect OpenAI-compatible client for Basalt."""

    def __init__(
        self,
        endpoint: str,
        api_key: str,
        expected_model: str,
        timeout_s: float = 300.0,
    ):
        assert_basalt_endpoint(endpoint)
        if not api_key:
            raise ValueError("Missing Basalt API key")
        self.endpoint = endpoint.rstrip("/")
        self.api_key = api_key
        self.expected_model = expected_model
        self.timeout_s = timeout_s
        self.opener = urllib.request.build_opener(bm._NoRedirectHandler())

    def _headers(self, json_body: bool = False) -> dict[str, str]:
        h = {"Authorization": f"Bearer {self.api_key}"}
        if json_body:
            h["Content-Type"] = "application/json"
        return h

    def _request_json(self, path: str, payload: dict | None = None) -> dict:
        url = f"{self.endpoint}{path}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(
            url,
            data=data,
            headers=self._headers(json_body=payload is not None),
            method="POST" if data is not None else "GET",
        )
        with self.opener.open(req, timeout=self.timeout_s) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def server_info(self, min_ctx: int = 8192) -> dict:
        health = self._request_json("/health")
        props = self._request_json("/props")
        models = self._request_json("/v1/models")

        if health.get("service") != "basalt" or not health.get("loaded"):
            raise RuntimeError(f"Basalt server not ready: {health}")
        n_ctx = int(props.get("default_generation_settings", {}).get("n_ctx") or health.get("max_context") or 0)
        if n_ctx < min_ctx:
            raise RuntimeError(f"Basalt n_ctx={n_ctx} is below required min_ctx={min_ctx}")
        model_ids = [m.get("id") for m in models.get("data", []) if isinstance(m, dict)]
        if self.expected_model not in model_ids:
            raise RuntimeError(f"Expected model {self.expected_model!r} not in /v1/models: {model_ids}")

        entry = next(m for m in models["data"] if m.get("id") == self.expected_model)
        raw_path = props.get("model_path") or ""
        return {
            "service": health.get("service"),
            "build_info": props.get("build_info"),
            "model_id": self.expected_model,
            "model_file": Path(raw_path).name if raw_path else None,
            "n_ctx": n_ctx,
            "kv": (entry.get("basalt") or {}).get("kv"),
            "gpus": (entry.get("basalt") or {}).get("gpus"),
            "supported_efforts": (entry.get("reasoning") or {}).get("supported_efforts"),
            "default_effort": (entry.get("reasoning") or {}).get("default_effort"),
            "capabilities": (props.get("basalt") or {}).get("capabilities"),
        }

    def chat_completion(
        self,
        prompt: str,
        *,
        reasoning_effort: str,
        reasoning_budget: int | None = None,
        response_format: dict | None = None,
        temperature: float = 0.0,
        max_tokens: int = 16384,
    ) -> dict:
        payload: dict = {
            "model": self.expected_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "reasoning_effort": reasoning_effort,
        }
        if reasoning_budget is not None:
            payload["reasoning_budget"] = reasoning_budget
        if response_format is not None:
            payload["response_format"] = response_format

        t0 = time.monotonic()
        error = None
        response = None
        try:
            response = self._request_json("/v1/chat/completions", payload=payload)
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:400]
            error = f"HTTPError {exc.code}: {body}"
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
        wall_ms = round((time.monotonic() - t0) * 1000.0, 2)

        if response is not None and response.get("model") != self.expected_model:
            raise RuntimeError(
                f"Response model mismatch: expected {self.expected_model!r}, got {response.get('model')!r}"
            )
        return {"wall_ms": wall_ms, "error": error, "response": response}


def extract_basalt_telemetry(call: dict) -> dict:
    resp = call.get("response") or {}
    usage = resp.get("usage") or {}
    timings = resp.get("timings") or {}
    comp_details = usage.get("completion_tokens_details") or {}
    prompt_details = usage.get("prompt_tokens_details") or {}
    choice = (resp.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    rc = msg.get("reasoning_content") or ""

    prompt_tok = usage.get("prompt_tokens")
    comp_tok = usage.get("completion_tokens")
    rtok = comp_details.get("reasoning_tokens")
    if rtok is None:
        rtok = 0
    cached_tok = prompt_details.get("cached_tokens")
    if cached_tok is None:
        cached_tok = timings.get("cache_n") or 0
    vis_tok = max(0, (comp_tok or 0) - rtok) if comp_tok is not None else None

    prompt_ms = timings.get("prompt_ms")
    pred_ms = timings.get("predicted_ms")
    draft_n = timings.get("draft_n") or 0
    draft_acc = timings.get("draft_n_accepted") or 0

    return {
        "wall_ms": call.get("wall_ms"),
        "error": call.get("error"),
        "finish_reason": choice.get("finish_reason"),
        "prompt_tokens": prompt_tok,
        "completion_tokens": comp_tok,
        "cached_tokens": cached_tok,
        "reasoning_tokens": rtok,
        "visible_tokens": vis_tok,
        "reasoning_chars": len(rc),
        "ttft_ms": round(float(prompt_ms), 2) if prompt_ms is not None else None,
        "prompt_ms": round(float(prompt_ms), 2) if prompt_ms is not None else None,
        "predicted_ms": round(float(pred_ms), 2) if pred_ms is not None else None,
        "prompt_tps": timings.get("prompt_per_second"),
        "generation_tps": timings.get("predicted_per_second"),
        "draft_n": draft_n,
        "draft_n_accepted": draft_acc,
    }


def summarize_basalt_telemetry(rows: list[dict]) -> dict:
    walls = [r["wall_ms"] / 1000.0 for r in rows if r.get("wall_ms") is not None]
    ttfts = [r["ttft_ms"] / 1000.0 for r in rows if r.get("ttft_ms") is not None]
    ptps = [r["prompt_tps"] for r in rows if r.get("prompt_tps") is not None]
    gtps = [r["generation_tps"] for r in rows if r.get("generation_tps") is not None]
    fin: dict[str, int] = {}
    for r in rows:
        k = r.get("finish_reason") or ("error" if r.get("error") else "none")
        fin[k] = fin.get(k, 0) + 1
    draft_n = sum(r.get("draft_n") or 0 for r in rows)
    draft_acc = sum(r.get("draft_n_accepted") or 0 for r in rows)

    def p95(vals: list[float]) -> float | None:
        if not vals:
            return None
        s = sorted(vals)
        idx = min(len(s) - 1, int(round(0.95 * (len(s) - 1))))
        return round(s[idx], 3)

    return {
        "calls": len(rows),
        "finish_reasons": dict(sorted(fin.items())),
        "total_wall_s": round(sum(walls), 3),
        "mean_wall_s": round(statistics.mean(walls), 3) if walls else None,
        "median_wall_s": round(statistics.median(walls), 3) if walls else None,
        "p95_wall_s": p95(walls),
        "median_ttft_s": round(statistics.median(ttfts), 3) if ttfts else None,
        "median_prompt_tps": round(statistics.median(ptps), 2) if ptps else None,
        "median_generation_tps": round(statistics.median(gtps), 2) if gtps else None,
        "total_prompt_tokens": sum(r.get("prompt_tokens") or 0 for r in rows),
        "total_cached_tokens": sum(r.get("cached_tokens") or 0 for r in rows),
        "total_completion_tokens": sum(r.get("completion_tokens") or 0 for r in rows),
        "total_reasoning_tokens": sum(r.get("reasoning_tokens") or 0 for r in rows),
        "total_visible_tokens": sum(r.get("visible_tokens") or 0 for r in rows),
        "total_reasoning_chars": sum(r.get("reasoning_chars") or 0 for r in rows),
        "calls_with_reasoning_tokens": sum(1 for r in rows if (r.get("reasoning_tokens") or 0) > 0),
        "calls_with_reasoning_chars": sum(1 for r in rows if (r.get("reasoning_chars") or 0) > 0),
        "total_draft_n": draft_n,
        "total_draft_accepted": draft_acc,
        "draft_accept_rate": round(draft_acc / draft_n, 4) if draft_n else None,
    }


def extract_request_and_code_from_prompt(prompt: str) -> tuple[str, str]:
    """Extract the quoted request and supplied code/diff section from a saved Stage::Check prompt."""
    req = ""
    req_marker = "The request the change was made for:\n\n"
    if req_marker in prompt and sce.CHECK_BODY in prompt:
        raw_req = prompt.split(req_marker, 1)[1].split(sce.CHECK_BODY, 1)[0]
        req = "\n".join(line[2:] if line.startswith("> ") else line.lstrip(">") for line in raw_req.splitlines())
    code = ""
    code_marker = "Base-to-head diffs and numbered code excerpts:\n\n"
    if code_marker in prompt:
        raw_code = prompt.split(code_marker, 1)[1]
        if sce.CHECK_OUTPUT in raw_code:
            raw_code = raw_code.split(sce.CHECK_OUTPUT, 1)[0]
        # Strip line number prefixes ("  123: ") and diff prefixes ("+"/"-") so quotes match cleanly
        stripped = []
        for line in raw_code.splitlines():
            m = re.match(r"^\s*\d+:\s?(.*)$", line)
            if m:
                stripped.append(m.group(1))
            elif line.startswith(("+", "-")) and not line.startswith(("+++", "---")):
                stripped.append(line[1:])
            else:
                stripped.append(line)
        code = "\n".join(stripped)
    return req, code


def verify_quote_in_prompt(quote: str, source: str, prompt: str) -> bool:
    """Verify a non-empty quote (>= 12 chars) against the request or code excerpts inside a saved prompt."""
    q = sce.normalize_ws(quote.strip().strip('"\'`'))
    if len(q) < sce.MIN_QUOTE_CHARS:
        return False
    req, code = extract_request_and_code_from_prompt(prompt)
    src = (source or "").strip()
    if src.lower().startswith("request"):
        return q in sce.normalize_ws(req)
    return q in sce.normalize_ws(code) or q in sce.normalize_ws(req)


def load_saved_check_prompts(replay_dir: Path) -> tuple[list[dict], dict]:
    """Load exact saved Stage::Check batch prompts from a private local trace dir and verify against live-results.json."""
    lr = hca.load_json(ROOT / "live-results.json")["check"]
    rows_meta = lr["rows"]
    files = sorted(replay_dir.glob("check__*.json"))
    if not files:
        raise FileNotFoundError(f"No check__*.json prompt traces found in {replay_dir}")
    jobs = []
    seen = set()
    for p in files:
        d = json.loads(p.read_text(encoding="utf-8"))
        cid = d["case"]
        keys = d["keys"]
        for k in keys:
            seen.add(f"{cid}/{k}")
        jobs.append({
            "id": d["job_id"],
            "case": cid,
            "keys": keys,
            "prompt": d["prompt"],
        })
    if seen != set(rows_meta):
        raise ValueError(f"Saved prompt cohort mismatch: got {len(seen)} findings, expected {len(rows_meta)}")
    return jobs, rows_meta


def run_stage_check(
    client: BasaltClient,
    *,
    effort: str,
    reasoning_budget: int | None,
    batch_size: int,
    use_json_schema: bool,
    dev_root: Path,
    eval_repo: Path,
    private_root: Path,
    out_path: Path,
    replay_prompts_dir: Path | None = None,
) -> dict:
    info_start = client.server_info(min_ctx=49152)
    if replay_prompts_dir is not None:
        jobs, rows_meta = load_saved_check_prompts(replay_prompts_dir)
        cases = None
    else:
        jobs, rows_meta, cases = sce.load_check_cohort(dev_root, batch_size=batch_size)

    slug = (info_start.get("model_file") or client.expected_model).lower().replace(".basalt", "")
    bs_tag = f"-b{batch_size}" if batch_size != 8 else ""
    btag = f"-rb{reasoning_budget}" if reasoning_budget is not None else ""
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    private_dir = private_root / f"stage-check-basalt-{slug}-{effort}{bs_tag}{btag}-{stamp}"
    private_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(private_root, 0o700)
    os.chmod(private_dir, 0o700)

    snap_tmp = None
    records = []
    context_stats = {}
    try:
        snaps: dict[str, Path] = {}
        if replay_prompts_dir is None:
            snap_tmp = Path(tempfile.mkdtemp(prefix="basalt-check-snaps.", dir="/private/tmp"))
            os.chmod(snap_tmp, 0o700)
            for cid in sorted({j["case"] for j in jobs}):
                c = cases[cid]
                sdir = snap_tmp / cid
                e3.extract_git_snapshot(eval_repo, c["base"], sdir / "base")
                e3.extract_git_snapshot(eval_repo, c["head"], sdir / "head")
                snaps[cid] = sdir

        for idx, job in enumerate(jobs, 1):
            cid = job["case"]
            if replay_prompts_dir is not None:
                prompt = job["prompt"]
                request_text = ""
            else:
                c = cases[cid]
                request_text = c.get("input", {}).get("prompt", "") or ""
                ctx_block, st = sce.build_base_head_context_block(
                    snaps[cid] / "base", snaps[cid] / "head", eval_repo, c["base"], c["head"], job["cited_lines"]
                )
                context_stats[job["id"]] = st
                prompt = (
                    f"{sce.CHECK_HEADER}"
                    f"{sce.quote_request(request_text)}"
                    f"{sce.CHECK_BODY}\n"
                    f"Findings:\n\n```json\n{json.dumps(job['payload'], indent=2)}\n```\n\n"
                    f"Base-to-head diffs and numbered code excerpts:\n\n{ctx_block}\n\n"
                    f"{sce.CHECK_OUTPUT}"
                )
            call = client.chat_completion(
                prompt,
                reasoning_effort=effort,
                reasoning_budget=reasoning_budget,
                response_format=sce.CHECK_JSON_SCHEMA if use_json_schema else None,
            )
            content = ta.extract_call_content(call)
            parsed = sce.parse_check_response(content, job["keys"])
            tel = extract_basalt_telemetry(call)

            placed = {}
            answers_meta = {}
            for k, ans in parsed["answers"].items():
                if replay_prompts_dir is not None:
                    qf = ans["intent"] != "none" and verify_quote_in_prompt(ans["quote"], ans["source"], prompt)
                else:
                    qf = (
                        ans["intent"] != "none"
                        and sce.verify_quote(ans["quote"], ans["source"], request_text, snaps[cid] / "base", snaps[cid] / "head")
                    )
                tier = sce.tempest_place(ans["holds"], ans["cause"], ans["intent"], qf, may_be_follow_up=False)
                placed[k] = tier
                answers_meta[k] = {
                    "holds": ans["holds"],
                    "cause": ans["cause"],
                    "intent": ans["intent"],
                    "quote_found": qf,
                    "hand_off": ans["hand_off"],
                    "tier": tier,
                }

            raw_p = private_dir / f"{job['id']}.json"
            raw_p.write_text(
                json.dumps({
                    "job_id": job["id"],
                    "case": cid,
                    "keys": job["keys"],
                    "prompt": prompt,
                    "call": call,
                    "parsed": parsed,
                    "placed": placed,
                    "answers_meta": answers_meta,
                    "telemetry": tel,
                }, indent=2),
                encoding="utf-8",
            )
            os.chmod(raw_p, 0o600)
            records.append({
                "id": job["id"],
                "case": cid,
                "keys": job["keys"],
                "error": call.get("error"),
                "parsed": parsed,
                "placed": placed,
                "answers_meta": answers_meta,
                "telemetry": tel,
            })
            print(
                f"  [Basalt/Check/{effort}{bs_tag}{btag}] ({idx}/{len(jobs)}) {job['id']}: usable={parsed['usable']} "
                f"wall={tel['wall_ms']}ms ptps={tel['prompt_tps']} gtps={tel['generation_tps']} "
                f"rtok={tel['reasoning_tokens']} fin={tel['finish_reason']}",
                flush=True,
            )
    finally:
        if snap_tmp is not None:
            shutil.rmtree(snap_tmp, ignore_errors=True)

    scored = sce.score_check_run(records, rows_meta)
    scored["telemetry"] = summarize_basalt_telemetry([r["telemetry"] for r in records])

    lr_sum = hca.load_json(ROOT / "live-results.json")["check"]["summary"]
    output = {
        "schema_version": 1,
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": "stage_check_basalt_vs_local_splash_and_opus",
        "backend": "basalt",
        "server_info": info_start,
        "reasoning_effort": effort,
        "reasoning_budget": reasoning_budget,
        "batch_size": batch_size,
        "use_json_schema": use_json_schema,
        "replayed_from_local_prompts": replay_prompts_dir is not None,
        "private_trace_dir_basename": private_dir.name,
        "context_stats_totals": {
            "files": sum(s["files"] for s in context_stats.values()),
            "added_files": sum(s["added_files"] for s in context_stats.values()),
            "modified_files": sum(s["modified_files"] for s in context_stats.values()),
            "unchanged_files": sum(s["unchanged_files"] for s in context_stats.values()),
            "excerpt_lines": sum(s["excerpt_lines"] for s in context_stats.values()),
            "diff_lines": sum(s["diff_lines"] for s in context_stats.values()),
        } if context_stats else None,
        "opus_5_5_high_reference": {
            "opus_5_5_high_check_A": lr_sum["check-A"]["common"],
            "opus_5_5_high_check_B": lr_sum["check-B"]["common"],
        },
        "score": scored,
    }

    forbidden = []
    if replay_prompts_dir is not None:
        reports_dir = ROOT / "data/models/opus-xhigh+codex-6.2/reports"
        for cid in sorted({j["case"] for j in jobs})[:5]:
            rep = hca.load_json(reports_dir / f"{cid}.1.json")
            for f in rep["findings"][:4]:
                for fld in ("title", "failureScenario"):
                    v = (f.get(fld) or "").strip()
                    if len(v) >= 24:
                        forbidden.append(v[:48])
    else:
        for job in jobs[:5]:
            for row in job["payload"][:4]:
                for fld in ("title", "scenario"):
                    v = (row.get(fld) or "").strip()
                    if len(v) >= 24:
                        forbidden.append(v[:48])
    hca.verify_no_private_text_leak(output, forbidden)

    out_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def run_p1_harm(
    client: BasaltClient,
    *,
    effort: str,
    private_root: Path,
    out_path: Path,
) -> dict:
    info_start = client.server_info(min_ctx=8192)
    jobs, cr, serious_defects = bm.load_harm_inputs()

    slug = (info_start.get("model_file") or client.expected_model).lower().replace(".basalt", "")
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    private_dir = private_root / f"p1-harm-basalt-{slug}-{effort}-{stamp}"
    private_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(private_root, 0o700)
    os.chmod(private_dir, 0o700)

    records = []
    tels = []
    for idx, job in enumerate(jobs, 1):
        call = client.chat_completion(
            job["prompt"],
            reasoning_effort=effort,
            temperature=0.0,
            max_tokens=16384,
        )
        content = ta.extract_call_content(call)
        parsed = bm.parse_harm_response(content, job["keys"])
        tel = extract_basalt_telemetry(call)
        tels.append(tel)
        raw_p = private_dir / f"{job['id']}.json"
        raw_p.write_text(
            json.dumps({
                "job_id": job["id"],
                "case": job["case"],
                "keys": job["keys"],
                "prompt": job["prompt"],
                "call": call,
                "parsed": parsed,
                "telemetry": tel,
            }, indent=2),
            encoding="utf-8",
        )
        os.chmod(raw_p, 0o600)
        records.append({
            "id": job["id"],
            "case": job["case"],
            "pairs": job["pairs"],
            "http_error": call.get("error"),
            "parsed": parsed,
        })
        print(
            f"  [Basalt/P1/{effort}] ({idx}/{len(jobs)}) {job['id']}: usable={parsed['usable']} "
            f"wall={tel['wall_ms']}ms ptps={tel['prompt_tps']} gtps={tel['generation_tps']} "
            f"rtok={tel['reasoning_tokens']} fin={tel['finish_reason']}",
            flush=True,
        )

    scored = bm.score_harm_run(records, cr, serious_defects)
    scored["telemetry"] = summarize_basalt_telemetry(tels)

    output = {
        "schema_version": 1,
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": "p1_harm_basalt_vs_local_splash",
        "backend": "basalt",
        "server_info": info_start,
        "reasoning_effort": effort,
        "private_trace_dir_basename": private_dir.name,
        "score": scored,
    }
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["stage-check", "p1-harm"])
    parser.add_argument("--endpoint", required=True)
    parser.add_argument("--api-key-env", default="BASALT_API_KEY")
    parser.add_argument("--model", default="ckpt")
    parser.add_argument("--effort", default="none", choices=["none", "low", "high", "xhigh"])
    parser.add_argument("--reasoning-budget", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--no-json-schema", action="store_true")
    parser.add_argument("--dev-root", type=Path, default=hca.DEFAULT_DEV_ROOT)
    parser.add_argument("--eval-repo", type=Path, default=e3.DEFAULT_EVAL_REPO)
    parser.add_argument("--replay-prompts-dir", type=Path, default=None)
    parser.add_argument("--private-root", type=Path, default=bm.DEFAULT_PRIVATE_ROOT)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    api_key = os.environ.get(args.api_key_env, "").strip()
    if not api_key:
        raise SystemExit(f"Environment variable {args.api_key_env} is empty or unset")

    client = BasaltClient(
        endpoint=args.endpoint,
        api_key=api_key,
        expected_model=args.model,
        timeout_s=300.0,
    )
    if args.task == "stage-check":
        run_stage_check(
            client,
            effort=args.effort,
            reasoning_budget=args.reasoning_budget,
            batch_size=args.batch_size,
            use_json_schema=not args.no_json_schema,
            dev_root=args.dev_root,
            eval_repo=args.eval_repo,
            private_root=args.private_root,
            out_path=args.out,
            replay_prompts_dir=args.replay_prompts_dir,
        )
    else:
        run_p1_harm(
            client,
            effort=args.effort,
            private_root=args.private_root,
            out_path=args.out,
            replay_prompts_dir=args.replay_prompts_dir,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
