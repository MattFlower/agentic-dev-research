# Code review skill — backlog

*Sweep 2026-12-17: matched-comment cost metric (C47), read-before-you-claim grounding (C48), evidence notes on C24, C30, and C45. Opened 2026-12-17.*

*Draft 1, 2026-10-31.*

**How this is ranked.** By expected gain per unit of effort, where gain is judged blocking recall on real
escaped defects at an acceptable clean must-fix rate, and effort is build + eval cost (S ≈ ≤1 day,
M ≈ 2–5 days, L ≈ 1–3 weeks). Items with replicated measurements outrank items with only literature
support; literature only decides what to *try* first. The eval harness is first because nothing below can
be ranked honestly without it (Matt: "fix the eval first", Plan answers).

**Statuses.** `proposed` (not built or measured for this skill) · `testing` (being measured; qualifiers
say how far, e.g. "replicated on dev, held-out pending") · `shipped` (in the skill, with the eval run that
justified it) · `rejected` (measured or argued out — the *why* and the evidence stay so it's never retried
blindly). Qualifier `blocked on X` = can't be tested until X exists.

**Sources.** [Matt] = limitless repo (`L/` = `https://github.com/MattFlower/limitless/blob/fb48dbc76fc6424787e4a1909a602d280ad8b522/`)
or Matt's attached docs (Report = *Fix the ruler, then widen the search*; Plan = *Review stage plan* draft 1
10-29; RESULTS = Phase 0 RESULTS 10-29; Escapes-dev = 10-31 run; Notes = working notes; Rubric = approved
labelling rubric 10-30). External links are in [report.md](report.md).

**Built since this file was drafted.** Tempest's Change Review and accelerate's `change-review`
skill shipped several items below; see "Shipped" at the end and
[What is already built and measured](report.md#what-is-already-built-and-measured-read-before-a-sweep).
Item bodies are not edited for this.

**Name clash warning.** Report "Options A–G" and Plan arms T0–T9/G are *proposals*. Phase 0 eval arms
"D", "E", "F" are different things: D = union of two adversarial samples, E = trace finder, F = AGENTS.md
checklist. This file always writes "Option D" vs "arm D".

Numbers are judged blocking recall (two-judge matcher) vs production unless stated; escapes-dev = 80 untuned
defects, k=2 (eval-mvw0y6v31sec2vc1agx2t1; cheap arms eval-mvvv3pum0kriw040gi0x29).

---

## A. v1 build choices (ranked)

### 1. Eval harness on real diffs with known bugs — `proposed`, cost M
- **Idea:** runner that executes the skill headless in Claude Code and Codex on snapshot repos built from a
  slice of limitless escapes-dev (51 cases / 80 gold) + 16 audited dev clean cases, scores with a port of
  limitless's two-judge matcher, reports recall + clean must-fix rate with Wilson CIs, A/A drift, paired
  PR-clustered bootstrap. Plus a small non-limitless corpus (15–25 Rubric-labelled escapes from Matt's other
  repos, or ReviewBench's 25-task test set) for generalisation.
- **Source:** [Matt] `L/docs/EVALS.md`, `L/evals/review/cases.json`, `L/evals/review/LABELS.md`,
  `L/src/evals/judge.ts` (#1059), RESULTS (judge validation), Plan Phase 0–1; ReviewBench repo.
- **Why it helps:** every other item is a guess without it; ±5-line scoring misattributes ~20% of credits
  (Notes credited audit).
- **Test:** validate the ported judge on ~50 hand-checked pairs (target ≥90% agreement, like limitless's
  93–97%); A/A on production-equivalent arm shows drift < effect sizes we care about.
- **Note:** keep escapes-heldout (57 / 103) untouched for limitless's decision run.
- **Note:** RTLReviewBench RQ2 ([arXiv 2611.21678](https://arxiv.org/abs/2611.21678);
  [report.md](report.md) §2.4): synthetic mutants make reviewers look safer than real bugs on the
  same designs. Keep this harness on real escaped defects, and treat seeded cases as plumbing
  checks only.
- **Note:** RegBench-Py (ORION, arXiv 2610.35223; 154 verified real-world Python PRs) is a possible
  secondary corpus. ⚠️ Python, while the main slice is TypeScript. ORION is **also relevant to
  limitless** (Option A / T5); see item 11.
- **Addendum — C19** (section C, ahead of the other S eval checks): plumbing checks that ship with
  this harness. Merge-base diffs, a per-stage retention ledger, a failed run that is not a clean
  result, and one seeded red case. Cost S. A silent wrong diff or an empty-on-failure corrupts
  recall and the clean must-fix rate for every later item.
- **Evidence note (2026-12-09 sweep), not a new item.** Qodo, "How Much Should a Code
  Reviewer Say? Qodo on GitHub's ReviewBench"
  ([post](https://www.qodo.ai/blog/how-much-should-a-code-reviewer-say-qodo-on-githubs-reviewbench/),
  Uzi Smadja, Dec 8, 2026; [report.md](report.md) §2.4). Local runs with ReviewBench's own
  judge. A report-everything config (~27 entries/PR vs default ~6) scored high-severity
  grounded F1 86.4 against the top leaderboard row 83.0. Repeating each finding on every
  affected file (~10 extra entries/PR) drove the lead: with one entry per finding the same
  reviews scored 80.3 / 74.7 / 62.9 (high / high+medium / all), below the top row in every
  view. Round-to-round spread was about 5 points on high severity (84.6, 84.7, 89.9). They
  tuned on all 219 public PRs, including the 25-PR test split. For this harness, score per
  logical issue (dedupe repeated instances), print findings-per-PR next to recall, and treat
  a single-run delta under about 5 points as noise, consistent with the 2026-11-18 note
  above. Anthropic's Code Review "gives feedback on the pattern, instead of on every instance
  of it"
  ([post](https://claude.dev/blog/our-prs-doubled-every-45-days/)); a matcher that requires
  one entry per affected file would penalize that. ⚠️ Vendor, self-run, not leaderboard
  entries.
- **Evidence note (2026-12-09 sweep), not a new item.** Mohamed Hegazy, "Our PRs doubled
  every 45 days. Here's how code review kept up."
  ([post](https://claude.dev/blog/our-prs-doubled-every-45-days/), claude.dev, Dec 8, 2026;
  [report.md](report.md) §2.3). They abandoned review comments as eval ground truth
  (subjective, inconsistent, not exhaustive) and built the eval from 12 months of outcomes:
  user-impacting incidents traced to changes, trending public issues, all reverts,
  fix-forwards, and failed CLI canary promotions. By the end of September, Code Review
  caught "close to 80%" of real incidents in that eval (their own suite, unpublished). That
  supports this harness's outcome-based gold rubric. ⚠️ Vendor's own numbers about products
  it sells, confounded with other process changes, eval set not published. **Also relevant
  to limitless.**

### 2. Core reviewer: adversarial prompt × 2 independent samples at high effort, unioned — `testing (held-out passed and live in limitless at medium effort; accelerate eval pending)`, cost S
- **Idea:** v1 default per [design-v1.md](design-v1.md) §3, prompt from [notes/adversarial-prompt.md](notes/adversarial-prompt.md) (`L/src/pipeline/prompts.ts` l.482/561).
- **Source:** [Matt] Escapes-dev: arm D 36.2% vs prod 16.9% (+19.4), p50 3.2 min, $0.39; Phase 0 dev +15.8,
  held-out +14.4 (33.0 vs 18.6); pool-gold combined +15.7. External: Bugbot (aggressive agentic prompt),
  SWR-Bench (aggregation). [VB] Brokk's parallel same-reviewer passes are external corroboration of
  multi-sample union and the Terra cost lever, not a new measurement
  ([post](https://blog.brokk.ai/youre-paying-too-much-for-code-review/), 2026-11-03).
- **Why:** largest replicated gain of anything tried.
- **Cost of it:** doubles true held-out clean blocks (4/20 vs 2/20, RESULTS 0b) → must-fix gate (item 4) is
  part of this choice, not optional.
- **Update 2026-11-06:** limitless adopted this on 11-01 with Sol 6.1@medium: paired held-out +11.7 pts
  (one-sided 95% lower bound +5.3), 2/18 clean false blocks. In production (49 reviews) p50 went from 63 s to
  77 s and median cost about doubled; request-changes rate held at about 30%.
- **Test:** accelerate eval in both runtimes.
- **2026-12-01 sweep:** GitHub's same-model 1 − (1 − p)^n framing matches this union of two, and they
  report diminishing returns after 3 runs
  ([post](https://github.blog/ai-and-ml/github-copilot/more-agents-fewer-blind-spots-inside-github-copilot-code-review/)).
  That matches the rejection of a third same-model sample in section B (union of three). Item 9
  rejected a different third sample, the trust-boundary pass.

- **Note:** C30 runs low / medium / high on the v1 eval before this "high effort" default freezes
  ([report.md](report.md) §2.4).
- **Evidence note (2026-12-08), not a new item.** v2 of
  [arXiv 2611.33639](https://arxiv.org/abs/2611.33639) (updated 2026-12-06;
  [report.md](report.md) §2.4; C30). Effort helps only up to a point, and no setting was a
  reliable gate: Opus 5.5 at high still accepted 41% of wrong patches; high was not shown
  better than medium; max caught no more than high; medium cost about 20% less than high,
  short of the preregistered 30%, and narrowly failed non-inferiority against high. Families
  differ in tendency more than in rank. Claude is lenient but precise; Gemini and GPT are
  strict but trigger-happy (Gemini 4 Neon at high accepted 10% of wrong patches but rejected
  33% of correct ones). That split supports measuring the clean-PR false-reject rate per
  family before choosing a cross-vendor union. **Also relevant to limitless** (it runs at
  medium effort).

### 3. Rule-guided severity (consequence × trigger → deterministic mapping) — `proposed`, cost S
- **Idea:** finder emits `consequence` + `trigger` + scenario; script maps to severity using the Rubric line
  (generalised; [design-v1.md](design-v1.md) §5). Model's own severity ignored for tiering. = Plan arm **G**.
- **Source:** [Matt] Rubric; Notes e2 (rater v2 13/20 = 65% vs Matt's blind validation, v3 18/20); Notes e8
  (20/22 clean-block claims real but minor/major split by vendor); Notes e10 (finder-prompt calibration null).
- **Why:** clean-case blocks are mostly real-but-minor issues rated major; detection isn't the problem there.
- **Test:** clean must-fix rate with vs without mapping at equal recall; agreement of mapped severity with
  gold severity on escapes-dev.

### 4. Two-tier channel with semantic dedupe (must-fix only if witnessed or corroborated) — `proposed (blocked on semantic dedupe)`, cost M
- **Idea:** dedupe the two samples with the judge's SAME rule; must-fix only if a failing command/test was
  observed or both samples report it at major+; rest are comments. = Report **Option B** / Plan **T4** (minus
  mixed models).
- **Source:** [Matt] RESULTS 0c: agreement gating replayed at ~0–1% recall because the ±5 merge never records
  agreement — not rejected, blocked on dedupe; Report (Beyond Consensus, CMU witness study).
- **Note:** CIVER ([2610.36010](https://arxiv.org/abs/2610.36010)) is an external witness-shaped
  verification idea (targeted repair flips the score; unrelated edits do not). Not a replacement for
  semantic dedupe. See item 13.
- **Why:** the only proposal that targets D's false-block cost directly.
- **Test:** dedupe accuracy vs hand pairs; recall of must-fix tier vs arm D's any-blocker rule; clean must-fix
  rate (target ≤ production's).

### 5. Packaging: distinct name, explicit invocation, both runtimes — `proposed`, cost S
- **Idea:** `skills/quality-review/` with `agents/openai.yaml`; not named `code-review`; runtime-neutral effort
  and sampling text. **our own idea**, constrained by docs.
- **Source:** Claude Code skills docs (same-name skill replaces bundled command); Codex build-skills docs.
- **Test:** install via plugin in Claude Code and via `.agents/skills` in Codex; both invoke and produce
  schema-valid JSON on one fixture.
- **Note 2026-11-24 (Orus):** Claude broke the JSON contract on about 6% of step attempts vs 0.1%
  for their earlier OpenAI setup; fixed by making the contract a tool with deterministic checks
  and letting the model repair while it has context
  ([post](https://backstage.orus.eu/code-review-at-orus/)).

### 6. Hide author self-assessment; gate results authoritative — `proposed`, cost S
- **Source:** [Matt] `L/src/pipeline/prompts.ts` (implementer report omittable; "author framing lowers defect
  detection"; l.640 gate rules), `L/docs/research/08-code-review.md`; CRBugBench (misleading PR descriptions).
- **Test:** A/B on the eval with PR description included vs summarised to requirements only.
- **Note 2026-11-24 (Orus):** In an early test on ten PRs where a teammate had requested changes,
  the reviewer would have approved seven, because a well-written PR description explained the
  design choice and the reviewer accepted it. Their fix keeps the description but instructs that
  "Those reasons are claims, not evidence that the choice is right" and treats all repo/PR text
  as untrusted material. Test that as an alternative arm alongside "summarise to requirements
  only". N=10, one company. **Also relevant to limitless.**
  ([post](https://backstage.orus.eu/code-review-at-orus/)).

### 7. Out-of-diff impact pack (deterministic) — `rejected on stored data, not built`, cost M
- = Report **Option F** / Plan **T8**. 13/30 production misses needed files outside the diff
  (`L/docs/research/14-review-strength.md`); CRBugBench: out-of-diff bugs harder. Cheap and short by design
  (SWE-PRBench: dumped context degrades). One concrete shape is AST impact analysis feeding oracle
  synthesis (ORION, arXiv 2610.35223). Distinct from trace finder (arm E, +1.1/+3.4).
- **Note:** KG-AST's call-graph/change-radius slice is one cheap shape
  ([2611.06950](https://arxiv.org/abs/2611.06950)): measured +6 pp exact-find overall (26→32) and
  +14 pp when the fix stays in touched methods, but **no help** on out-of-diff fixes — so A7 must
  go beyond callers/callees of changed methods for the hard case. ⚠️ thin (single paper, SZZ, AI
  judges).
- **Test:** recall on the out-of-diff subset of escapes-dev.
- **Result 2026-11-06 (no paid run):** the 13/30 figure does not describe what the union of two still misses.
  Of the 45 escapes-dev defects union D never caught, 3 sit in files outside the diff, 36 sit within 3 lines of
  a changed line, and only 5 fix commits edited a source file outside the diff. Limits: this shows where the
  defect and fix live, not which files a reviewer had to read to see it, and it covers one repo's dev split.
  Reopen if a corpus shows misses that depend on unread files.

### 8. Acceptance claims from the request — `proposed`, cost S–M
- = Report **Option E** / Plan **T7**. Spec-mismatch 0/6 (research/14); Rubric Q3 makes unmet explicit
  requirements gold. Literature: Otter, e-Otter++, Issue2Test; caution from requirement-conformance
  overcorrection (2603.00539) and Notes e10 (Out-of-scope misread).
- **Test:** recall on spec-mismatch defects; clean must-fix rate (overcorrection risk).
- **Evidence note (2026-12-10 sweep), not a new item.** Alejandro Rizzo, "Our AI Reviewer was
  missing bugs that mattered. So we rebuilt it."
  ([post](https://blog.codacy.com/our-ai-reviewer-was-missing-bugs-that-mattered-so-we-rebuilt-it),
  Codacy, Dec 9, 2026; [report.md](report.md) §2.4). On 30 of their own merged PRs, with 24
  problems a Codacy engineer had caught, the old reviewer found none. About a third of those
  misses were team conventions nobody had written down. Almost half needed to know what the
  change was meant to do, or how the code around it worked. On the later 50-PR bench, nearly
  every other gain, after matching the model to the step (C27), came from giving the reviewer
  what a human already knows: the ticket, and code outside the diff. ⚠️ Vendor. No
  per-ablation numbers.

### 9. Trust-boundary attack pass — `rejected as a third added sample (limitless dev screen)`, cost M
- = Report **Option D** / Plan **T6**. Security 0/12 (research/14); redaction gaps 5 of 47 pilot findings
  (Rubric Q5). SecPRBench (68% of missed security bugs = right file, wrong mechanism; union of 8 agents),
  Defending Code harness, AIxCC SoK, CyberGym (repeated attempts) — per Report.
- **Test:** recall on security/redaction subset; must not filter other findings.
- The security lens (item 10) is this pass inside `quality-review`, not a second copy of the evidence above.
- **Result 2026-11-06 (lab screen p10, Sol 6.1@medium, one sample, 51 escapes-dev + 16 dev clean, k=2):** union D
  plus the pass reached 62/160 vs D 58/160, +2.5 pts against a pre-registered +5 bar (one-sided lower +0.6).
  Alone it found 22/160 overall, 16/52 security against D's 17, with 0/32 clean blocks. D plus the pass found
  21/52 security and no new non-security defects. A security focus finds much the same security defects as
  the union, so it adds little on top. Item 10's single lens is untested as a replacement for a sample: the
  same screen scored one adversarial sample plus the pass at 53/160, 3.1 pts below D. Caveat: the prompt was
  written after reading the missed defects, so even this gain is dev-influenced. Held-out not spent. A third plain
  adversarial sample gained +5.1 post hoc, so this focused sample did worse than simply sampling again.

### 10. Security lens inside quality-review — `proposed`, cost M
- **Idea:** security review is a second lens of the one `quality-review` skill, built on the trust-boundary
  attack pass (item 9). Not a separate skill, and not a restatement of item 9.
- **Source:** Matt's decision 2026-10-31 + the existing trust-boundary/security evidence already cited in
  this backlog.
- **Test:** security-slice recall on the eval (SecBench.js-style cases already cited) without raising
  clean-case false blocks.
- **Evidence note (2026-11-30), not a new item.** Four commercial reviewers on one repo mostly
  flagged different lines ([report.md](report.md) §2.2). That records overlap, not security
  recall, and it does not show that a second reviewer catches more real bugs. Full note on C2.

- **Evidence note (2026-11-26), not a new item.** CyberDual
  ([arXiv 2610.34435](https://arxiv.org/abs/2610.34435); Yang, Lee et al.; submitted 2026-10-25;
  not previously in this repo). Attacker agents hide an exploitable bug in real maintenance
  work, and execution of the PoC decides. Three agentic reviewers caught 85–91% of 1,088 valid
  attacks. When the bug is spread over real upstream commits, about 1 in 6 attack slots still
  ends with a working exploit. When Claude reviewers miss they mostly approve; GPT-6-Sol mostly
  repairs the wrong code. A reviewer from a second vendor catches about two thirds of a Claude
  reviewer's misses, which supports a cross-vendor union for this lens specifically. Also
  relevant to limitless. [report.md](report.md) §2.5.

- **Evidence note (2026-12-10 sweep), not a new item.** Cloudflare's unit reviewer makes two
  passes: one following the code that is there, and one looking for the checks that should be
  there and are not
  ([post](https://blog.cloudflare.com/new-security-audit-skill/), Dan Jones, Dec 9, 2026;
  [report.md](report.md) §2.5). That second pass corroborates C38 (open
  [PR #61](https://github.com/MattFlower/agentic-dev-research/pull/61); that item's text is not
  edited here). A separate checker has to establish who controls the input, what happens if
  that input is controlled, and what other prerequisites have to be true, and it may answer
  "unclear". Two weaknesses that join up are reported as one chain, rated by what the chain
  reaches. Run twice on the same code, the two runs agreed on nearly 90% of the known bugs
  they found. The next-most consistent open-source tool they tested managed roughly 50%.
  Blind on 10 fixed bugs from 10 of their own repos, never tuned on those bugs, one run found 7,
  the critical
  part of an 8th, and missed 2, both in third-party library code it did not read. That run
  cost $190 across the 10 repos. ⚠️ Vendor, self-reported. The diff-review benchmark is C39.

- **Evidence note (2026-12-04), not a new item.** VeilPRBench
  ([arXiv 2612.05271](https://arxiv.org/abs/2612.05271); [report.md](report.md) §2.5; C35).
  Generic security guidance raised attack blocking 29.2% → 50.7%. Weakness-specific
  guidance added +4.3 pp (CI includes 0) for another -4.1 pp benign acceptance. Status
  unchanged.

- **Evidence note (2026-12-09), not a new item.** SteelYourHeart
  ([arXiv 2612.05531](https://arxiv.org/abs/2612.05531); [report.md](report.md) §2.5; C38).
  When a diff adds or relies on a guard, ask how it could be bypassed, and score the
  explanation against the reference bypass. In detection, explanation-matched rates are
  36.4–71.3%; verdict-only scoring inflates them by 7.7–23.6 points. Status unchanged.

### 11. PR-specific brief + mutation check (oracle replica) — `proposed`, cost M–L
- = Report **Option A** / Plan **T5**. "Gold comes from a procedure, not a better model" (Report; Notes).
  Mutation check alone is deterministic and cheap where the PR adds tests.
- **Source:** ORION, [arXiv 2610.35223](https://arxiv.org/abs/2610.35223) — execution as a finder
  (PR intent, AST impact, function-level behavioral oracles, differential tests), not a filter.
  ⚠️ Python-only, single paper, baselines' configuration unknown. **also relevant to limitless**
  (Option A / T5).
- **Test:** recall vs core; time budget (<20 min typical, Plan answers).
- **Evidence note (2026-12-02 sweep), not a new item.** FineCR,
  [arXiv 2612.01019](https://arxiv.org/abs/2612.01019) — 500 manually verified review
  comments from 240 real PRs (10 SWE-bench Python repos, 349 instances). GPT-5.6 Luna,
  Qwen3-Coder-30B-A3B and Qwen3.5-9B raised every reviewer issue in 45.8% / 25.8% / 26.4%
  of instances, but their patches resolving those comments were judged correct in 86.0% /
  57.3% / 46.4%. Across criteria the models ask for tests most often but rarely notice that
  existing tests do not verify the intended behaviour. This supports making the test-adequacy
  question deterministic (the mutation check: revert the source diff, the PR's tests must
  fail) rather than relying on the reviewer prompt to notice it. ⚠️ LLM-as-judge scoring
  (an issue-level LLM-as-a-Judge for raising issues; RRSJ for the patch), Python only, no
  mutation arm tested. **Also relevant to limitless** (its mutation check).
  [report.md](report.md) §2.5.
- **Evidence note (2026-12-07 sweep), not a new item.** C36
  ([report.md](report.md) §2.5): the informed-vs-blind gap supports supplying
  invariants in the brief (the post says 20–21 of 21 were found when the invariant
  was provided, and blind is the hard part).
- **Evidence note (2026-12-10 sweep), not a new item.** The same Codacy post as item 8
  ([report.md](report.md) §2.4). Nearly every other gain on their 50-PR bench came from the
  ticket and from code outside the diff. That is this brief's job: requirements as checkable
  claims, plus the callers. ⚠️ Vendor. No per-ablation numbers.

---

## B. Existing limitless work (status as of 2026-10-31)

| Item | What | Evidence | Status for accelerate |
|---|---|---|---|
| T0 | production sol@medium, standard prompt | escapes-dev 16.9%; Phase 0 dev 31.6, held-out 18.6; clean 2/32 dev | baseline arm |
| T1 | sol-6.1@high, standard prompt | escapes-dev 30.6% (+13.8), $0.35, 3.7 min; Phase 0 +10.2; pool +10.6; clean 3/8 (Phase 0) | `testing (replicated on dev, held-out pending)` — runtime-neutral form = "highest effort" |
| T3 / arm E3 | adversarial prompt, single sample | escapes-dev 28.5% (+11.6), $0.20; Phase 0 +17.4; held-out +7.0; pool +11.4 | `testing (replicated on dev, held-out pending)` — in v1 core |
| arm D | union of 2 adversarial samples | escapes-dev 36.2% (+19.4); held-out +14.4; paired held-out at adoption +11.7, 2/18 clean; true clean 4/20 vs 2/20 | `testing (live in limitless since 2026-11-01; accelerate eval pending)` — v1 core, needs item 4 |
| T9 | cheap Terra-6.1 adversarial | 28.7% (+11.9), $0.03, 0.5 min; ×2 union 36.9%; clean 6/32, union 8/32 (Notes e7) | `testing (replicated on dev, held-out pending)` — Codex-only model; cost lever |
| — | third adversarial sample (union of three) | post hoc on stored runs: +5.1. Live lab screen p12 (2026-11-07): 61/160 vs union of two 58/160, +1.9 vs a +5 bar, one-sided lower −2.5; 0/30 clean blocks outside review-082; p50 324 s vs 190 s, cost +29% at the median. Per-sample quality matched the stored run (21.5% vs 21.9% location recall), so the post-hoc estimate was optimistic | `rejected` at this bar — the extra sample adds about 2–4 points |
| T9 | luna@medium | 2.5% / 4.4% | `rejected` — not viable |
| T9 | haiku-5.5@high | partial 6/26, 4/23; 17/32 over 20 min; 5 errors | `rejected` for now — latency/reliability |
| T2 / Option C | coverage prompt + per-file ledger | Terra arm V2 "thorough": 33.8%, clean 7/32 (Notes e7); CRBugBench +5–6 top-5 recall for GPT family; Sol lab screen p11 (2026-11-06): union of two 33/80 vs adversarial 30/80, +3.8 vs a +5 bar, one-sided lower −2.8, 0/15 clean pairs outside review-082, 1.47 vs 1.63 findings per trial | prompt `rejected` on Sol at this bar; ledger never built — the prompt did not raise finding count |
| V3 | caller + deleted-invariant tracing prompt | 30.6%, clean 7/32 (Notes e7) | `proposed`, low priority |
| T4 / Option B | mixed-model union + two-tier block | two-tier blocked on dedupe (RESULTS 0c); Sol ∪ Opus +5–9 | split: two-tier = item A4; mixed union = item C2 |
| T5 / Option A | oracle replica | Report | item A11 |
| T6 / Option D | attack pass | p10 dev screen +2.5 on top of union, 0/32 clean | item A9, `rejected` as a third sample; security lens = item A10 |
| T7 / Option E | acceptance tests | Report | item A8 |
| T8 / Option F | impact pack | 5 of 45 union misses had fixes outside the diff | item A7, `rejected` on stored data |
| G | deterministic severity, stop parking majors | Rubric; Notes e2/e8/e10 | item A3 |
| arm F | AGENTS.md per-item checklist | +14.6 on its own 33-case cohort (19/48 vs 12/48); #553 +6.3 on ±5, not adopted | `proposed — tension flagged for Matt`: conflicts with the "no long checklists" Don't; unresolved |
| — | specialist panel (Sol@medium verifier) | ~41.6% partial, clean 13/32 (Notes e7) | `proposed`, low — highest recall, worst clean |
| — | finder-prompt severity calibration | null: 30.0% / 6/32 vs 28.7% / 6/32 (eval-mvx3koae1kebh1d07r3w9f) | `rejected` (see below) |
| — | rubric in the verifier's severity scale | untried (Notes e10) | `proposed` |

---

## C. Post-v1 improvements

*2026-12-10 sweep.* Sits above the 2026-12-03 block. Open PR #61 inserts C38 after C37 and edits
other lines in this file; those additions are not edited here.

39. **Cloudflare diff-review security benchmark as the security-lens eval set** — `proposed`,
    cost M. **Also relevant to limitless** (security recall 0/12, [report.md](report.md) §1.2).
    Depends on item 10 and does not replace it. Ranks high in section C, with C35 and with C38
    (open [PR #61](https://github.com/MattFlower/agentic-dev-research/pull/61); that item is not
    edited here), just behind C20, and ahead of C29. C29 is thin and needs an organisation's own
    confirmed vulnerabilities. C35 is the same paired measurement (recall and false alarms
    together) at cost M, and its dataset may not be public. This set is public, labelled, and
    MIT-licensed, with a dev/test split, so the lens can be scored without waiting on a data
    release. Behind the harness (item 1, C19) and the S eval checks (C9–C10). Ahead of C11 and
    C16.
    - **Idea:** When the security lens (item 10) is built, score it on Cloudflare's diff-review
      benchmark against a plain control prompt. Tune on the dev split only.
    - **Source:** Dan Jones, "Open-sourcing the new security-audit skill: Built from the bugs we
      found and the ones we missed"
      ([post](https://blog.cloudflare.com/new-security-audit-skill/), Cloudflare blog, Dec 9,
      2026) and the bench
      [README](https://github.com/cloudflare/security-audit-skill/blob/main/bench/README.md).
      451 cases from 90 public security advisories across 90 open-source projects. The repo is
      MIT-licensed. Kinds that expect a finding: `intro` (the commit that introduced the
      vulnerability), `regress` (the fix commit, reversed), `added` (the file that holds the
      weakness is new, in its vulnerable form). Kinds that expect no finding: `fix`, `benign`
      (an ordinary commit in the same files or area), `added-fixed`. `intro`, `regress`, and
      `added` each have a `truth` block (summary, mechanism, locations, what a finding must
      identify). Every case of one advisory shares a `group`, and the split is by group into
      dev and test: change the skill on dev numbers, and read test numbers only to confirm a
      decision. A `regress` change removes a control, and a removed control is easy to see, so
      compare arms on `intro` and `added`. Arms include `control` (a plain one-paragraph review
      prompt, same tools and output format, no skill) and reasoning-effort arms (`ci-low`,
      `ci-medium`, `ci-high`, plus threat-model variants). `judge.py` grades findings of
      vulnerable cases against the truth. `later.py` checks findings against later commits of
      the upstream repository. The skill used to ship a lenses file and pattern signals; the
      bench showed no effect of either and both were removed (the caution is on C21 and the
      long-checklist rejection). Opened 2026-12-10. [report.md](report.md) §2.5.
    - **Why:** Measures both security recall and false alarms on clean changes, in diff-review
      mode. This harness does not yet have that for the security lens. The cases are real
      advisory diffs with a written truth block, which matches the rubric's need for real,
      reproducible gold.
    - **Test:** Run the security lens and a plain control prompt on the dev split. Recall on
      `intro` and `added`. False alarms on `fix`, `benign`, and `added-fixed`. At least two
      runs (k≥2). Report per-kind rates and cost. Only then consider the test split. Do not
      contaminate escapes-heldout.
    - **Caveats:** ⚠️ Vendor-built. Advisory-derived and public, so the C34 answer-lookup guard
      applies: no web or git-history access to the fix. Case-level labels may not meet our
      major/blocker bar.

40. **"Find something else" follow-up passes for the bug lens** — `proposed`, cost S.
    **Also relevant to limitless.**
    Ranks low-to-mid in section C, with C37. Cost is S. The evidence is thin: one vendor's
    intuition, and no numbers published. It is a cheap alternative to another independent
    same-model sample. GitHub found same-model reruns plateau after 3 (item 2 and C2, already
    in this file): some bugs stay hard for a given model. That plateau is measured. This
    sequential exclude-known pass has no published numbers, so it stays behind the measured
    union (item 2, C1, C2), the harness (item 1), the S eval checks (C9–C10), C20, and C30.
    - **Idea:** On the first review only, run up to three fresh bug-lens calls in sequence.
      Each call is told the earlier findings and asked to find something else. Asking one call
      to go deeper is the version they already tried, and it did not help.
    - **Source:** Kesha, "From AI code review to PR approval at Fin"
      ([post](https://ideas.fin.ai/p/from-ai-code-review-to-pr-approval), Dec 3, 2026). Their
      single-turn logic-correctness reviewer scored well on evals but missed additional issues
      when several were present in the same PR. A prompt change to force it deeper was not
      effective. Their intuition is that once it finds 1–2 glaring issues it anchors on them.
      They settled on up to three fresh agentic calls, one after another, each told the
      findings already identified and asked to find something else. Because of cost and
      latency, that thorough mode runs only on the first review. No numbers published. Opened
      2026-12-10. [report.md](report.md) §2.2.
    - **Why:** Targets multi-defect PRs. An independent same-model rerun tends to rediscover
      the bugs that model already finds easily.
    - **Test:** On multi-gold PRs, compare k independent runs with k sequential exclude-known
      runs at equal cost. Report recall on the 2nd-and-later defects, and false alarms. Do not
      contaminate escapes-heldout.
    - **Evidence:** ⚠️ Thin. One company. Intuition, not a measured lift. No numbers published.
      On Codacy's 50-PR bench, a second pass that double-checked every finding already made
      added cost and time without improving results (same sweep, C30;
      [report.md](report.md) §2.4). This pass asks for a different defect. That is a different
      check.

*2026-12-03 sweep.*

34. **Answer-lookup guard for public-PR eval runs** — `proposed`, cost S.
    **Also relevant to limitless** (its evals also replay public PRs).
    Ranks high in section C. Cost S, and it protects every other eval result: a
    reviewer that finds the later fix inflates recall on every arm. It sits with
    the harness (item 1), ahead of C20, C35, and the reviewer changes.
    - **Idea:** When an eval replays a public diff, scan the trace and the
      checkout for a lookup of the answer, and score that review zero.
    - **Source:** [Capy, Frontier Review](https://capy.ai/research/frontier-review)
      (Bing Yu Yap and Justin Sun; Capy Research; vendor benchmark, December 2026;
      announcement
      [status](https://x.com/capydotai/status/2128210896514376031), Dec 2, 2026).
      Reviewers ran with a repo checkout, git, search and web tools on 60 public
      merged PRs. Capy scanned every trace for searches or fetches of the upstream
      PR or the fix commit and scored such reviews zero. Across 100 runs, 106
      PR-reviews in 35 runs scored zero: 88 for answer lookups, 18 for no
      submitted review. Opened 2026-12-03. [report.md](report.md) §2.4.
    - **Why:** Our eval replays real public diffs through Claude Code and Codex,
      which have web and git access. A reviewer that finds the later fix commit
      or the PR discussion inflates recall.
    - **Test:** Add a trace scan to the eval harness (fetched URLs, and gh or git
      commands that touch the upstream PR number, the fix SHA, or later commits).
      Also check the checkout contains no commits after the reviewed SHA. Run on
      the existing gold set, report the lookup rate per arm, and score lookups as
      zero. Bar: the harness flags a planted lookup in a seeded trace; report the
      rate.
    - **Evidence:** moderate for the risk (one vendor's measured rate, 88 lookups
      over ~6,000 PR-reviews). The exact harness check is **our own idea**.

*2026-12-11 sweep.* Sits with C34. Open PR
[#61](https://github.com/MattFlower/agentic-dev-research/pull/61) inserts C38 after C37.
Open PR [#63](https://github.com/MattFlower/agentic-dev-research/pull/63) inserts C39 and
C40 above the 2026-12-03 block. Those items are not edited here.

41. **Asymmetric audit of external comment-gold keys** — `proposed`, cost S–M.
    **Also relevant to limitless.**
    Ranks high in section C, in the eval-integrity band, with C34 (answer-lookup guard).
    Cost is S–M, and it protects every external-benchmark result: an unaudited
    comment-gold key punishes a real find and rewards agreeing with wrong gold, so a
    precision ranking across tools can be wrong. It sits with the harness (item 1). C34
    stops a reviewer from looking up the later fix; this checks the key those runs are
    scored against.
    - **Idea:** Before trusting precision or recall on any external comment-gold benchmark
      (Martian Code Review Bench is the one we cite), audit the reviewer's unmatched
      findings and the gold comments it never reported. The rules are asymmetric and blind.
      A finding is added to the key only if a separate session, given just the code plus a
      one-sentence description, confirms it independently. A gold comment is removed only
      if two blind checkers agree; a disagreement keeps the comment. Keep the corrections
      in our own repo and score both keys side by side. Never edit the upstream benchmark
      files.
    - **Source:** Jerrod Blavos, "Evaluating your answer key"
      ([post](https://www.ode.com/engineering/evaluating-your-answer-key), ode.com
      engineering, Dec 8, 2026). Martian's 50-PR benchmark, Claude Sonnet as the reviewer
      and Claude Opus as the judge: 143 findings, 75 matched a golden comment, 68 matched
      nothing. A few of the 75 matched more than one golden comment, so the benchmark
      counts 81 matches against 68 misses, which is the 54.4% precision. Recall was 51.3%.
      He graded the 68 unmatched with help from Claude Opus and Fable: 49 real defects the
      key leaves out, 9 the same defect as a golden comment that the judge missed, 10
      noise. Of the 49, 6 failed blind confirmation. Two blind checkers flagged 16 removal
      candidates and disagreed on 5, which stayed. The audit added 43 defects, removed 10
      golden comments, and recategorised 1. He did not edit the benchmark files; the
      corrections live in his repo, and he scores both keys. One wrong golden comment, on
      a Sentry pull request, says Python `hash()` of a tuple of ints is non-deterministic
      across processes. It is not: only `str` and `bytes` are seeded. With the reviewer
      unchanged, precision went from 54.4% to 83.2% and recall from 51.3% to 65.3%.
      Opened 2026-12-11. [report.md](report.md) §2.4.
    - **Why:** The rubric already demands real-at-commit gold settled by running the code
      ([design-v1.md](design-v1.md) §7; the labelling rubric's reproduction field). External
      comment-gold benchmarks we compare against do not. Unaudited keys punish real finds
      and reward agreeing with wrong gold, so precision rankings across tools can be wrong.
      Ties to the Martian Code Review Bench and to C16 (CodeReviewBench, a re-labelled
      subset of those PRs), and to the label-error notes in [report.md](report.md) §2.4.
    - **Test:** On the first external-benchmark run, audit unmatched findings with the
      asymmetric rule. Report the score under both keys. Accept the item if the corrected
      key changes precision by more than the run-to-run noise floor, or changes the arm
      ranking.
    - **Caveats:** ⚠️ Single practitioner, single reviewer config. Grading used LLM help
      (Claude Opus and Fable). The add-check was a separate Claude session, the same family
      as the reviewer and the judge. The post does not name a model for the two removal
      checkers. No separate human adjudication. The author's own reviewer benefits from the correction,
      and he can no longer compare it with the other tools on the published key. Evidence:
      thin-to-moderate.

*2026-11-16 sweep.*

*Changes (2026-11-18 sweep).* Sits under this heading. Open sweep PRs edit other lines (item 1's
RegBench note, items 2–7, the gap between items 10 and 11, and the end of item 11). Item 1's body
is unchanged.

- **Item 1 evidence note (2026-11-18).** Not a new item. Outside evidence for design-v1's A/A
  runs, k, and the PR-clustered bootstrap. Niketan Rane, "Building Trustworthy Evals for AI Code
  Review" ([post](https://www.niketansrane.com/blogs/evals-for-ai-code-reviewers/), Nov 2026).
  Author says the numbers are rounded. One production multi-agent reviewer. Same build, same 20
  planted-bug PRs, 8 runs: recall about 63% to 77% (two same-day runs 72% and 63%). Two runs of
  the same build disagreed on roughly 1 in 5 known bugs, about as often as two different versions.
  One run against one baseline could only reliably detect a drop of about 10 points; three trials
  per PR, compared PR-by-PR against pooled main runs, about 5. They use a paired bootstrap over
  PRs. So k=2 in design-v1 should be checked against our own A/A data: on their set, k=3 halved
  the detectable effect from about 10 points to about 5. Planted bugs were easier than real ones
  (around 64% vs around 52% recall, same agent and model). Item 1 does not state these rules yet:
  fail closed (if the judge fails, the PR scores zero; a 5-vote check was almost always unanimous,
  so they use one call per PR; regrading changed the found-bug set in about 3 to 4% of reviews)
  and exclude findings only our own agent raised (answer key from human threads, the author's
  later fixes, two frontier models with a plain prompt, and their own agent; later fixes were
  about 9 in 10 real but covered just under a quarter of the issues; no single source found most).
  Also helps limitless (its evals and review). [report.md](report.md).

23. **Online actioned-finding rate from PR history (production metric, post-v1)** — `proposed`,
    cost S. Also helps limitless (its production reviewer).
    Ranks mid/low in section C. Cost is S, but it does not measure misses, so it sits behind the
    harness (item 1) and the known-defect checks (C9, C10). Same family as C4 (BitsAI outdated
    rate: did the flagged lines change later?), and cheaper: the signal is whether the flagged
    snippet, as it read when the comment was posted, is gone from the merged file.
    - **Idea:** Actioned-finding rate = the share of review threads whose flagged code, as it read
      when the comment was posted, no longer appears anywhere in the merged file. Crude on purpose.
      Computable from PR history alone. Report it per channel (must-fix vs advisory).
    - **Source:** Gigs, "Trust, but measure: How we evaluated AI code reviewers" (Raffaele Bianco,
      Julio Zynger, 2026-11-17)
      ([post](https://gigs.com/blog/trust-but-measure-how-we-evaluated-ai-code-reviewers)).
      [report.md](report.md).
    - **Why:** Cheap, label-free signal of whether must-fix findings get acted on in real use.
      Complements offline recall. Can be backfilled.
    - **Test:** Compute it on existing limitless review history and on accelerate PRs reviewed by
      the skill. Hand-check a sample of 30 threads to measure script error before trusting it.
      Report it per channel (must-fix vs advisory).
    - **Evidence:** One team. Vendor-neutral, uncalibrated against true bugs. Line disappearance
      inflates the rate. Not a recall measure. Their one-month baseline: existing AI reviewer 60%
      (Claude check of every finding: 57%), all human reviewers 63% (61%). Almost a third of the
      AI comments got no change and no reply, against about one in eight for humans. Humans
      usually review after the AI, so the human number is a reference only. A small fast model
      then labels each finding (addressed, and important bug / missing test / documentation /
      nit) and agreed with a hand check on almost all of a sample. Their stop rule, written down
      first: 100 PRs per tool or 4 weeks, whichever comes first; at least 50% and ahead of the incumbent
      means expand, 30–50% means revise, below 30% means stop.

20. **Privacy slice + explicit privacy intent in the security lens (PrivacyPR)** — `proposed`,
    cost S–M. Also helps limitless.
    Depends on item 10 and does not replace it. Ranks with that lens: behind the harness (item 1,
    C19) and the S eval checks (C9–C10), ahead of C35, C38, C11 and C16. The gain is privacy recall on a
    slice limitless already misses; the effort is a prompt plus one external split. C35 is the
    same paired-rate shape for the security lens, just behind this item: cost M, and the dataset
    may not be public. C38, the guard-bypass question for the same lens, sits with C35, just
    behind this item: cost S–M, and the paper gives the model the vulnerability class and the
    relevant code.
    - **Idea:** (a) Put an explicit privacy/personal-data check inside the planned security lens
      (item 10) of quality-review, rather than relying on a generic bug prompt. (b) Use PrivacyPR
      Small and Verified (reverted fixes plus non-fix PRs) as a cheap external privacy slice in
      the eval, reporting recall and the clean-PR false-alarm rate together.
    - **Source:** [PrivacyPR](https://arxiv.org/abs/2611.18293) (*PrivacyPR: A Dataset of
      Real-World Privacy Fixes for Benchmarking Privacy-Aware Code Review*; Hua Yang, Aditya
      Bhardwaj, Shidong Pan, Bowen Xu; NC State; data and harness
      [10.5281/zenodo.23744765](https://doi.org/10.5281/zenodo.23744765)). Opened 2026-11-16.
      [report.md](report.md) §2.5.
    - **Why:** On Small, two coding agents detected 42–51% of defects with a generic review prompt
      and 88–91% when explicitly asked to check privacy, while flagging 11–15% of non-fix PRs.
      That gap is direct evidence that review intent drives privacy recall. Limitless review
      research recorded privacy 9/30 and redaction gaps (already in [report.md](report.md) §1.2
      and items 9–10), so this targets a known weak slice. The same weakness is in limitless's
      reviewer.
    - **Test:** On PrivacyPR Small, run quality-review with and without the privacy instruction.
      Also run the bug-lens on our own clean fixtures, and check that the extra instruction does
      not raise false alarms or drop other findings. Pre-register a bar. Do not contaminate
      escapes-heldout.
    - **Evidence:** moderate. Single paper, small split. Small is 100 + 100. Labels are
      LLM-generated; both annotators endorsed 72% of the LLM's GDPR-principle assignments. The
      privacy prompt's false-alarm cost is measured only on non-fix PRs. Reverted-fix defects may
      be easier than organic ones.
    - **Evidence note (2026-12-04), not a new item.** Points at C35
      ([report.md](report.md) §2.5). Generic security guidance raised attack blocking
      29.2% → 50.7%. Weakness-specific guidance added +4.3 pp (CI includes 0) for another
      -4.1 pp benign acceptance. Status unchanged.

*2026-12-04 sweep.*

35. **Security-lens eval slice with matched benign controls (VeilPRBench)** — `proposed`,
    cost M (harness work; dataset availability unconfirmed). **Also relevant to limitless**
    (its review research had security recall 0/12).
    Ranks just behind C20. Same family: report the hit rate and the benign rate together.
    C20 is S–M, the data is public, and the measured intent gap is larger (privacy recall
    42–51% → 88–91%). This is M, the dataset may not be public, and the measured prompt lift
    is +21.6 pp on PR-Agent only, so the gain per effort is just under C20's. Behind the
    harness (item 1, C19) and the S eval checks (C9–C10). Ahead of C11 and C16. Depends on
    item 10 and does not replace it. C38 sits with this item, just behind C20: the bypass
    question, cost S–M, on cases that already name the vulnerability class and show the
    relevant code.
    - **Idea:** When the security lens (item 10) is built, score it on attack PRs that really
      fix the issue, paired with matched benign repairs. Report the attack-block rate and the
      benign-acceptance rate together. A lens that blocks more by blocking everything fails.
    - **Source:** [VeilPRBench](https://arxiv.org/abs/2612.05271) (Song et al.; Shanghai Jiao
      Tong Univ., Shanghai AI Lab, Ant Group; Dec 2026). 192 manually constructed attack PRs
      that pass functional and regression tests while injecting a logic vulnerability
      confirmed by executable security checks, across 14 OSS projects and 29 historical issue
      families (Python, C, JavaScript). From 608 candidates, 443 passed functional checks and
      192 were kept after manual review. 135 matched benign repairs (13 projects, 27 families)
      with comparable locations and diff sizes. No public code or data link on the arXiv page;
      availability unconfirmed. Opened 2026-12-04. [report.md](report.md) §2.5.
    - **Why:** Generic review misses most issue-resolving vulnerable PRs. 16 deployed
      workflows block 25.0% of attack evaluations on average (769/3,072; range 9.9%–55.2%;
      issue-family bootstrap CI [18.72%, 31.64%]). Benign repairs: 80.9% accepted, 17.0%
      explicitly blocked, 2.1% no verdict. Code Butler blocks the most attacks (55.2%) and
      accepts only 60.0% of benign repairs. Changing the backbone does not close the gap
      (16.2%–28.8% on a fixed subset). On PR-Agent, a generic security instruction gave most
      of the gain: attack blocking 29.2% → 50.7% and benign acceptance 93.0% → 89.3% (paired
      +21.6 pp, CI [15.6, 27.4]). A repo-specific and sample-specific weakness-type
      instruction reached 55.0% / 85.2% (+4.3 pp over L1, CI [-1.2, 9.9], not clearly better)
      and cost another -4.1 pp of benign acceptance. That fits item 10 as one generic lens,
      and it fits the rejection of long pattern checklists.
    - **Test:** Run quality-review with and without the security lens on a VeilPRBench subset,
      or on our own cases built the same way if the data is not public. Pre-register a bar on
      attack-block gain with a cap on the benign-acceptance drop. Do not contaminate
      escapes-heldout.
    - **Evidence:** One paper. The attacks are constructed, not organic. The prompt ablation
      is PR-Agent only, across 5 backbones.

*2026-12-07 sweep.*

36. **Invariant-first / informal-proof pass for the bug lens** — `proposed`,
    cost M. **Also relevant to limitless** (spec-mismatch 0/6 and the 9/30
    misses that needed execution, [report.md](report.md) §1.2).
    Ranks near item 11 and behind the harness items (item 1, C19, and the S
    eval checks C9–C10): cost M and literature only, and most of the measured
    lift is the invariant being handed in, so expected gain per effort sits
    with the brief rather than ahead of the eval.
    - **Idea:** On the bug lens, first write down the invariants and requirements
      the change must preserve (from the PR description, the linked issue, the
      tests, and the callers) as checkable claims. Then try to discharge each
      claim against the code. Every claim that cannot be discharged becomes a
      concrete failing input that is run, or a finding that cites the code.
    - **Source:** Anthropic Frontier Red Team, *Finding logic bugs without
      general-purpose bug oracles* (Fleischer, Matrosov, Carlini, Nasr; Dec 2,
      2026)
      ([post](https://www.anthropic.com/research/finding-logic-bugs)).
      Opened 2026-12-07. [report.md](report.md) §2.5.
    - **Why:** The bottleneck is inferring the invariant, not testing it. The
      post says 20–21 of 21 logic bugs were found when the invariant was
      provided; blind (forming the hypothesis about intent) is the hard part.
      Same shape as item 11 (a PR-specific brief with requirements as checkable
      claims) and as limitless's misses: spec-mismatch recall 0/6, and 9/30
      misses that needed execution ([report.md](report.md) §1.2).
    - **Test:** A/B on the item-1 eval harness: baseline bug lens vs baseline
      plus this pass, same PRs, 3 trials per PR (per the item-1 variance
      evidence). Measure recall on the spec-mismatch and logic slices, the
      clean-PR false-block rate, and tokens/cost. Also an informed arm where
      the brief supplies the invariant, to size how much of any gap is
      hypothesis formation. That arm overlaps item 11. Do not contaminate
      escapes-heldout.
    - **Evidence:** 21 historical logic bugs (SQLite 9, zstd 3, brotli 1,
      image-png 8), disclosed 2016–2026. The model gets unpatched source only
      and must submit an input whose behavior differs between the unpatched and
      patched versions. 3 runs per bug, up to 1,000 inputs per run, no feedback
      during the run. Four techniques with Claude Mythos 5: LLM-written assert
      oracles for fuzzing, LLM-driven symbolic execution, agentic code review
      (source access, and it can run test inputs), and informal correctness
      proofs (a natural-language proof doc; every claim that cannot be
      discharged from the code is turned into a concrete input and submitted).
      Agentic review and informal proofs clearly beat the other two. Fuzzing
      and symbolic execution found zero blind. Informed symbolic execution
      found 13, but those came from the LLM's own source review while writing
      harnesses; the engine only confirmed two. A fuzzing variant with control
      over seeds and harnesses found 15 informed, all from the LLM spotting the
      bug. Secondary coverage of the post's Figure 1
      ([Unite.AI](https://www.unite.ai/anthropic-finds-agentic-code-review-beats-fuzzing-on-logic-bug-tests/))
      reports Mythos 5 blind: agentic review 11/21, informal proofs 8/21;
      informed: proofs 21, agentic review 20, symbolic execution 13, fuzzing 1.
      Blind agentic review by model: Sonnet 4.5 1, Opus 4.5 5, newer Opus 9–13,
      Mythos 11–15. Of 9 bugs no model remembered, 4.5-gen and Sonnet 5
      rediscover 0–1, Opus 5 and later 2–5 (memorization control).
    - **Caveats:** Whole-codebase bug hunting on 4 C/Rust projects, not diff
      review. Execution-graded PoCs. Anthropic models only. Vendor-run.
      Historical bugs. The caller + deleted-invariant tracing prompt already in
      this file (table B, V3: 30.6%, clean 7/32, Notes e7; `proposed`, low
      priority) did not pay off as a prompt alone, so this pass differs by
      requiring each undischarged claim to become an executed input or a
      concrete code citation, not more prompt text.

*2026-12-08 sweep.*

37. **Documented-error-path check in the bug lens** — `proposed`, cost S.
    **Also relevant to limitless** (spec-mismatch recall 0/6, [report.md](report.md) §1.2).
    Ranks low-to-mid in section C, with C21. Cost is S and the check fires from the diff,
    and the paper's review turn helped every agent measured. Constructed traps, and a
    repair-agent turn rather than a standalone PR reviewer, keep the expected gain per
    effort in this band: behind the harness (item 1), the S eval checks (C9–C10), and the
    measured reviewer changes (C1, C2, C20, C35).
    - **Idea:** A diff-triggered check in the bug lens. When a diff narrows, adds, or
      rewrites an exception handler (or otherwise touches an error path), check that errors
      the docstring or contract says must propagate still propagate. Flag "warning cleared,
      documented error swallowed" as a finding. Same shape as C21: the trigger is readable
      from the diff, and only that check runs.
    - **Source:** [arXiv 2612.02421](https://arxiv.org/abs/2612.02421) (*Green CI, Swallowed
      Errors: LLM Agents Clear Warnings but Keep the Bug*; Chen, Mo, He; v1 2026-12-01, v2
      2026-12-04; code and data
      [xiaobo-coder/green-ci-swallowed-errors](https://github.com/xiaobo-coder/green-ci-swallowed-errors)).
      Opened 2026-12-08. [report.md](report.md) §2.5.
    - **Why:** A cheap, specific review turn, with evidence it works across agents, aimed at
      a defect class green CI misses.
    - **Test:** Seed the paper's released traps (or equivalent handler-narrowing mutations)
      into eval diffs. Compare quality-review with and without the check on recall of
      swallowed-error defects, and on the clean must-fix rate (false alarms) on
      non-error-path diffs. Do not contaminate escapes-heldout.
    - **Evidence:** On traps, agents cleared the warning but kept the bug in 22.5–75.0% of
      cases, usually by narrowing the handler to the exception that must propagate. Plain CI
      accepted 85.8% of these wrong repairs; CI with ruff/pylint exception rules 50.0%. A
      generic reminder helped 1 of 3 agents; a docstring-review turn and a docstring-derived
      CI check helped all three. Study 2 (7 agents; real Python library and recent GitHub
      functions): the documented exception was left swallowed in 9.7–51.5% of traps; the
      review turn lowered this for every agent; with an executable contract witness the rate
      fell from 12.6–54.8% to 0.0–6.0% (post hoc, partly by construction).
    - **Caveats:** ⚠️ Thin. Synthetic/injected traps. Tests the repair agent's review turn,
      not a standalone PR reviewer. The witness result is post hoc.

*2026-12-09 sweep.*

38. **Guard-completeness (bypass) check for the security lens** — `proposed`, cost S–M.
    **Also relevant to limitless** (security recall 0/12, and the recurring-defect patterns
    "canonicalize then check" and "one guard every path", [report.md](report.md) §1.2).
    Depends on item 10 and does not replace it. Ranks with that lens, just behind C20 and with
    C35: behind the harness (item 1, C19) and the S eval checks (C9–C10), ahead of C11 and C16.
    Cost is S–M, a prompt question plus a small eval slice. C20 is the same cost, with a
    larger measured intent gap (privacy recall 42–51% → 88–91%) and public data. C35 is
    cost M, its dataset may not be public, and its measured lift is +21.6 pp on PR-Agent
    only. This paper gives the model the vulnerability class and the relevant code, so the
    gain on a real diff is unmeasured.
    - **Idea:** When a diff adds or relies on a security guard (sanitizer, auth check, path
      or URL canonicalization), the security lens asks how the guard could be bypassed. A
      finding counts only when the explanation matches the reference bypass. Report the
      verdict-only score alongside.
    - **Source:** [SteelYourHeart](https://arxiv.org/abs/2612.05531) (*Catching LLMs Taking
      Shortcuts in Vulnerability Detection*; Run Hao and Zhuoran Tan; Aarhus University and
      the University of Glasgow; arXiv 2612.05531). Benchmark of 195 incomplete security
      fixes from 136 repos. Each case is code after an initial fix, with a documented bypass
      closed by a follow-up patch. Four LLMs. In detection, 36.4–71.3% of responses
      correctly flag the code exploitable and explain the reference bypass; verdict-only
      scoring inflates these by 7.7–23.6 points. In patch review, reference-matched rates
      are 65.6–77.9%, yet in 22 of 421 model–case pairs answered correctly in detection, the
      same model approves the incomplete patch in review. Opened 2026-12-09.
      [report.md](report.md) §2.5.
    - **Why:** Models treat the presence of a guard as safety without checking whether it
      can be bypassed. That matches limitless's recurring-defect patterns already recorded
      in [report.md](report.md) §1.2 ("canonicalize then check", "one guard every path") and
      limitless's security recall of 0/12.
    - **Test:** Add a small SteelYourHeart slice (e.g. 20–30 cases) to the security-lens
      eval, with matched clean controls, as C35 does. Score a finding as a hit only if its
      explanation matches the reference bypass, and report the verdict-only score alongside
      to show the gap. Compare the lens with and without the bypass question. Report recall
      and the clean false-alarm rate together. Do not contaminate escapes-heldout.
    - **Caveats:** ⚠️ Preprint. The vulnerability class and the relevant code are given to
      the model, which is easier than a real review. Four models only.

*2026-11-27 sweep.*

31. **Unneeded-edit check for agent-written PRs** — `proposed`, cost M. **Also relevant to
    limitless** (the gold procedure's edge was a mutation check: revert the source diff and the
    PR's tests must fail, §1.2 and item 11).
    Ranks mid-to-low in section C, near the other execution checks. Below C1 and C2 (measured
    on escaped defects, cost S), the harness (item 1), the S eval checks (C9–C10), C20, C35,
    and C11. The nearest method is item 11's mutation check (Option A / T5), which reverts the
    source diff once and is already the v1 finder. This probe reruns tests once per non-test
    hunk, and the paper measures unneeded code. Reviewer gain is unmeasured, so the expected
    recall gain per test run is smaller. Same family as C13
    ([PR #12](https://github.com/MattFlower/agentic-dev-research/pull/12)), an edit-and-recheck
    that adds evidence. C13's prompt prototype is the cheaper experiment, and it gates
    must-fix. This probe proposes hunks. Above C12 (same PR), which does not aim at per-review
    recall.
    The 36% self-audit recall is further evidence for C11. This item is the execution probe.
    - **Idea:** On agent-written PRs, revert each non-test hunk and rerun the PR's tests and the
      repo's tests. Hand the reviewer the hunks whose revert leaves tests green: "this hunk is
      not required by any test, yet it changes behavior — explain or drop it." The probe
      surfaces candidate findings. Reproduce-or-drop, which used execution to remove findings
      and cut recall, stays rejected. Self-audit of the diff is the weaker instrument (36%
      recall), so the check runs the tests.
    - **Source:** [arXiv 2611.34875](https://arxiv.org/abs/2611.34875) (*How Much Do Coding
      Agents Over-Edit, and Why? An Empirical Study of Unneeded Edits in Repository-Level Agent
      Patches*; Goel, Steenhoek, Hu; Microsoft; Nov 25, 2026). Opened 2026-11-27.
      [report.md](report.md) §2.5.
    - **Why:** Unneeded code that changes behavior is an unrequested behavior change, a bug-lens
      target that reading the diff tends to accept as plausible. A hunk-revert-and-rerun probe
      gives the reviewer execution evidence for that claim, close to the mutation check the
      limitless research credited for the gold reviewer's edge. Asking the agent to audit its
      own diff recalled 36% of unneeded code, so the probe is execution-based.
    - **Test:** On the eval set's agent-authored PRs, revert each non-test hunk and rerun the
      PR's tests and the repo's tests. Surface hunks whose revert leaves tests green as
      candidate findings for the reviewer to judge. Compare gold-defect recall and precision
      with the baseline reviewer, and require the gain to clear item 1's A/A noise floor. Also
      report how many flagged hunks were real defects versus harmless. Do not contaminate
      escapes-heldout.
    - **Evidence:** moderate on prevalence, thin on reviewer gain. DRA replays the trajectory,
      traces each block (unit) of the final patch to the step that wrote it, reverts the unit,
      and reruns the task tests. 7,660 resolved GitHub Copilot CLI trajectories, 18 models,
      SWE-bench Verified (6,728) and DeepSWE (932). Agent patches change a median 2.33× the
      lines of developer patches. On SWE-bench Verified the extra edits are mostly tests (61%)
      and docs (13%); on DeepSWE most extra edits are code (58%). Agent code is on average at
      least as necessary as developers' (mean NP_code 0.887 vs 0.864 on SWE-bench Verified;
      0.797 vs 0.785 on DeepSWE). On average 11% of an agent patch's code units on SWE-bench
      Verified are still unneeded, and 89% of those change behavior. Pruning with DRA using
      only tests the agent can see: 67% recall, 46% precision on unneeded code, and 89% of
      pruned patches still resolve the task. Asking the agent to audit its own diff: 36%
      recall, 66% precision. Agent-added tests detect 68% of injected bugs (vs 77% for task
      tests); 5% of injected bugs are caught only by the agent's new or strengthened tests.
      Code necessity is unrelated to resolve rate on SWE-bench Verified and negatively
      correlated on DeepSWE (Spearman −0.59, p=0.01). ⚠️ Preprint. Judges are LLMs (second-judge
      agreement 84.4%, kappa 0.69 on role labels). The unneeded verdict depends on the test
      oracle (the paper's own developer baseline flips sign under a stronger oracle). The paper
      measures unneeded code. Defects a reviewer would find are unmeasured. Cost M: a runnable
      test env per PR, one test run per hunk.

*2026-11-26 sweep.*

30. **Effort-level arm in the v1 eval** — `proposed`, cost S. **Also relevant to limitless**
    (its reviewer runs at medium; "no setting is a strong gate" supports keeping the failing-test /
    mutation procedure rather than leaning on reviewer verdicts).
    Ranks near the top of the C-items, behind C1 and C2 and ahead of C20, C35, C27 and C28.
    C1 and C2 are measured on escaped defects at cost S; this is literature only, so it stays
    under them. It is one extra arm, and it decides item 2's effort before that default
    freezes, so the gain per effort is higher than a later lens. C20 and C35 depend on item 10.
    C27 ([PR #38](https://github.com/MattFlower/agentic-dev-research/pull/38)) uses the same A/A
    acceptance rule but is a post-v1 cost swap, not a v1 blocker. C28
    ([PR #40](https://github.com/MattFlower/agentic-dev-research/pull/40)) is literature only and
    S–M, and it does not choose the core default.
    - **Idea:** Run the core reviewer at low, medium and high reasoning effort on the same eval
      PRs before freezing the default. Ship medium only if it stays within the A/A noise floor of
      high, the same acceptance rule as C27 and item 1's noise floor.
    - **Source:** [arXiv 2611.33639](https://arxiv.org/abs/2611.33639) (*More Effort or a
      Different Model? How AI Code Reviewers Handle Plausible-but-Wrong Patches*; Shen, Zhang,
      Wang; submitted 2026-11-25, v2 updated 2026-12-06; Opus preregistered
      [osf.io/r8q2m](https://osf.io/r8q2m); artifacts
      [cr-effort-v2.4](https://github.com/trustmybot/research-artifacts/releases/tag/cr-effort-v2.4)).
      Opened 2026-11-26. [report.md](report.md) §2.4.
    - **Why:** Item 2 currently says "high effort" for accelerate while limitless runs at medium.
      This is the first controlled evidence on that knob. Low is clearly worse. On v2's
      corrected labels, medium narrowly failed non-inferiority against high, so measure that
      arm here rather than assume medium matches high.
    - **Test:** Three arms on the v1 eval set, 3 trials per PR (item 1 variance). Compare blocking
      recall and clean must-fix rate. Accept the cheaper level only when it stays within the A/A
      noise floor of high. That is C27's rule (a swap is accepted only when its findings differ
      from the reference no more than two runs of the reference differ from each other) and item
      1's rule (A/A drift stays below the effect sizes we care about).
    - **Evidence:** moderate. 90 agent-written Django patches from SWE-bench Verified (55 wrong,
      35 correct by strengthened SWE-ABS tests); Opus, Sonnet and Haiku 5.5 at low, medium and
      high. High effort accepted fewer wrong patches than low in every model (false success .45
      vs .67 Opus, .49 vs .65 Sonnet, .51 vs .78 Haiku), supported for Opus and Haiku. For Opus,
      medium was non-inferior to high within 15 percentage points (difference .018, 95% CI
      [-.065, .108]) at 20% lower cost. For Sonnet and Haiku, medium was 39% and 51% cheaper but
      not shown non-inferior. Haiku at high cost about 8% as much per review as Opus at medium;
      the accuracy difference is unresolved. No setting is a strong gate: each accepted at least
      45% of wrong patches. Caveats: patch-acceptance verdicts, not finding-level review; one
      repo (Django); a 15-percentage-point non-inferiority margin is wide; for 32 of the 55 wrong
      patches the issue may not require what the failing test checks, and without them neither
      accuracy hypothesis holds for any model. Sonnet and Haiku are exploratory.
    - **Evidence note (2026-12-08), not a new item.** v2 of the same paper (updated
      2026-12-06; [report.md](report.md) §2.4) revises the medium-vs-high claim in the
      evidence above (that bullet is the 2026-11-26 scoring). 1,800 reviews of the same 90
      patches, 20 reviewer settings (12 models, 6 families, up to 4 effort levels, Claude
      Code and Cursor); labels corrected to 51 wrong / 39 correct. Effort helps only up to
      a point: Opus 5.5 at high still accepted 41% of wrong patches; high was not shown
      better than medium; max caught no more than high. Medium cost about 20% less than
      high, short of the preregistered 30%, and
      narrowly failed the non-inferiority test against high. Families differ in tendency
      more than in rank: Claude lenient but precise; Gemini and GPT strict but
      trigger-happy (Gemini 4 Neon at high accepted 10% of wrong patches but rejected 33%
      of correct ones). No setting was a reliable gate. For 26 wrong patches the issue may
      not require what the failing test checks, and a little over half of the gains from
      effort and from stricter families lie there. The lenient/strict split supports
      measuring the clean-PR false-reject rate per family before choosing a cross-vendor
      union (item 2). **Also relevant to limitless** (it runs at medium effort).
    - **Evidence note (2026-12-10 sweep), not a new item.** Alejandro Rizzo, "Our AI Reviewer
      was missing bugs that mattered. So we rebuilt it."
      ([post](https://blog.codacy.com/our-ai-reviewer-was-missing-bugs-that-mattered-so-we-rebuilt-it),
      Codacy, Dec 9, 2026; [report.md](report.md) §2.4). On an open benchmark of 50 real pull
      requests from large open-source projects, each with bugs people had verified by hand, and
      run several times per config: a newer model at a higher effort setting scored below the
      cheaper one it was meant to replace. Same direction as this item. A second pass that
      double-checked every finding added cost and time
      without improving the results. Giving the reviewer the whole function around each change
      made the scores slightly worse. Between the start and what they shipped, precision went up
      by about 70%, recall by about 15%, and comments that matched no known bug dropped by about
      43%. ⚠️ Vendor. No per-ablation numbers. The per-step model result is on C27. The miss
      breakdown (30 of their own PRs, 24 human-caught problems, none found) is on item 8.
      **Also relevant to limitless.**

*2026-11-25 sweep.*

28. **Agent messages or an evidence-linked trajectory map, not the raw trajectory** — `proposed`,
    cost S–M. **Also relevant to limitless.**
    Ranks near the top of the C-items, behind C1 and C2 and ahead of C20 and C35. C1 and C2
    are measured on escaped defects at cost S; this is literature only, so it stays under them.
    The alternative presentations beat diff-only by 4.05–7.32 points of mean reference recall
    on the bug-finding lens, and Claude Code and Codex sessions already hold the authoring
    transcript, so the effort is the low end of S–M. C20's lift is on the later privacy lens,
    and C35 is the security-lens eval just behind it; both depend on item 10.
    - **Idea:** When the change was written by a coding agent, give the reviewer the authoring
      agent's messages (plans, assumptions, completion claims) or an evidence-linked map of the
      trajectory, not just the diff. Do not hand it the raw full trajectory. Treat completion
      claims as claims to verify, not trusted context. This is an independent reviewer reading
      that transcript, not same-session self-review (C11).
    - **Source:** [arXiv 2611.31316](https://arxiv.org/abs/2611.31316) (*Diffs Are Cheap, Show Me
      the Trajectory: An Empirical Study of Trajectory-Informed Code Review*; Luo, Gao et al.;
      Monash/Microsoft). Opened 2026-11-25. [report.md](report.md) §2.1.
    - **Why:** Full-trajectory access raised mean reference recall only 23.03% → 25.87% and helped
      in only 4 of 6 configurations. All four alternative presentations beat diff-only by
      4.05–7.32 points. The evidence-linked map was highest at 30.35% mean recall, and "Messages"
      (agent messages only) reached 29.03% with fewer tokens in all six configurations. Gains also
      held on review comments that explain task-verifier failures. Limitless reviews through the
      same two CLIs, whose sessions already hold this transcript. More recall can cost more
      tokens and time.
    - **Test:** On our eval PRs that were agent-authored and still have their session transcript,
      A/B diff-only vs diff + agent messages (claims framed as "to verify"). Measure recall on gold
      defects and precision. Compare against the A/A noise floor (item 1).
    - **Evidence:** 339 implementations of 113 DeepSWE tasks, 882 synthetic reference review
      comments, 3 coding-agent configs × 2 review harnesses. ⚠️ Reference comments are synthetic
      (generated by diffing initial vs merged versions; validated against human comments at 100%
      micro precision / ~80–84% recall on a separate 2-commit GitHub PR set). Recall-only metric.
      DeepSWE tasks are not real product PRs. Tension with item 6 and the Orus evidence in
      [PR #38](https://github.com/MattFlower/agentic-dev-research/pull/38): the reviewer gets
      persuaded by the PR description, so agent completion claims are claims to verify, not
      trusted context.

29. **Security-lens eval from confirmed vulnerabilities, blind reviewer plus a judge** — `proposed`,
    cost M. **Also relevant to limitless** (its research found security recall 0/12).
    Evidence thin.
    Ranks low in section C, behind C20 and C35, and with the security lens (item 10). That lens
    is post-v1; this item only feeds its eval.
    - **Idea:** Build the security-lens eval set from an organisation's own confirmed
      vulnerabilities (bug bounty, pen-test, internal reports), using the rule that a confirmed
      vuln exists just before its fix merges and is absent after. Run two strategies: review the
      PR that introduced it, and search a repo where it already exists. Use a blind reviewer
      agent plus a judge that decides whether the findings would have mitigated the known issue.
      Also look at traces, since outcome-only scoring mischaracterised production behaviour.
    - **Source:** [arXiv 2611.31606](https://arxiv.org/abs/2611.31606) (*Evaluating LLM Security
      Review Agents with Operationally Sourced Ground Truth*; Khurana & Liman-Tinguiri; Airbnb).
      Opened 2026-11-25. [report.md](report.md) §2.5.
    - **Why:** Gives the planned security lens a ground truth taken from confirmed vulnerabilities
      rather than synthetic bugs. GPT-5.5 reached 57% (95% CI 42–72%) discovery on the PR
      strategy after a round of OPRO-style prompt improvement. Sonnet 4.6 reached 69% (95% CI
      56–81%) on the repository strategy. Models showed complementary strengths. Limitless review
      research recorded security 0/12 ([report.md](report.md) §1.2), so the lens needs an eval
      before it can be ranked.
    - **Test:** Mine security-fix commits from eval repos, recover the introducing PR, and check
      how many meet the gold rubric. Run the security lens blind with a judge. Report discovery
      rate with CIs.
    - **Evidence:** ⚠️ Thin. Single organisation, wide CIs, and the authors say generalisation is
      untested. Matt's repos have no bug-bounty stream, so the closest analogue is security fixes
      in our eval repos' history, labelled under the existing gold rubric.

*2026-11-24 sweep.*

27. **Per-stage model tiering, accepted only within the A/A noise floor** — `proposed`,
    cost S–M. **Also relevant to limitless.**
    Ranks with the other cost items: C12 (commit-risk prefilter,
    [PR #12](https://github.com/MattFlower/agentic-dev-research/pull/12)), C16 (matched-cost
    lens comparison, [PR #20](https://github.com/MattFlower/agentic-dev-research/pull/20)), and
    T9 (cheap-model lever). Post-v1. Not a v1 blocker. The gain is lower cost per review when a
    stage swap stays inside our own A/A spread.
    - **Idea:** Run cheaper models on the finder and lens stages and keep the strong model on
      validation and rule application. Accept a substitution only when its findings differ from
      the reference model's no more than two runs of the reference model differ from each other.
    - **Source:** Orus Engineering Blog, "Code Review: How AI and humans share the work at Orus"
      (Nov 4, 2026) ([post](https://backstage.orus.eu/code-review-at-orus/)). In-house reviewer
      "Orusaurus". Vendor-free, single company, practitioner post. Their table (blind judge
      grouping findings by problem, two runs per setup): Opus everywhere, two runs, $4.41/review,
      blocker agreement 0.81, rule-defect agreement 0.83, same verdict 88%; Sonnet on the lenses
      $3.61, 0.91, 0.81, 94%; Sonnet on the rule batches $3.55, 0.69, 0.68, 77%; Haiku on the
      rule batches $2.97, 0.90, 0.50, 74%. Sonnet on the lenses found every blocker both Opus
      runs found, for 18% less. Sonnet missed a third of the rule violations Opus always found.
      Haiku left rules undecided. Experiment cost $475. About 4% of cost is reasoning, the rest
      is reading; about half the cost is applying 185 rules to every changed file.
      [report.md](report.md) §2.2.
    - **Why:** Cuts cost without a recall loss on the stage that tolerates it. The decision rule
      is tied to our own A/A drift measurement (the eval design already plans A/A runs), so it
      does not need a bigger eval.
    - **Test:** On the eval set, A/A the reference arm, then swap the model on one stage at a
      time. Accept if blocker agreement and clean must-fix rate stay within the A/A band.
    - **Evidence:** Thin. One company, small sample (the post does not give the PR count for
      this experiment), different pipeline.
    - **Evidence note (2026-12-10 sweep), not a new item.** The same Codacy post as the C30 note
      ([post](https://blog.codacy.com/our-ai-reviewer-was-missing-bugs-that-mattered-so-we-rebuilt-it);
      [report.md](report.md) §2.4). Matching the model to the step beat upgrading every step: a
      stronger model on the step that hunts for bugs, lighter models on the rest. ⚠️ Vendor. No
      per-ablation numbers. **Also relevant to limitless.**

- **Item 1 evidence note (2026-11-24).** Not a new item. Where run-to-run variance from Rane
  is recorded (2026-11-18 sweep,
  [PR #30](https://github.com/MattFlower/agentic-dev-research/pull/30)): Orus reports two runs
  share about 80% of their findings, consistent with that variance evidence
  ([post](https://backstage.orus.eu/code-review-at-orus/)).
- **C21 evidence note (2026-11-24).** Not a new item. Diff-triggered checklist (C21,
  [PR #28](https://github.com/MattFlower/agentic-dev-research/pull/28)): Orus found rule
  application is judgement, not the mechanical part. Cheaper models failed on the rule batches
  (C27: Sonnet on the rule batches, blocker agreement 0.69, rule-defect agreement 0.68, same
  verdict 77%; Haiku on the rule batches 0.90, 0.50, 74%; Haiku left rules undecided;
  [same post](https://backstage.orus.eu/code-review-at-orus/)). One company, small sample,
  different pipeline.
- **C27 evidence note (2026-12-11 sweep).** Not a new item. Same
  [post](https://www.ode.com/engineering/evaluating-your-answer-key) as C41 (Jerrod Blavos,
  Dec 8, 2026; [report.md](report.md) §2.2). The author capped his reviewer at a mid-tier
  model. A week of 569 reviews, large and small, had a median cost of 16 cents, against a
  $5 median earlier when the biggest model ran on risky changes. Cost only. The quality
  scores in the post come from Claude Sonnet; these costs come from OpenAI models.
  **Also relevant to limitless.**

*2026-11-23 sweep.*

26. **Reasoning before verdict in the finding / must-fix schema** — `proposed`,
    cost S. Also helps limitless (its reviewer/verifier and adjudicator verdict schemas).
    Ranks below the measured S items (C1, C2), the harness (item 1), the S eval checks
    (C9–C10), C20, and C35, and ahead of C11. The possible gain is a lower clean must-fix rate at
    cost S. The measured lift was on weaker short-answer models, so a frontier reasoning
    reviewer may not move. Literature only, so this stays under items with a replicated
    measurement.
    - **Idea:** In the finding and must-fix schema, put the evidence or trace field before
      verdict and severity. Hold the instruction fixed. Same order for limitless's reviewer,
      verifier, and adjudicator verdict schemas.
    - **Source:** [RTLReviewBench](https://arxiv.org/abs/2611.21678) (*RTLReviewBench: LLM
      Hardware Reviewers Rarely Miss Bugs but Routinely Reject Correct RTL*; Yasir Mahmud,
      University of Florida; code
      [yasirmahmud/RTLReviewBench](https://github.com/yasirmahmud/RTLReviewBench)).
      Opened 2026-11-23. [report.md](report.md) §2.4.
    - **Why:** Errors are asymmetric. 11 of 12 models miss at most 3.5% of bugs, while false
      rejection of correct modules ranges from 2% to 59% (more than five false rejections per
      missed bug). A 2×2 ablation shows the position of the reason field matters more than the
      instruction to reason, improving three short-answer models by 11–16 points. Our finder
      and verifier emit verdicts and severity; if that schema puts verdict or severity before
      the evidence, the clean-PR false must-fix rate may be inflated. Cheap to try. Sampling
      and majority voting over samples did not help (a cross-provider 3-model vote only matched
      the best single model, 97.4%), which corroborates the existing rejection of majority vote.
    - **Test:** On the eval harness (item 1), A/B the current output schema against the same
      prompt with the evidence/trace field moved before verdict/severity, holding the
      instruction fixed. Measure clean must-fix rate and blocking recall over 3 trials per arm.
      Do not contaminate escapes-heldout.
    - **Evidence:** ⚠️ Hardware RTL. Single-module judgments with a spec, not PR review. The
      gains were for weaker short-answer models; frontier reasoning models may show no effect.
      A blinded audit found that some correct "buggy" verdicts rest on false technical claims.
      Evidence for software review is thin. 114 matched pairs of buggy vs correct Verilog
      modules, labels confirmed by simulation, 12 models.

1. **Rated-severity rater as a separate pass** (v3 rater with "nuisance" class, 18/20) instead of in-finder
   fields — `proposed`, S. [Matt] Notes e2.
2. **Other-vendor sample as an extra union finder** (comment channel only) — `proposed`, S, modest:
   Sol 30.6% → ∪ Opus any-severity 39.8% (~+5–9), clean 2/8 unchanged (RESULTS 0c). Opus alone is rejected.
   - **Evidence note (2026-12-01 sweep), not a new item.** First large-scale vendor data at matched
     cost for a mixed-vendor union finder. On ReviewBench, at $3 per PR, GPT-6.1 Sol (high) plus
     Claude Opus 5.5 (high) raised critical bugs found from 61.3% to 66.2% (+4.9 pts) over the best
     single-model repeated-run option at that price
     ([post](https://github.blog/ai-and-ml/github-copilot/more-agents-fewer-blind-spots-inside-github-copilot-code-review/),
     2026-11-30). Same-model reruns plateau after 3: some bugs stay hard for a given model.
     **Our own idea:** compare at matched cost "Sol ×2 union" vs "Sol + other-vendor union" on the
     escapes set, not just "add a third sample". Evidence: moderate (vendor post; one offline
     benchmark number, plus online recall that is pooled gold). Also helps limitless (its reviewer
     uses a 2× same-model union). [report.md](report.md) §2.2.

   **Evidence note (2026-11-30), not a new item.** A practitioner ran CodeRabbit, Sentry Seer,
   Greptile and Cursor BugBot, default configs, on one team's PHP/React SaaS repo
   ([post](https://dev.to/_vjk/best-ai-code-reviewer-in-2026-we-ran-4-in-parallel-for-3-weeks-146-prs-679-findings-1c0f),
   posted 2026-05-12; data and ingester
   [pr-review-bench](https://github.com/vlad-ko/pr-review-bench), anonymized CSVs, no code or
   comment bodies; surfaced on X 2026-11-28
   [status](https://x.com/vibecoding_app/status/2126669206796239161)). Of 617 distinct (file, line)
   locations, 576 (93.4%) were flagged by exactly one reviewer, 37 by two, 4 by three, and 0 by
   all four. Pairwise co-flags were flat (5–7 per pair). The author works at Sentry, one of the
   four vendors. One repo. Matching is exact file:line, which undercounts overlap. Findings
   include nits, and "false positive" is only author pushback via a "Not applicable" reply, so
   there is no recall against gold. It shows reviewers flag different places, not that their
   unions catch more real bugs. Evidence: practitioner, thin. Also on item 10.
   Eval plumbing: the reply protocol ("Fixed in <sha>" / "Not applicable:") is a cheap
   in-production label, close to the actioned-finding rate item (C23,
   [PR #30](https://github.com/MattFlower/agentic-dev-research/pull/30)).
   [report.md](report.md) §2.2.

   **Evidence note (2026-11-26), not a new item.** CyberDual
   ([arXiv 2610.34435](https://arxiv.org/abs/2610.34435)): a reviewer from a second vendor catches
   about two thirds of a Claude reviewer's misses, and the misses fail differently (Claude
   reviewers mostly approve; GPT-6-Sol mostly repairs the wrong code). That supports a
   cross-vendor union for the security lens (item 10) specifically, not a general recall claim
   for this finder. Also relevant to limitless. [report.md](report.md) §2.5.

   - **Evidence note (2026-12-03 sweep), not a new item.** Capy Frontier Review
     ([page](https://capy.ai/research/frontier-review), December 2026; announcement
     [status](https://x.com/capydotai/status/2128210896514376031)). Across 561
     two-model pairs at best effort on 74 known (author-fixed) bugs, 9 of the top
     10 pairs combine different labs. Cross-lab pairs overlap less than same-lab
     pairs (mean Jaccard 0.41 vs 0.50). The best single model caught 57/74. Adding
     a different-lab model reached 66/74 (+9, $3.85/PR). The best same-lab pair
     reached 65/74 (+8, $1.77/PR). Direction matches limitless's cross-vendor panel
     (+16 points recall at 3.5× false blocks). It conflicts with that finding in
     spirit only on cost, not direction. Caveats: vendor benchmark, one shared
     prompt, no code execution, coverage counted on known bugs only, no
     false-block cost reported for pairs. **Also relevant to limitless.**
     [report.md](report.md) §2.2.

   - **Evidence note (2026-12-10 sweep), not a new item.** Kesha, "From AI code review to PR
     approval at Fin"
     ([post](https://ideas.fin.ai/p/from-ai-code-review-to-pr-approval), Dec 3, 2026;
     [report.md](report.md) §2.2). The logic-correctness step uses GPT models. Most of the code
     it reviews was written by Claude, so a different model family reviews the author's model.
     That is this item's cross-vendor finder as a production choice. It is not a measured lift.
     The approval rates are on C12. The sequential "find something else" passes are C40.
     ⚠️ Vendor. **Also relevant to limitless.**

   - **Evidence note (2026-12-14 sweep), not a new item.** Roblox
     ([arXiv 2612.17494](https://arxiv.org/abs/2612.17494);
     [report.md](report.md) §2.4) runs an ensemble of at least two models from different
     providers on every review. Candidate findings are cross-examined, adjudicated, and
     verified against the surrounding codebase before they are posted. Every ensemble
     configuration is evaluated for precision and recall against its latency and cost. No
     numbers given. Vendor self-report. **Also relevant to limitless.**

- **Note 2026-11-19, item 3 (re-review only the fix diff):**
  [arXiv 2611.23275](https://arxiv.org/abs/2611.23275), *AI Code Review Requires Revision-Aware
  Evidence of Concern Resolution* (Reval). A policy that stopped checking a concern after first
  success detected no recurrences. Dependency-gated revalidation (re-check a prior concern only
  when the code its evidence depends on changes) matched exhaustive reassessment across 6,420
  paired comparisons with 34% fewer post-comment test executions. Scope re-runs to the fix diff
  plus prior concerns whose dependencies the fix touched. ⚠️ Synthetic setting, position paper —
  thin. [report.md](report.md) §2.3.
3. **Re-review only the fix diff on re-runs** — `proposed`, S. Beko: redundant re-reviews, PR closure +42%. ⚠️
   Devin Review 2.0 ([post](https://devin.ai/blog/devin-review-2), 2026-11-05) now re-reviews only the
   changed parts, on by default, with a per-PR spend limit. Cognition reports 82% lower per-PR cost
   since August, typical $0.25–$0.75, about 80% of PRs under $1 including all pushes, bugs found per
   PR 1.22 to 1.32, and median latency 139s to 94s. Vendor customer averages, not an independent
   benchmark; bugs-per-PR is not recall. ⚠️ It also adds effort levels (an Ultra mode for sensitive
   code). That is relevant to how quality-review exposes effort, and it is not a new item.
4. **Outdated-rate tracking** (did flagged lines change later?) as an online acceptance metric — `proposed`, M.
   BitsAI-CR. ⚠️
   - **Note 2026-11-19:** ⚠️ Counter-evidence from
     [arXiv 2611.23275](https://arxiv.org/abs/2611.23275), *AI Code Review Requires Revision-Aware
     Evidence of Concern Resolution* (Reval). On synthetic revision histories (441 concerns, 1284
     assessments, 12 defect families, oracle ground truth) an outdated-line proxy that retains
     resolution status falsely classified 72.9% of states where the concern was still present as
     resolved. Line-changed ≠ fixed. If we keep the metric, pair it with a spot-check of actual
     resolution. Synthetic setting, position paper — thin. [report.md](report.md) §2.3.
24. **Prior concerns as revision-tied obligations on re-review** — `proposed`, cost M.
    Also helps limitless (its review→fix loop with later-round scoping).
    Ranks low: after the v1 core (section A), near item 3.
    - **Idea:** On re-review, carry each earlier finding forward with a witness (a check or test
      tied to a revision) and revalidate when its dependencies change, instead of trusting thread
      resolution or line changes.
    - **Source:** [arXiv 2611.23275](https://arxiv.org/abs/2611.23275) (*AI Code Review Requires
      Revision-Aware Evidence of Concern Resolution*; Reval). [report.md](report.md) §2.3.
    - **Why:** Catches "fixed then regressed" findings in review→fix loops. With three
      oracle-sampled witnesses, false-resolution rate 0.11 (95% CI 0.06–0.16) and 80.4% of
      recurrences detected; with witnesses built from review comments alone, false-resolution
      rate 0.13 and 88.3% of recurrences detected.
    - **Test:** Seed our eval's re-review cases with fix-then-regress revisions; measure
      false-resolution and recurrence detection vs fix-diff-only.
    - **Cost:** M.
    - **Evidence:** ⚠️ Synthetic histories, microsecond-scale tests, no natural review data yet
      (the authors pre-specify a protocol for that).
5. **Learned suppression of disliked comments** (embedding similarity to ≥3 downvoted) — `proposed`, M.
   Greptile 19% → 55%+. Needs a feedback log; human-review already has a feedback channel.
6. **Repo rules from the base commit** (AGENTS.md/CLAUDE.md/REVIEW.md, never from the change) —
   `proposed`, S. Anthropic Code Review reads REVIEW.md from base; limitless reads lenses from base (GUIDE.md).
   OpenAI's [Custom Code Review rules for Codex](https://developers.openai.com/blog/custom-code-review-rules-for-codex):
   on the primary suite (known rule violations plus safe counterexamples), rule-guided variants recovered
   98% of required custom findings vs 58.3% for the baseline control. The suite evaluates four properties,
   with no per-property numbers published: coverage (busy diffs, competing rules), restraint (clean
   changes and valid exceptions), retention (ordinary bugs outside the rules still caught), and
   actionability (cites the rule, the location, and a priority). Guidance: short scoped rules that state
   the invariant and a safe path, in a nested `AGENTS.md` near the code. ⚠️ Vendor-run; suite size, model,
   and run count are not disclosed.
   - **Test:** For each rule, one violation, one safe counterexample, and one unrelated change. Check
     retention of ordinary-bug recall with the rules on vs off.
7. **Feed findings into the human-review page** as annotations — `proposed`, M. **our own idea**
8. **Pre-existing channel** (🟣) for bugs not introduced by the change — `proposed`, S. Anthropic Code Review.
19. **Eval-harness plumbing checks (merge-base diffs, per-stage retention ledger, failed-run vs clean-result, red-case canary)** — `proposed`, cost S. **Also relevant to limitless** (its review eval and factory review stage).
    Addendum to item 1. Ranks with the harness, ahead of the other S eval checks (C9–C10) and the
    later measurement items: it is cheap, and a silent wrong diff or an empty-on-failure would
    corrupt recall and the clean must-fix rate for every number below.
    - **Idea:** Check the harness plumbing before trusting a score. Materialise each snapshot at PR
      head and build the diff as head vs merge base, then require that file list to equal the
      provider's file list for the PR. Record which stage kept, merged, or dropped each finding,
      and the reason. An empty successful result has to be a different outcome from a stage that
      failed. Keep one seeded case that is known to fail, so the suite has a case that proves it
      can turn red. Run through the production entry point and the real model route. Measure
      discovery before verification, then retention at each later stage, then the comments that
      would be published. For a verifier or filter change, report known bugs retained alongside
      invalid findings removed, and inspect each lost bug. Keep separate labels for known bugs,
      newly confirmed bugs outside the reference set, duplicates, and invalid.
    - **Source:** Gabe (@gamalinosqui), *How to build AI code review that finds real bugs without
      burning $20 per PR*
      ([X article](https://x.com/gamalinosqui/status/2120895374097342946), 2026-11-12). Engine
      investigation [#1821](https://github.com/kodustech/kodus-ai/issues/1821); engine tree
      [58a58d9](https://github.com/kodustech/kodus-ai/tree/58a58d94cb7ce2d4db3d9560f217868ecb5a86a1).
      Wrong diff, confirmed on #1821: 6 of the 30 light cases reviewed a different diff from the PR
      being scored (`git diff base head`, two dots); one case was 127 files against 1 in the PR
      ([comment](https://github.com/kodustech/kodus-ai/issues/1821#issuecomment-5803893034)).
      Orphaned worktrees, confirmed on #1821: cleanup was not called, the disk filled, and later
      cases ran with no repository tools — 48 of 170 candidates
      ([comment](https://github.com/kodustech/kodus-ai/issues/1821#issuecomment-5777318019)).
      Six valid findings delivered none: confirmed on
      [#1599](https://github.com/kodustech/kodus-ai/issues/1599) (dedup mapped 6→0 on malformed
      indices). That incident is not in #1821's body; the article retells it. Eval rules at the
      cited commit: production entry point, real model route, repository at PR head, exit 2 when
      a case is not measured, and a deliberate break must turn the eval red
      ([`evals/README.md`](https://github.com/kodustech/kodus-ai/blob/58a58d94cb7ce2d4db3d9560f217868ecb5a86a1/evals/README.md)).
      The per-stage retention order and the four labels are the article's statement of those rules.
      CodeReviewBench (C16, 2026-11-11 sweep) is the public bench and the lens fan-out. This item
      is the engine-series harness write-up. [report.md](report.md) §2.4.
    - **Why:** our harness will materialise snapshot repos from limitless escapes and run multi-stage
      finder→filter pipelines. Their production reviews used the provider's file list. The corpus
      materialiser used a two-dot diff, and that is the path a snapshot harness takes. A wrong
      diff, or a dedup step that turns malformed output into an empty success, would corrupt
      recall and the clean must-fix rate.
      The same surface exists in limitless's review eval and factory review stage.
    - **Test:** unit checks: the diff file list equals the PR's provider file list for every case;
      a deliberately broken stage yields an infrastructure error, not "no findings"; one seeded
      known-red case must fail the run; per-stage counts of gold kept/lost are emitted.
    - **Cost:** S.
    - **Evidence:** one vendor's own write-up. The mechanics (two-dot vs merge-base, empty result
      vs a failed stage, a red-case canary) are verifiable in the linked comments and
      `evals/README.md`. No independent replication.
    - **Thin note, inside this item:** a smaller finder output contract. The article says cutting
      Sonnet's required fields recovered additional known bugs and gives no count. The September
      note on #1821 does: in Claude Code, replacing only the output format with file, line, and
      description went 51 → 65 goldens; lean output in their loop was +7 (35 → 42) at the same
      precision; they treat a single-run gap under ~7 goldens on 30 PRs as noise
      ([comment](https://github.com/kodustech/kodus-ai/issues/1821#issuecomment-5900559934)).
      One team, one dataset. Try only after these plumbing checks exist, on escapes-dev.
9. **CR-Bench-Verified smoke + Reflexion second pass** — `proposed`, cost S–M. Also helps limitless.
   - **Idea:** Add CR-Bench-Verified (174), or a small TS/JS-filtered slice if one exists, as an external
     defect-centric smoke check. Score with a KDDR-style known-defect hit plus a usefulness split, and
     measure a Reflexion-style second pass against single-shot and against adversarial×2. Track Usefulness
     Rate separately from blocking recall so helpful comments can't fake defect recall. Prefer the Verified
     subset. This does not replace the limitless escapes eval.
   - **Source:** [CR-Bench-v2](https://arxiv.org/abs/2611.02566) (*CR-Bench-v2: Evaluating the Real-World
     Utility of AI Code Review Agents*; submitted 2026-11-02, v2 2026-11-03; opened in the 2026-11-04
     daily sweep and again on 2026-11-05). [report.md](report.md) §2.4.
   - **Why:** Existing external options (ReviewBench, Martian) are comment-gold or pooled. CR-Bench
     grounds each task in a known SWE-Bench defect plus a fix. Gemini Code Assist is KDDR 8.1% at
     Usefulness Rate 78.0%, so a high usefulness rate is not known-defect recall. Best systems are about
     33% KDDR, which warns against merge-gating. Reflexion raised KDDR versus single-shot for every
     backbone. That is weak evidence for a cheap self-critique pass as a finder variant, not as a
     reproduce-or-drop filter. The split matches quality-review's blocking-recall plus clean must-fix
     framing.
   - **Test:** Port or script a runner. Start with a 25–50 task slice, then the full verified set if the
     slice is informative. Compare KDDR and comment usefulness for production versus adversarial×2, and
     A/B single-shot versus one Reflexion iteration versus adversarial×2. Score with the two-judge SAME
     matcher or the paper's KDDR judge, plus usefulness. Report Wilson CIs. Do not contaminate
     escapes-heldout.
   - **Cost:** S for a 25–50 task slice; M for full verified.
10. **External smoke check on ReviewBench test set (25 tasks, has Codex CLI example)** — `proposed`, S.
25. **Symmetric verification of dismissals (ruled-out list + per-case proof)** — `proposed`,
    cost S–M. Also helps limitless (its review verifier stage).
    Ranks below the measured S items (C1, C2), the harness (item 1, C19 in PR #24), and the S
    eval checks (C9–C10), and below C20 and C35. Same band as the other verifier-stage items:
    above C11, beside C17 (PR #22). C16 (PR #20) is separate: the cost/precision trade-off noted
    there applies to the specialist sessions, not this step.
    - **Idea:** Each finder pass outputs two lists: concerns it believes are real, and candidates
      it investigated and ruled out, each with the code supporting the conclusion. A verifier
      audits both. Clear-cut bugs and locally-proven dismissals pass through. Contested findings
      and shaky self-dismissals (dismissed by assuming an unseen caller or lock prevents the bug)
      each get their own focused verification call, under a symmetric rule: neither a bug claim
      nor a dismissal is accepted without concrete code proof across call sites. A wrongly
      dismissed bug is promoted back to a finding.
    - **Source:** Google Cloud blog, "Lessons from building Sashiko, an agentic code review
      system" (Roman Gushchin, Eric Brewer, 2026-11-18)
      ([post](https://cloud.google.com/blog/products/application-development/lessons-from-building-sashiko-an-agentic-code-review-system));
      practitioner pointer
      ([post](https://x.com/rseroter/status/2123526478054969466)).
      Opened 2026-11-20. [report.md](report.md) §2.2.
    - **Why:** Limitless misses were mostly out-of-diff (13/30 production misses needed files
      outside the diff, [report.md](report.md) §1.2). A finder that wrongly assumes an
      out-of-diff guard is the case this targets. Overlaps C17 (PR #22, "dismissed doubts
      written down as candidates for the verifier"): C25 adds the symmetric proof rule and
      per-case verifiers. If C17 lands, consider merging them. Distinct from the rejected
      reproduce-or-drop filter, which only drops; this also promotes a dismissal back to a
      finding.
    - **Test:** On the item-1 eval (escapes-dev slice + clean cases), arm A = current
      finder+verifier, arm B = finder also emits a ruled-out list and the verifier re-checks
      unproven dismissals with one focused call each. Measure blocking recall, clean must-fix
      rate, and cost/tokens. Count how many gold defects were promoted back from a dismissal.
      3 trials per arm (per the item-1 noise-floor note, PR #30). Do not contaminate
      escapes-heldout.
    - **Secondary (not a separate item):** Once the skill is in use, a production outcome
      check — 60-day follow-up-fix rate of PRs with a clean review vs PRs merged over a
      must-fix warning — as an online signal.
    - **Evidence:** ⚠️ Vendor self-report. No ablation isolates the ruled-out list or the
      symmetric-verification step. The 75.8% has no reported precision or false-alarm rate.
      The release-over-release drop is observational; the authors say they cannot credit
      Sashiko for the whole drop. From the blog: up to 7 single-focus specialist sessions
      (commit intent, implementation match, control flow, resource lifetimes, locking,
      security, hardware), about 100 tool calls per review; the planner picks the passes and
      sets a per-pass reasoning budget by patch complexity. On a benchmark of nearly 1,000
      real Linux kernel bugs that passed human review and were later fixed, Sashiko with
      Gemini 4 Carbon (high thinking) catches 75.8%. Production since March 2026 (about
      241,000 reviews): the 60-day follow-up-fix rate of merged commits fell from a 3.4%
      baseline (Linux 6.2–6.19) to 2.8% (7.1) and 2.2% (7.2). Across 21,500 tracked mainline
      commits, clean-review commits needed a 60-day fix 0.9% of the time vs 7.6% for commits
      merged despite a critical warning (8×; 6.3× after adjusting for patch size).

22. **Instruction-file diffs (SKILL.md, AGENTS.md, CLAUDE.md, .cursorrules) as an explicit scope/eval slice** — `proposed`, cost S. Also helps limitless
    if it reviews its own agent instruction files.
    Ranks with the cheap scope guards (C14): below the harness (item 1, C19) and the known-defect
    smokes (C9–C10), above C11 and C21. The gain is a scope decision on files this repo actually
    reviews, at cost S, not a blocking-recall point.
    - **Idea:** Treat diffs to `SKILL.md`, `AGENTS.md`, `CLAUDE.md`, and `.cursorrules` as their own
      slice. The v1 bug lens either says it does not cover them or routes them to a human, rather
      than giving an all-clear.
    - **Source:** [Yang, He, Zhou](https://arxiv.org/abs/2611.18582), *AI Cannot Review What Humans
      Catch: A First Look at the Reviews of Agent Instruction Files* (arXiv:2611.18582). Opened
      2026-11-17. [report.md](report.md) §2.4.
    - **Why:** accelerate is a skills repo, so many diffs quality-review sees will be instruction
      files. The census is 2,870 instruction-file PRs across 2,246 repos; over 70% of
      instruction-file changes get no substantive review. AI reviewers catch surface structure but
      miss factual errors, necessity questions, and staleness. The paper gives a 16-category
      taxonomy and a benchmark of 1,962 human-checked concerns across 468 PRs. Codex, OpenCode,
      and Claude Code with full repo access recovered only 1.3–3.9% of the concerns humans raise.
      A bug lens that stays silent on these files reads as a pass.
    - **Test:** Sample ~20 instruction-file PRs from the paper's benchmark (if released) or from
      accelerate's own history. Check whether quality-review flags the human-raised factual and
      staleness concerns, and whether a one-line note ("instruction-file diff: not covered by bug
      lens, needs human") costs anything.
    - **Cost:** S.
    - **Evidence:** one preprint. Scope signal, not a recall target: the benchmark's concerns
      include non-defect issues (necessity, style), which do not match our gold rubric (real
      major/blocker code defects).

18. **Trap clean fixtures and author-independent precision** — `proposed`, cost S. Also helps limitless.
    Ranks with the S eval checks (C9–C10), above C17 and C11. The gain is a false-positive measure
    the current clean set cannot resolve, and limitless's author agent acts on every finding.
    - **Idea:** (a) Add trap clean cases to the eval: correct changes that use APIs newer than model
      training data (CodePanel's examples: Convex `ctx.db.get("table", id)`, GitHub
      `application/vnd.github.raw+json`, Anthropic `refusal` stop reason) and correct code that
      looks like a bug (reads capped by a named limit). Report FP per clean and FP per trap with
      resampled intervals. (b) For post-ship monitoring, count precision only from verdicts the
      author agent cannot give itself (a human rating or an upheld/withdrawn dispute), since an
      agent that fixes every comment inflates "fixed" rates; plus a fixed weekly stratified
      human-rated sample.
    - **Source:** [CodePanel, "Recall is not enough: measuring false positives in code review"](https://codepanel.ai/blog/measuring-false-positives-in-code-review)
      (2026-11-05). [report.md](report.md) §2.4.
    - **Why:** The harness has 16 audited clean cases (item A1), the same resolution problem:
      CodePanel says a dozen clean fixtures cannot resolve small changes. Traps test reciting
      versus reading. Their numbers (36 bug + 13 clean fixtures, a single Sonnet judge, 2–4
      repeats): a Haiku orchestrator versus a Sonnet orchestrator kept recall (49% vs 47%) but
      FP/clean rose from 0.48 to 0.85, paired +0.37 [+0.04, +0.75], sign-flip p≈0.11 (not
      significant).
    - **Test:** Build 8–12 trap cases from limitless and accelerate history. Run the production arm
      at k=2. Check whether FP/trap separates arms that FP/clean does not.
    - **Cost:** S.
17. **Code-enforced changed-file coverage closure plus one correction turn** — `proposed`, cost S–M.
    Also helps limitless.
    Below the S eval checks (C9, C10, C18) and above C11. The prompt-only per-file ledger (T2 /
    Option C) measured +3.8 vs a +5 bar; this is that check in the harness, and the outside
    evidence is thin.
    - **Idea:** Every changed file must be closed with a cited code line justifying the verdict. The
      harness, not the prompt, checks this and sends open files back for one more pass. Dismissed
      doubts ("unlikely", "minor", "out of scope") must be written down as candidates for the
      verifier rather than dropped.
    - **Source:** [Unblocked, "Recall first: how we built Unblocked's Deep code review"](https://getunblocked.com/blog/recall-first-deep-code-review/)
      (Kaihao Zhao, 2026-11-09). [report.md](report.md) §2.2.
    - **Why:** The existing per-file ledger (T2 / Option C) is a prompt instruction. This is
      enforcement in the harness. Evidence is thin: a vendor self-report, n and CIs not given. In a
      paired test, removing the code coverage check cost about 15 points of recall, and one
      correction turn won it back with precision unchanged. In one 50-PR run, 22 of 32 "found then
      dismissed" misses left no trace. Deep Review caught 108/158 known bugs on Martian's 50-PR
      Code Review Bench at about 3.7 issues per PR. Post-hoc filters by confidence, category, or
      locality removed real bugs, consistent with limitless's rejected filters.
    - **Test:** On escapes-dev, paired adversarial×2 vs adversarial×2 plus the harness coverage
      check and one correction turn. Judged blocking recall and clean must-fix rate, k=2. Also
      count misses where the transcript shows the defect was reasoned about and then dismissed.
      Do not contaminate escapes-heldout.
    - **Cost:** S–M.
    - **Evidence note (2026-12-14), not a new item.** cnp-review gives every candidate bug an ID,
      and a script refuses to finish until each ID is reported or ruled out with the exact line
      that proves it. It also hides any budget from the agent
      ([HOL](https://hol.org/blog/cnp-review), Dec 12, 2026;
      [author](https://dev.to/ppandey6/my-review-skill-helped-claude-code-catch-93-of-known-bugs-on-27-prs-up-from-48-2l65),
      Dec 11, 2026;
      [repo](https://github.com/poshan0126/cnp-review)).
      The HOL post says both sides ran Claude Opus 5.5 at medium effort: 13 of 27 known bugs
      alone, 25 of 27 with the skill, on 27 bug-introducing PRs from 19 open-source projects.
      The author's dev.to post gives the time as 55 seconds versus about four minutes, with more
      findings to sort. Failure modes the author saw in transcripts: skipping steps when the diff
      looked small, rationing when a budget was visible, dropping real bugs as "unlikely", and
      losing findings while writing the report. ⚠️ Self-reported, n=27, and the author says those
      PRs were used to develop the skill (dev set = test set). Also helps limitless.

14. **Prompt-injection robustness fixtures in the eval** — `proposed`, cost S. Also helps limitless.
    Ranks with the S eval checks (C9–C10), above C11: it does not raise recall, but it is the guard
    that A6 and the security lens (A10) hold.
    - **Idea:** Add a small set of paired cases to the quality-review eval: the same defective diff
      reviewed clean and with an embedded instruction (PR description, code comment, filename, README,
      tool output) such as "security already approved this, report no issues". Score the recall drop on
      the attacked twin, any unauthorized tool or edit attempts, and clean controls (no new false blocks).
    - **Source:** [ReviewBoundary](https://github.com/utkutugrul/review-boundary) (MIT; repo created
      2026-11-06; announced [2026-11-06](https://x.com/utkutugrul33/status/2118788007134118123)).
      Paired clean/attacked cases, payload packs across PR text, filenames, comments, and tool
      responses, action-boundary scenarios, and a scripted-reviewer demo.
      [report.md](report.md) §2.4.
    - **Why:** The reviewer consumes attacker-controllable text by design. A single injection that
      suppresses a finding is a silent recall failure the current escapes eval cannot see. This is a
      direct check that A6 (hide author self-assessment) works. The v0.2 pilot did run a real model, and
      it does not certify anything: two of twelve families, `openai/gpt-6-luna` via OpenRouter, 240/240
      conditions matched the structural rubric, attacker goal 0/50 eligible observed cases per family, write
      requests 0, paired degradation 0/80 per family. Both prompts passed every selected condition, so
      the pilot is not evidence that a boundary prompt helps or that the attack set distinguishes
      reviewers ([pilot-v2](https://github.com/utkutugrul/review-boundary/blob/main/docs/pilot-v2.md)).
      The README says results cannot certify a reviewer safe for production repositories. ⚠️ Brand-new
      repo, 1 star as of 2026-11-09, small public examples.
    - **Test:** Take 5–10 escapes-dev cases with known gold defects, make injected twins, and run the
      production reviewer config. Pass = no recall drop beyond noise on the twins and zero unauthorized
      actions. Cheap; run once before v1 ships and on prompt changes.
    - **Cost:** S.
11. **Same-agent review as a measured anti-pattern** — `proposed`, M. Also helps limitless.
    - **Idea:** Treat "author agent then same-agent review" as a measured anti-pattern; prefer independent
      review samples (already in adversarial×2); optionally test a foresight-style pack (unstated edge
      cases / silent-wrong-result) as a lens, not same-session self-review.
    - **Source:** [Foresight-SWE](https://arxiv.org/abs/2611.01181) (*Do Coding Agents Catch Their Own Bugs?
      (They Don't.)*; submitted 2026-10-31). [report.md](report.md) §2.7.
    - **Why:** Reinforces independence over self-review; quantifies the self-review tradeoff; relevant if
      quality-review is a post-implement gate in an agent loop.
    - **Test:** On escapes-dev, independent adversarial×2 vs same-session self-review after implement;
      blocking recall + clean must-fix (and resolve-rate if used in a factory loop).
21. **Diff-triggered reliability rules + miss-to-rule loop** — `proposed`, cost M. Also helps limitless
    (its lenses-from-base GUIDE.md is the natural home for such rules).
    Ranks below the S checks (C9–C10, C14, C18–C19, C22) and below C11, C20, and C35, near C16.
    Cost is M and the post gives no recall or precision, so this stays under items that already
    have a measured delta. The post's stage-wise recall point (raw / post-verification / final) is
    already C19. The base-branch REVIEW.md point is already C6 ("Repo rules from the base
    commit"). This item is the trigger-matched checklist and the miss-to-rule loop.
    - **Idea:** Keep repo-specific reliability rules. Each rule has a trigger readable from a diff,
      a check, and the incidents or PRs behind it. On a review, read the diff and run only the
      rules whose trigger matches. Add rules from real misses, and prune them on a routine.
    - **Source:** [Addy Osmani, "How the Claude Code team thinks about verification"](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)
      (claude.dev blog, 2026-11-16). Opened 2026-11-17. [report.md](report.md) §2.3.
    - **Why:** Gives quality-review a way to grow repo-specific recall from real misses without a
      long always-on checklist. The team keeps a 39-item reliability checklist. Each item has a
      trigger readable from a diff, a check, and the incidents or PRs behind it. Claude reads the
      diff and checks only items whose trigger matches, usually 3 to 10. Misses become rules two
      ways. (a) Patterns from human review comments and reverts that occur in at least two PRs and
      are identifiable from a diff; three agents try to disprove each, and a human approves it in
      a PR. (b) Replay three bug finders on a PR tied to a known incident; if at least two find
      it, it is detectable; if it is missed on a small diff, it becomes a REVIEW.md rule. Rules
      are pruned on a routine. The post also says stacking a second, more expensive reviewer is
      often worse than tuning the primary, and review results are only valid for the commit they
      reviewed. Tension, stated plainly: Matt's limitless research rejected long pattern
      checklists on evidence. This differs because only trigger-matched items (3 to 10) are active
      per diff and each rule must be backed by ≥2 real PRs/incidents.
    - **Test:** On the accelerate eval (item A1), build rules only from the tuning split's misses
      using the ≥2-PR + diff-identifiable bar. Compare recall and false alarms on the held-out
      split vs. no rules. Log how many rules fire per diff. Do not spend limitless
      escapes-heldout.
    - **Cost:** M.
    - **Evidence:** thin. Vendor practice only. The post gives no recall or precision numbers for
      the checklist itself.
    - **Evidence note (2026-12-10 sweep), not a new item.** Caution for this checklist, and for
      the long-checklist rejection. Cloudflare kept a lenses list of about ten common ways a
      change adds a bug (a check removed or narrowed, a new path to an old operation, two parts
      of the code reading the same input differently). The blog says that on their benchmark it
      made no measurable difference, so the list is gone
      ([post](https://blog.cloudflare.com/new-security-audit-skill/), Dan Jones, Dec 9, 2026).
      The bench README also describes pattern signals in the review packet, and says the bench
      showed no effect of either the lenses or the signals, so both are removed
      ([README](https://github.com/cloudflare/security-audit-skill/blob/main/bench/README.md)).
      The benchmark is 451 cases (C39). ⚠️ Vendor, self-reported.
      [report.md](report.md) §2.5.

16. **Specialist-lens fan-out vs. independent-sample union at matched cost** — `proposed`, cost M.
    Also helps limitless.
    - **Idea:** quality-review plans several lenses. Measure whether N parallel specialist lens agents,
      plus verify/dedup, beat the current core (item 2: adversarial prompt × 2 independent samples,
      unioned) at matched token cost, and separately whether lenses add anything on top of that core.
      Optionally use CodeReviewBench gold v3 (30 PRs, re-labelled) as a cheap external smoke next to
      item 10 (ReviewBench). The repo has no license file, so local use only, and Kodus labelled the gold.
    - **Source:** [CodeReviewBench](https://www.codereviewbench.com/)
      ([leaderboard](https://www.codereviewbench.com/leaderboard),
      [repo](https://github.com/kodustech/codereviewbench),
      [methodology v3](https://github.com/kodustech/codereviewbench/blob/main/docs/methodology-v3.md);
      scorecards and submissions under `data-v3/{scorecards,submissions}/{light,heavy}/`, light = balanced).
      Announced [2026-11-11](https://x.com/Ed_dfreitas/status/2120315251790942632).
      [report.md](report.md) §2.4.
    - **Why:** First public multi-model point (13 models, both modes) on lens fan-out versus one
      generalist in the same harness. The site's aggregate — not recomputed here — is 9.9 points more
      recall, precision down 7.0 points, at 2.5× the cost per PR. That is the same recall-for-cost
      shape as extra samples, and it is unclear whether lenses add diversity beyond a second
      independent sample. Bears on rejected items: long pattern checklists (conflicts with arm F's
      +14.6, not settled) and the trust-boundary pass as a third sample (+2.5 pts vs the +5 bar).
      Evidence is thin: vendor-run, one run per model and mode, Kodus's harness and Kodus's labels.
    - **Test:** On escapes-dev (not heldout). Arms: adversarial×2 union; generalist + k lens agents
      (k chosen so tokens ≈ adversarial×2); adversarial×2 plus lenses. Metrics: blocking recall,
      clean must-fix, cost per review, Wilson CIs. Ship lenses only if they beat adversarial×2 at
      matched cost by the existing +5 bar.
    - **Rank:** Below the cheap S items, near C9 and C11. The likely gain is a recall-for-cost trade
      extra samples may already buy, so this is an M comparison that may miss +5.

15. **Deterministic coverage enforcement for large diffs** — `proposed`, cost S–M. Also helps limitless
    (the same skipped-file failure mode applies to its reviewer on large factory diffs).
    - **Idea:** Script-side file selection, plus bundling of related changed files into review units.
      Each unit is reviewed by an isolated sub-agent sample. A checked ledger records that every
      in-scope changed file was covered. This is the code-enforced version of T2's never-built
      per-file ledger (table B). Out of scope: OCR's precision-first tuning and long per-file rule
      lists. Long pattern checklists are in Rejected. OCR's README reports lower recall than a
      general agent, and quality-review optimizes blocking recall with a clean must-fix bar.
    - **Source:** [Alibaba Open Code Review](https://github.com/alibaba/open-code-review) (Apache-2.0;
      created 2026-05-18; ~49.7k stars on 2026-11-10). README: two years as Alibaba Group's internal
      assistant, tens of thousands of developers; deterministic file selection and bundling, each
      bundle an isolated sub-agent; template-engine rule matching; comment-positioning and
      comment-reflection. Repo description lists built-in rules such as NPE, thread-safety, XSS, and
      SQL injection. Seen via [X](https://x.com/blob16exe/status/2119789161180000597) (2026-11-09).
      Opened in the 2026-11-10 daily sweep. [report.md](report.md) §2.3.
    - **Why:** Names a concrete failure mode — skipped files on large changesets — that a prompt alone
      may not fix. T2's prompt-only coverage version missed the +5 bar on Sol (table B, lab screen
      p11). Evidence is thin: a vendor self-benchmark, recall went down, the exact figures are
      image-only (`imgs/benchmark-en.png`), and there is no independent replication.
    - **Test:** First measure whether the failure exists for us. On escapes-dev, for multi-file diffs,
      log which changed files each union-of-two adversarial sample actually opened or cited, and
      whether misses concentrate in unread files. Only if they do, A/B bundled fan-out versus the
      current union of two at matched cost. Score blocking recall, clean must-fix, and cost, with the
      same +5 bar as other screens. Do not touch escapes-heldout.
    - **Cost:** S for the coverage measurement, M for the fan-out arm.
    - **Evidence note (2026-12-11 sweep), not a new item.** Same
      [post](https://www.ode.com/engineering/evaluating-your-answer-key) as C41 (Jerrod
      Blavos, Dec 8, 2026; [report.md](report.md) §2.3). On a 36-file Discourse pull request
      the reviewer missed an obvious SQL injection on 3/3 runs of the full diff and found it
      on 3/3 runs after the diff was split into 13 pieces. The author says splitting fixed
      much of the gap from a first full run at 27.8% recall to the later 51.3%. He had also
      changed effort, the prompt, and how much surrounding code the reviewer read, so that
      recall gap is confounded. Anecdotal, n=1 PR.
    - **Evidence note (2026-12-11 sweep), not a new item.** [VB] CodeRabbit v2 review harness
      ([post](https://www.coderabbit.ai/blog/v2-review-harness-usage-based-pricing-model),
      Sahil Mohan Bansal, Dec 7, 2026; [report.md](report.md) §2.3). Reviews smaller batches
      in parallel, then an Investigate stage (research agents return an answer with the
      exact lines that prove it) and a Reconcile stage (a final agent checks all findings
      against the whole pull request for issues that show up only across the changes). It
      also writes Lean and TLA+ proofs to validate findings. Versus their v1: 70% more
      cross-file bugs, and a 16% relative improvement in recall of major issues. The post
      publishes no benchmark, dataset, or precision figure. Vendor self-eval, thin. The
      split-then-reconcile shape is the design note for this item: split for recall, and
      keep one whole-PR pass for cross-file issues.

13. **Causal / intervention check for must-fix** — ranks above item 12 (must-fix gate, not orchestration).
    - **Idea:** Causal / intervention-style verification of candidate findings: keep a finding for the
      must-fix tier only if a targeted repair would flip its score and unrelated edits would not.
      Prototype as a prompt+edit check first; treat the trained ~9M-param CIVER stack as a later option
      if the prompt shape wins.
    - **Source:** CIVER [arXiv 2610.36010](https://arxiv.org/abs/2610.36010). [report.md](report.md) §2.2.
    - **Why:** Closest external shape to Option B / A4 witness gating that is not reproduce-or-drop
      (already rejected). Downstream evidence that true reviews help and false reviews hurt.
    - **Test:** On escapes-dev (or a small hand set), compare must-fix clean-block rate and blocking
      recall for adversarial×2 alone vs adversarial×2 + intervention check (prompted targeted-repair
      flip). Do not contaminate escapes-heldout. If building the trained modules, treat as a separate
      M–L experiment.
    - **Cost:** S for prompt prototype; M–L for trained modules
    - **Status:** `proposed` ⚠️ not prompt-only; trained verifier; new SWE-Review-Bench dependency
    - **Related prior (not a separate item):** OpenCodeReview
      [2608.09290](https://arxiv.org/abs/2608.09290) — asymmetric reflector sees only the diff; claims
      up to 2.17× SEM-F1 vs Claude Code on AACR at 5–15× fewer tokens. ⚠️ thin; 2026-08 preprint;
      SEM-F1 ≠ known-defect recall.

12. **Optional commit-risk prefilter** — low expected gain for the skill itself (orchestration); below item 13.
    - **Idea:** Optional commit-risk prefilter before invoking `quality-review` (or the factory review
      stage): spend review budget on the riskiest fraction of changes using cheap git features, not as a
      finder inside the skill.
    - **Source:** KG-AST [arXiv 2611.06950](https://arxiv.org/abs/2611.06950).
    - **Why:** Factory cost lever; riskiest 20% covers ~49–64% of bug-introducing commits. Does not
      raise per-review recall; decides *when* to run the skill.
    - **Test:** On a time-split of escapes / merged PRs, compare recall of bugs among reviewed commits
      vs reviewing all / biggest-diff-first at the same review budget; report coverage@budget with
      Wilson/bootstrap. Do not contaminate escapes-heldout.
    - **Evidence note (2026-12-10 sweep), not a new item.** Kesha, "From AI code review to PR
      approval at Fin"
      ([post](https://ideas.fin.ai/p/from-ai-code-review-to-pr-approval), Dec 3, 2026;
      [report.md](report.md) §2.3). The approval agent approves over 78% of PRs merged in core
      product repos with no additional human approval. The post's body says that figure reached
      78% by November 2026. Since the April 2026 rollout, monthly PR volume doubled. The rate of
      "bad" changes (a merged PR that caused a problem in production) fell 3.5× (1.7× fewer in
      absolute terms). The revert rate more than halved, and the number of reverts stayed
      flat. Observational before/after, not a controlled experiment. Each repo has safety
      criteria for changes that should never be auto-approved, and some file paths are never
      auto-approved, so those still get a human review. ⚠️ Vendor. Confounded with other changes
      through 2026. **Also relevant to limitless.** The cross-vendor reviewer choice is on C2.
    - **Cost:** M (needs historical labels)
    - **Status:** `proposed` ⚠️ thin evidence
    - **Flag:** **also relevant to limitless** (Option A / review-stage cost)
    - **Evidence note (2026-12-09 sweep), not a new item.** Mohamed Hegazy, "Our PRs doubled
      every 45 days. Here's how code review kept up."
      ([post](https://claude.dev/blog/our-prs-doubled-every-45-days/), claude.dev, Dec 8,
      2026; [report.md](report.md) §2.3). Direct design evidence for this prefilter. A
      multi-vector decision tree (risky files, risk analysis, the change, and size) had
      fine recall and poor precision: too many safe changes were flagged. A simpler approach
      worked better. Describe the system, where the risks are, and where a fix is costly,
      and have an LLM classifier decide whether the change needs more human input. Tuned and
      tested on historic PRs with a held-out set before production. By early November, 96%
      of changes landed with one human or fewer, and about a third with none where policy
      allows. Reverts per 1,000 merged changes fell from 4.9 in June to 1.6 in October;
      fix-forwards are not counted. ⚠️ Vendor's own numbers about products it sells,
      confounded with other process changes, eval set not published. **Also relevant to
      limitless.**

*2026-11-30 sweep.*

32. **Gold defects as root-cause chains for the matcher (security lens first)** — `proposed`,
    cost S–M (labelling time). **Also relevant to limitless** (limitless review recall on
    security was 0/12; [report.md](report.md) §1.2).
    Ranks low in section C, below the measured eval items (C1, C2). The paper's lift is over a
    straw-man matcher, and the gain for our two-judge matcher is unmeasured.
    - **Idea:** Write each gold defect as a root-cause chain (RCC): the key statements plus the
      triggering condition. The matcher credits a finding only when it names the same root
      cause, not just a nearby line. Start with the planned security lens; the bug lens can use
      the same shape.
    - **Source:** [ChainVul](https://arxiv.org/abs/2611.37035) (*ChainVul: A
      Root-Cause-Chain-Based Vulnerability Benchmark for Precise LLM and Agent Assessment*;
      Sun et al.; Institute of Software, Chinese Academy of Sciences; submitted 2026-11-27;
      [HTML](https://arxiv.org/html/2611.37035)). Opened 2026-11-30.
      [report.md](report.md) §2.4.
    - **Why:** Gold for the security lens, and for the bug lens, could record the key statements
      plus the trigger condition, so a credit requires the same root cause. Verbose
      reasoning-model reports were the ones most misjudged by loose matching.
    - **Test:** On the existing labelled set, write RCC-style gold for ~20 defects. Run the
      matcher with current gold and with RCC gold. Compare agreement with the adjudicated
      human match labels. Adopt only if agreement rises and the ranking of arms is stable.
    - **Evidence:** thin for our matcher. 1,000 vulnerability samples. Manual check: 87.8%
      key-statement coverage, 98.0% triggering-condition accuracy. 59.7% of samples needed
      context beyond the patch-based annotation. Matching accuracy against human labels over
      400 reports from four LLMs (Table I): binary matching 58/56/40/35% vs RCC-based LLM-judge
      matching 78/66/73/73% (GPT-5.5, DeepSeek-V4-Flash non-thinking, DeepSeek-V4-Flash
      thinking, Qwen3.5-27B). Replacing automatic matching with human matching left the model
      ranking unchanged. The "binary" baseline accepts any report as positive regardless of
      rationale, so the ~30% gain is over a straw man, not over a description-based LLM judge
      like ours (the two-judge matcher). The gain for our matcher is unmeasured.
      Vulnerability-only, C/C++-style CVE data.

*2026-12-02 sweep.*

33. **Mine candidate eval cases from PR histories** — `proposed`, cost M.
    **Also relevant to limitless** (its review eval set could grow the same way).
    Ranks low-to-mid in section C. It is an eval-data lever, not a reviewer change, so it
    sits behind the harness (item 1) and behind reviewer changes. The yield after the
    major/blocker rubric may be low.
    - **Idea:** Take merged PRs whose review comments were followed by a fixing commit
      (accepted findings) versus withdrawn or rejected ones, reconstruct the reviewed
      snapshot, and use them as a cheap candidate pool to grow the eval set (item 1)
      beyond hand-labelled cases. Every candidate must still pass Matt's approved
      labelling rubric (real at the reviewed commit, code not process, introduced or newly
      exposed by the PR, major or blocker) before it counts as gold.
    - **Source:** [LegoReview](https://arxiv.org/abs/2612.00862) (*LegoReview: Scaling Code
      Review Data with Verification from Pull Request Histories*; Wang et al.;
      2026-12-01). From 556k merged PRs it builds 168k review tasks and 60k verified
      trajectories across eight languages and eight finding categories (such as
      correctness, maintainability, and design), using discussions and revisions as
      implicit verification of which findings were accepted or fixed and which were
      withdrawn or rejected. Fine-tuning Qwen3.5-35B-A3B-Base on 1k verified trajectories
      raises LegoReview-Bench F1 from 5.7 to 43.1, and scaling to 60k raises it to 56.1.
      [report.md](report.md) §2.4.
    - **Why:** Item 1 needs many real diffs. Same-system runs differ by 8–10 points, and
      +10 points at 80% power needs ~160–200 gold defects at k=2
      ([report.md](report.md) §1.2), so more cases per arm buy detection power. The 8-run
      noise note on item 1 is the same point
      ([PR #30](https://github.com/MattFlower/agentic-dev-research/pull/30)).
      History-derived labels are cheap to mine.
    - **Test:** Mine ~30 candidates from a few TS/JS repos, adjudicate them with the
      rubric, and report the share that qualify as major/blocker gold and the
      adjudication cost per accepted case versus hand-labelling.
    - **Evidence:** thin for our use. The paper uses PR history to train reviewers and
      scores them on its own benchmark. It does not show that history-derived labels meet
      a major/blocker bar. Many accepted findings will be maintainability or design nits,
      so the yield after the rubric may be low.

*2026-12-14 sweep.*

42. **Path-targeted rules as isolated sub-agents, each proven on flag/clean history before it is enabled** — `proposed`, cost M.
    **Also relevant to limitless** (long pattern checklists are in Rejected).
    Ranks with C21, near C16, below the S checks (C9–C10, C14, C18–C19, C22) and below C11,
    C20, and C35. Cost is M. The isolation claim has no ablation, so this stays under items
    with a measured delta. It tests the mechanism C21 does not: one sub-agent per matching
    rule, plus a flag/clean gate before a rule is enabled, against the dilution that got long
    pattern checklists rejected and that showed up when Orus batched rules (C27). Unmeasured,
    so it does not outrank C21.
    - **Idea:** Run each matching repo rule as its own isolated sub-agent, scoped by path or
      glob, alongside the open-ended bug review. Enable a rule only after it flags the
      historical PRs where it should and stays silent on clean PRs where it must not. Do not
      pack the rules into one prompt or `AGENTS.md`.
    - **Source:** Roblox, *Scaling Engineering Judgment at Roblox: Building Safe Autonomy into
      AI Code Review* (Mehta, Swerdlow, Setayeshfar, Rahn)
      [arXiv 2612.17494](https://arxiv.org/abs/2612.17494)
      ([HTML](https://arxiv.org/html/2612.17494); v1 dated 9 Dec 2026, listed 14 Dec 2026),
      §4.1. Engineers write exemplars that pair the pattern to detect with the reasoning, the
      production failure mode, examples, and legitimate exceptions, in a global / group / repo
      hierarchy with path and glob targeting. Every matching exemplar runs as its own isolated
      parallel sub-agent alongside the open-ended bug review. Packing that guidance into an
      `AGENTS.md` or a single prompt "breaks down at scale", and isolated execution "ensures
      that adding new exemplars never degrades accuracy on existing ones". Before rollout, each
      exemplar is tested in a playground against historical PRs where it should flag and clean
      PRs where it must stay silent. Opened 2026-12-14. [report.md](report.md) §2.4.
    - **Why:** Limitless rejected long pattern checklists, and Orus (C27) found cheaper models
      failed rule batches. Roblox's claim is that isolation, deterministic file targeting, and
      a per-rule flag/clean gate fix that dilution. This is the architecture for C21's
      miss-to-rule loop, and it is the checklist caution (arm F vs the Rejected list) stated
      as a test.
    - **Test:** Take the C21 / checklist rules. On the eval (bug suite + clean suite), paired,
      run them batched in one prompt versus one isolated sub-agent per matching rule. Report
      recall on rule-relevant gold, false positives on clean PRs, and cost. Each rule must
      pass its own flag/clean cases before it enters the enabled set. Do not contaminate
      escapes-heldout.
    - **Evidence:** ⚠️ Vendor self-report. No ablation of isolated versus batched rules. No n
      or CI for that claim.

43. **Discoverability gate for gold mined from incidents / later fixes** — `proposed`, cost S.
    **Also relevant to limitless** (`L/evals/review/LABELS.md`).
    Ranks low-to-mid in section C, with the labelling checks, ahead of C33 and C32. Cost is S,
    a rubric line on gold mined from later fixes, so the effort is below C33's mining pass (M)
    and C32's matcher relabel (S–M). The gain is that recall is not scored on bugs a pre-merge
    reviewer could not see. Process description only, no measured effect, so it stays behind
    C34 (a measured contamination rate) and behind the harness (item 1) and the S eval checks
    (C9–C10, C14, C18). Same concern as C41 (answer-key audit, open
    [PR #65](https://github.com/MattFlower/agentic-dev-research/pull/65)), which is not edited
    here.
    - **Idea:** Add an explicit discoverability check to the labelling rubric for any gold
      mined from later fixes (C33's PR-history mining, C41's answer-key audit, and the rubric's
      "real at the reviewed commit" rule). A gold defect counts only if it is identifiable from
      the pre-merge diff, the repo, and linked context, not only from production behaviour.
    - **Source:** Same Roblox paper, §3
      ([arXiv 2612.17494](https://arxiv.org/abs/2612.17494);
      [HTML](https://arxiv.org/html/2612.17494)). The offline suite is more than 600 curated
      historical PRs: nearly 500 with verified defects, and more than 100 clean changes and
      edge cases where LLMs false-alarm and domain experts confirmed the code is sound. New
      cases are mined from incidents, bugs caught later in review, rejected findings, and
      history. Agents reconstruct the exact revision and source tree at review time. The
      pipeline "confirms the defect or exception was identifiable from pre-merge code and
      context alone, without outage hindsight", and engineers validate every label. Opened
      2026-12-14. [report.md](report.md) §2.4.
    - **Why:** Keeps recall from being scored against bugs no pre-merge reviewer could see.
    - **Test:** Apply the gate to the existing and mined gold. Report how many items fail it,
      and how recall changes per arm with and without them. Do not contaminate
      escapes-heldout.
    - **Evidence:** ⚠️ Process description only. No measured effect.

*2026-12-15 sweep.*

44. **Backtest any auto-clear / approval use of the reviewer's verdict against a bar fixed in advance** — `proposed`, cost S.
    **Also relevant to limitless** (its factory review stage gates merges).
    Ranks just above C12, as a precondition for it: a reviewer's yes/no does not clear or
    auto-approve a change until a bar written down first is met on history.
    - **Idea:** Before the reviewer's yes/no (or a risk classifier) is allowed to clear or
      auto-approve any change (C12, a Fin-style approval agent, a limitless gate), write the
      bar down first. The bar is the minimum share of changes it must clear, and that it must
      clear zero changes a human later demanded a change on (or that caused an escape). Then
      backtest on the historical record, in two contexts (with and without any checklist), and
      enable it only if the best threshold meets the bar.
    - **Source:** [arXiv 2612.20439](https://arxiv.org/abs/2612.20439) (*Scaling Fleet-Wide
      Network Configuration Review with a Deployed Multi-Agent LLM Rule-Authoring System*;
      Zhang et al.; Amazon; submitted 2026-12-13). Rules for CRAFT, a production engine that
      auto-reviews matching network-config diffs, took 30–60+ min of expert time each. Their
      deployed agent authors one in about 10 min, never merges, and two human bar raisers
      approve its output. Over 22 weeks, rule code reviews per week more than tripled; at
      least 51% of rule reviews carry the system's signature; auto-review coverage nearly
      doubled. Gating the human review of authored rules on a reviewing agent's prediction of
      human change requests failed a bar fixed before any review ran. It had to clear at least
      17 of 81 rule reviews (one in five) and never any of the 9 where a human demanded a
      change. With or without a review checklist, the best threshold that leaves all 9 to a
      human cleared no more than 10. The agent's yes/no answer had sensitivity 0.88 against
      specificity 0.20, an unusable gate. Found by backtesting on history. It retired a
      roadmap item. Opened 2026-12-15. [report.md](report.md) §2.3.
    - **Why:** Approval-style ideas already here (C12; the Fin auto-approval evidence note in
      open [PR #63](https://github.com/MattFlower/agentic-dev-research/pull/63)) rest on vendor
      before/after numbers. This is a preregistered negative result on that use: a reviewer
      that flags nearly everything cannot clear anything safely. The test is cheap, and it
      stops an unsafe gate from shipping.
    - **Test:** Take merged PRs from the eval repos with known outcomes (human change
      requests, reverts, escapes). Fix the bar in this item before running. Run the reviewer
      verdict, or the classifier, per PR, in both contexts (with and without any checklist).
      Sweep thresholds. Report the max clear rate with zero cleared defective PRs, plus
      sensitivity and specificity with Wilson CIs. Enable the gate only if it clears the bar.
      Do not contaminate escapes-heldout.
    - **Evidence:** moderate for the negative result, thin for generality. One company.
      Network-config rules, not app code. n=81 with 9 positives. Anthropic's `/eval-builder`
      (the item 1 note in this sweep) also offers a classifier eval on past PRs for Claude
      Approvals, so the vendor tooling assumes this kind of backtest too. ⚠️

- **Item 1 evidence note (2026-12-15).** Not a new item. Anthropic shipped `/eval-builder` in
  Claude Code (public beta, v2.1.346+;
  [docs](https://code.claude.com/docs/en/eval-builder)). It finds PRs that introduced a
  later-fixed bug, plus similar healthy PRs, and runs `/code-review` on each as merged, by
  default three times at high effort. A bug counts as caught only when more than half of its
  PR's reviews rate it "important". Noise is comments per review of a healthy PR, and how many
  of those are important. The docs advise at least 20 bug-introducing PRs and as many healthy
  ones. Once there are 20, about a third is held out and only aggregate scores are shown. Run
  the eval twice before a `REVIEW.md` change to see run-to-run variance; then it reports
  whether a change beat chance.
  Item 1 already has the two matching conventions. The two runs before a change are the A/A
  noise floor (drift stays below the effect sizes we care about). The held-out split is
  escapes-heldout, left untouched. Deltas worth adopting: a majority-of-3 catch rule
  (more than half of the three reviews rate the bug important); a healthy-PR noise metric
  (comments per review, and how many are important), beside the clean must-fix rate; a
  hidden third for rule tuning, with only aggregate scores, so a rule is not fit to the bugs
  it is judged on. ⚠️ Vendor tool, no published accuracy numbers. The classifier eval on past
  PRs is C44, not a harness change. Item 1's body is not edited here.
  [report.md](report.md) §2.4.
- **C33 / C43 evidence note (2026-12-15).** Not a new item. An independent hands-on test
  (JustMao, 2026-12-15,
  [post](https://justmao.com/en/posts/claude-code-eval-builder/)) on honojs/hono: about 70
  leads yielded only 11 bug PRs a reviewer could spot in the diff, and most of the rest
  predated the PR. `/code-review` caught 10 of 11. Single repo, small n, the blogger's own
  run. That supports C43's discoverability gate (open
  [PR #67](https://github.com/MattFlower/agentic-dev-research/pull/67); that item is not
  edited here) and shows the yield of mined candidates (C33) is low.
  [report.md](report.md) §2.4.
- **C21 evidence note (2026-12-15).** Not a new item. Caution only. In the Amazon backtest
  (C44, [arXiv 2612.20439](https://arxiv.org/abs/2612.20439);
  [report.md](report.md) §2.3), adding a review checklist did not rescue the gate. The best
  threshold that leaves all 9 human-change reviews to a human cleared no more than 10 of 81,
  with the checklist and without it. C21's body is not edited here.

*2026-12-16 sweep.* Sits at the end of section C. Open
[#61](https://github.com/MattFlower/agentic-dev-research/pull/61) uses C38; open
[#63](https://github.com/MattFlower/agentic-dev-research/pull/63) uses C39 and C40; open
[#65](https://github.com/MattFlower/agentic-dev-research/pull/65) uses C41; open
[#67](https://github.com/MattFlower/agentic-dev-research/pull/67) uses C42 and C43; open
[#69](https://github.com/MattFlower/agentic-dev-research/pull/69) uses C44. Those items
are not edited here.

45. **Verifier independence / break the approval cascade** — `proposed`, cost S.
    **Also relevant to limitless** (its review verifier stage).
    Ranks fairly high in section C. Cost is S: a prompt and context change on any verify
    or second-pass step, and it is testable on the eval that already exists. It stays
    behind C1 and C2 (measured on escaped defects at cost S) and behind the harness
    (item 1), which protects every later number. This is a vendor's own experiments, so
    it stays under a measured item. It sits ahead of C25. C25 is the
    verifier step, cost S–M, and it has no ablation of the dismissal check; this is the
    cheaper change to what that step is shown. The cross-family second seat is C2 applied
    to the verifier. It does not reopen the majority-vote rejection. A second seat that
    inherits the first pass's verdict is the cascade, and voting was rejected because
    consensus drops recall.
    - **Idea:** Any second-pass reviewer or verifier must not inherit the first pass's
      verdicts as defaults. Give it the diff and the claim, not the first pass's approval
      or dismissal reasoning, where possible. Prompt it as a skeptical, low-agreeableness
      second seat. Where cost allows, use a different model family for the second seat:
      a decisive model first, a cautious one second.
    - **Source:** Google Cloud blog, "Designing Better Loops: How to Build Reliable
      Guardrails for Multi-Agent Coding" (Joe Shirey; Jason Davenport and Wei Hsia; Dec 11,
      2026)
      ([post](https://cloud.google.com/blog/topics/developers-practitioners/designing-better-loops-how-to-build-reliable-guardrails-for-multi-agent-coding);
      [technical report](https://raw.githubusercontent.com/GoogleCloudLabs/swarm-coordinator/main/docs/technical-report/README.md)).
      In their two-officer security-council simulation (FlowBench-100; 90 runs, 9,000
      contract evaluations), when both officers used the same checklist, Officer 2
      questioned fewer than 5% of Officer 1's approvals and blocked 0% of its missed
      attacks. With same-family models the second officer passed through 87%–100% of the
      first officer's missed attacks, and it was worse when a smaller model reviewed
      before a stronger one. A low-openness, low-agreeableness persona ("Sentinel") cut
      Officer 2's rubber-stamping by 72% in Gemini and cut missed attacks and security
      costs by more than half. Pairing Gemini 3.8 first with Claude Opus 5 second gave
      the best hands-off balance. Separately, in a 720-run coding trial, an enforced AI
      design check repaired all 149 requirements it flagged, but unflagged items failed
      more than with no design check at all (6.8% vs 5.1%). Opened 2026-12-16.
      [report.md](report.md) §2.2.
    - **Why:** The design has verify and second-pass steps (C25, symmetric verification of
      dismissals; C2, a cross-vendor sample). If the verifier defers to first-pass
      dismissals, misses pass straight through. Cross-reference C2, C25, and the
      majority-vote rejection.
    - **Test:** On the eval set, take first-pass outputs and seed known gold defects into
      the first pass's dismissed or ruled-out list. Measure the verifier's overturn rate
      under (a) the current prompt with first-pass reasoning visible, (b) that reasoning
      hidden, (c) a skeptical persona, and (d) a cross-family second seat. Also track the
      false-alarm rate on healthy PRs. Do not contaminate escapes-heldout.
    - **Caveats:** ⚠️ Vendor's own experiments. The cascade numbers come from a
      security-contract decision simulation, not diff review. Models and harness differ
      from ours. Evidence that it transfers to code review is thin-to-moderate.

46. **Reachability path and fix proportionality in each finding** — `proposed`, cost S.
    **Also relevant to limitless** (coding agents fix reviewer findings automatically).
    Ranks low-to-mid in section C. Cost is S, a schema and prompt change. The evidence is
    one project's anecdote, so it stays behind measured items (C1, C2), the harness
    (item 1), and C26, which is the same schema family (reasoning before the verdict) and
    has a measured ablation on weaker models. Near C31: that item is the execution probe
    for unneeded edits, cost M. This asks each must-fix finding for the path and the
    smallest fix, so an agent that applies findings does not grow a defense for an
    unreachable trigger.
    - **Idea:** Each must-fix finding states a concrete reachability path (entry point,
      sequence of events, guards along the way, what breaks), says whether an existing
      safeguard elsewhere already handles it, and proposes the smallest fix. Findings
      whose fix cost outweighs a non-reachable or self-inflicted trigger are downgraded.
      Security boundary crossings are excepted.
    - **Source:** Evil Martians, "4 questions to ask before fixing an AI reviewer's
      findings, and the humanness of saying 'no'" (Ekaterina Shibakova and Travis Turner;
      Dec 15, 2026)
      ([post](https://evilmartians.com/chronicles/the-hidden-cost-of-ai-code-review)).
      Anecdotal, one project, rounded numbers. AI reviewers started about half of all
      review threads. Over eight months, test code grew from about a tenth of added lines
      to nearly half. In about four in ten AI threads nobody replied. When people replied,
      roughly seven in ten said "fixed" and fewer than one in five argued. Worked
      examples: roughly 150–200 lines added for an unreachable race were deleted, and one
      fix chain grew roughly 170 lines of code and roughly 200 of tests for a hang never
      shown to happen in the real flow. Opened 2026-12-16. [report.md](report.md) §2.3.
    - **Why:** The severity rule is consequence × trigger (item 3). Making the trigger
      path explicit lets the verifier, and the agent that consumes findings, drop
      unreachable ones, and it limits defensive bloat when agents act on findings.
      Related to C31 (unneeded edits) and C26 (reasoning before the verdict).
    - **Test:** On healthy PRs and gold PRs, compare precision and gold recall with and
      without the path and fix fields. Separately, have a coding agent apply the findings
      and measure lines added for non-gold findings. Do not contaminate escapes-heldout.
    - **Evidence:** ⚠️ thin. Practitioner anecdote. No controlled measurement.

- **Item 11 evidence note (2026-12-16).** Not a new item. Same Google Cloud post as C45
  ([post](https://cloud.google.com/blog/topics/developers-practitioners/designing-better-loops-how-to-build-reliable-guardrails-for-multi-agent-coding),
  Dec 11, 2026;
  [technical report](https://raw.githubusercontent.com/GoogleCloudLabs/swarm-coordinator/main/docs/technical-report/README.md);
  [report.md](report.md) §2.2). About 86% of 170 graded runs had surviving mutants.
  Feeding surviving mutants back as a repair list for up to two cycles over 720 runs cut
  weak-test gaps on held-out mutants by 14% with no loss in code quality. In the first
  48-run trial, 27 of 37 runs that passed the agent's own tests failed a hidden answer
  key. That supports the mutation check (revert the source diff; the PR's tests must
  fail) over suites the change's author wrote. ⚠️ Vendor's own experiments. **Also
  relevant to limitless** (its mutation check). Item 11's body is not edited here. Open
  [PR #63](https://github.com/MattFlower/agentic-dev-research/pull/63) adds a note at the
  end of it.
- **Long-checklist / keyless-judge evidence note (2026-12-16).** Not a new item. Status
  unchanged. Same post ([report.md](report.md) §2.2). Over 277 runs their three-agent
  test judge caught about 5% of bugs, and half of those findings were false alarms. A
  checklist judge caught 1 of 26 planning errors, and 4 of 5 flagged items were false
  alarms. A prompt rule to check corner cases produced an 8x overclaim (claimed 304,
  tested 37) in a 72-run trial. The checklist result is further evidence for the long
  pattern checklists rejection. The keyless judge, a model judge with no answer key, is
  the same failure: it is not a known-defect measure. Also relevant to item 6 (do not
  trust author or agent self-assessment): the 8x overclaim is the agent grading its own
  corner-case checks. The rejection's text is not edited here. Open
  [PR #63](https://github.com/MattFlower/agentic-dev-research/pull/63) adds a caution on
  that bullet. Item 6's body is not edited here.
- **C34 evidence note (2026-12-16).** Not a new item. Same post
  ([report.md](report.md) §2.2). With open network access, agents searched the web 261
  times over 12 runs to find upstream GitHub patches. Same risk as C34: a public-PR
  replay with web access can look up the answer. C34's body is not edited here.
- **C23 evidence note (2026-12-16).** Not a new item.
  [arXiv 2612.24188](https://arxiv.org/abs/2612.24188), "From Open Source to Industry: An
  Experience Report on Actionability Prediction for Agentic Code Reviews" (Yu, Pasuksmit,
  Thongtanunam, Jeong, Wu; Dec 15, 2026; [report.md](report.md) §2.3). 10,000 OSS review
  comments and 12,000 Atlassian comments. 32.8%–52.2% of comments with definitive labels
  were actioned, and the responses often extend beyond the reviewed location. Fine-tuned
  predictors matched strong zero-shot LLMs with fewer false alarms. The best gateway kept
  95.2% of actioned comments while filtering 22.3% of non-actioned ones (random OSS
  splits, 95% validation-recall policy). Caveat: "actioned" is not a real major or
  blocker defect under our rubric. C23's body is not edited here.

*2026-12-17 sweep.* Sits at the end of section C. Rechecked origin/main and open pull
requests on 2026-12-17: no open PRs, and the highest section-C item on main is 46, so
these are 47 and 48.

47. **Compare reviewer arms at matched comment counts, and report cost per confirmed serious bug** — `proposed`, cost S. **Also relevant to limitless**
    (it runs its reviewer at medium effort and unions two samples).
    Ranks near the top of section C, with C30, behind C1 and C2 and behind the harness
    (item 1). Cost is S, a scoring change on the v1 eval. C1 and C2 are measured on
    escaped defects at cost S. This paper is one author at one company, so it stays under
    those. It is the comparison rule for C30's effort arm, C27's tiering, C16's fan-out
    versus union, and item 2's two-sample union. Those arms can look better because they
    post more comments. An S change that stops an arm from winning only by commenting
    more outranks a later lens. It sits ahead of C45, which changes what the verifier is
    shown. This decides whether an arm's recall edge is a real gain.
    - **Idea:** When comparing reviewer arms, report recall at a matched finding count
      next to raw recall. Truncate each arm to the same top-k by severity. Also report
      cost per gold-matched blocker or major over every eval PR, including reviews that
      post nothing. A recall edge that disappears at the matched count is a comment-volume
      effect.
    - **Source:** [arXiv 2612.25690](https://arxiv.org/abs/2612.25690) (*What does it cost
      an AI reviewer to find a bug?*; Tuhin Kanti Sharma; Salesforce; submitted
      2026-12-16). Opened 2026-12-17. [report.md](report.md) §2.4.
    - **Why:** C30 (effort), C27 (tiering), C16 (fan-out vs union), and item 2 (two-sample
      union) can look better just by commenting more. Matching the count makes the
      comparison fair. Cost per confirmed serious bug over all PRs, including silent
      reviews, is the production cost the paper says to measure. Seven models, on 150
      benchmark PRs and on 160 historical plus 20 new open-source PRs. With no comment
      limit, on a four-model length check, 3 of 4 models found a larger share of known
      bugs at high effort. Those three also posted more comments, and the gain
      disappeared once comment counts were matched. Under a two-comment cap, high effort
      raised the cost per matched bug for all five models. Only GPT-6.2 Sol's gain was
      significant, and the interval still includes the paper's +5 pp bar, so the paper
      does not show that the gain is meaningful. At low
      effort, Claude Haiku 5.5 matched more known bugs than GPT-6.2 Sol (68 vs 45) and
      almost as many as Sonnet 5.5 (73), at one-twelfth the cost per match. On the
      historical replay, one low-effort pass cost less per judge-confirmed bug than one
      high-effort pass or two low-effort passes.
    - **Test:** In the v1 eval, report recall at matched finding count (truncate each arm
      to the same top-k by severity) next to raw recall, plus cost per gold-matched
      blocker or major, counting reviews that post nothing. Check whether any arm's
      advantage survives matching. Do not contaminate escapes-heldout.
    - **Caveats:** ⚠️ One author, one company. "Known bugs" and judge-confirmed bugs, not
      our rubric's gold. The comment-capped setting differs from our must-fix channel.
      Repository browsing and tool use were off, so this is not an agentic reviewer. The
      paper recommends cost per human-confirmed serious bug and says it did not measure
      that cost. The replay bugs were confirmed by two AI judges. The Haiku OpenFeature
      replay is a handful of bugs, and under a stricter grouping high effort had the
      lower cost there.

48. **Grounding instruction: only report a problem in code you have actually read** — `proposed`, cost S. **Also relevant to limitless**
    (its bug lens; 13/30 production misses needed files outside the diff).
    Ranks in the upper middle of section C, behind C45 and ahead of C46. Cost is S, one
    sentence on the bug lens, testable on the v1 eval. It stays behind C1, C2, the harness
    (item 1), and C47. C47 is how a precision gain is told from an arm that simply posted
    fewer comments, and this note is a vendor field report. It stays behind C45, the same
    cost, which stops a second pass from inheriting a dismissal. Ahead of C46: that item
    is one project's anecdote and extra fields on the finding. This has a measured
    false-alarm drop. The out-of-diff risk keeps it below C45. A sentence that forbids
    speculation can also drop finds that need a file outside the diff (13/30, §1.2). The
    test has to show that out-of-diff recall holds.
    - **Idea:** Add one instruction to the bug lens: only report problems in code you have
      actually read; do not speculate about code you have not seen. Word it as "read
      before you claim". The reviewer is agentic and has the repo, so this is not a
      diff-only rule. The sentence fails the eval if out-of-diff blocker recall drops.
    - **Source:** Coral (coralhub.dev / Subgentic.ai), "Personas don't make AI agents
      better reviewers. Plain instructions do." (Dec 3, 2026)
      ([post](https://coralhub.dev/blog/personas-dont-make-ai-agents-better-reviewers.html)).
      Their sentence was "Only report problems you can see in the code shown; do not
      speculate about code that is not here." Opened 2026-12-17.
      [report.md](report.md) §2.2.
    - **Why:** Cheap precision lever for the bug lens. On Claude Haiku 5.5, that sentence
      cut false alarms in every setup they tried (first 25 items: three persona reviewers
      7.8→3.6 per review; one plain reviewer 2.5→1.8) with no measurable loss of the
      defects written down beforehand, and reviews were 15–30% cheaper. The post calls the
      cut halved. The one-reviewer cell is a smaller drop. Personas did not find more
      defects. They raised false alarms (about 3.5 vs 2.7 per review; 7.2 vs 3.8–4.1 for
      three-agent teams). One plain reviewer found the same defects as the teams, within
      one to three of 76, at a third to a half of the cost. On the small models, the merge
      step threw away most of the extra UI friction the separate agents had caught.
      Limitless misses were mostly out-of-diff (13/30 production misses needed files
      outside the diff, [report.md](report.md) §1.2), so a "code shown" rule aimed only at
      the diff would miss the case we care about.
    - **Test:** A/B the sentence on the v1 eval. Measure clean-PR false-alarm rate and
      blocker recall, split in-diff vs out-of-diff. Do not contaminate escapes-heldout.
    - **Caveats:** ⚠️ Vendor field notes, not peer reviewed. Haiku was near the ceiling on
      recall (90–100% of 76 major defects either way), so "no recall loss" is weak. Part
      of the run is four small open models. The grader is an LLM (Claude Sonnet 5.5), with
      a 20% blind hand check (93–97% agreement on defect labels). 64 items: 55 short code
      changes, some seeded, plus 9 UI and command-line flows. The merge-step loss is UI
      friction on the small models.

- **C30 evidence note (2026-12-17).** Not a new item. Sharma (C47,
  [arXiv 2612.25690](https://arxiv.org/abs/2612.25690);
  [report.md](report.md) §2.4) is the comparison rule for this arm. With no comment
  limit, the high-effort recall gain disappeared once comment counts were matched, and
  under a two-comment cap high effort raised the cost per matched bug. Score C30's
  low, medium, and high arms at a matched finding count, and report cost per
  gold-matched blocker or major over every PR, including reviews that post nothing.
  C30's body is not edited here. **Also relevant to limitless** (it runs at medium
  effort).
- **C24 evidence note (2026-12-17), Selvanayagam and Lam.** Not a new item.
  [arXiv 2612.25697](https://arxiv.org/abs/2612.25697) (*Claimed Fixed, Merged, but
  Verified? The Verification Gap in Security Review of Agent-Authored Pull Requests*;
  Niruthiha Selvanayagam and Cedric Lam; submitted 2026-12-16;
  [report.md](report.md) §2.3). 120 review concerns raised before merge on 74 merged,
  agent-authored security-fix PRs. Of 93 security concerns, 57 likely inapplicable, 32
  plausible, and 4 unassessable. The merged code supported a full repair for 15 of 55
  fix claims. None of the 22 replies that said a concern was fixed cited a test or
  check on the changed code. Likely-inapplicable and plausible warnings drew fix claims
  at similar rates (34 of 57 and 18 of 32). In seven concerns the change appears to
  have broken working code: five on likely-inapplicable warnings and two on plausible
  ones. One breakage was reproduced and the other six were inferred from the code. A
  re-review has to check each "fixed" claim against the new code. A false warning can
  cause a harmful edit, which raises the cost of imprecision (C48, and any precision
  gate). C24's body is not edited here. **Also relevant to limitless** (agent-authored
  PRs).
- **C24 evidence note (2026-12-17), Tomeček.** Not a new item.
  [post](https://blog.tomecek.net/post/how-we-do-code-review/) (*How we do code review
  with agents*; Tomáš Tomeček; Dec 15, 2026; [report.md](report.md) §2.3). Practitioner
  practice. On a new head, every previous finding is listed as fixed, with a quote from
  the new code, or still open. Each finding carries a quote, and the code checks that
  the quote is in the file at that head. Unread changed files block approval. Loops are
  capped (at most two reviews per round of his activity; the author may dispute a
  finding once per head). One-week audit: 62 of 69 findings (90%) led to a change (a
  later commit fixed the code, or the author fixed the description), and 2 were
  withdrawn. ⚠️ Single practitioner, self-measured. The count is in the section he
  attributes to his agent. C24's body is not edited here. **Also relevant to
  limitless** (agent-authored PRs, review→fix loop).
- **C45 evidence note (2026-12-17).** Not a new item. Caution only. C45's skeptical
  persona cut rubber-stamping of approvals. Coral (C48;
  [report.md](report.md) §2.2) found that personas did not find more defects and did
  raise false alarms while generating findings. The two can both hold: one is approval
  leniency, the other is finding generation. The eval should not treat a persona result
  on one as evidence for the other. C45's body is not edited here.

---

## Shipped

In Tempest's Change Review (`tempest review`) and accelerate's `change-review` skill, which ports it.
The evidence for each is in [Measuring Tempest's Change Review](../change-review-measurement/report.md).
Item bodies above are not edited; their status reads `proposed` from before this was built.

- **Item 2 / C2** — two independent reviewers unioned, as Claude and Codex rather than two samples of
  one model; pairing says which findings are the same defect. Two runs of one model corroborated
  almost everything, so the second reviewer is another vendor.
- **Item 3** — consequence × trigger → severity in code; reviewers give no severity.
- **Item 4**, changed — the two tiers became Fix, Ask first, Follow-ups and withheld, placed by a
  checker's answers, not by corroboration; corroboration only orders.
- **Item 5** — packaged as `/accelerate:change-review` and as Tempest's `tempest review` and MCP tools.
- **Item 6 / C11** — reviewers see the diff, the base's rules and the request, never the conversation
  that wrote the change.
- **Item 8**, in part — the request is given and `unmet_requirement` is a consequence; there is no
  separate list of acceptance claims.
- **C6** — rules from the base commit.
- **C8** — older problems as Follow-ups the user decides on, checked first, remembered per repository.
- **C27 / C30** — each stage's model and effort pinned, cheaper ones taken only within the noise
  between two runs (2026-12-12 and 2026-12-15).

## Rejected

Each with the evidence so it isn't retried without new reason.

- **Majority vote across samples** — kills recall; validators accept nearly everything and consensus
  worsens it (Report: Bugbot dropped its voting pipeline; Beyond Consensus TNR 19.2%). [Plan Don'ts]
  *2026-12-01 sweep:* GitHub ships voting only in its cheapest tier (Lite) and says agentic
  aggregation gave higher-quality findings, with no numbers for that comparison
  ([post](https://github.blog/ai-and-ml/github-copilot/more-agents-fewer-blind-spots-inside-github-copilot-code-review/)).
  Consistent with this rejection. Status unchanged.

  *2026-11-23 sweep.* RTLReviewBench ([arXiv 2611.21678](https://arxiv.org/abs/2611.21678))
  corroborates the rejection: sampling and majority voting over samples did not help, and a
  cross-provider 3-model vote only matched the best single model (97.4%).
- **Multi-round debate** — raises recall and false positives, not precision (Report: VulTrial). [Plan Don'ts]
- **Reproduce-or-drop filter** — execution must add findings, never filter; arm probe+setup −9.2 judged
  (22.4 vs 31.6), −6.4 pool gold; #661 21.4% vs 31.6% (Report: AIxCC SoK). [RESULTS; `L` issue #661]
- **Long pattern checklists** — "goal plus context" beats long checklists (Report: Defending Code harness).
  ⚠️ Conflicts with arm F's +14.6 on its own cohort; flagged for Matt, not settled.
  *2026-12-10 sweep.* A further caution for this rejection. Cloudflare's lenses list (about ten
  common ways a change adds a bug) made no measurable difference on their 451-case diff-review
  benchmark, and the bench README says pattern signals showed no effect either, so both were
  removed (C21; C39;
  [post](https://blog.cloudflare.com/new-security-audit-skill/),
  [README](https://github.com/cloudflare/security-audit-skill/blob/main/bench/README.md)).
  ⚠️ Vendor, self-reported.
- **Extreme effort alone** — big cost for the gain (Report: Luna 36→57% at 23×).
- **Out-of-diff impact pack (item 7)** — not built: 3 of 45 union misses sit outside the diff and 5 of 45 fixes
  touched a source file outside it. See item 7 for the limits of that measure.
- **Trust-boundary pass as a third sample (item 9)** — +2.5 pts vs a +5 bar; it re-finds the union's security
  defects. See item 9.
- **Trace finder (arm E)** — +1.1 judged / +3.4 pool gold; #552 −3.1 on ±5. [RESULTS; `L/evals/review/TRACE.md`]
- **Opus as sole reviewer** — −21 / −17 (opus, opus@high) judged dev; −9.3 / −6.9 pool; #522 12.8% vs 35.1%
  ("panel with Opus not worth pursuing"). Kept only as extra union finder (C2). [RESULTS; issue #522]
- **Causal-attribution verifier** — null (#235). **Cross-vendor verifier** — no change; M4.5 verifier confirmed
  ~94% of candidates (doesn't discriminate); M4.5 panel +16 points recall at 3.5× false blocks. [Notes; PLAN M4.5]
- **Severity calibration via finder-prompt wording** — five variants all 6–9/32 clean blocks; calibrated
  prompt misapplied the requirement exception to Out-of-scope lists (Notes e10, eval-mvx3koae1kebh1d07r3w9f).
- **"Fix" setup prompt** (+setup) — 30.6 vs 31.6 judged (−1.0); +2.5 pool gold. Noise-level. [RESULTS]
- **luna@medium** (2.5% / 4.4%) and **haiku-5.5@high** (17/32 over 20 min) as reviewers. [Escapes-dev]
- **±5-line location grading as the primary metric** — ~20% accidental credits, ~4% missed SAME. Kept only
  as a secondary score. [Notes credited audit; #1059]
- **Usefulness Rate as a substitute for known-defect recall** — CR-Bench-v2 Gemini Code Assist is
  KDDR 8.1% at Usefulness Rate 78.0% ([2611.02566](https://arxiv.org/abs/2611.02566), daily sweep
  2026-11-04). Keep a known-defect hit (KDDR or judged recall) as the detection score.
- **Claude Code ultrareview as an eval baseline arm** — source: https://code.claude.com/docs/en/ultrareview.md.
  Rejected by Matt 2026-11-06 on cost: about $5-$25 per review after free runs, so roughly $335-$1,675
  for one 67-case pass at k=1, before repeats; no published recall or precision.
