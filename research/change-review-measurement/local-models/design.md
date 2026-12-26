# Local Change Review Model Benchmark: Design and Rationale

*2026-12-19 (updated 2026-12-20 for `Jundot/Qwen4-35B-A3B-oQ6h-mtp` and `mlx-community/Qwen4-35B-A3B-8bit` via oMLX Splash)* · Scope: offline dev-only stage pilot under `research/change-review-measurement/local-models/`*

## Goal

Evaluate whether locally hosted MLX models on Apple Silicon can run isolated, non-discovery stages of Tempest's Change Review pipeline reliably, fast enough, and without regressions against the recorded cloud baselines (`corrected-ranking.md`, `pairing-after-check.md`, `pairing-trial.md`).

This workstream is strictly **offline**, **dev-only**, and **stage-isolated**:
- No held-out cases are touched.
- No production Change Review code, prompts, or live settings are modified.
- No paid generation, paid judging, or owner judging is used.
- No repair experiments are run (`handoff.md` notes that local stage quality must be measured before any repair question).

## Target Models and Single-Resident Memory Protocol

This Mac has 128 GiB unified memory (`hw.memsize = 137,438,953,472`) running local oMLX (`/Applications/oMLX.app`, `omlx-server`) at `http://127.0.0.1:8989` with a configured memory ceiling of `115,962,818,792` bytes (~108.00 GiB) and `single_model_mode: false`.

Three quantized MLX models have been benchmarked sequentially (strictly one resident at a time):
1. **Run first:** `NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp` (`mlx-community/NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp`)
   - Observed resident size: `actual_size = 58,710,648,160` bytes (~54.68 GiB), `current_model_memory = 61,358,031,171` bytes (~57.14 GiB), `loaded_count = 1`.
   - Native thinking always on (`thinking_default: true`), supported `reasoning_levels: ["low", "high", "max"]` (no `"off"`).
2. **Run second:** `Qwen4-35B-A3B-oQ6h-mtp` (`Jundot/Qwen4-35B-A3B-oQ6h-mtp`, native oMLX VLM engine)
   - Local path: `~/.omlx/models/Jundot/Qwen4-35B-A3B-oQ6h-mtp` (11 safetensors shards, 45.22 GiB on disk, `qwen4_moe` + `omlx_oqh` mixed 6/8-bit affine quantization + `mtp_num_hidden_layers = 1`, `oq_imatrix_report.json` present).
   - Observed resident size when loaded alone: `actual_size = 49,008,016,632` bytes (~45.64 GiB), `current_model_memory = 50,971,505,248` bytes (~47.47 GiB), load time 7.21 s.
   - Supported `reasoning_levels: ["off", "low", "high", "xhigh"]`; synthetic probe verified `reasoning_effort="off"` emits `0` reasoning tokens / `0` reasoning chars while `"low"` enables concise thinking.
3. **Run third (requested Splash 8-bit comparison):** `Qwen4-35B-A3B-8bit` (`mlx-community/Qwen4-35B-A3B-8bit`, served through oMLX **Splash 1.8.0** external engine)
   - Local path: `~/.omlx/models/mlx-community/Qwen4-35B-A3B-8bit` (12 safetensors shards, 58.56 GiB full model), preconfigured with `external_engine="splash"` in `~/.omlx/model_settings.json` and Splash hub entry `~/.omlx/splash/hub/models--omlx--Qwen4-35B-A3B-8bit-db6d8a94`.
   - Runtime evidence: `/v1/models/status` reports `external_engine="splash"`, `loaded_count=1`, `current_model_memory=53,399,219,077` B (~49.73 GiB), `actual_size` growing from 38.40 GiB at load (18.48 s) to 48.69–49.51 GiB as Splash persistent KV cache warmed; `server.log` confirms `Splash 1.8.0` on `127.0.0.1:50246` with `--offline --draft-model RadixArk/Qwen4-35B-A3B-Dflash2 --kv-format int8 --activations bf16 --persistent-cache`.
   - Guarded on every request by `--require-engine splash` in `benchmark.py`. Supported `reasoning_levels: ["off", "low", "high", "xhigh"]`; synthetic probe verified `off` emits `0` reasoning tokens / `0` chars (306.4 tok/s) and `low` emits thinking (287 tokens, 170.7 tok/s).

### Hard Memory and Local-Only Guardrails

Because oMLX has `single_model_mode: false`, requesting an unloaded model ID would trigger automatic loading of a second model alongside the resident one (~89+ GiB combined weights before KV cache), risking severe memory pressure or OOM. To prevent that structurally:

1. **Pre-flight resident check before every request:** Before each HTTP call, the harness queries `GET http://127.0.0.1:8989/v1/models/status` and asserts:
   - `loaded_count == 1`
   - Exact loaded model ID list equals `[expected_model_id]`
   - `is_loading is False` for all models
   - Model ID is in the explicit allowlist (`NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp`, `Qwen4-35B-A3B-oQ6h-mtp`, or `Qwen4-35B-A3B-8bit`; blocks unlisted variants such as `Qwen4-35B-A3B-4bit`, `Qwen3.8-27B-8bit`, and cloud models). When `--require-engine` is set (e.g. `splash`), also asserts `external_engine == required_engine` before every call.
   If any check fails, the harness aborts immediately without sending a completion request.
2. **Concurrency capped to 1:** Strictly sequential single-request execution (`concurrency = 1`).
3. **Verified local-only transport:** Loopback host (`127.0.0.1` / `localhost`) only, with explicit empty `ProxyHandler({})` and `_NoRedirectHandler` (refusing all HTTP 3xx redirects rather than following `Location` headers) so neither shell proxies nor server redirects can send traffic off localhost. Zero cloud fallback. Verified by both socket-free and loopback HTTP 302 offline unit tests in `test_benchmark.py`.
4. **Explicit single-resident lifecycle restoration:** The benchmark script itself never loads or unloads models. When switching models via supported local oMLX API endpoints (`POST /v1/models/{id}/unload` and `/load`), the operator verifies release (`loaded_count == 0`, `current_model_memory == 0`) before loading the target, and restores the server to its initial resident state upon completion (leaving oMLX unloaded if it started unloaded).

## Harness Choice: Direct Local HTTP vs `pi` vs `omlx launch`

Up until now, Change Review research used native cloud harnesses (`claude` and `codex` CLIs via Tempest's `stage_eval`) for code-reading stages (`harm`, `check`, `reading`), and single-turn tool-disabled CLI calls for text-only stages (`pairing`, post-check duplicate detection, `repair_filter`).

For local MLX models, three harness options exist:
- **Direct local HTTP (`http://127.0.0.1:8989/v1/chat/completions`) — chosen for this isolated stage pilot.**
  - Gives hard loopback-only and pre-flight `loaded_count == 1` guarantees on every request.
  - Exposes exact oMLX telemetry (`time_to_first_token`, `prompt_tokens_per_second`, `generation_tokens_per_second`, `prompt_tokens`, `completion_tokens`, `reasoning_tokens`, `cached_tokens`, `total_time`) alongside `/v1/models/status` memory snapshots and `vm_stat`.
  - Preserves native `reasoning_effort` (`low` / `high`) and cleanly separates `reasoning_content` from `content`.
  - Exact single-turn match for text-only stages (post-check duplicate detection and cross-reviewer pairing) with zero CLI wrapper or system-prompt overhead.
- **`pi` CLI (`--offline --provider omlx --model <exact-id> --no-session --no-mcp --no-extensions`) — recommended for future code-reading local trials.**
  - `pi --offline --list-models` already registers both `omlx/NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp` and `omlx/Qwen4-35B-A3B-4bit`.
  - When a stage needs read-only repository tools (`harm` with repo reads, `check`, `reading`, or reviewer passes), `pi` provides clean read-only tool restriction (`--tools read,grep,find,ls`) and `--offline` mode without cloud CLI fallback risk.
  - Note: `pi --list-models` currently lists the `omlx` entries with thinking disabled (`no`), so direct HTTP is better for measuring native thinking/reasoning effort on text-only isolated stage inputs.
- **`omlx launch claude` / `omlx launch codex` — not used for this offline benchmark.**
  - Useful for interactive workflows, but adds cloud-CLI scaffolding, prompt/tool overhead, and potential model-alias/telemetry surface unnecessary for isolated stage measurement.

## Pilot Stages, Inputs, and Baseline Comparisons

All inputs come strictly from the committed dev-only saved review reports under `research/change-review-measurement/data/` and existing blind judgements in `corrected-ranking.json`, `pairing-after-check.json`, `pairing-trial.json`, and `repair-decisions.json`.

### Stage 1 (Primary): Harm Ranking (`harm`)

- **Inputs:** Exact 17 dev reports in `data/arms/focused-built/reports/*.1.json` (16 non-empty, 18 batches of up to 8 findings, 80 total Ask first findings: 35 shared + 45 restored), matching `corrected-ranking.json["reconstructed"]["batches"]` batch-for-batch and key-for-key.
- **Prompt fidelity and known difference vs baseline:**
  - Uses Tempest `prompt.rs::harm_prompt` (`HARM` + `HARM_OUTPUT`) criteria verbatim: same `serious`/`limited` definitions, same `reach` definitions, same standalone `because` rules (no finding IDs or cross-references), same JSON schema, and same per-finding fields (`key`, `title`, `file`, `line`, `scenario`, `checked` = `check.why`).
  - **Key methodological difference:** In `corrected-ranking.md`, Claude Haiku/Sonnet/Opus ran with read-only codebase tools (`read the code it names`, `git diff <base>`). Here, the local model sees only the isolated saved stage inputs (no tools, no repository access), and the prompt explicitly replaces the `git diff` / read-code sentence with an instruction to weigh only the supplied finding details and checker summary. Comparisons against Haiku/Sonnet/Opus must therefore be interpreted as **isolated text-only local stage vs tool-enabled cloud stage**; any miss on serious findings will be flagged as a potential code-context gap to test later with `pi` read-only tools.
- **Settings (identical for NemoChonk and Qwen4):**
  - `temperature: 0.0`, `max_tokens: 8192` (headroom for reasoning tokens + JSON).
  - Three runs per model:
    - `harm-high-1`: `reasoning_effort = "high"` (pass 1)
    - `harm-high-2`: `reasoning_effort = "high"` (pass 2 — repeat stability and warm-cache timing check)
    - `harm-low-1`: `reasoning_effort = "low"` (speed vs quality tradeoff; both target models support `"low"` and `"high"`).
- **Automated metrics (no owner judging):**
  - **Serious misses:** missed count out of 5 blind-agreed serious findings (both Opus 5.5 high and GPT-6.2 Astra medium rated serious) and whether all 5 land in Top-3 Ask first under Tempest's stable partition tie order (`top3` vs `top3_without_harm = 4`).
  - **False positives:** how many of the 42 blind-agreed limited findings are marked `serious`.
  - **Disputed sensitivity:** how many of the 33 reader-split findings are marked `serious`, plus agreement with Opus-only and Astra-only references.
  - **Older defect-label check:** coverage of the 9 findings labelled serious defects in `data/labels.json`.
  - **Unusable answers & automated format checks:** HTTP errors, non-JSON / truncated replies, missing/extra/duplicate keys, invalid `harm` or `reach` enum values, blank `because`, or non-standalone explanations containing finding ID tokens (`\bF[0-9]+\b`).
  - **Repeat stability:** number of finding flips between `harm-high-1` and `harm-high-2`.
  - **Performance & memory:** median/p95/total wall latency, server `total_time`, TTFT, prompt tok/s, generation tok/s, reasoning vs visible completion tokens, cached tokens, oMLX `current_model_memory` / `actual_size`, and `vm_stat` snapshots.

### Stage 2 (Secondary, Exact Apples-to-Apples): Post-Check Duplicate Detection (`postcheck`) and Cross-Reviewer Pairing (`pairing`)

Unlike harm ranking, both Pairing and Post-Check Duplicate Detection are **already 100% text-only (no tools, no code reading)** in production Change Review and in `pairing-after-check.md` / `pairing-trial.md`. Local models receive the **exact same prompt text** as the Claude Opus 5.5 high baselines.

1. **Post-check duplicate detection (`postcheck`):**
   - **Inputs:** Exact 50 saved dev reports across 13 dev PRs reconstructed deterministically via `pairing_after_check.py::archived()` (`SEPARATE` prompt, visible Codex general vs focused findings only).
   - **Baseline (`pairing-after-check.json`):** Claude Opus 5.5 high — 50 calls, 110 visible links (95 agreed same, 4 partial, 11 disputed), 7/8 known Fix/Ask conflicts, 7/7 agreed same among same-line Fix/Ask links, 0 rejected edges, median 3.09 s/call, $2.38.
   - **Settings:** `postcheck-high-1` (`reasoning_effort = "high"`, `temperature = 0.0`) and `postcheck-low-1` (`reasoning_effort = "low"`, `temperature = 0.0`).
   - **Automated metrics:** known Fix/Ask conflict recall (of 8), agreed-same links, partial-match false links, distinct-pair false links, same-line Fix/Ask screening precision, unjudged novel links (explicitly separated, never treated as known truth), rejected/invalid edges, unusable JSON responses, latency, throughput, and memory.
2. **Base cross-reviewer pairing (`pairing`):**
   - **Inputs:** Exact 50 saved dev reports reconstructed deterministically via `pairing_trial.py::inputs()` (`BASE` prompt, Reviewer A vs Reviewer B lists).
   - **Baseline (`pairing-trial.json`):** Claude Opus 5.5 high (`base`) — 50 calls, 246 cross-reviewer pairs (246/246 mirrored the original corroborated findings), 0 rejected edges, median 2.56 s/call, $3.66.
   - **Settings:** `pairing-high-1` (`reasoning_effort = "high"`, `temperature = 0.0`) and `pairing-low-1` (`reasoning_effort = "low"`, `temperature = 0.0`) as feasible within runtime budget.
   - **Automated metrics:** exact pair recall and precision vs original corroborated `shared` pairs (and vs Opus `base` baseline), missed corroborated pairs, extra non-mirrored pairs, rejected/out-of-range/degree>1 edges, unusable responses, latency, throughput, and memory.
   - **Caveat:** Archived saved reports preserve only the lead wording of corroborated findings (100% identical text across Reviewer A and B), making this a formatting and non-over-merging control rather than a paraphrased matching test.
3. **Real-input unmerged cross-reviewer pairing (`pairing-unmerged`, distinct from mirrored archive controls):**
   - **Inputs (read-only local dev captures):** Seven unmerged pre-settlement reviewer lists from fresh dev reviews (`review-045`, `052`, `053`, `069`, `093`, `106`, `119`) with genuine separate original Claude (Reviewer A, 45 findings) and Codex general + focused (Reviewer B, 139 findings, 43 focused) wording (`0/30` identical titles or scenarios across recorded pairs; `0/954` identical cross-candidates), including all unpaired candidates (15 on A, 109 on B).
   - **Order-sensitivity design:** Run exact `BASE` prompt at `reasoning_effort = "low"` (`temperature = 0.0`) twice: once in original captured order (`pairing-unmerged-orig-low`) and once under a deterministic per-case permutation of both A and B lists (`pairing-unmerged-perm-low`), remapping returned labels back to original 1-indexed reviewer slot IDs before scoring.
   - **Metrics (no external judge or paid calls):** Set agreement vs originally recorded links (explicitly framed as **agreement only**, not ground truth), safety-relevant disagreements (joining slots locally to settled `fresh/reports/*.1.json` tiers, severities, focus flags, and required-defect proximity without exporting text), order-permutation stability, identical-wording frequency, coverage/errors, latency, throughput, and memory.

## Calibration of Automated Checks

Before running live models, the harness is calibrated against **synthetic fixtures** (`test_benchmark.py`) covering:
- Loopback and non-proxy enforcement (rejects external URLs).
- Resident model pre-flight guard (rejects empty, multi-model, loading, mismatched, or 8-bit models).
- Strict response parsing: clean JSON, fenced JSON, trailing text, truncated thinking/JSON, wrong/missing/duplicate keys, invalid enum values, blank `because`, and ID-referencing `because` (`F12`).
- Metric parity checks against `corrected_ranking.py` (stable Top-3 partition, blind consensus matrices) and `pairing_trial.py` (degree-1 edge validation, known-conflict matching).
- Privacy verifier ensuring exported JSON contains only IDs, enums, counts, timings, and memory figures—never finding titles, scenarios, prompts, or model prose.

## Replaying private captures

Set `CHANGE_REVIEW_DEV_ROOT` and `CHANGE_REVIEW_CONTEXT_ROOT` to the
private input directories described in [the repair replay](../handoff-reproduction.md)
before running the unmerged pairing scripts. The corresponding command
flags are `--dev-root` and `--context-root`. Keep per-run exports outside
Git. The [anonymous measurements and offline check](../local-inference/report.md)
are available without those inputs.

## Privacy and Data-Handling Boundary

- All raw prompts, raw local model replies, `reasoning_content`, and per-request HTTP traces are written exclusively to `~/tempest/change-review-local-models-runs/` (created with `0o700` permissions, outside the git repository).
- Scripts process saved report files locally and print only aggregate statistics, IDs, counts, timings, and memory numbers.
- No finding text, code snippets, diffs, raw prompts, or raw model prose are transmitted to remote providers, printed into agent messages, or committed to git.
- Unit tests use synthetic fixtures only.
