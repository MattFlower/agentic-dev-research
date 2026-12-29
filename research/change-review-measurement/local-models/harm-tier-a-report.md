# Expanding Local Harm Ranking Evaluation: Offline Cohort Audit, Tier A Paired Benchmarks, Code-Reading Ablation, and Standalone Stress Test

*2026-12-20 to 2026-12-21 · [Prior local stage pilot](report.md) · [Benchmark design](design.md) · [Cohort audit JSON](harm-cohort-audit.json) · [Tier A runner](tier_a_harm_eval.py) · [Eval 3 code ablation](eval3_code_ablation.py) · [P4 standalone stress](p4_standalone_stress.py) · [Direct-Splash runner](direct_splash_harm_eval.py)*

**Keep `Qwen4-35B-A3B-8bit` via oMLX Splash (`reasoning_effort="off"`, direct loopback HTTP) as the sole local harm-ranking candidate; reject `NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp` (`low` & `high`) and `Muse-Glimmer-1.5-30B` (`INT4-Q4_K` & `Duckets` Splash across `off/low/high/xhigh`) for harm ranking; keep direct text-only prompts over `pi` tool-wrapping; and keep production Haiku 5.5 high unchanged until Tier B fresh-PR ground truth exists.**

- **Cohort audit finding (`harm-cohort-audit.json`):** Across all 49 dev cases (31 distinct PRs, exact 1:1 with unique request prompts), the previous `corrected-ranking.json` cohort (`P1`) has only **5 blind-agreed serious positives**, which collapse under PR and location deduplication to **2 distinct PRs** (`PR #384` `review-050`, `PR #421` `review-103` + `review-106`) and **2 file-line clusters** (`src/pipeline/engine.ts:184`, `src/cli/service.ts:448–450`). Outside `P1`, offline local files contain **101 previously unbenchmarked saved-Haiku harm findings** (**56 deduplicated clusters across 9 PRs**, including **2 truly fresh PRs**), plus `17` findings in the previous exact pilot (`P3`), **0 independent blind harm judgements**, and **0 fresh-PR executable harm-severity oracles**. All 10 historical arms under `data/models/*` overrode `Stage::Harm` to **Opus 5.5** via `TEMPEST_REVIEW_CLAUDE_MODEL=claude-opus-5-5` (`settings.rs:91–93`) and are excluded from Haiku baselines.
- **Tier A paired benchmark (`118` findings across 6 separated cohorts × 2 passes = 40 calls per model):** Both models passed **8/8 hard contract gates** (`40/40` usable batches, `236/236` answers, `0` duplicate keys, `0` ID leaks, `0` Tempest `parse_harms` mismatches, `0` truncations). **`Qwen4-35B-A3B-8bit` Splash (`off`)** finished in **`130.0 s`** (**`3.25 s`** median, **`4.61 s`** p95, `0` reasoning tokens, `97.5%` repeat self-agreement), reaching **`95.5%`** agreement and **`100%` (13/13)** Haiku-serious retention on fresh PRs (`F1 + F1b`), **`90.7% / 88.4%`** on exact non-`P3` cohorts, **`85.2% / 86.1%`** on `all_non_p3` (no directional bias, McNemar `p = 0.61 / 0.42`; Follow-ups `25/27 = 92.6%`), and missing the predeclared `all_tier_a_6_cohorts` Top-3 Ask overlap gate by **1 slot** (`32/38 = 84.21%` vs `>= 85.0%`; passes on `all_non_p3` at `85.7%`). **`NemoChonk-Q4` (`low`)** failed operational latency gates catastrophically (**`3,081.6 s`** total = `51.4 min`, **`63.34 s`** median / **`174.43 s`** p95 = **19.5×–37.8× slower** than Qwen4, `193,101` reasoning tokens = `92.3%` of output), showed statistically significant directional `serious` over-calling vs Haiku (McNemar `p = 0.0042` Pass 1, `p = 0.00015` Pass 2; `58–62` vs `46`), and degraded on Pass 2 (`Top-3 Ask` dropped `86.8% → 79.0%`).
- **Targeted code-reading ablation (Eval 3, 3 disagreement batches / 24 findings):** Adding reviewed `head/` code excerpts + `base..head` diffs or interactive `pi --offline` read-only tools (`read,grep,find,ls`) recovered **0 of 3** PR `#385` (`review-052/F13, F14, F15`) Haiku-serious misses (proving they are model/rubric divergence, not missing code context), reduced PR `#387` (`review-056`) false-alarm promotions (`3/8 → 2/8` with excerpts, `1/8` with `pi`), and caused severe reliability regressions (`code_excerpts_direct`: `2/3` usable due to `Extra data` JSON failure on `F2a__review-052-b0`; `pi_readonly_tools`: `2/6` usable, `2` 300 s timeouts, `2` empty-content failures after `16–19` turns and `77k–90k` reasoning chars because `pi` omits `reasoning_effort="off"`).
- **Standalone-explanation stress test (`P4`, `ranking-replay.json`, 64 findings / 10 batches × 2 prompts × 2 passes = 40 calls):** Replicated Haiku's [ranking-replay](../ranking-replay.md) behavior cleanly on `Qwen4-35B-A3B-8bit` Splash (`off`): **`6 / 6`** finding-ID leaks (`\bF[0-9]+\b`) without the standalone rule dropped to **`0 / 0`** across all `128` standalone answers (matching Haiku's `5 / 3 → 0 / 0`), with `40/40` usable batches, `0` reasoning tokens, `96.9–98.4%` repeat stability, and **`90.6–93.8%`** agreement with Haiku (`3.36 s` median).

---

## 1. Offline Dev-Only Cohort Audit & Deduplication

Built and unit-tested in [harm_cohort_audit.py](harm_cohort_audit.py) and [test_harm_cohort_audit.py](test_harm_cohort_audit.py), enforcing `split == "dev"` across all 49 dev cases (100% ID parity with `data/eval-dev/reports`, zero held-out access, zero live calls, privacy-verified export in [harm-cohort-audit.json](harm-cohort-audit.json)).

### PR-Level and Defect-Level Deduplication
- **49 dev cases → 31 distinct PRs** (exact 1:1 bijection with unique request prompt hashes; `51` raw required defects → **`42` PR-deduplicated required defect clusters**):
  - **17 `subset.txt` cases → 15 distinct PRs** (`13` required clusters).
  - **15 related-revision cases** outside `subset.txt` share a PR and request prompt with `subset.txt` (`18` new required clusters).
  - **17 truly fresh cases → 16 completely fresh PRs** with zero overlap with `subset.txt` (`11` required clusters across `7` defect-bearing PRs + `9` clean PRs).
- **`P1` (`corrected-ranking.json`) positive concentration:** The 5 blind-agreed serious positives (`review-050/F8`, `review-103/F7, F9`, `review-106/F12, F14`) span only **2 distinct PRs** (`PR #384` and `PR #421`) and **2 file-line clusters** (`src/pipeline/engine.ts:184`, `src/cli/service.ts:448–450`). On `P1`, Haiku 5.5 high self-agreed on **`71/80` (`88.8%`, 9 flips)**; `Qwen4-35B-A3B-8bit` Splash (`off`) agreed with `haiku1`/`haiku2` on **`70/80` (`87.5%`) / `71/80` (`88.8%`)** and **`66/71` (`93.0%`)** on stable Haiku ratings (`1/42` agreed-limited FP vs Haiku's `4/42` & `2/42`), whereas `NemoChonk-Q4` (`low`) agreed on **`66/80` (`82.5%`) / `67/80` (`83.8%`)** (`4/42` agreed-limited FP).

### Complete Stratified Inventory (Previous vs Fresh vs Excluded)

| Cohort / Stratum | Group | Cases (Non-empty) | Distinct PRs | Findings (Ask / FU) | Batches (Exact `harmStage` / Recon.) | Saved Harm Baseline Provenance | Independent Harm Truth |
|---|---|---:|---:|---:|---:|---|---|
| **`P1_corrected_ranking`** (`focused-built`) | Previous (frozen) | 17 (16) | 14 | 80 (80 / 0) | 0 / 18 | Saved Haiku 5.5 high (×2) + Sonnet + Opus | **Yes:** 5 serious (2 PRs), 42 limited, 33 split |
| **`P2_legacy_stage_harm`** (`stages/harm-haiku-high`) | Previous (superseded) | 17 | — | 70 (35 P1 + 35 withheld) | legacy | Saved Haiku 5.5 high (stock) | Partial overlap with `P1` |
| **`P3_exact_pilot`** (`DEV_ROOT/fresh`: `053, 106`) | Previous (subset PRs) | 2 (2) | 2 (`#385, #421`) | 17 (11 / 6) | **3 exact** / 0 | Saved Haiku prod + exact replay | **Missing** (1 Ask defect test `repair_ci.ts`) |
| **`P4_ranking_replay`** (`ranking-replay.json`) | Previous (ID-ref biased) | 6 (6) | 5 (subset) | 64 (51 / 13) | 0 / 10 | Saved Haiku 5.5 high (×4) | **Missing** (ID-leak stress cohort only) |
| **`F1_fresh_prs_exact`** (`CTX_ROOT/fresh`: `045, 119`) | **Fresh PRs (Haiku-ready)** | **2 (2)** | **2 (`#379, #446`)** | **11 (9 / 2)** | **2 exact** / 0 | **Saved Haiku 5.5 high prod (`5 ser / 6 lim`)** | **Missing** |
| **`F1b_fresh_prs_transfer_repeat`** (`tier-transfer`: `119`) | **Fresh PRs (Haiku-ready)** | **1 (1)** | **1 (`#446` repeat)** | **11 (8 / 3)** | 0 / 2 | **Saved Haiku 5.5 high prod (`8 ser / 3 lim`)** | **Missing** (4 findings overlap `F1` within 15L) |
| **`F2a_related_prs_exact`** (`scenarios/new/fresh`: `052, 069`) | **Related PRs (Haiku-ready)** | **2 (2)** | **2 (`#385, #394`)** | **17 (15 / 2)** | **3 exact** / 0 | **Saved Haiku 5.5 high prod (`4 ser / 13 lim`)** | **Missing** |
| **`F2b_related_prs_transfer`** (`tier-transfer`: 6 cases) | **Related PRs (Haiku-ready)** | **6 (6)** | **6 (subset PRs)** | **47 (34 / 13)** | 0 / 8 | **Saved Haiku 5.5 high prod (`19 ser / 28 lim`)** | **Missing** (overlaps `F2a` on `052, 069`) |
| **`S1_subset_pr_fresh_review`** (`CTX_ROOT/fresh`: `093`) | Subset-PR fresh review | 1 (1) | 1 (`#408`) | 15 (14 / 1) | **2 exact** / 0 | **Saved Haiku 5.5 high prod (`4 ser / 11 lim`)** | **Missing** |
| **`M_*` (10 arms in `data/models/*`)** | **Excluded from Haiku pairing** | 17 | 15 (subset) | 971 (149 clusters) | 0 / recon. | **Opus 5.5** (`TEMPEST_REVIEW_CLAUDE_MODEL=claude-opus-5-5` overrode `Stage::Harm`) | **Missing** (`labels.json` defect existence only) |
| **`U1_untouched_fresh_prs`** (`eval-dev` only) | Untouched fresh PRs | 15 | **14** (5 defect, 9 clean) | No checked/harm report | — | None | **Missing** (9 required defects in `dev.json`) |
| **`U2_untouched_related_revisions`** (`eval-dev` only) | Untouched related revisions | 9 | 6 (subset PRs) | No checked/harm report | — | None | **Missing** (14 required defects in `dev.json`) |

- **Deduplicated offline Haiku-ready non-`P1`/non-`P3` pool (`F1 + F1b + F2a + F2b + S1`):** `101` raw findings → **`56` defect clusters across `9` distinct PRs** (`26` clusters with saved Haiku `serious`; fresh PRs alone: `22` raw → `15` clusters across `2` PRs).
- **Executable label & ground-truth gaps:** Of `10` committed `tools/*.ts` harnesses, only `1` (`tools/repair_ci.ts` on `review-053/F16`, subset PR `#385`, `P3`, Haiku=`limited`) targets a harm-stage-eligible `ask` finding, and it verifies repair behavior rather than harm-rubric severity. Calibration on `P1` confirms `labels.json` (`real`/`debatable`/`not_real`, `severity`, `recorded`) is **not** a substitute for harm ground truth (`3/7` `real+required+major` findings were blind-agreed `limited`, while `2/5` blind-agreed `serious` findings were older `introduced=False` defects).
- **Predefined two-tier gate structure (frozen prior to Eval 1):**
  - **Tier A (Offline Haiku-Parity & Reliability Gate):** 8 hard contract gates (`100%` usable, `100%` coverage, `0` dup/missing/extra keys, `0` `parse_harms` mismatches, `0` blank `because`, `0` `\bF[0-9]+\b` leaks, `0` reasoning tokens when `off`, `0` single-resident violations), 6 paired agreement gates (`>= 80%` exact agreement, `>= 85%` exact & all Haiku-serious retention, `<= ±15 pp` serious-rate delta, `>= 85%` Top-3 Ask overlap, `>= 90%` repeat self-agreement; McNemar `p < 0.05` asymmetry flag), and 3 operational gates (`<= 10 s` median, `<= 25 s` p95, `0%` truncations). Passing Tier A qualifies a candidate for an expanded ground-truth study; it **cannot** justify production promotion alone.
  - **Tier B (Production Promotion Gate — `BLOCKED_MISSING_GROUND_TRUTH_AND_FRESH_PR_COVERAGE`):** Requires `>= 10` distinct fresh PRs outside `P1`, `>= 8` fresh PRs with agreed serious positives, `>= 15` deduplicated agreed serious positives and `>= 60` agreed limited negatives outside `P1` (`<= 25%` from any single PR), backed by independent two-reader blind harm judging or automated executable harm-rubric oracles, with non-inferiority vs Haiku (`0` net missed agreed serious, `0` Top-3 regressions, `<= +2 pp` FP increase, leave-one-PR-out stability, `<= 1.0×` Haiku p95 latency).

---

## 2. Eval 1 vs Eval 2: Paired Tier A Harm Benchmark (118 Findings, 6 Cohorts × 2 Passes)

Executed sequentially in [tier_a_harm_eval.py](tier_a_harm_eval.py) (`temperature=0.0`, `max_tokens=16384`, exact `benchmark.py` text-only harm prompt, strictly one resident model verified before/after every request, unloaded to `loaded_count == 0` between and after runs).

### Operational, Contract, and Stability Summary (40 Calls Each)

| Metric | `Qwen4-35B-A3B-8bit` Splash (`off`) | `NemoChonk-Q4` (`low`) | Tier A Gate |
|---|---:|---:|---|
| **Usable batches / answered findings** | **40/40 (100%) / 236/236** | **40/40 (100%) / 236/236** | `100%` (Both **PASS**) |
| **Hard contract errors** *(dup/miss/extra/blank/ID-leak/`parse_harms`/trunc)* | **0** | **0** | `0` (Both **PASS**) |
| **Total wall time (40 calls)** | **130.0 s (2.2 min)** | 3,081.6 s (51.4 min) | — |
| **Median batch latency** | **3.254 s** | 63.340 s (**19.5× slower**) | `<= 10.0 s` (Qwen4 **PASS**, Nemo **FAIL**) |
| **p95 batch latency** | **4.609 s** | 174.427 s (**37.8× slower**) | `<= 25.0 s` (Qwen4 **PASS**, Nemo **FAIL**) |
| **Median TTFT / gen throughput** | **0.235 s / 152.5 tok/s** | 0.905 s / 71.0 tok/s | — |
| **Total completion / reasoning tokens** | **16,504 / 0 (0.0%)** | 209,254 / 193,101 (**92.3%**) | `0` when `off` |
| **oMLX server memory / peak wired (`vm_stat`)** | **49.73 GiB / 47.18 GiB** | 57.14 GiB / 64.80 GiB | — |
| **Repeat self-agreement (Pass 1 vs Pass 2, 118 items)** | **115/118 (97.5%, 3 flips)** | 112/118 (94.9%, 6 flips) | `>= 90%` (Both **PASS**) |

### Per-Cohort & Slice-Aggregate Results vs Saved Haiku 5.5 High (Pass 1 | Pass 2)

| Cohort / Slice (Items, PRs) | Model | Agree vs Haiku | Haiku Serious Retained | Local vs Haiku Serious | McNemar `p` *(flag `< 0.05`)* | Top-3 Ask Overlap | Repeat Stability |
|---|---|---:|---:|---:|---:|---:|---:|
| **`F1_fresh_prs_exact`** (11, `#379, #446`) | **Qwen4 `off`** | **90.9% \| 90.9%** | **5/5 \| 5/5 (100%)** | 6 \| 6 (H=5) | 1.0 \| 1.0 | **6/6 \| 6/6 (100%)** | **100%** |
| | Nemo `low` | 90.9% \| 81.8% | 5/5 \| 5/5 (100%) | 6 \| 7 (H=5) | 1.0 \| 0.50 | 6/6 \| 5/6 (83.3%) | 90.9% |
| **`F2a_related_prs_exact`** (17, `#385, #394`) | **Qwen4 `off`** | **82.4% \| 76.5%** | 3/4 \| 3/4 (75%) | 5 \| 6 (H=4) | 1.0 \| 0.63 | 4/5 \| 4/5 (80.0%) | 94.1% |
| | Nemo `low` | 58.8% \| 64.7% | 3/4 \| 4/4 (75–100%) | 9 \| 10 (H=4) | — | 4/5 \| 4/5 (80.0%) | 94.1% |
| **`S1_subset_pr_fresh_review`** (15, `#408`) | **Qwen4 `off`** | **100% \| 100%** | **4/4 \| 4/4 (100%)** | 4 \| 4 (H=4) | 1.0 \| 1.0 | **3/3 \| 3/3 (100%)** | **100%** |
| | Nemo `low` | **100% \| 100%** | **4/4 \| 4/4 (100%)** | 4 \| 4 (H=4) | 1.0 \| 1.0 | **3/3 \| 3/3 (100%)** | **100%** |
| **`P3_exact_pilot`** *(prev)* (17, `#385, #421`) | Qwen4 `off` | 76.5% \| 76.5% | **6/6 \| 6/6 (100%)** | 10 \| 10 (H=6) | 0.125 \| 0.125 | 2/3 \| 2/3 (66.7%) | **100%** |
| | Nemo `low` | 94.1% \| 82.4% | 6/6 \| 6/6 (100%) | 7 \| 9 (H=6) | — | 3/3 \| 1/3 (33.3%) | 88.2% |
| **`F1b_fresh_prs_transfer_repeat`** (11, `#446`) | **Qwen4 `off`** | **100% \| 100%** | **8/8 \| 8/8 (100%)** | 8 \| 8 (H=8) | 1.0 \| 1.0 | **3/3 \| 3/3 (100%)** | **100%** |
| | Nemo `low` | 90.9% \| 90.9% | 8/8 \| 8/8 (100%) | 9 \| 9 (H=8) | 1.0 \| 1.0 | 2/3 \| 2/3 (66.7%) | **100%** |
| **`F2b_related_prs_transfer`** (47, 6 PRs) | Qwen4 `off` | 76.6% \| 80.8% | 14/19 \| 15/19 (74–79%) | 20 \| 20 (H=19) | 1.0 \| 1.0 | 14/18 \| 14/18 (77.8%) | 95.7% |
| | Nemo `low` | **87.2% \| 87.2%** | **18/19 \| 18/19 (94.7%)** | 23 \| 23 (H=19) | — | 15/18 \| 15/18 (83.3%) | 95.7% |
| **`F1 + F1b` all fresh PRs** (22, 2 PRs) | **Qwen4 `off`** | **95.5% \| 95.5%** | **13/13 \| 13/13 (100%)** | 14 \| 14 (H=13) | 1.0 \| 1.0 | **100% \| 100%** | **100%** |
| | Nemo `low` | 90.9% \| 86.4% | 13/13 \| 13/13 (100%) | 15 \| 16 (H=13) | 0.50 \| 0.25 | 88.9% \| 77.8% | 95.5% |
| **`exact_non_p3`** (`F1+F2a+S1`, 43, 5 PRs) | **Qwen4 `off`** | **90.7% \| 88.4%** | 12/13 \| 12/13 (92.3%) | 15 \| 16 (H=13) | 0.63 \| 0.38 | **92.9% \| 92.9%** | **97.7%** |
| | Nemo `low` | 81.4% \| 81.4% | 12/13 \| 13/13 (92–100%) | 19 \| 21 (H=13) | 0.070 \| **0.0078** | 92.9% \| 85.7% | 95.3% |
| **`all_non_p3`** (101, 9 PRs) | **Qwen4 `off`** | 85.2% \| **86.1%** | 85.0% \| 87.5% | 43 \| 44 (H=40) | **0.61 \| 0.42** | **85.7% \| 85.7%** | **97.0%** |
| | Nemo `low` | 85.2% \| 85.2% | 95.0% \| 97.5% | 51 \| 53 (H=40) | **0.0074 \| 0.00098** | 85.7% \| 82.9% | 96.0% |
| **`all_tier_a_6_cohorts`** (118, 9 PRs) | **Qwen4 `off`** | 83.9% \| 84.8% | 87.0% \| 89.1% | 53 \| 54 (H=46) | **0.17 \| 0.096** | **84.2% \| 84.2%** *(miss)* | **97.5%** |
| | Nemo `low` | 86.4% \| 84.8% | 95.7% \| 97.8% | 58 \| 62 (H=46) | **0.0042 \| 0.00015** | 86.8% \| **79.0%** | 94.9% |

- **Tier A gate verdicts (predefined, no moved goalposts):**
  - `Qwen4-35B-A3B-8bit` Splash (`off`): **8/8 contract PASS**, **3/3 operational PASS**, **5/6 paired agreement PASS**; missed `top3_ask_overlap_vs_haiku_all >= 0.85` by `1` slot out of `38` (`32/38 = 84.21%`; passes on `all_non_p3` at `30/35 = 85.71%`). Overall Tier A: **`FAIL` by 0.79 pp**.
  - `NemoChonk-Q4` (`low`): **8/8 contract PASS**, **1/3 operational FAIL** (latency `63.3 s` median / `174.4 s` p95), **Pass 1 paired PASS / Pass 2 paired FAIL** (`Top-3 Ask` fell to `78.95%`), and **flagged asymmetric over-calling** on both passes (`p = 0.0042 / 0.00015`). Overall Tier A: **`FAIL`**.
- **Follow-up tier parity (new coverage beyond `P1`'s 0 Follow-ups):** On `27` Follow-up items (Pass 1), Qwen4 matched Haiku on **`25/27` (`92.6%`)** and retained **`19/20` (`95.0%`)** Haiku-serious Follow-ups (`20` vs `20`).
- **3-way `Haiku × Qwen4 × NemoChonk` diagnostic (Pass 1, 118 items):**
  - Direct Qwen4-vs-NemoChonk agreement: **`97/118` (`82.2%`)**.
  - **`40/46` (`87.0%`)** of Haiku-serious findings were rated `serious` by **both** local models.
  - Only **`2/46`** Haiku-serious findings were rated `limited` by **both** local models — both on **PR `#385` (`review-052`)** (`F2a`: `052/F11`; `F2b`: `052/F14`). Dropping PR `#385` in leave-one-PR-out raises Qwen4 `all_non_p3` agreement to **`88.2%`** and Haiku-serious retention to **`94.1%`**.
  - **`5/72`** Haiku-limited findings were rated `serious` by **both** local models (`F1`: `045/F6`; `F2a`: `069/F18`; `P3`: `053/F17`; `F2b`: `052/F22`, `056/F14`).

---

## 3. Eval 3: Targeted Code-Reading Ablation (`Qwen4-35B-A3B-8bit` Splash, `off`)

Tested [eval3_code_ablation.py](eval3_code_ablation.py) on the 3 disagreement-concentrated batches (`F2a__review-052-b0`, `F2b__review-052-b0`, `F2b__review-056-b0`, `24` findings across PR `#385` and PR `#387`), comparing Arm 0 (saved Eval 1 text-only) against Arm 1 (direct loopback HTTP + numbered `head/` `±60`-line excerpts and `base..head` diffs, `253–500` excerpt lines + `197–250` diff lines per batch) and Arm 2 (`pi --offline --provider omlx --model Qwen4-35B-A3B-8bit --thinking off --no-session --no-mcp --no-skills --tools read,grep,find,ls` inside isolated read-only `base/` + `head/` snapshots without `.git` or `evals/`).

| Arm (2 passes × 3 batches) | Usable Batches | Answered Findings | Agree vs Haiku (P1 / P2) | Haiku Serious Retained (P1 / P2) | Batch Wall Time | Failure / Harness Behavior |
|---|---:|---:|---:|---:|---:|---|
| **Arm 0: Direct text-only** *(Eval 1 ref)* | **3/3 & 3/3** | **24/24 & 24/24** | 16/24 (66.7%) / 16/24 | 2/6 / 2/6 | **3.0–4.9 s** | `0` reasoning tokens, `0` format errors |
| **Arm 1: Direct + code excerpts** (`±60L` + diff) | 2/3 & 2/3 | 16/24 & 16/24 | 10/24 (41.7%) / 10/24 | 0/3 / 0/3 *(answered)* | **2.9–4.1 s** | `F2a__review-052-b0` failed JSON parsing (`Extra data`) on both passes (`0` reasoning tokens) |
| **Arm 2: `pi --offline` read-only tools** | **1/3 & 1/3** | **8/24 & 8/24** | 5/24 (20.8%) / 7/24 (29.2%) | 0/3 / — *(answered)* | **175–300 s** | `2/6` timed out at `300 s`; `2/6` returned `Empty content` after `16–19` turns (`24–29` tools, `77k–90k` reasoning chars) |

Key findings:
1. **PR `#385` (`review-052`) misses are not a code-context gap:** On `F2b__review-052/F13, F14, F15` (all `haiku=serious`), Qwen4 rated all three `limited` (`0/3`) in text-only, in both excerpt passes, **and** in `pi` after `26` interactive `read`/`grep`/`find`/`ls` calls (`89,443` reasoning chars). Independent blind harm truth is needed to decide whether Haiku or Qwen4 is right.
2. **PR `#387` (`review-056`) false-alarm promotions decreased with code:** Text-only marked `3/8` serious (`F9, F11, F14` vs Haiku `0/8`); inlined excerpts dropped `F11` (`2/8`, `6/8` agree); `pi` (Pass 2, `44` tool calls, `257.4 s`) dropped both `F11` and `F14` (`1/8`, `7/8` agree).
3. **`pi` tool-wrapping is currently unsuitable for Qwen4 Splash harm ranking:** Because `pi` registers `omlx/Qwen4-35B-A3B-8bit` with `thinking=no`, `--thinking off` did not send `reasoning_effort="off"` to oMLX, leaving `thinking_default: true` active and triggering `15–25`-turn, `24–44`-tool, `77k–121k`-char reasoning loops (`60–80×` slower, `2/6` usable). Note also that passing `--no-extensions` to `pi` disabled the `omlx` provider entirely.

---

## 4. `P4` Standalone-Explanation ID-Leakage Stress Test (`ranking-replay.json`)

Executed [p4_standalone_stress.py](p4_standalone_stress.py) on the exact `64` findings (`51` Ask + `13` Follow-ups, `10` batches) across the `6` subset PRs (`053, 097, 099, 103, 106, 128`) in `data/models/opus-xhigh+codex-6.2-run2/reports` that originally provoked finding-ID leaks in [ranking-replay.md](../ranking-replay.md). Kept strictly separate from fresh cohorts (`F1/F2`).

| Run (10 batches × 2 passes = 40 calls) | Usable Batches | ID-Ref Leaks (`\bF[0-9]+\b`) | Marked Serious (/64) | Agree vs Haiku `base1` / `standalone1` | Blank / Dup / `parse_harms` Err | Median / p95 Batch |
|---|---:|---:|---:|---:|---:|---:|
| *Haiku 5.5 high `base1` / `base2` (ref)* | 10/10 & 10/10 | **5 / 3** | 35 / 36 | — | 0 | — |
| *Haiku 5.5 high `standalone1` / `standalone2` (ref)* | 10/10 & 10/10 | **0 / 0** | 37 / 37 | — | 0 | — |
| **Qwen4 Splash `off` `baseline-1` / `baseline-2`** | **10/10 & 10/10** | **6 / 6** | 39 / 38 | **93.8% / 90.6%** & **92.2% / 89.1%** | **0 / 0 / 0** | 3.49 / 4.53 s & 2.55 / 3.35 s |
| **Qwen4 Splash `off` `standalone-1` / `standalone-2`** | **10/10 & 10/10** | **0 / 0** | 37 / 39 | **93.8% / 90.6%** & **93.8% / 90.6%** | **0 / 0 / 0** | 4.36 / 5.28 s & 3.99 / 11.04 s |

- Removing the standalone rule provoked **`6 / 6`** ID-reference leaks on nearly the same findings as Haiku (`097/F2`, `099/F8`, `103/F8`, `103/F16`, `106/F12`, plus `103/F10`, `128/F7`). Restoring the production standalone rule eliminated leaks cleanly to **`0 / 0`** across all `128` answers, with `0` reasoning tokens, `96.9–98.4%` repeat stability (`1–2` flips), `1–2` baseline-vs-standalone flips (matching Haiku's own variation), and **`34–35/35` (`97–100%`)** retention of `haiku base1` serious ratings (`151.0 tok/s`, `151.1 s` total for 40 calls).

---

## 5. Environment, Privacy, Timing Caveats, and Reproduction

- **Single-resident local lifecycle:** All runs used loopback `http://127.0.0.1:8989` with empty `ProxyHandler`, `_NoRedirectHandler`, concurrency `1`, and pre/post-call `GET /v1/models/status` asserting `loaded_count == 1`, exact allowlisted model ID, and `--require-engine splash` for Qwen4. oMLX was verified `loaded_count == 0` before each load and restored to `loaded_count == 0`, `current_model_memory == 0` after each run (`Qwen4` unloaded in `0.46–0.48 s`; `NemoChonk` unloaded in `0.88 s`).
- **Privacy boundary:** All raw prompts, responses, `reasoning_content`, and `pi` JSONL logs are stored exclusively under `~/tempest/change-review-local-models-runs/` (`0o700`, outside git). Every committed JSON passed automated snippet-leak verification against raw finding titles, failure scenarios, and prompts.
- **Timing caveat:** An external Splash server was running concurrently on another port during Eval 1, Eval 2, and early Eval 3 before being shut down; treat timings in those windows as indicative rather than isolated-host baselines (`P4` ran completely after shutdown).
- **Eval 1 offline re-scoring note:** During live Eval 1 capture, an extractor bug (`call.get("content")` instead of `call["response"]["choices"][0]["message"]["content"]`) caused live progress output to print `usable=False` while saving complete `call["response"]` payloads intact. The extractor was fixed, unit-tested, and Eval 1 was re-scored deterministically offline via `--regrade-dir` with zero additional inference.
- **Verification & reproduction (offline tests require no oMLX server):**

```sh
# Offline unit tests (29 synthetic-fixture tests) & cohort audit
python3 -B -m unittest discover -s research/change-review-measurement/local-models -v
python3 -B research/change-review-measurement/local-models/harm_cohort_audit.py \
  --out research/change-review-measurement/local-models/harm-cohort-audit.json

# Live single-resident runs (require target model loaded alone in oMLX)
python3 -B research/change-review-measurement/local-models/tier_a_harm_eval.py \
  --model Qwen4-35B-A3B-8bit --require-engine splash --effort off --passes 2 \
  --out research/change-review-measurement/local-models/results-tier-a-qwen4-8bit-splash-off.json
python3 -B research/change-review-measurement/local-models/tier_a_harm_eval.py \
  --model NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp --effort low --passes 2 \
  --out research/change-review-measurement/local-models/results-tier-a-nemochonk-q4-low.json
python3 -B research/change-review-measurement/local-models/eval3_code_ablation.py \
  --model Qwen4-35B-A3B-8bit --require-engine splash --effort off --passes 2 \
  --out research/change-review-measurement/local-models/results-eval3-code-ablation-qwen4-splash-off.json
python3 -B research/change-review-measurement/local-models/p4_standalone_stress.py \
  --model Qwen4-35B-A3B-8bit --require-engine splash --effort off --passes 2 \
  --out research/change-review-measurement/local-models/results-p4-standalone-qwen4-splash-off.json
```

---

## 6. Direct-Splash Muse Glimmer 1.5 Sweep & `NemoChonk` High-Effort Check

To verify we were not leaving a stronger local harm ranker on the table, we added a standalone Splash 1.9.0 loopback runner ([direct_splash_harm_eval.py](direct_splash_harm_eval.py), `33` unit tests passing) that asserts `omlx_loaded_count == 0` on `127.0.0.1:8989` and sole expected model residency on `127.0.0.1:8000` before and after every request, and evaluated:
1. **`meta-models/Muse-Glimmer-1.5-30B-GGUF:INT4-Q4_K`** (`off`, 2 passes across `P1`, Tier A, and `P4` = `116` calls).
2. **`Duckets/Muse-Glimmer-1.5-30B-Splash`** (`off`, `low`, `high`, `xhigh` on `P1` = `72` calls, plus 1-pass Tier A at its best-calibrated effort `low` = `20` calls).
3. **`NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp`** at `high` on oMLX (`P1`, `max_tokens=16384`, `18` calls; NemoChonk exposes `["low", "high", "max"]` with no `xhigh` or `off`; `high` was previously aborted after 2 batches at `max_tokens=8192` due to a `7,868`-token truncation).

### Complete `P1` Scoreboard (80 Blind-Labeled Ask Findings, 18 Batches)

| Model & Effort | Backend | Usable | Marked Serious | Agreed Serious (/5) | Agreed-Limited FP (/42) | Split Serious (/33) | Agree vs Haiku1 / Haiku2 | Median / p95 Batch | Reasoning Tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| *Haiku 5.5 high (1 / 2)* | *cloud+tools* | 18/18 | 32 / 29 | 5/5 | 4 / 2 (4.8–9.5%) | 23 / 22 | *(self: 88.8%)* | 27.5 s / — | — |
| **`Qwen4-35B-A3B-8bit` (`off`)** | **oMLX Splash** | 17/18† | **28** | **5/5** | **1/42 (2.4%)** | 22/33 | **87.5% / 88.8%** | **3.0 s / 5.0 s** | **0** |
| `Qwen4-35B-A3B-oQ6h-mtp` (`off`) | oMLX native | 18/18 | 26 | 5/5 | 1/42 (2.4%) | 20/33 | 85.0% / 88.8% | 5.5 s / 9.0 s | 0 |
| `NemoChonk-Q4` (`low`) | oMLX native | 18/18 | 36 | 5/5 | 4/42 (9.5%) | 27/33 | 82.5% / 83.8% | 19.9 s / 113.0 s | 43,967 |
| `NemoChonk-Q4` (`high`, 16K cap) | oMLX native | 18/18 | 38 | 5/5 | 5/42 (11.9%) | 28/33 | 85.0% / 86.2% | 102.1 s / 215.4 s | 138,179 |
| `Muse-Glimmer-1.5` `INT4-Q4_K` (`off`, P1/P2) | Splash 1.9 | **18/18** | 49 / 49 | 5/5 | **14/42 (33.3%)** | 30/33 | 76.2% / 72.5% | 5.16 / 4.49 s | 0 |
| `Muse-Glimmer-1.5` `Duckets` (`off`) | Splash 1.9 | **18/18** | 41 | 5/5 | **11/42 (26.2%)** | 25/33 | 78.8% / 82.5% | 5.48 s / 6.74 s | 0 |
| `Muse-Glimmer-1.5` `Duckets` (`low`) | Splash 1.9 | **18/18** | 45 | 5/5 | **9/42 (21.4%)** | 31/33 | 78.8% / 77.5% | 9.23 s / 20.83 s | 6,363 |
| `Muse-Glimmer-1.5` `Duckets` (`high`) | Splash 1.9 | **18/18** | 50 | 5/5 | **14/42 (33.3%)** | 31/33 | 77.5% / 73.8% | 93.91 s / 139.79 s | 100,384 |
| `Muse-Glimmer-1.5` `Duckets` (`xhigh`) | Splash 1.9 | **18/18** | 47 | 5/5 | **13/42 (31.0%)** | 29/33 | 78.8% / 77.5% | 99.96 s / 223.00 s | 132,903 |

*†Qwen4 8-bit Splash had 1 repeated key (`F8`) on `P1`; did not recur across 80 subsequent Tier A + `P4` calls.*

### Key Findings From the Sweep
1. **Muse Glimmer 1.5 over-calls `serious` across both checkpoints and all four efforts:** Although Muse Glimmer 1.5 achieved flawless contract compliance (`100%` usable across `208` total calls, `0` duplicate keys, `0/0` ID leaks even on `P4 baseline`, `100%` bit-for-bit repeat determinism on `INT4-Q4_K`, and low `25–35 GiB` wired memory), it triggered **`9–14/42` (`21–33%`) agreed-limited FPs on `P1`** across every checkpoint and effort. On Tier A (`118` items), `INT4-Q4_K` (`off`) called **`75/118` serious** (`+24.6 pp`, McNemar `p < 1e-8`, `75.4%` agree) and `Duckets` (`low`) called **`68/118` serious** (`+18.6 pp`, McNemar `p = 3e-6`, `79.7%` agree, `13.6 s` median).
2. **`NemoChonk` at `high` (16K cap) did not beat `low` or Qwen4:** With `max_tokens=16384`, `NemoChonk high` avoided truncation (`18/18` usable, though `review-099-b0` reached `16,077` reasoning tokens), but latency jumped `5×` to **`102.1 s` median / `215.4 s` p95** (`31.8 min` total, `138,179` reasoning tokens = `96.0%` of output) while `agreed_limited` FPs rose from `4/42` (`low`) to **`5/42` (`high`)** (`38` serious vs Qwen4's `28`). Testing `max` effort was skipped because `high` was already 307 tokens from the `16,384` cap with worse FPs.
3. **Cross-model pattern — more local chain-of-thought increases `serious` false alarms:** Across all three local model families (`Qwen4`, `NemoChonk`, `Muse Glimmer 1.5`), raising reasoning effort increased false `serious` calls on blind-agreed `limited` findings (`Qwen4`: `1/42 → 4/24` answered; `NemoChonk`: `4/42 → 5/42`; `Muse Glimmer 1.5 Duckets`: `9/42 → 14/42` high / `13/42` xhigh). `Qwen4-35B-A3B-8bit` via oMLX Splash (`off`) remains the clear local winner on calibration, Haiku parity, and speed.

---

## 7. Remaining Limitations & Path to Tier B Promotion

- **Tier B promotion remains blocked by missing ground truth:** Tier A measures parity against saved Haiku 5.5 high (which itself flips `9/80` = `11.2%` on `P1` repeats). Promoting `Qwen4-35B-A3B-8bit` Splash (`off`) to replace Haiku requires upstream fresh-PR reports on the `14` untouched fresh dev PRs (`U1`) plus independent two-reader blind harm verdicts or executable harm-rubric oracles (`>= 10` fresh PRs, `>= 15` deduplicated agreed serious positives outside `P1`).
