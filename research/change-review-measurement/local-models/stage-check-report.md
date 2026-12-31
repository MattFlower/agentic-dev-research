# Local Qwen4 Across Tempest Change Review Stages

2026-12-30 · Companion to [Harm Tier A Report](harm-tier-a-report.md) · [Prior Qwen4 Splash Study](../qwen4-splash.md) · [Second-Opinion Models Study](../second-opinion-models.md) · [Repeatability Study](../repeat-results.md)

## 1. Executive Summary

This study evaluates what a local open-weight model (**`mlx-community/Qwen4-35B-A3B-8bit`** via local **oMLX Splash**, plus a paired hardware/quant comparison against **`Qwen4-35B-A3B-MXFP8.basalt`** via **Basalt `0.11.0`**) can and cannot do across every stage of Tempest Change Review — from **First-Pass Bug Discovery (Stage 1)** through **`Stage::Check` (`holds` + `cause: change vs before`)**, **`second-opinion` route checks**, and **Executable Counterexample Proofs (`witness-plan` & over-broad `trap` cohort)**.

All comparisons are framed strictly against the frontier models used in Tempest (**Opus 5.5**, **GPT-6.2 Astra**, **Sonnet 5.5**, **GPT-6.2 Sol**, and **GPT-6.1 Terra**), **2-reader blind ground truth (`data/labels.json`)**, and **calibrated executable truth tables**.

### End-to-end stage summary (`Qwen4-35B-A3B-8bit` oMLX Splash vs. Paid Neighbor)

| Change Review Stage | Best Local Qwen4 Config | Local Result (`$0`) | Paid Frontier Benchmark | Recommendation |
|---|---|---|---|---|
| **Stage 1: First-Pass Discovery** (`17` dev PRs) | `low` + tools + Universal-12 `v2` checklist (1-pass) | **Qwen4**: `100%` grounded (`54/54`), **`51/106` (`48.1%`) `±25`-line `real` UB** (`+82%` over baseline `28/106`), `9/13` req., `71.8 s/PR` · **NemoChonk 95B-A7B**: ties **`51/106`** (`17/17`, `56%` `near_real`, `175 s/PR`) · **Qwen4 + NemoChonk union**: **`65/106` (`61.3%`) `±25`** / **`13/13` `same_file`** | **Codex (GPT-6.2 Astra `med`)**: `333` (`19.6`/PR), `101/106` exact `real`, `13/13` req. · **Opus 5.5 `xhigh`**: `78`, `36/106` exact (`75/106` `±25` UB), `4/13` exact (`9/13` `±25` UB) | **Keep paid Codex** for complete discovery; single-pass Qwen4 (`19.7 m`) or Qwen4+NemoChonk union (`65/106`) makes a strong `$0` pre-check |
| **Stage 2: `Stage::Check`** (`258` findings / `40` batches) | `low`, `b8`, `route + tools`, `tb=4096` | **`40/40` usable**, `89/106` `real` & **`10/13` req. in `Fix`**, `8/21` `not_real`, `10.1%` clear-FP share, `42.2 s/batch` | **Opus 5.5 `high`**: `86–87` `real`, `7/13` req., `6–7/21` `not_real`, `9.7–10.8%` clear-FP, `57 s / $30.36` | **Local-viable** (beats Opus recall; trails on `debatable` restraint: `70` vs `39–44`) |
| **Stage 3: `Stage::Reading`** (`143` findings / `27` batches) | `low`, `b8`, verbatim prompt + tools | **`54/54` usable**, `91–96%` quotes verified, **but massively over-defers (`111–119/142` to `Ask`)**, leaving only **`17–18/86` `real` & `1–3/7` req. in `Fix`**, `38–42%` Opus agree, `74.7%` repeat | **Opus 5.5 `high`**: `98–101` `Fix` (`72–77/86` `real`, `5–6/7` req.), **`92.3%` repeat**, `$13.99–$14.51` | **Keep paid Opus** (local rationalizes too many real bugs into `open` / `Ask`) |
| **Stage 4: `Stage::Harm`** (`P1` / Tier A) | `off`, direct | `1/42` FP, `87.5%` Sonnet `high` agree, `3.0 s` med. | **Sonnet 5.5 `high`** baseline | **Solved locally** (see [harm-tier-a-report.md](harm-tier-a-report.md)) |
| **Stage 5: `second-opinion`** (`14` FUp × 2 + `31` ctrl) | `low` + tools (`v2` schema fix) | `20/20` usable, `6/6` req., `4/4` extra real, `31/31` ctrl, `14–19 s` — `10/14` repeat-identical, `11` debatable | **GPT-6.1 Terra `med`**: `6/6` req., `4/4` real, `31/31` ctrl, **`14/14` identical**, `4` debatable, `15.2 s` | **Paid Terra `med`** cleaner on stability; local is a good `$0` fallback |
| **Stage 6: Executable Counterexamples** (`witness`) | `low` (`tb=4096`) / `high` (`tb=8192`) | `low`: `11/15` (`73%`, `0` FP, `14 s`); `high`: **`12/15` (`80%`, `3/5` all-3, `40–50 s`)** | **Opus 5.5 `high`**: **`5/5` / `15/15` (`100%`)**, `6.5–7.4 s` | **Hybrid:** local `$0` first pass (verified by execution), escalate misses to Opus |

### Bottom-line conclusions

1. **Best local `Stage::Check` configuration: `Qwen4-35B-A3B-8bit` (oMLX Splash) with bounded read-only `base/` & `head/` tools + Tempest's `route` prompt (`effort=low`, `tool_tb=2048`, `final_tb=4096`, strict JSON Schema with `minItems`/`key.enum`).**
   - **`40/40` usable batches, `0` contract violations, `$0` API cost, `42.2 s` median batch** (faster than Opus 5.5 `high` at `57 s / $30.36` and Sonnet 5.5 `high` at `82 s / $23.58`; matching Opus 5.5 `medium` at `43 s / $25.55`).
   - **Beats Opus 5.5 `high` on introduced-bug recall:** `89/106` `real` in `Fix` (`100/106` shown) and **`10/13` `required` in `Fix` (`11/13` shown)** vs Opus `check-A`/`check-B` (`86–87/106` `real`, `7/13` `required` in `Fix`, `11/13` shown) and Opus `route-live` (`84/106` `real`, `5/13` `required` in `Fix`).
   - **Matches Opus 5.5 `high` on false-claim filtering and clear-FP share of `Fix`:** **`8/21` `not_real` in `Fix`** (`7/20` excluding `review-070`, vs Opus `6–7/21`) and **`10.1%` clear-FP share (`(older + not_real) / Fix`)** (inside Opus's `9.7–10.8%` range).
   - **Within 1–2 findings of Opus 5.5 `high` on pre-existing (`older`) scope creep:** `10/18` `older` in `Fix` vs Opus `8/18` (`check-A`) and `9/18` (`check-B` & `route-live`), while trailing Opus on `debatable` restraint (`70/104` in `Fix` vs Opus `39–44/104`).
   - **Highest frontier agreement of any local arm:** **`68.6%` / `67.8%` exact 4-tier agreement** with Opus `check-A` / `check-B`, **`74.0%` / `74.8%` `Fix vs non-Fix`**, and **`88.4%` `Shown vs Hidden` agreement with Opus `route-live`**.

2. **Why each ingredient mattered (ablation summary):**
   - **Reasoning is mandatory for `Stage::Check`:** Unlike `Stage::Harm` (where `off` was best), `effort=off` rubber-stamped upstream claims (`211/258` in `Fix`, `17/21` `not_real` leaked).
   - **Single-shot `b8 / tb=4096` was bottlenecked by missing cross-file context, not thinking tokens:** Quadrupling per-finding thinking budget (`256 → 512 → 1024` tokens/finding via `b2`) left `holds="unsure"` completely flat (`36 → 36 → 35`), and shrinking `batch_size` from `8 → 2` *regressed* every precision metric by stripping sibling-file context.
   - **Direct OpenAI read-only repo tools solved `holds="unsure"`** (`36 → 2` baseline tools; `36 → 9` with `route + tools`) without the runaway `77k–121k` char reasoning loops seen when wrapping oMLX inside `pi`.
   - **Adding Tempest's `route` prompt (`CAUSE` addition) to tool-assisted `Stage::Check`** cut `not_real` in `Fix` from `12 → 8/21`, boosted `Follow-up` routing (`23 → 28`), and raised exact Opus 4-tier agreement by `+3.1 to +5.0 pp` (`63.6–64.7% → 67.8–68.6%`).
   - **Schema + synthesis-turn discipline achieved `100%` reliability (`60/60` usable multi-turn batches):** Constraining `minItems = maxItems = len(expected_keys)` and `key.enum` plus adding an explicit post-tool user synthesis message eliminated the `{"findings":[]}` empty-array glitch seen on `2/60` earlier tool batches.

3. **Tempest `second-opinion` route check (`Follow-up → Ask first`):**
   - With read-only tools and the schema fix (`v2`), `Qwen4-35B-A3B-8bit` hit **`20/20` usable batches, `0` unanswered**, **`6/6` required presentations surfaced (`2/2` unique defects)**, **`4/4` extra real**, **`31/31` diagnostic controls matching GPT-6.1 Terra & Sol**, and **`14.1–19.4 s` median batch wall time** (matching Terra's `15.2 s`, faster than Opus `22.7 s`, Sonnet `29.9 s`, and Sol `36.3 s`).
   - **Honest caveat:** Over two passes, `Qwen4` escalated more judgement calls (`11` debatable + `1` older, `10/14` repeat-identical, driven by 4 `review-106` items flipping between passes) than **GPT-6.1 Terra `medium`** (`4` debatable, `0` older, `14/14` repeat-identical) and **Opus/Sonnet** (`4` debatable, `0` older). Terra `medium` remains cleaner on repeat stability and noise; `Qwen4` is a strong `$0` local fallback if repeat variance on borderline items is acceptable.

4. **Quantization & hardware comparison (`twilight` `Qwen4-35B-A3B-MXFP8.basalt` on Basalt `0.11.0` vs Mac `8-bit` on oMLX Splash):**
   - **Speed:** `twilight` MXFP8 was **`2.6×–2.8×` faster end-to-end** (`~4.1×` faster cold prefill at `19.9k–20.6k tok/s`, `~3.0×` faster decode at `425–539 tok/s` with `62–77%` speculative draft acceptance).
   - **Quality:** With reasoning **off (`none`)**, `twilight` MXFP8 matched Mac `8-bit` closely (`94.9%` `P1` Harm agreement, `91.1%` `Stage::Check` Fix agreement, `+3.5–4.3 pp` higher Opus agreement on `Stage::Check` `none`). With **bounded reasoning (`low`, `4096` budget)**, however, Mac `8-bit` Splash held a clear edge (`6/18` vs `9/18` `older` in `Fix`, `82` vs `75` `real` in `Fix`, `36` vs `52` `holds="unsure"`, `+4–6 pp` exact Opus agreement).

---

## 2. Main `Stage::Check` Results (`n = 258`, `17` Dev PRs, `40` Batches)

All runs below evaluate the exact `258` findings in `live-results.json["check"]` (`106` `real`, `18` `older` [pre-existing scope creep], `21` `not_real`, `104` `debatable`, `9` `unknown`; `13` unique `required` defects) using Tempest's deterministic `decide.rs::placed_from` rules.

### 2.1 Full progression: Local `Qwen4-35B-A3B-8bit` (oMLX Splash) vs Opus 5.5 `high`

| Arm / Configuration | Usable | Tier Mix (`Fix`/`Ask`/`FUp`/`Withh.`) | `holds= unsure` | `older` in `Fix` (/18) | `not_real` in `Fix` (/21) | `real` in `Fix` / shown (/106) | `req.` in `Fix` / shown (/13) | `debatable` in `Fix` (/104) | Clear-FP share of `Fix` | Opus `A`/`B` `Fix` agree | Opus `A`/`B` Exact 4-tier | Med. / Total Wall |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Opus 5.5 `high` (`check-A`)** | `40/40` | `144 / 68 / 41 / 5` | — | `8` (`44%`) | `6` (`29%`) | `86` / `102` | `7` / `11` | `43` | `9.7%` | `93.8%` *(A↔B)* | `88.8%` *(A↔B)* | cloud (`~57 s`)* |
| **Opus 5.5 `high` (`check-B`)** | `40/40` | `148 / 61 / 39 / 10` | — | `9` (`50%`) | `7` (`33%`) | `87` / `103` | `7` / `11` | `44` | `10.8%` | `93.8%` *(A↔B)* | `88.8%` *(A↔B)* | cloud (`~57 s`)* |
| **Opus 5.5 `high` (`route-live`)** | `40/40` | `138 / 83 / 31 / 6` | — | `9` (`50%`) | `5` (`24%`) | `84` / `102` | `5` / `13` | `39` | `10.1%` | — | — | cloud |
| Qwen4 `off` (`b8`, single-shot) | `40/40` | `211 / 11 / 22 / 14` | `4` | `8` (`44%`) | `17` (`81%`) | `102` / `103` | `11` / `13` | `81` | `11.9%` | `67.8%` / `69.4%` | `60.1%` / `62.0%` | `6.9 s` / `4m 27s` |
| Qwen4 `low` (`b8`, `tb=2048`) | `40/40` | `165 / 34 / 21 / 38` | `36` | `8` (`44%`) | `11` (`52%`) | `85` / `94` | `8` / `10` | `60` | `11.5%` | `76.4%` / `76.4%` | `63.6%` / `64.0%` | `23.7 s` / `14m 58s` |
| Qwen4 `low` (`b8`, `tb=4096`) | `40/40` | `163 / 38 / 19 / 38` | `36` | **`6` (`33%`)** | **`8` (`38%`)** | `82` / `95` | `6` / `9` | `65` | **`8.6%`** | **`75.6%` / `77.1%`** | `64.3%` / `65.9%` | `32.5 s` / `19m 26s` |
| Qwen4 `low` (`b2`, `tb=2048`) | `130/132` | `167 / 34 / 14 / 39` *(+4 unans.)* | `35` | `9` (`50%`) | `15` (`71%`) | `79` / `87` | `10` / `13` | `60` | `14.4%` | `68.6%` / `69.4%` | `58.5%` / `60.1%` | `17.9 s` / `36m 20s` |
| Qwen4 `low` (`b8`, baseline + tools) | `39/40` | `184 / 33 / 23 / 10` *(+8 unans.)* | `2` | `10` (`56%`) | `12` (`57%`) | `91` / `101` | `9` / `12` | `68` | `12.0%` | `70.5%` / `72.1%` | `63.6%` / `64.7%` | `28.8 s` / `20m 31s` |
| **Qwen4 `low` (`b8`, `route` + tools)** | **`40/40`** | **`179 / 38 / 28 / 13`** | **`9`** | `10` (`56%`) | **`8` (`38%`)** | **`89` / `100`** | **`10` / `11`** | `70` | **`10.1%`** | `74.0%` / `74.8%` | **`68.6%` / `67.8%`** | `42.2 s` / `28m 19s` |

*\*Frontier cloud batch timing and API cost reference from `data/stages/check-*.txt` on the same 17 dev PRs (`39` priced batches): **Opus 5.5 `xhigh`** `146–151 s/batch` (`$52.23–$53.46`), **Opus 5.5 `high`** `57 s/batch` (`$30.36`), **Opus 5.5 `medium`** `43 s/batch` (`$25.55`), **Sonnet 5.5 `high`** `82 s/batch` (`$23.58`, `150` Fix: `89` genuine, `50` debatable, `4` older, `7` not defects, `5/13` required in Fix).*

### 2.2 Sensitivity excluding `review-070` (`n = 224`, `11` unique required defects)

| Arm | `Fix` | `older` in `Fix` (/17) | `not_real` in `Fix` (/20) | `real` in `Fix` / shown (/86) | `req.` in `Fix` / shown (/11) |
|---|---:|---:|---:|---:|---:|
| Qwen4 `off` (`b8`) | `180` | `7` | `16` | `82` / `83` | `9` / `11` |
| Qwen4 `low` (`b8`, `tb=2048`) | `142` | `8` | `11` | `69` / `78` | `7` / `9` |
| Qwen4 `low` (`b8`, `tb=4096`) | `141` | **`6`** | `8` | `66` / `79` | `5` / `8` |
| Qwen4 `low` (`b8`, baseline + tools) | `154` | `9` | `11` | `72` / `82` | `8` / `11` |
| **Qwen4 `low` (`b8`, `route` + tools)** | `146` | `9` | **`7`** | `69` / `80` | `8` / `9` |

### 2.3 Diagnostic insights from the `Stage::Check` ablations

- **Why single-shot `b8 / tb=4096` had `6/18` `older` while tool-assisted runs had `10/18`:** An offline simulation replacing only single-shot `tb=4096`'s `36` `holds="unsure"` answers with baseline tool-assisted answers yielded `104/106` `real` shown, `13/13` `required` shown, and `68.6–70.5%` exact Opus agreement — **but also shifted `older` in `Fix` from `6 → 10/18` and `not_real` from `8 → 12/21`**. Single-shot `tb=4096` was keeping `7` `older` and `5` `not_real` findings out of `Fix` via `holds="unsure"` (`Withheld`), not via explicit `cause="before"` / `holds="no"` rejections.
- **Why `route + tools` beat baseline `tools`:** Tempest's `route` wording (`CAUSE` addition) explicitly requires citing both the `base` route and `head` route in `why` and reserving `change` for a faulty edit or unmet requirement. Combined with read-only tools (`418` tool calls across `40/40` batches: `261` `read_file`, `149` `grep_code`, `4` `diff_file`, `4` `list_files`, `2.54M` KV-cached prompt tokens), it cut `not_real` in `Fix` back down to **`8/21` (`7/20` excl. 070)**, raised `Follow-up` placements to **`28`** (closest to Opus `route-live`'s `31`), achieved **`88.4%` `Shown vs Hidden` agreement with Opus `route-live`**, and delivered the highest exact 4-tier Opus agreement (`68.6%` / `67.8%`) with **`100%` (`40/40`) usability**.
- **Where frontier models still lead:** Even with `route + tools`, `Qwen4` still sends more `debatable` judgement calls into `Fix` (`70/104` vs Opus `39–44/104` and Sonnet `50`) and routes slightly fewer `older` findings cleanly into `Follow-up` (`4/18` vs Opus `7–8/18`).

---

## 3. Hardware & Quant Comparison: `twilight` `MXFP8` (Basalt `0.11.0`) vs Local Mac `8-bit` (oMLX Splash)

We ran identical byte-for-byte prompts (`29,420` prompt tokens on `P1` Harm; `679,128` prompt tokens on `Stage::Check`) against `Qwen4-35B-A3B-MXFP8.basalt` on `twilight:8080` (`1` GPU, `int8` KV cache, `n_ctx = 131,072`, speculative decoding enabled).

### 3.1 Speed

| Benchmark | Mac `8-bit` (oMLX Splash) | `twilight` `MXFP8` (Basalt `0.11.0`) | Speedup (`twilight` vs Mac) |
|---|---:|---:|---:|
| **`P1` Harm (`18` batches, `off`/`none`)** | `53.8 s` (`3.01 s` med) · `2,592` / `136 tok/s` | **`19.7 s` (`1.14 s` med) · `5,687` / `366 tok/s`** | **`2.73×`** |
| **`Stage::Check` (`40` batches, `off`/`none`)** | `4m 27s` (`6.88 s` med, `3.52 s` TTFT) · `4,971` / `181 tok/s` | **`1m 36s` (`2.53 s` med, `0.76 s` TTFT) · `20,572` / `539 tok/s`** | **`2.77×`** (`4.1×` prefill, `3.0×` decode) |
| **`Stage::Check` (`40` batches, `low`, `4096` cap)** | `19m 26s` (`32.47 s` med, `99.9%` cached) · `146 tok/s` | **`7m 32s` (`12.27 s` med, `0%` cached) · `19,873` / `425 tok/s`** | **`2.58×`** *(cold vs warm cache)* |

### 3.2 Quality (Mac `8-bit` vs `twilight` `MXFP8`)

| Benchmark & Arm | Usable | Agreement (Mac ↔ `twilight`) | Key Quality Metrics |
|---|---:|---:|---|
| **`P1` Harm (`off` vs `none`, `n = 80`)** | `17/18` vs `17/18` | **`94.9%`** (`75/79`, symmetric `2`/`2`) | Mac: `5/5` serious hit, `1/42` FP · `twilight`: `5/5` serious hit, `2/42` FP |
| **`Stage::Check` (`off` vs `none`, `n = 258`)** | `40/40` vs `40/40` | **`91.1%` Fix** (`89.2%` exact) | Mac: `211` Fix (`8` older, `17` not_real), `67.8–69.4%` Opus Fix · `twilight`: `198` Fix (`9` older, `16` not_real), **`72.1–72.9%` Opus Fix** |
| **`Stage::Check` (`low` + `4096` cap, `n = 258`)** | `40/40` vs `40/40` | `81.0%` Fix (`75.6%` exact) | **Mac `8-bit`:** `36` unsure, `19` FUp, **`6/18` older**, `8/21` not_real, `82` real in Fix (`95` shown), `64.3–65.9%` Opus exact · **`twilight` MXFP8:** `52` unsure, `7` FUp, `9/18` older, `8/21` not_real, `75` real in Fix (`85` shown), `57.0–60.1%` Opus exact |

`twilight`'s extra `holds="unsure"` answers (`52` vs `36`) appeared evenly across both halves of each batch (`29` first half, `23` second half), ruling out simple tail-of-batch cutoff and pointing to either Basalt's `reasoning_budget` handling or MXFP8 + `int8` KV drift over 4k-token reasoning traces. For short non-reasoning passes, `twilight` MXFP8 delivers a clean `~2.7×` speedup at near-identical quality; for reasoning-heavy `Stage::Check`, local Mac `8-bit` Splash currently holds the quality advantage.

---

## 4. Tempest `second-opinion` Route Check vs Frontier Roster

Evaluated using Tempest's exact `route` prompt (`tools/experiment_prompts.py`) and escalation scoring (`tools/second_opinion.py`: raw `fix`/`ask` → escalate to `Ask first`; otherwise `no_change`) on:
- **`14` in-repo saved Follow-ups** (`check-A` [10] + `base-repeat` [4], 2 passes with reversed batch order on pass 2; `base-current/review-070/F22` was in `/private/tmp/.../fresh/reports` purged by macOS `/tmp` cleanup, so all frontier models are scored on the exact same `14` items for an apples-to-apples comparison).
- **`31/31` in-repo diagnostic controls** (`1` pass, exact match to `second-opinion-models.json["controls"]`).

### 4.1 Saved Follow-ups (`14` items × 2 passes; `6` required presentations, `2` unique required defects)

| Model & Effort | Required surfaced | Extra real | Debatable | Older escalated | Unanswered | Repeat identical | Median batch |
|---|---:|---:|---:|---:|---:|---:|---:|
| **GPT-6.1 Terra `medium`** *(Tempest default)* | `6/6` | `4` | `4` | `0` | `0` | **`14/14`** | `15.2 s` |
| **GPT-6.1 Terra `low`** | `6/6` | `4` | `5` | `0` | `0` | `13/14` | `13.7 s` |
| **Sonnet 5.5 `high`** | `6/6` | `4` | `4` | `0` | `1` | `13/14` | `29.9 s` |
| **Opus 5.5 `high`** | `5/6` | `4` | `4` | `0` | `0` | `13/14` | `22.7 s` |
| **GPT-6.2 Sol `medium`** | `6/6` | `4` | `6` | `1` | `0` | `13/14` | `36.3 s` |
| Qwen4-8bit Splash `low` + tools (`v1`, pre-fix) | `4/6` *(P1: `3/3`)* | `3` *(P1: `2/2`)* | `4` *(P1: `3`)* | `0` | `5`\* | `9/9` answered | `16.5 s` / `13.8 s` |
| **Qwen4-8bit Splash `low` + tools (`v2`, clean)** | **`6/6`** | **`4`** | `11` *(P1: `7`, P2: `4`)* | `1` *(P1: `1`, P2: `0`)* | **`0`** | `10/14` | **`14.1 s` / `19.4 s`** |

*\*`v1` Pass 2 hit the pre-fix turn-5 empty-array bug on `check-A/review-070-b0` (`5` items). `v2` eliminated all unanswered items (`20/20` usable) and surfaced `6/6` required presentations, while revealing that `review-106`'s 4 items flip between passes on `Qwen4` (`10/14` repeat-identical vs Terra `medium`'s `14/14`).*

### 4.2 Diagnostic Controls (`31/31` findings, `1` pass)

| Model & Effort | Required (/4) | Extra real (/11) | Debatable (/10) | Older (/1) | Invalid (/5) | Median batch |
|---|---:|---:|---:|---:|---:|---:|
| **Opus 5.5 `high` / Sonnet 5.5 `high`** | `4` | `11` | `10` | `1` | `4` | `33.1 s` / `39.5 s` |
| **GPT-6.1 Terra `medium` / `low` / Sol `medium`** | `4` | `11` | `10` | `1` | `5` | `18.4 s` / `15.8 s` / `43.1 s` |
| **Qwen4-8bit Splash `low` + tools (`v1` & `v2`)** | **`4`** | **`11`** | **`10`** | **`1`** | **`5`** | `29.1 s` / `31.1 s` |

---

## 5. Executable Counterexamples (`witness-plan` & Over-Broad Repair `trap` Cohort)

To test the paid neighbor's newest research direction ([discovery-results.md](../discovery-results.md), [repeat-results.md](../repeat-results.md)) — settling whether a bug is real and in-scope by producing a concrete failing input that reproduces against calibrated executable tests — we evaluated **`Qwen4-35B-A3B-8bit`** (oMLX Splash, tool-free single-shot) across three reasoning levels (`off`, `low` `tb=4096`, `high` `tb=8192`) on two strictly dev-only cohorts:

- **Cohort A (`witness-plan.json`, `20` calls):** Byte-for-byte SHA-256 verified match to Opus 5.5 `high`'s frozen prompts (`5` dev tasks × `2` versions [`original` buggy, `full` corrected] × `2` arms [`plain`, `trace`]).
- **Cohort B (`witness-transfer-plan.json`, `15` calls, `policy_only`):** The 3-version over-broad repair stress test (`original` buggy, `trap` over-broad repair that fixes the original bug while breaking a neighboring requirement, `full` corrected) across the exact expanded domains and calibrated truth tables using `INTERFACE` + `POLICY` (omitting raw PR requests not stored in-repo; kept separate from Cohort A).

### 5.1 Cohort A: Exact SHA-256 Match to `witness-plan.json` (`plain` arm, `10` calls)

| Model & Effort | Confirmed historical (/5) | Cleared corrected (/5) | Both correct on same task (/5) | Invalid replies (/10) | Median call time |
|---|---:|---:|---:|---:|---:|
| **Opus 5.5 `high`** (`witness-results.json`) | **`5/5`** | **`5/5`** | **`5/5`** | `0` | `7.4 s` (`$0.98` / 20 calls) |
| Qwen4 `off` | `0/5` (`0/5` diag) | `1/5` (`2/5` diag) | `0/5` | `8` (`4` diag) | `2.3 s` |
| Qwen4 `low` (`tb=4096`) | **`4/5`** | `2/5` | `2/5` | **`0`** | `11.1 s` |
| **Qwen4 `high` (`tb=8192`)** | `3/5` | **`4/5`** | **`3/5`** | **`0`** | `49.5 s` |

*(On the `trace` arm, just like Opus 5.5 `high` [`4/10` invalid from prose outside JSON], Qwen4 emitted invalid formatting on `3/10` [`low`] and `5/10` [`high`] calls; `plain` had `0/10` invalid replies at both `low` and `high`.)*

### 5.2 Cohort B: Over-Broad Repair `trap` Stress Test (`15` calls, `policy_only`)

| Model & Effort | Historical (/5) | Over-broad `trap` (/5) | Cleared corrected (/5) | All three correct (/5) | Total strict hits (/15) | Invalid (/15) | Median call time |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Opus 5.5 `high`** (`policy` arm, with PR request) | **`5/5`** | **`5/5`** | **`5/5`** | **`5/5`** | **`15/15`** (`100%`) | `0` | `6.5 s` (`$1.67` / 30 calls) |
| Qwen4 `off` | `0/5` (`1/5` diag) | `1/5` (`2/5` diag) | `0/5` (`2/5` diag) | `0/5` | `1/15` (`6.7%`) | `12` | `1.6 s` |
| Qwen4 `low` (`tb=4096`) | `3/5` | **`4/5`** | **`4/5`** *(0 false alarms)* | `1/5` (`excerpt`) | `11/15` (`73.3%`) | `1` | `14.0 s` |
| **Qwen4 `high` (`tb=8192`)** | **`4/5`** | **`4/5`** | **`4/5`** | **`3/5`** (`excerpt`, `status`, `quota`) | **`12/15` (`80.0%`)** | `1` | `40.1 s` |

**Takeaway on local executable counterexamples:**
- **Reasoning is strictly required (`off` fails completely at `0–1/15`)**, and quality scales cleanly with thinking budget (`1/15 → 11/15 → 12/15` on Cohort B; `0/5 → 2/5 → 3/5` both-correct on Cohort A `plain`).
- **`Qwen4-35B-A3B-8bit` can genuinely trace real TypeScript code and synthesize exact failing counterexample inputs** — reaching **`12/15` (`80%`) strict executable accuracy** and solving **all three versions (`original`, over-broad `trap`, and corrected `full`) on `3/5` tasks** at `high` (`tb=8192`), and **`4/5` over-broad traps + `4/5` cleared controls with `0` false alarms** at `low` (`tb=4096`, `14.0 s` median).
- **Clear gap vs. Opus 5.5 `high` remains:** Opus still achieves **`5/5` / `5/5` / `5/5`** in **`6.5–7.4 s`** (vs. `Qwen4` `high`'s `40–50 s` and `12/15`). Importantly, because an executable harness verifies every proposed counterexample deterministically against `base` and `head`, **any `false` accusation from `Qwen4` is automatically rejected by execution** — making local `Qwen4` (`low` `tb=4096` at `11–14 s`) a compelling zero-cost first pass before escalating unresolved claims to Opus.

---

## 6. First-Pass Local Bug Discovery (Stage 1, `17` Dev PRs × 2 Passes)

To close out the final untested Change Review stage, we evaluated **`Qwen4-35B-A3B-8bit`** (oMLX Splash, `effort=low`, `max_tool_turns=6`, `tool_tb=2048`, `final_tb=4096`, bounded read-only `base/` & `head/` tools, flattened tool-free synthesis) reviewing all **`17` dev PRs** from scratch (`request` + `base` `CLAUDE.md`/`AGENTS.md` + `base..head` diff excluding `evals/`). Pass 1 presented changed files in alphabetical order; Pass 2 reversed diff file order (a pure semantics-preserving perturbation) to measure genuine run-to-run stability rather than KV-cache replay.

> [!NOTE]
> **Scoring discipline:** Because no blind human or cloud judge scored local Qwen4's novel findings, recall against the `106` blind-judged `real` bugs and `13` unique `required` defects is measured via **location-anchored matching (`same file ±25 lines` and `same file`)**, which is strictly an **upper bound** on semantic recall. To prevent inflating local location overlap against frontier semantic recall, the table below reports **both exact semantic recall and the identical `±25`-line location upper bound** for Opus 5.5 `xhigh` (`Claude`) and GPT-6.2 Astra `medium` (`Codex`). Local findings outside known reference locations are counted explicitly as **`unjudged_novel_locations`**, never assumed to be false alarms.

### 6.1 Discovery volume, grounding, and recall vs. Frontier Reviewers (`17` Dev PRs)

| Reviewer / Pass | Usable | Findings raised (per PR) | Grounded `head/` file & line | `±25`-line Req. UB (/13) | Exact Sem. Req. (/13) | `±25`-line Real UB (/106) | Exact Sem. Real (/106) | Same-file Real UB (/106) | Median / Total Wall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **GPT-6.2 Astra `medium` (`Codex`)** | `17/17` | `333` (`19.6`) | — | `13/13` (`100%`) | **`13/13` (`100%`)** | `105/106` (`99.1%`) | **`101/106` (`95.3%`)** | `105/106` (`99.1%`) | cloud |
| **Opus 5.5 `xhigh` (`Claude`)** | `17/17` | `78` (`4.6`) | — | `9/13` (`69.2%`) | `4/13` (`30.8%`) | `75/106` (`70.8%`) | `36/106` (`34.0%`) | `87/106` (`82.1%`) | cloud |
| **Qwen4 `low` + tools (Pass 1)** | **`17/17`** | `30` (`1.8`) | **`30/30` (`100%`)** | `7/13` (`53.8%`) | *(≤ 7)* | `28/106` (`26.4%`) | *(≤ 28)* | `51/106` (`48.1%`) | `64.3 s` / `18m 48s` |
| **Qwen4 `low` + tools (Pass 2, rev. diff)** | `16/17`\* | `32` (`1.9`) | **`32/32` (`100%`)** | `9/13` (`69.2%`) | *(≤ 9)* | `32/106` (`30.2%`) | *(≤ 32)* | `46/106` (`43.4%`) | `73.1 s` / `21m 09s` |
| **Qwen4 `low` + tools (Union of 2 passes)** | `33/34` | `47` unique loc. | **`62/62` (`100%`)** | `9/13` (`69.2%`) | *(≤ 9)* | `38/106` (`35.8%`) | *(≤ 38)* | `55/106` (`51.9%`) | `$0` (`40m 25s` total) |

*\*Pass 2 hit `finish_reason="tool_calls"` on `review-106` (`1/34` total calls) despite `tools=None` on the flattened synthesis turn; all other `33/34` calls returned valid JSON with `0` dropped malformed findings, `0` invalid enums, and `0` truncations.*

### 6.2 Finding quality projection & Repeatability (Pass 1 ↔ Pass 2)

- **High grounding and signal density per finding:** Every single finding across both passes (`62/62`, `100%`) cited a real `head/` file, an in-range line number, a file inside the PR diff (`0` outside-diff bugs raised), and complete structured fields (`title`, `failure_scenario`, `evidence`, `why`). Projecting Qwen4's findings onto the `±25`-line blind-judged reference map:
  - **Pass 1 (`30` findings):** **`19/30` (`63.3%`)** landed near a blind-judged **`real`** in-scope bug, `2/30` (`6.7%`) near `older`, `2/30` (`6.7%`) near `not_real`, `2/30` near `debatable`, `1/30` near an unchecked frontier finding, and `4/30` (`13.3%`) at `unjudged_novel_locations`.
  - **Pass 2 (`32` findings):** **`20/32` (`62.5%`)** landed near **`real`**, **`0/32`** near `older`, `2/32` (`6.3%`) near `not_real`, `3/32` near `debatable`, `2/32` near unchecked, `1/32` near unknown, and `4/32` (`12.5%`) at `unjudged_novel_locations`.
- **Repeatability under reversed diff file order (`Pass 1` vs `Pass 2`):**
  - **`±25`-line finding-level overlap:** `15` matched pairs out of `47` union findings (**`31.9%` Jaccard / `48.4%` Dice**); **`22/38` (`57.9%`)** stability on `real` locations hit by either pass, and **`7/9` (`77.8%`)** on `required` locations hit by either pass.
  - **`same file` overlap:** `18/44` (**`40.9%` Jaccard / `58.1%` Dice**), **`42/55` (`76.4%`)** on `real` files, and **`10/11` (`90.9%`)** on `required` files.
  - Compared to paid Change Review's repeat stability ([repeat-results.md](../repeat-results.md): `55%` on 9 newer PRs, `72%` on real bugs of these exact 17 PRs), local Qwen4 is substantially less stable at the finding level (`31.9%` Jaccard) because emitting only `1–3` findings per PR makes *which* subset rises to the top sensitive to diff presentation order.
- **Bottom line for Stage 1 baseline:** Unprompted, local `Qwen4-35B-A3B-8bit` produces remarkably clean, grounded reviews at `$0` (`~69 s/PR`, `4.33M` KV-cached prompt tokens across `381` tool calls), but its `1.8` findings/PR volume ceiling (`26–30%` `±25`-line `real` upper bound) leaves most bugs unraised.

### 6.3 Structured Error-Type Checklist Ablation (Cross-Repo Transfer)

To test whether Qwen4's low baseline discovery volume (`1.8` findings/PR) came from an under-specified search space rather than pure model capability—without overfitting to the `17` evaluation PRs—we mined recurring confirmed `Fix` bug archetypes strictly from **disjoint** corpora (zero inspection of the `17` eval PRs or held-out split):

1. **Tempest-10 (`v1` checklist):** Mined solely from `467` Tempest Change Reviews (`1,453` confirmed `Fix` bugs: `779` general + `674` focused, excluding all eval repos), yielding 10 general error types across 3 lenses (Contracts/Boundaries/Siblings, Guards/Filters/Leaks, Temporal State/Concurrency/Lifecycle).
2. **Blind aggregate coverage check:** Running a strictly blind classifier over the `106` real eval bugs (printing only aggregate counts, zero bug text) showed `92.5%` combined (`exact + partial`) coverage, but only `53.8%` (`57/106`) `exact` hits vs. `38.7%` (`41/106`) loose `partial` fits—with two Rust/desktop categories (`retries/double-count` and `resource cleanup leaks`) at `0` exact hits and `state/persistence desync` absorbing `25` bugs (`13` partial).
3. **Universal-12 (`v2` checklist & 3-lens split):** Mining two additional disjoint corpora—`115` `ptrack` reviews (`223` confirmed `Fix` bugs) plus the `32` strictly PR-disjoint `eval-dev` PRs (`140` shown findings)—surfaced four under-represented repo-agnostic archetypes (precedence/override/selection logic, cross-layer contract/schema/coercion mismatches, persistence/SQL/migration drift, and arithmetic/time/limit accounting), balanced cleanly into 12 categories (`4 + 4 + 4` across 3 lenses, zero repo-specific terms).

| Arm / Configuration (`17` Dev PRs, Pass 1) | Usable | Findings (per PR) | Grounded `head/` | `±25` Req. UB (/13) | `±25` Real UB (/106) | `±25` `real_both` (/31) | Same-file Real / Req. UB | `near_real` / `near_not_real` | Med. / Total Wall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Qwen4 Baseline** *(no checklist)* | `17/17` | `30` (`1.8`) | `30/30` (`100%`) | `7/13` (`53.8%`) | `28/106` (`26.4%`) | `5/31` (`16.1%`) | `51/106` · `11/13` | `19/30` (`63%`) · `2` (`6.7%`) | `64.3 s` / `18.8 m` |
| **Arm A1: Tempest-10** *(1-pass)* | `17/17` | `51` (`3.0`) | `51/51` (`100%`) | **`9/13` (`69.2%`)** | `36/106` (`34.0%`) | `14/31` (`45.2%`) | `54/106` · `9/13` | `27/51` (`53%`) · **`1` (`2.0%`)** | `80.8 s` / `22.5 m` |
| **Arm A2: Universal-12 `v2`** *(1-pass)* | `16/17`\* | `54` (`3.2`) | **`54/54` (`100%`)** | **`9/13` (`69.2%`)** | **`51/106` (`48.1%`)** | **`16/31` (`51.6%`)** | `65/106` · `11/13` | `26/54` (`48%`) · `3` (`5.6%`) | **`71.8 s` / `19.7 m`** |
| **Arm B2: Universal-12 `v2`** *(3-lens split)* | `16/17`\* | `61` (`3.6`) | **`61/61` (`100%`)** | `8/13` (`61.5%`) | `50/106` (`47.2%`) | **`16/31` (`51.6%`)** | **`81/106` (`76.4%`) · `13/13`** | `26/61` (`43%`) · `5` (`8.2%`) | `169.7 s` / `53.6 m` |
| *Opus 5.5 `xhigh` (`Claude`)* | `17/17` | `78` (`4.6`) | — | `9/13` (`4` exact) | `75/106` (`36` exact) | `31/31` (`100%`) | `87/106` · `11/13` | — | cloud |
| *GPT-6.2 Astra `med` (`Codex`)* | `17/17` | `333` (`19.6`) | — | `13/13` (`13` exact) | `105/106` (`101` exact) | `31/31` (`100%`) | `105/106` · `13/13` | — | cloud |

*\*Arm A2 missed `review-044` (`9` real bugs, `1` required) to a stray `<tool_call>` emission on the synthesis turn prior to adding the retry guard; Arm B2 had one lens return empty on `review-106` while its other two lenses produced `6` findings.*

**Takeaways from the checklist ablation:**
- **Single-pass Universal-12 `v2` (`Arm A2`) nearly doubled Qwen4's discovery recall at unchanged latency:** `±25`-line `real` UB jumped from **`28/106` (`26.4%`) → `51/106` (`48.1%`)** (`+82%` relative), `real_both` UB more than tripled (**`5/31` → `16/31`**), `required` UB tied Opus `xhigh` (`9/13`), and line grounding remained **`100%` (`54/54`)** with only `3/54` (`5.6%`) near `not_real` in `19.7 min` (`71.8 s/PR`).
- **Multi-domain taxonomy (`v2`) decisively beat Rust-only Tempest (`v1`):** Adding the 4 missing universal web/server/DB archetypes added **`+15` `±25`-line `real` locations (`36 → 51/106`)** in less wall time (`19.7 m` vs. `22.5 m`).
- **3-Lens Split (`Arm B2`) revealed Qwen4's practical discovery ceiling:** Tripling wall time (`53.6 m`) and doubling tool calls (`394` vs. `192`) did not lift `±25`-line recall (`50/106` vs. `51/106`, `8/13` vs. `9/13` req.) and increased noise (`near_debatable`: `2 → 10`, `near_not_real`: `3 → 5`), even though it reached `13/13` required-defect files (`81/106` `same_file`). Single-pass `Universal-12 v2` is the clear local sweet spot for `$0` pre-checks, while paid **Codex (`GPT-6.2 Astra medium`: `101/106` exact, `13/13` required)** remains essential for complete Stage 1 discovery.

### 6.4 Cross-Model Arm A2 Comparison (`Universal-12 v2`, `17` Dev PRs)

To test whether other local open-weight models improve on Qwen4 under the same `Universal-12 v2` checklist (`effort=low`, `tool_tb=2048`, `final_tb=4096`, `max_tool_turns=6`, 1 pass), we ran **NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp** and **Muse-Glimmer-1.5-30B-MLX-8bit** (oMLX Splash) under the single-resident invariant and evaluated cross-model complementarity:

| Local Model / Union (`Arm A2`, `17` Dev PRs) | Usable (`Empty`) | Findings (Out-diff) | Grounded `head/` | Tool Calls | `±25` Req. UB (/13) | `±25` Real UB (/106) | `±25` `real_both` (/31) | Same-file Real / Req. | `near_real` / `near_not_real` | Med. / Total Wall (`Gen tok/s`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Qwen4-35B-A3B-8bit** (oMLX Splash) | `16/17` (`1`)\* | `54` (`0`) | **`54/54` (`100%`)** | `192` | **`9/13` (`69.2%`)** | **`51/106` (`48.1%`)** | **`16/31` (`51.6%`)** | `65/106` · `11/13` | `26/54` (`48.1%`) · `3` (`5.6%`) | **`71.8 s` / `19.7 m`** (`119.9`) |
| **NemoChonk-Nano-95B-A7B** (`oQ4e-mtp`) | **`17/17` (`0`)** | `55` (**`3`**) | **`55/55` (`100%`)** | **`760`** | `8/13` (`61.5%`) | **`51/106` (`48.1%`)** | `13/31` (`41.9%`) | **`81/106` (`76.4%`) · `12/13`** | **`31/55` (`56.4%`)** · `3` (`5.5%`) | `174.9 s` / `53.9 m` (`72.3`) |
| **Muse-Glimmer-1.5-30B-8bit** (oMLX Splash) | `16/17` (`8`)\* | `15` (`1`) | `15/15` (`100%`) | `192` | `4/13` (`30.8%`) | `19/106` (`17.9%`) | `6/31` (`19.4%`) | `39/106` · `7/13` | `10/15` (`66.7%`) · `1` (`6.7%`) | `235.1 s` / `66.3 m` (`30.9`) |
| **Union: Qwen4 + NemoChonk** (`2` local models) | `17/17` | `89` unique loc. | `109/109` (`100%`) | `952` | **`9/13` (`69.2%`)** | **`65/106` (`61.3%`)** | **`19/31` (`61.3%`)** | **`83/106` (`78.3%`) · `13/13`** | — | `$0` (`73.6 m` seq.) |
| **Union: Qwen4 + NemoChonk + Glimmer 1.5** | `17/17` | `124` raw | `124/124` (`100%`) | `1,144` | **`10/13` (`76.9%`)** | **`66/106` (`62.3%`)** | **`20/31` (`64.5%`)** | `83/106` (`78.3%`) · `13/13` | — | `$0` (`139.9 m` seq.) |
| *Opus 5.5 `xhigh` (`Claude`)* | `17/17` | `78` | — | — | `9/13` (`4` exact) | `75/106` (`36` exact) | `31/31` | `87/106` · `11/13` | — | cloud |
| *GPT-6.2 Astra `med` (`Codex`)* | `17/17` | `333` | — | — | `13/13` (`13` exact) | `105/106` (`101` exact) | `31/31` | `105/106` · `13/13` | — | cloud |

*\*Qwen4 missed `review-044` to a stray `<tool_call>` before the synthesis retry guard was added; Muse Glimmer 1.5 failed synthesis on `review-078` and returned `{"findings": []}` on `8/17` PRs.*

**Key cross-model takeaways:**
- **NemoChonk-Nano-95B-A7B is a strong, distinct peer to Qwen4:** It hit `17/17` usable with `0` empty PRs, executed **`4×` more repo tool calls (`760` vs. `192`)**, was the only local model to raise multiple valid **outside-diff `newly_exposed` bugs (`3`)**, tied Qwen4 at **`51/106` (`48.1%`) `±25` `real` UB**, beat Qwen4 on **`same_file` (`81/106` / `12/13` vs. `65/106` / `11/13`)** and **precision (`56.4%` vs. `48.1%` `near_real`)**, at `2.7×` Qwen4's wall time (`53.9 m` vs. `19.7 m`).
- **Model diversity beats self-ensembling:** `Qwen4` and `NemoChonk` had low finding-level overlap (`20/89` matched pairs, **`22.5%` Jaccard / `36.7%` Dice**), with **`37` shared `real` locations + `14` Qwen4-only + `14` NemoChonk-only**. Their 2-model union jumped to **`65/106` (`61.3%`) `±25` `real` UB** and **`13/13` (`100%`) `same_file` required** — beating Qwen4's own 3-lens split (`50/106` in `53.6 m`) by **`+15` real locations**.
- **Muse-Glimmer-1.5-30B-8bit underperformed on both recall and long-context speed:** Even under oMLX Splash (where short prompts decode at `~251 tok/s`), long multi-turn discovery prompts slowed median decode to **`30.9 tok/s`** (`66.3 m` total), and the model returned empty finding arrays on **`8/17` PRs** (`19/106` `real` UB), contributing only `+1` real / `+1` required location on top of `Qwen4 + NemoChonk`.
- **Deferred large local candidate (`GLM 5.3 Flash`):** Direct loopback OpenAI support (`--direct-openai`) and `glm-5.3-flash` allowlisting were implemented and unit-tested (`60/60`), and tool calling was verified on `127.0.0.1:8000` (`ds4.c`, `100k` context). However, a `review-080` smoke test ran past `8 min` (vs. `54.8 s` on Qwen4) with `98.4 GiB` wired RAM / `0.89 GiB` free (`1.4 GiB` swap), so full GLM 5.3 Flash benchmarking is deferred until higher-memory hardware is available.

---

## 7. `Stage::Reading` (`one` → `Fix` vs. `open` → `Ask first`, `143` Findings / `27` Batches × 2 Passes)

To determine whether a local-model toggle in Tempest could also offload **`Stage::Reading`** (`$13.95–$21.56` across 17 PRs, `18–20%` of Claude spend), we replayed Tempest's exact verbatim `READING` prompt and placement rules (`one` → `fix`, `open` → `ask`) on **`Qwen4-35B-A3B-8bit`** (oMLX Splash, `effort=low`, `tool_tb=2048`, `final_tb=4096`, bounded read-only `base/` & `head/` tools, fixed-key JSON schema with `minItems` / `key.enum`) across the exact `143`-finding / `27`-batch / `16`-PR dev cohort from `live-results.json["reading"]` (2 passes, reversed batch order on Pass 2).

### 7.1 `Stage::Reading` Results (`common_n = 142` answered by all 5 Opus 5.5 `high` arms)

| Model & Arm | Usable | `Fix` (`one`) | `Ask` (`open`) | `real` kept in `Fix` (/86) | `req.` kept in `Fix` (/7) | `debatable` in `Fix` (/40) | `older` in `Fix` (/9) | `not_real` in `Fix` (/7) | Passage verified | Repeat identical | Opus `A`/`B` agree | Median batch / Cost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Opus 5.5 `high` (`reading-A`)** | `27/27` | `101` | `41` | **`77`** (`89.5%`) | **`6/7`** | `17` | `5` | `2` | — | **`92.3%`** *(A↔B)* | `92.3%` *(A↔B)* | `$13.99` |
| **Opus 5.5 `high` (`reading-B`)** | `27/27` | `98` | `44` | **`72`** (`83.7%`) | **`5/7`** | `17` | `5` | `4` | — | **`92.3%`** *(A↔B)* | `92.3%` *(A↔B)* | `$14.51` |
| **Opus 5.5 `high` (`blind-live`)** | `27/27` | `99` | `43` | `77` (`89.5%`) | `6/7` | `13` | `5` | `4` | — | `89.4%` *(b1↔b2)* | — | `$14.45` |
| **Opus 5.5 `high` (`scope-live`)** | `27/27` | `86` | `56` | `68` (`79.1%`) | `5/7` | `10` | `5` | `3` | — | — | — | `$15.34` |
| **Qwen4 `low` + tools (Pass 1)** | **`27/27`** | `31` | `111` | **`17`** (`19.8%`) | **`1/7`** | `8` | `3` | `3` | **`107/111`** (`96.4%`) | `74.7%` *(P1↔P2)* | `38.0%` / `41.5%` | `39.3 s` / `$0` |
| **Qwen4 `low` + tools (Pass 2, rev.)** | **`27/27`** | `23` | `119` | **`18`** (`20.9%`) | **`3/7`** | `1` | `1` | `3` | **`108/119`** (`90.8%`) | `74.7%` *(P1↔P2)* | `38.0%` / `40.1%` | `32.1 s` / `$0` |

### 7.2 Verdict on `Stage::Reading`

- **Flawless execution, decisive judgment failure:** The fixed-key tool harness ran with **`54/54` (`100%`) usability**, `0` contract violations, `0` truncations, `502` tool calls, `3.47M` KV-cached prompt tokens, and **`90.8%–96.4%` verbatim verified quotes** (`107/111` Pass 1, `108/119` Pass 2).
- **Massive over-deferral to `Ask first` (`open`):** Asked whether another reading of the request or repository docs could defend the existing code, `Qwen4` rationalized **`78%–84%` (`111–119/142`)** of findings into `Ask first`, gutting `Fix` from Opus's **`72–77/86` `real` bugs (`5–6/7` required)** down to **`17–18/86` (`1–3/7` required)**. Agreement with Opus `reading-A`/`reading-B` was only **`38.0%–41.5%`**, and Pass 1 ↔ Pass 2 repeat stability dropped to **`74.7%` (`106/142`)** vs. Opus's **`92.3%` (`131/142`)** (with `19` `real` bugs flipping between passes).
- **Clear toggle boundary:** **Do NOT offload `Stage::Reading` to local Qwen4.** A local-model toggle in Tempest should offload strictly **`Stage::Check` + `Stage::Harm`** (shifting **`~49%–58%` of Claude API spend** / **`~39%–53%` of total 2-provider spend** with Codex), keeping Discovery, `Stage::Pair`, `Stage::Reading`, and `second-opinion` on paid frontier models.

---

## 8. Harness & Engineering Lessons

1. **Why direct OpenAI read-only tools beat `pi --offline`:** Wrapping oMLX Splash in `pi` triggered oMLX's `thinking_default: true` without `reasoning_effort` or `thinking_budget`, causing `200–300 s` runaway `77k–121k` char reasoning loops and `2/6` usability (Eval 3). Calling `/v1/chat/completions` directly with explicit `reasoning_effort="low"`, `tool_thinking_budget=2048`, `final_thinking_budget=4096`, `max_tool_turns=4–6`, and `4` path-guarded read-only tools (`read_file`, `grep_code`, `list_files`, `diff_file`) kept reasoning concise and unlocked `2.5M–4.3M` KV-cached prompt tokens per benchmark.
2. **Preventing empty-array structured outputs after tool turns (`Stage::Check` vs. open-ended Discovery):**
   - In fixed-key **`Stage::Check`**, transitioning directly from `role: "tool"` into `response_format` JSON Schema without `minItems` caused Qwen4 to emit `{"findings":[]}` (`15` chars) on `2/60` batches (`v1`). Adding a post-tool user synthesis message plus `minItems = maxItems = len(expected_keys)` and `"key": {"enum": expected_keys}` brought multi-turn tool usability to **`60/60` (`100%`)**.
   - In open-ended **First-Pass Discovery** (where the true finding count is unknown, so `minItems` cannot be fixed), the exact same Splash `response_format` grammar collapsed **`28/34` PRs** to `{"findings":[]}` (`13` with zero reasoning, `15` even after burning `5k–15k` chars of reasoning). Simply turning off `response_format` while keeping `role: "tool"` messages in the history caused Qwen4 to keep emitting `<tool_call>` (`finish_reason="tool_calls"`, `content=""`) even with `tools=None`. **Flattening the inspected tool snippets into a clean single-turn tool-free synthesis prompt** (preserving the original diff prefix for KV cache reuse) solved both failure modes, raising discovery usability to **`33/34` (`97.1%`)** with `62/62` (`100%`) grounded findings.

---

## 9. Guardrails, Methodology & Reproducibility

- **Strictly dev-only:** All runs were restricted to verified dev cases (`data/eval-dev/reports/` allowlist + `refs/eval/<cid>/{base,head}` in `limitless-eval`, excluding `evals/`). Zero held-out cases or `cases.backup.json` were accessed.
- **Single-resident invariant:** Local oMLX runs verified `loaded_count == 1`, exact allowlisted model ID, `external_engine == "splash"`, port `8000` closed, and concurrency `1` before/after every call; models were unloaded (`loaded_count == 0`, `current_model_memory == 0`) immediately after each run.
- **Privacy & credential hygiene:** Raw prompts, code excerpts, and model replies are stored solely in `0o700`/`0o600` directories outside git (`~/tempest/change-review-local-models-runs/`). All exported JSONs passed `verify_no_private_leak`; `basalt_eval.py` reads credentials exclusively from `BASALT_API_KEY`.
- **Unit tests:** `60/60` unit tests pass (`1` skipped loopback-socket test) via `python3 -B -m unittest discover -s research/change-review-measurement/local-models -v`.

### Artifact index

- Runners & tests: [discovery_eval.py](discovery_eval.py), [test_discovery_eval.py](test_discovery_eval.py), [stage_check_eval.py](stage_check_eval.py), [test_stage_check_eval.py](test_stage_check_eval.py), [stage_reading_eval.py](stage_reading_eval.py), [test_stage_reading_eval.py](test_stage_reading_eval.py), [second_opinion_eval.py](second_opinion_eval.py), [test_second_opinion_eval.py](test_second_opinion_eval.py), [basalt_eval.py](basalt_eval.py), [test_basalt_eval.py](test_basalt_eval.py), [witness_eval.py](witness_eval.py), [test_witness_eval.py](test_witness_eval.py)
- Local benchmark JSON exports (gitignored per-machine outputs): `results-discovery-qwen4-8bit-splash-low-tools*.json`, `results-discovery-nemochonk-q4-low-tools-checklist-v2.json`, `results-discovery-muse-glimmer-1.5-30b-8bit-splash-low-tools-checklist-v2.json`, `results-stage-check-qwen4-8bit-splash-*.json`, `results-stage-reading-qwen4-8bit-splash-low-tools.json`, `results-stage-check-qwen4-mxfp8-basalt-*.json`, `results-second-opinion-qwen4-8bit-splash-low-tools*.json`, `results-witness-qwen4-8bit-splash-*.json`
