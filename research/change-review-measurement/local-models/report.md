# Local Change Review Stage Pilot: NemoChonk-95B (oQ4e-mtp) vs Qwen4-35B (oQ6h-mtp & 8bit Splash)

*2026-12-19 to 2026-12-20 · [Design](design.md) · [Anonymous measurements](../local-inference/results.json) · [Harness](benchmark.py) · [Unit tests](test_benchmark.py) · [Comparison script](compare.py) · [Qwen4 oQ6h replay](run_qwen4.sh) · [Qwen4 8bit Splash replay](run_qwen4_8bit_splash.sh)*

**Neither local model is a drop-in replacement across every stage yet, and thinking mode (`off` vs `low`) creates a sharp stage-by-stage trade-off on `Jundot/Qwen4-35B-A3B-oQ6h-mtp`.**
- **Harm ranking (18 dev batches, 80 Ask first findings, local text-only vs cloud+tools):** `Qwen4 oQ6h-mtp` at `reasoning_effort="off"` completed 18/18 batches in **98.1 s** (median **5.5 s**, p95 **9.0 s**, verified 0 reasoning tokens), matching all **5/5** blind-agreed serious findings (5/5 Top-3) with **1/42** agreed-limited FPs (**1/35** on the subset `harm-low-1` answered) and **5/9** older serious defects. At `reasoning_effort="low"`, `Qwen4 oQ6h-mtp` hit **2/18 runaway 16,384-token thinking-cap truncations** (**11/80** findings unanswered: 7 agreed limited, 4 disputed; **3/35** FPs on answered agreed-limited; **6/9** older serious defects; median **17.4 s**, p95 **104.8 s**). `NemoChonk oQ4e-mtp` (`low`) completed 18/18 batches with **5/5** agreed serious, **4/42** agreed-limited FPs, and **5/9** older serious defects, but with heavy thinking tail latency (median **19.9 s**, p95 **113.0 s**, 88.7% reasoning tokens). Five agreed-serious examples cannot establish general superiority of any setting.
- **Real-input unmerged cross-reviewer pairing (7 dev captures, 0/30 identical wording, agreement vs recorded links only):** `Qwen4 oQ6h-mtp` at `low` achieved the highest order-permutation stability (**Jaccard 0.8788**, **5/7** exact cases vs Qwen4 `off` **0.7500** 4/7 and NemoChonk `low` **0.7027** 3/7) with **10× lower p95 latency** than NemoChonk (**17.1–17.8 s** vs **185.9–187.8 s**), though it diverged from recorded links on 3/30 pairs in both orders (largely same-line general→focused Codex swaps). At `off`, Qwen4 ran in **1.4–3.1 s** median (p95 **5.2–7.1 s**), reaching **29/30** in original order and **27/30** permuted.
- **Post-check duplicate detection (16 stratified dev reports, exact `SEPARATE` prompt):** The original prompt ends with the data block after saying `"Use an empty list"` in the header; on `Qwen4 oQ6h-mtp`, this caused bare-array schema failures on **15/16** calls at `off` and **3/16** calls at `low` (whereas `NemoChonk` had **0/16** unusable and matched **37/37** Opus links and **7/8** known conflicts at p95 **64.1–69.6 s**). A single bounded exploratory `off` pass appending an explicit post-data JSON-object reminder (leaving original runs and parser unchanged) eliminated all schema failures (**16/16 usable**, **19.9 s** total, median **1.25 s**, **32/37** Opus links, Jaccard **0.800**), but introduced **1 `partial`** link inside same-line Fix/Ask (6 `same`, 1 `partial`) and hit **6/8** known conflicts.
- **Mirrored archive pairing control (16 stratified dev reports, 87 identical-lead pairs):** Both `NemoChonk low` and `Qwen4 low` matched Opus `base` on **16/16** reports (**87/87**, 0 rejected; Qwen4 median **4.5 s** vs NemoChonk **11.6 s**), whereas `Qwen4 off` dropped to **15/16** usable, **6** rejected edges, and **80/87** recalled.

## Verified Local-Only Environment, Provenance, and Lifecycle

- **Endpoint & transport:** Local oMLX server (`/Applications/oMLX.app`, `omlx-server`, v0.8.7) at `http://127.0.0.1:8989`, invoked with `urllib.request.ProxyHandler({})` plus `_NoRedirectHandler` (loopback-only, no proxy, HTTP 3xx redirects refused, zero cloud fallback) and concurrency capped to `1`.
- **Single-resident enforcement:** Before and after every HTTP request, `benchmark.py` queried `GET /v1/models/status` and verified `loaded_count == 1`, exact allowlisted model ID loaded, and `is_loading == False`.
- **Models & provenance:**
  1. `NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp` (`~/.omlx/models/mlx-community/NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp`): `actual_size` **54.68 GiB** (`58,710,648,160` bytes), `current_model_memory` **57.14 GiB** (`61,358,031,171` bytes) flat across all 80 requests; peak `vm_stat` wired **63.52 GiB**, min free **0.65 GiB**. `reasoning_levels: ["low", "high", "max"]` (cannot disable thinking; `enable_thinking=False` still emitted 36 reasoning tokens).
  2. `Qwen4-35B-A3B-oQ6h-mtp` (`~/.omlx/models/Jundot/Qwen4-35B-A3B-oQ6h-mtp`): 11 safetensors shards, **45.22 GiB** on disk (`48,549,819,891` bytes), `qwen4_moe` (40 layers, 256 experts / 8 active, `mtp_num_hidden_layers=1`, `omlx_oqh` mixed 6/8-bit affine quantization, `oq_imatrix_report.json`). Loaded from idle unloaded server (`loaded_count=0`, `active_requests=0`) via `POST /v1/models/Qwen4-35B-A3B-oQ6h-mtp/load` in **7.21 s**; `actual_size` **45.64 GiB** (`49,008,016,632` bytes), `current_model_memory` **47.47 GiB** (`50,971,505,248` bytes) flat across all 176 requests; peak `vm_stat` wired **55.89 GiB**, min free **0.11 GiB** (during concurrent Rust build; 3.3–20.5 GiB otherwise). Unloaded after completion (`POST .../unload`, **1.04 s**) and verified back at initial unloaded state (`loaded_count=0`, `current_model_memory=0`, `active_requests=0`).
  3. `Qwen4-35B-A3B-8bit` via **oMLX Splash 1.8.0** (`~/.omlx/models/mlx-community/Qwen4-35B-A3B-8bit`): 12 safetensors shards, **58.56 GiB** full model, preconfigured `external_engine="splash"` in `~/.omlx/model_settings.json` with `~/.omlx/splash/hub/models--omlx--Qwen4-35B-A3B-8bit-db6d8a94`. Loaded from idle unloaded server (`loaded_count=0`, `active_requests=0`) in **18.48 s**; runtime evidence confirmed `external_engine="splash"` on `/v1/models/status` (enforced before/after every call via `--require-engine splash`) and `Splash 1.8.0` on `127.0.0.1:50246` in `server.log` (`--offline --draft-model RadixArk/Qwen4-35B-A3B-Dflash2 --kv-format int8 --activations bf16 --persistent-cache`, PIDs `92615`/`92773`). `current_model_memory` held at **49.73 GiB** (`53,399,219,077` bytes); Splash `actual_size` grew from **38.40 GiB** at load to **48.69 GiB** after 176 calls (**49.51 GiB** at idle handoff), peak `vm_stat` wired **55.72 GiB**, min free **5.20 GiB**. Left resident and idle (`loaded_count=1`, `active_requests=0`) per coordinator handoff for subsequent Codex harness comparison.
- **Thinking telemetry verification (`Qwen4-35B-A3B-oQ6h-mtp` & `Qwen4-35B-A3B-8bit` Splash):**
  - Synthetic pre-checks confirmed `reasoning_effort="off"` emits `0` reasoning tokens / `0` reasoning chars (`think_tag=False`; `oQ6h-mtp` up to 217 tok/s, `8bit Splash` 306.4 tok/s), while `"low"` emits thinking (`oQ6h-mtp` 145 tok / 107 tok/s; `8bit Splash` 287 tok / 170.7 tok/s).
  - Across all **96** live `off` benchmark calls on each Qwen4 model (`pairing-unmerged` 14, `harm` 18, `postcheck` 32, `pairing` 16, exploratory `postcheck` 16), `calls_with_reasoning_tokens == 0` and `calls_with_reasoning_chars == 0`. Across all **80** live `low` benchmark calls on each Qwen4 model, `calls_with_reasoning_tokens == 80` and `calls_with_reasoning_chars == 80` (`176` total calls per model). Private traces: `~/tempest/change-review-local-models-runs/{nemochonk-q4,qwen4-35b-oq6h-mtp,qwen4-35b-8bit-splash}/` (`0o700`).
- **Timing caveat:** A concurrent Rust build on the host overlapped part of Qwen4 `pairing-unmerged` (`low`) and early `harm-off-1`; wall times and tok/s in those windows are indicative rather than isolated single-workload baselines.

## Stage 1: Real-Input Unmerged Cross-Reviewer Pairing (7 Dev Reports, Distinct from Mirrored Controls)

Exact `BASE` pairing prompt (`temperature=0.0`, `max_tokens=16384`) on seven read-only pre-settlement dev captures (`review-045`, `052`, `053`, `069`, `093`, `106`, `119`; Claude Opus 5.5 high on side A vs Codex GPT-6.2 Astra medium general + focused on side B):
- **Coverage:** 45 A candidates (15 unpaired in recorded), 139 B candidates (43 focused, 109 unpaired in recorded), **954** candidate cross-pairs, **30** recorded links.
- **Identical wording frequency:** **0/30** recorded pairs share an identical title, scenario, or normalized text, and **0/954** cross-candidates share identical `(title, failureScenario)` (vs 87/87 = 100% in the mirrored archive control).
- **Scoring note:** Recorded links come from the original review's pairing pass and are scored strictly as **set agreement only**, not ground truth (no external judge or paid calls).

| Model & run | Order | Local links | Shared (/30) | Only recorded | Only local | Jaccard vs recorded | Exact cases (/7) | Safety-rel disag. (rec / loc) | Unusable | Rej edges | Median | p95 | Total | Gen tok/s | Reason tok |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| NemoChonk Q4 (`orig-low`) | original | 31 | 30/30 | 0 | 1 | 0.9677 | 6/7 | 0 / 1 | 0 | 0 | 29.6 s | 185.9 s | 331.1 s | 86.9 | 24,862 |
| NemoChonk Q4 (`perm-low`) | permuted | 32 | 25/30 | 5 | 7 | 0.6757 | 2/7 | 4 / 7 | 0 | 0 | 31.6 s | 187.8 s | 483.4 s | 73.5 | 34,469 |
| Qwen4 oQ6h (`orig-off`) | original | 32 | 29/30 | 1 | 3 | 0.8788 | 4/7 | 0 / 3 | 0 | 0 | 3.1 s | 7.1 s | 23.2 s | 143.1 | 0 |
| Qwen4 oQ6h (`perm-off`) | permuted | 31 | 27/30 | 3 | 4 | 0.7941 | 3/7 | 3 / 4 | 0 | 0 | 1.4 s | 5.2 s | 16.7 s | 125.8 | 0 |
| Qwen4 oQ6h (`orig-low`)* | original | 31 | 27/30 | 3 | 4 | 0.7941 | 4/7 | 2 / 4 | 0 | 0 | 10.3 s | 17.1 s | 72.6 s | 79.5 | 4,283 |
| Qwen4 oQ6h (`perm-low`)* | permuted | 31 | 27/30 | 3 | 4 | 0.7941 | 3/7 | 3 / 4 | 0 | 0 | 13.2 s | 17.8 s | 89.1 s | 72.4 | 5,237 |
| Qwen4 8bit Splash (`orig-off`) | original | 31 | 27/30 | 3 | 4 | 0.7941 | 3/7 | 2 / 4 | 0 | 2 | 1.3 s | 2.9 s | 10.7 s | 336.1 | 0 |
| Qwen4 8bit Splash (`perm-off`) | permuted | 31 | 25/30 | 5 | 6 | 0.6944 | 2/7 | 5 / 6 | 0 | 0 | 1.0 s | 1.5 s | 7.6 s | 332.0 | 0 |
| Qwen4 8bit Splash (`orig-low`) | original | 31 | 27/30 | 3 | 4 | 0.7941 | 3/7 | 3 / 4 | 0 | 0 | 6.0 s | 8.0 s | 40.7 s | 172.6 | 5,613 |
| Qwen4 8bit Splash (`perm-low`) | permuted | 31 | 28/30 | 2 | 3 | 0.8485 | 4/7 | 2 / 3 | 0 | 0 | 5.7 s | 15.7 s | 48.2 s | 175.8 | 6,707 |

*\*Overlapped partially with host Rust build; timings indicative.*

### Order-permutation stability (remapped to original 1-indexed reviewer slots)

| Model & effort | Shared | Only orig | Only perm | Orig-vs-Perm Jaccard | Exact cases (/7) |
|---|---:|---:|---:|---:|---:|
| NemoChonk Q4 (`low`) | 26 | 5 | 6 | 0.7027 | 3/7 (`045`, `052`, `119`) |
| Qwen4 oQ6h (`off`) | 27 | 5 | 4 | 0.7500 | 4/7 (`045`, `052`, `053`, `119`) |
| **Qwen4 oQ6h (`low`)** | **29** | **2** | **2** | **0.8788** | **5/7 (`045`, `052`, `053`, `093`, `119`)** |
| Qwen4 8bit Splash (`off`) | 25 | 6 | 6 | 0.6757 | 3/7 (`045`, `052`, `119`) |
| Qwen4 8bit Splash (`low`) | 28 | 3 | 3 | 0.8235 | 5/7 (`045`, `052`, `053`, `106`, `119`) |

Key observations:
- **Zero schema failures across all 42 calls (14 NemoChonk + 28 Qwen4):** All calls returned usable JSON (`direct` on NemoChonk, `fenced` on Qwen4 `off`, `direct`/`fenced` on Qwen4 `low`) with 0 rejected edges. Across all 6 runs, every one of the 30 recorded Claude (`A`) slots remained paired (zero recorded Claude findings lost corroboration outright).
- **Same-line general→focused Codex swaps explain nearly every `only_recorded` shift:**
  - On `NemoChonk low`, all 5 `only_recorded` shifts under permutation (`053` `A7: B10→B27`, `069` `A5: B8→B19` & `A6: B11→B20`, `106` `A1: B1→B10` & `A5: B2→B15`) were same-line (`line_delta=0`) general→focused swaps (4/5 moved earlier under permutation; `053` `B10`/`B27` is the known partial-overlap pair from `pairing-after-check.md`; `106` `A5→B15` crosses `withheld`/`minor` + `fix`/`major`).
  - On `Qwen4 low`, `orig` and `perm` disagreed on only **2** edges (`069` `A5: B8→B19` and `106` `A5: B15→B2`), while consistently choosing focused `B27` over `B10` on `053` and focused `B10` over `B1` on `106` in **both** orders (and cleanly avoiding the `093` `A5-B15` cross-tier merge that appeared in NemoChonk `perm-low` and Qwen4 `orig-off`).
  - On `Qwen4 off`, `perm-off` also swapped `093` `A1: B4→B13` (`fix`/`fix`, focused, `line_delta=35`), while `orig-off` added the cross-tier `093` `A5-B15` (`withheld`/`ask`, `line_delta=10`, near required defect).
- **Consistent cross-model disagreement on `review-052` `["A6", "B9"]`:** Every single local run (all 6 runs across both NemoChonk and Qwen4, both orders, both efforts) linked `review-052` `A6-B9` (`ask`/`major` + `ask`/`major`, same file, `line_delta=149`, general pass), which the original review kept separate. Because no external judge was run, this remains an open safety-relevant disagreement.

## Stage 2: Harm Ranking (`harm`, 17 Dev Reports / 18 Batches / 80 Ask First Findings)

Replayed against committed blind judgements (`corrected-ranking.json`) and older defect labels (`data/labels.json`). Cloud baselines (`Haiku`, `Sonnet`, `Opus`) ran with read-only repo tools; local models ran text-only on isolated saved stage inputs (`key`, `title`, `file`, `line`, `scenario`, `checked = check.why`).

*Early NemoChonk `high`-effort finding:* Aborted after 2 batches at `max_tokens=8192` after `review-044-b0` took 120.1 s (7,449 reasoning tokens) and `review-050-b0` took 135.0 s and truncated (`finish_reason="length"`, 7,868 reasoning tokens). Default `max_tokens` was raised to `16384` for all subsequent runs.

| Run | Mode | Marked serious | Of 5 agreed serious | Agreed limited FP / answered (unans) | Of 33 split serious / answered (unans) | Top-3 (/5) | Older serious defects (/9) | Unusable batches (findings) | Blank / ID ref | Median batch | p95 batch | Gen tok/s |
|---|---|---:|---:|---|---|---:|---:|---|---:|---:|---:|---:|
| Claude Haiku 5.5 high (1) | cloud+tools | 32 | 5/5 | 4/42 (0) | 23/33 (0) | 5/5 | 6/9 | 0/18 (0) | 0 | 27.5 s | — | — |
| Claude Haiku 5.5 high (2) | cloud+tools | 29 | 5/5 | 2/42 (0) | 22/33 (0) | 5/5 | 6/9 | 0/18 (0) | 0 | 27.8 s | — | — |
| Claude Sonnet 5.5 high | cloud+tools | 20 | 5/5 | 0/42 (0) | 15/33 (0) | 5/5 | 6/9 | 0/18 (0) | 0 | 14.8 s | — | — |
| Claude Opus 5.5 xhigh (1) | cloud+tools | 16 | 5/5 | 0/42 (0) | 11/33 (0) | 5/5 | 5/9 | 0/18 (0) | 0 | 53.4 s | — | — |
| Claude Opus 5.5 xhigh (2) | cloud+tools | 15 | 5/5 | 1/42 (0) | 9/33 (0) | 5/5 | 5/9 | 0/18 (0) | 0 | 55.1 s | — | — |
| NemoChonk Q4 (`harm-low-1`) | local text-only | 36 | 5/5 | 4/42 (0) | 27/33 (0) | 5/5 | 5/9 | 0/18 (0) | 0 | 19.9 s | 113.0 s | 69.3 |
| Qwen4 oQ6h (`harm-off-1`)* | local text-only | 26 | 5/5 | 1/42 (0) | 20/33 (0) | 5/5 | 5/9 | 0/18 (0) | 0 | 5.5 s | 9.0 s | 66.4 |
| Qwen4 oQ6h (`harm-low-1`) | local text-only | 33 | 5/5 | **3/35 (7)** | **25/29 (4)** | 5/5 | 6/9 | **2/18 (11)** | 0 | 17.4 s | 104.8 s | 94.3 |
| Qwen4 8bit Splash (`harm-off-1`) | local text-only | 28 | 5/5 | 1/42 (0) | 22/33 (0) | 5/5 | 5/9 | **1/18 (0)**† | 0 | 3.0 s | 5.0 s | 136.2 |
| Qwen4 8bit Splash (`harm-low-1`) | local text-only | 33 | 5/5 | **4/24 (18)** | **24/26 (7)** | 5/5 | 6/9 | **4/18 (25)** | 0 | 14.3 s | 66.9 s | 128.0 |

*\*Early batches of `oQ6h harm-off-1` overlapped with host Rust build; timings indicative. †`8bit Splash harm-off-1` emitted one duplicate key (`review-099/F8`) marking `review-099-b0` unusable at batch level while returning first-seen valid ratings for all 80 findings.*

Key observations (distinguishing unanswered/unknown from correct `limited` calls):
- **Coverage failure on `Qwen4 harm-low-1`:** Two of 18 batches (`review-073-b0`: 133.1 s, 8 findings; `review-078-b0`: 104.8 s, 3 findings) hit the `16,384`-token completion cap inside `reasoning_content` (`finish_reason="length"`, empty `content`), leaving **11/80** findings unanswered (**0** agreed serious, **7** agreed limited, **4** disputed). Overall batch coverage was **16/18** (**69/80** findings answered).
- **Matched-subset FP comparison (`Qwen4 off` vs `low`):** On the 35 agreed-limited findings that `harm-low-1` actually answered, `harm-low-1` had **3/35** false serious calls (`review-053/F36`, `review-057/F10`, `review-070/F20`) vs **1/35** on `harm-off-1` (**1/42** overall: `review-057/F10`, the same single FP as Opus repeat). On the 69 jointly answered findings, `harm-off-1` and `harm-low-1` differed on 10 findings.
- **Mixed secondary signal:** `harm-low-1` marked **6/9** older labelled serious defects as serious (matching Haiku/Sonnet), compared with **5/9** for `harm-off-1`, `NemoChonk low`, and `Opus xhigh`. Because only 5 findings are blind-agreed serious (across 3 PRs), these counts show the coverage and FP trade-offs rather than establishing general superiority.
- **Latency & token profile:** `harm-off-1` finished all 18 batches in **98.1 s** (`5,538` visible tokens, `0` reasoning tokens, median **5.5 s**, p95 **9.0 s**), vs **620.0 s** on `Qwen4 harm-low-1` (`62,329` reasoning tokens = 92.7%) and **737.3 s** on `NemoChonk harm-low-1` (`43,967` reasoning tokens = 88.7%).

## Stage 3: Post-Check Duplicate Detection and Mirrored Archive Control (16 Stratified Dev Reports)

Deterministic 16-report stratified cohort (`STRATIFIED_REPORT_INDICES`: all 12 reports covering 8/8 known Fix/Ask conflicts and 5/5 partial-match reports, plus 4 controls `post-00..03`). Matched Opus baselines are computed on the exact same 16 reports (`*` = 50-report archive median).

### Post-check duplicate detection (`SEPARATE` prompt, 2 passes + 1 bounded exploratory `off` pass)

| Run | Prompt | Usable (/16) | Links | Agreed same | Partial (FP) | Disputed | Unjudged | Known Fix/Ask (/8) | Same-line Fix/Ask | Rej edges | Median | p95 | Total | Cached tok |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| Claude Opus 5.5 high (matched 16) | original | 16/16 | 37 | 32 | 4 | 1 | 0 | 7/8 | 7 same | 0 | 3.1 s* | — | — | — |
| NemoChonk Q4 (`postcheck-low-1`) | original | 16/16 | 42 | 32 | 5 | 1 | 4 | 7/8 | 7 same | 0 | 7.8 s | 69.6 s | 352.4 s | 0 |
| NemoChonk Q4 (`postcheck-low-2`) | original | 16/16 | 41 | 32 | 5 | 1 | 3 | 7/8 | 7 same | 0 | 7.2 s | 64.1 s | 355.8 s | 46,388 (88.8%) |
| Qwen4 oQ6h (`postcheck-off-1`) | original | **1/16** | 4 | 4 | 0 | 0 | 0 | 1/8 | 1 same | 0 | 1.7 s | 2.3 s | 28.7 s | 0 |
| Qwen4 oQ6h (`postcheck-off-2`) | original | **1/16** | 4 | 4 | 0 | 0 | 0 | 1/8 | 1 same | 0 | 0.2 s | 0.8 s | 8.9 s | 56,417 (99.9%) |
| Qwen4 oQ6h (`postcheck-low-1`) | original | **13/16** | 30 | 26 | 3 | 1 | 0 | 6/8 | 6 same | 0 | 8.5 s | 28.9 s | 207.3 s | 0 |
| Qwen4 oQ6h (`postcheck-low-2`) | original | **13/16** | 30 | 26 | 3 | 1 | 0 | 6/8 | 6 same | 0 | 8.9 s | 31.5 s | 217.7 s | 53,613 (94.9%) |
| *Exploratory:* Qwen4 oQ6h (`postcheck-off-exploratory-schema-reminder`) | +post-data reminder | **16/16** | 35 | 28 | 4 | 1 | 2 | 6/8 | **6 same, 1 partial** | 0 | **1.2 s** | **1.8 s** | **19.9 s** | 0 |
| Qwen4 8bit Splash (`postcheck-off-1`) | original | **3/16** | 2 | 2 | 0 | 0 | 0 | 2/8 | 2 same | 0 | 1.4 s | 2.2 s | 22.5 s | 0 |
| Qwen4 8bit Splash (`postcheck-off-2`) | original | **1/16** | 1 | 1 | 0 | 0 | 0 | 1/8 | 1 same | 0 | 0.1 s | 0.3 s | 2.6 s | 56,192 (99.5%) |
| Qwen4 8bit Splash (`postcheck-low-1`) | original | **12/16** | 32 | 25 | 5 | 1 | 1 | 6/8 | 6 same | 0 | 9.5 s | 44.6 s | 363.1 s | 0 |
| Qwen4 8bit Splash (`postcheck-low-2`) | original | **12/16** | 31 | 25 | 5 | 1 | 0 | 5/8 | 5 same | 0 | 7.6 s | 84.5 s | 338.9 s | 56,192 (99.5%) |
| *Exploratory:* Qwen4 8bit Splash (`postcheck-off-exploratory-schema-reminder`) | +post-data reminder | **16/16** | 35 | 28 | 4 | 1 | 2 | 6/8 | **6 same, 1 partial** | 0 | **0.3 s** | **1.3 s** | **7.0 s** | 48,064 (83.7%) |

Key observations:
- **Bare-array schema fragility on `Qwen4` under the original `SEPARATE` prompt:** Because the original prompt says `"Use an empty list when there is no match"` at the top and ends with the finding lists, Qwen4 `off` emitted bare JSON arrays (`[]` → 8 `no_json`; `[{...}]` → 7 `invalid_json`) on **15/16** calls, leaving only `post-16` usable. Even at `low`, **3/16** calls failed (`post-03`: missing `'overlaps'`, `post-42`: bare array, `post-49`: bare empty list — causing `post-49`'s known Fix/Ask conflict to be missed). On the 13 usable `low` calls, Qwen4 was conservative and clean (29/30 links matched Opus, 0 unjudged, 3 partial, 6/6 same-line Fix/Ask agreed same, bit-for-bit deterministic across passes 1 and 2).
- **Single bounded exploratory pass (`postcheck-off-exploratory-schema-reminder`):** Keeping the decision criteria, parser, and original results completely unchanged and appending a plain post-data reminder requiring one JSON object with an `"overlaps"` array (showing populated and empty examples, forbidding bare lists and commentary) dropped schema failures from **15/16 → 0/16** (`11 direct`, `5 fenced`, `0 rejected`), lifted Opus Jaccard from **0.108 → 0.800** (**32/37** shared), and ran all 16 reports in **19.9 s** (median **1.25 s**, p95 **1.77 s**, 0 reasoning tokens). Trade-off: it still missed 1 known conflict (`post-23`, 0 links → 6/8 total) and produced **1 `partial`** link inside same-line Fix/Ask (6 `same`, 1 `partial` vs 0 `partial` in Opus, NemoChonk `low`, and Qwen4 `low`).
- **Determinism & KV cache:** At `temperature=0.0`, `Qwen4 oQ6h-mtp` was **100% bit-for-bit identical** across `postcheck-low-1` and `postcheck-low-2` (identical `22,354` completion tokens, `94,387` reasoning chars, and link sets), whereas `NemoChonk oQ4e-mtp` showed slight repeat drift (pass-to-pass Jaccard 0.886 on 5 unjudged links across 2 control reports). On both models at `low`, 89%–95% KV-cache hits collapsed TTFT to 0.03–0.09 s without reducing total wall time because reasoning decode dominates (97.7%–98.0% of tokens); only at `off` did KV caching cut total wall time sharply (28.7 s → 8.9 s).

### Base cross-reviewer pairing — mirrored archive control (`BASE` prompt, 1 pass, 87 identical-lead pairs)

| Run | Usable (/16) | Pairs | Mirrored | Non-mirrored | Recall (/87) | Precision | Exact reports (/16) | Rej edges | Median | p95 | Total | Gen tok/s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Claude Opus 5.5 high (matched 16) | 16/16 | 87 | 87 | 0 | 1.000 | 1.000 | 16/16 | 0 | 2.6 s* | — | — | — |
| NemoChonk Q4 (`pairing-low-1`) | 16/16 | 87 | 87 | 0 | 1.000 | 1.000 | 16/16 | 0 | 11.6 s | 28.6 s | 220.0 s | 79.2 |
| Qwen4 oQ6h (`pairing-off-1`) | **15/16** | 82 | 80 | 2 | 0.9195 | 0.9756 | 10/16 | **6** | 3.0 s | 5.4 s | 57.0 s | 148.4 |
| **Qwen4 oQ6h (`pairing-low-1`)** | **16/16** | **87** | **87** | **0** | **1.000** | **1.000** | **16/16** | **0** | **4.5 s** | **8.8 s** | **81.5 s** | **136.2** |
| Qwen4 8bit Splash (`pairing-off-1`) | 16/16 | 87 | 86 | 1 | 0.989 | 0.989 | 14/16 | 4 | 2.2 s | 3.8 s | 38.4 s | 302.0 |
| Qwen4 8bit Splash (`pairing-low-1`) | 16/16 | 85 | 85 | 0 | 0.977 | 1.000 | 14/16 | 1 | 3.5 s | 7.3 s | 69.4 s | 187.4 |

Even on identical-lead archived lists, `Qwen4 off` suffered 1 unusable call (`pair-27`: `no_json`), 6 rejected edges (`pair-00`: 4, `pair-42`: 2), and 2 non-mirrored merges, whereas `Qwen4 low` achieved a clean 16/16 (87/87) match in 81.5 s (2.7× faster than NemoChonk `low`).

## Automated Check Calibration

`test_benchmark.py` (**13 synthetic-fixture unit tests, all passing**) verified:
- Loopback-only endpoint guard, empty proxy configuration, and HTTP 3xx redirect refusal (`_NoRedirectHandler`), tested offline both without sockets (301/302/303/307/308) and against a live loopback HTTP 302 server confirming zero hits to the redirect target.
- Model allowlist (`NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp`, `Qwen4-35B-A3B-oQ6h-mtp`, and `Qwen4-35B-A3B-8bit`; rejects `Qwen4-35B-A3B-4bit`, `Qwen3.8-27B-8bit`, and cloud models), pre-flight `loaded_count == 1` guard, and `--require-engine` runtime engine guard (`external_engine == "splash"`).
- Harm JSON parsing, automated checks (missing/duplicate/extra keys, invalid enums, blank `because`, finding-ID reference regex `\bF[0-9]+\b`, Top-3 stable partition keeping unusable items unpromoted).
- Pairing edge validation, deterministic permutation + canonical slot remapping + safety-relevant disagreement scoring, and exploratory post-data schema reminder preservation.
- Privacy leak verifier across both committed dev reports and the seven private `/private/tmp` captures.

## Limitations

1. **Text-only harm vs code-reading baseline:** Neither local model had tool/repository access during harm ranking. Follow-up code-reading evaluation (recommended via `pi --offline --provider omlx --model <exact-id> --no-session --no-mcp --no-extensions --tools read,grep,find,ls`) is needed before comparing against code-reading cloud stages.
2. **Small serious-finding denominator:** Only 5 of 80 Ask first findings are blind-agreed serious (on 3 PRs), with 33 reader splits; results cannot prove general equivalence or superiority.
3. **Agreement-only scoring on unmerged pairing (no external judge):** The seven unmerged dev captures measure set agreement against recorded links rather than blind code-reading ground truth (e.g., `review-052` `A6-B9` and general-vs-focused partner swaps remain unjudged).
4. **Stratified 16-report cohort and unjudged novel links:** Post-check and mirrored pairing covered the 16-report conflict/partial stratified subset; 2–4 novel post-check links outside the committed archive remain `unjudged`.
5. **Concurrent host workload during part of Qwen4 runs:** A host Rust build overlapped part of Qwen4 `pairing-unmerged` (`low`) and early `harm-off-1`, making latencies in those runs indicative.
6. **Single exploratory prompt test:** The post-data schema reminder on `postcheck` was tested once at `off` on Qwen4 only (no retries, no sweep, and not yet tested on `low` or NemoChonk).
