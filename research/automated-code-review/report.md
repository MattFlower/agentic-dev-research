# Automated code review

*Draft 1, 2026-10-31.*

*Sweep 2026-11-02: ultrareview description (§2.6), ORION, Macroscope Terra note. Eval-baseline arm rejected 2026-11-06.*

*Sweep 2026-12-02: PR-history eval mining (LegoReview, C33; §2.4), FineCR test-adequacy gap
(§2.5), Codit-Bench (§2.4). Opened 2026-12-02.*

*Sweep 2026-12-01: GitHub Copilot multi-reviewer post (§2.2), explain-and-fix replication (§2.4). Opened 2026-12-01.*

*Sweep 2026-11-30: ChainVul root-cause-chain gold (§2.4), four-reviewer overlap (§2.2), Sensor on Martian (§2.4), link ranking off-scope (§4). Opened 2026-11-30.*

*Sweep 2026-11-27: unneeded edits in agent patches (§2.5). Opened 2026-11-27.*

*Sweep 2026-11-26: reviewer effort (§2.4), CyberDual (§2.5), fix-loop deletion check (§2.4), Grapim benchmarks (§2.4), AI-code issue taxonomy (§2.4). Opened 2026-11-26.*

*Sweep 2026-11-25: trajectory-informed review (§2.1), operational security ground truth (§2.5). Opened 2026-11-25.*

*Sweep 2026-11-24: Orus (§2.2, §2.3), Claude Ship (§2.3), Teamscale (§2.2), ReviewBench gold provenance and CodeHealth (§2.4). Opened 2026-11-24.*

*Sweep 2026-11-20: Sashiko (§2.2), extracted review rules (§2.3). Opened 2026-11-20.*

*Sweep 2026-11-06: KG-AST (§2.1), CIVER (§2.2), Brokk [VB] (§2.2). Opened 2026-11-06.*

*Sweep 2026-12-10: Cloudflare diff-review security benchmark (C39; §2.5), find-something-else passes (Fin, C40; §2.2), Codacy rebuild ablations (§2.4, C30 and C27), SysAudit (§2.5, C36), practitioner floor/ceiling note (§2.4). Opened 2026-12-10.*

*Sweep 2026-12-07: invariant-first proof pass (Anthropic logic bugs, C36; §2.5), ReviewBench-M note (§2.4). Opened 2026-12-07.*

*Sweep 2026-12-11: answer-key audit (ode.com, C41; §2.4), diff-splitting on C15 (ode.com and
CodeRabbit v2 [VB]; §2.3), mid-tier reviewer cost (ode.com, C27; §2.2), shelf life of LLM
findings (§2.4). Opened 2026-12-11.*

*Sweep 2026-12-08: documented-error-path check (Green CI swallowed errors, C37; §2.5), reviewer-effort v2 (§2.4, C30 and item 2), QuantLib spec census (§2.5). Opened 2026-12-08.*

*Sweep 2026-12-09: guard-completeness check (SteelYourHeart, C38; §2.5), ReviewBench volume inflation (Qodo; §2.4, item 1), Anthropic outcome-based eval and risk routing (§2.3, item 1 and C12), StrixBench White (§2.5). Opened 2026-12-09.*

*Sweep 2026-12-14: Roblox path-targeted exemplar sub-agents and discoverability gate (C42, C43; §2.4), Kurokawa parallel lenses (§2.2). Opened 2026-12-14.*

*Sweep 2026-12-15: preregistered auto-clear backtest (Amazon CRAFT, C44; §2.3), /eval-builder docs and JustMao hands-on (§2.4, item 1, C33, C43), PreMortem payoff judges (§2.4, C30). Opened 2026-12-15.*

*Sweep 2026-12-16: verifier independence (Google Cloud "Designing Better Loops", C45; §2.2), reachability and fix proportionality (Evil Martians, C46; §2.3), actionability prediction (arXiv 2612.24188, C23; §2.3), Semgrep Preflight later-history replay (§2.5). Opened 2026-12-16.*

*Sweep 2026-12-18: file-coverage overclaim (Tara Research, C49; §2.4, §2.2), cross-provider resolve rate (JetBrains, C2; §2.2, §2.4), multi-harness ReviewBench graph (Zeroshot, C2 and the disproof verifier; §2.2, §2.4), context rot (mux; §2.1), GitLab Standard review (§2.1), Copilot Day review effort (§2.2, §2.3), Claude Code --stack (C50; §2.6). Opened 2026-12-18.*

*Sweep 2026-12-04: security-lens eval with matched benign controls (VeilPRBench, C35; §2.5). Opened 2026-12-04.*

*Sweep 2026-12-03: answer-lookup guard (Frontier Review, C34; §2.4), cross-lab pairs
(C2; §2.2), MergeReady-Bench (§2.4), closing findings (§2.3). Opened 2026-12-03.*

*Sweep 2026-11-09: ReviewBoundary (§2.4), Codex custom review rules (§2.3), Devin Review 2.0 (§2.3). Opened 2026-11-09.*

Status: first draft, written to be revised once Matt's prior docs are folded in further. Every
external source below was opened on 2026-10-31, except the 2026-11-02 sweep items named above,
CR-Bench-v2 (opened in the 2026-11-04 daily sweep and again on 2026-11-05), Foresight-SWE
(opened 2026-11-05), KG-AST, CIVER, and the Brokk post (opened 2026-11-06), ReviewBoundary, the Codex custom-rules post, and Devin Review 2.0 (opened 2026-11-09), Alibaba Open Code Review (opened 2026-11-10), CodeReviewBench and Sam on verification layers (opened 2026-11-11), Unblocked, CodePanel, and Patchlight (opened 2026-11-12), the Kodus engine article (opened 2026-11-13), the Claude Code verification post and instruction-file review paper (opened 2026-11-17), Sashiko and the extracted-rules study (opened 2026-11-20), Orus, Claude Ship, Teamscale, ReviewBench gold provenance and CodeHealth (opened 2026-11-24), trajectory-informed review and operational security ground truth (opened 2026-11-25), reviewer effort, CyberDual, fix-loop deletion, Grapim and AI-code taxonomy (opened 2026-11-26), unneeded agent edits (opened 2026-11-27), ChainVul, reviewer overlap, Sensor and link ranking (opened 2026-11-30), GitHub Copilot multi-reviewer and explain-and-fix replication (opened 2026-12-01), LegoReview, FineCR and Codit-Bench (opened 2026-12-02), the 2026-12-03 sweep (Frontier Review, MergeReady-Bench, and "Did the Finding Go Away?"), VeilPRBench (opened 2026-12-04), the Anthropic logic-bugs post and ReviewBench-M (opened 2026-12-07), and Green CI swallowed errors, reviewer-effort v2, and the QuantLib spec census (opened 2026-12-08), and SteelYourHeart, the Qodo ReviewBench volume post, the Claude Code PR-doubling post, the Oct 15 Claude Code review post, and StrixBench White (opened 2026-12-09), and the ode.com answer-key post, the CodeRabbit v2 harness post, and The Shelf Life of LLM Findings (opened 2026-12-11), and the Roblox review paper (arXiv 2612.17494) and Kurokawa's parallel-lens post (opened 2026-12-14), and the Amazon CRAFT rule-authoring paper (arXiv 2612.20439), Anthropic's /eval-builder docs, the JustMao hands-on, and PreMortem (arXiv 2612.21234) (opened 2026-12-15), and the Google Cloud "Designing Better Loops" post and its technical report, arXiv 2612.24188, the Evil Martians post, and Semgrep Preflight (opened 2026-12-16), and the Tara Research Overclaim Index, the JetBrains multi-provider review post, the Zeroshot ReviewBench graph, the mux context-rot post, the GitLab 19.7 Standard code review post, the GitHub Copilot Day Q&A, and the Claude Code v2.1.352 release notes (opened 2026-12-18); anything that could not be opened is listed in "Not verified". Numbers from different benchmarks are not comparable.

**Precedence for Matt's figures** (as instructed): the 2026-10-31 escapes-dev run beats Phase 0
`RESULTS.md` (2026-10-29), which beats the working notes on overlapping figures; where the notes
are newer than RESULTS (sections e6–e10, 2026-10-31), the notes win.

Tags: **[Matt]** = Matt's prior work (limitless repo or attached docs), **[PR]** peer-reviewed,
**[arXiv]** preprint, **[IB]** independent benchmark, **[VB]** vendor post, **[doc]** vendor docs,
**[X]** practitioner post, ⚠️ thin evidence.

Limitless links are pinned to commit `fb48dbc` (main, 2026-10-31 21:52 EDT):
`L/` = `https://github.com/MattFlower/limitless/blob/fb48dbc76fc6424787e4a1909a602d280ad8b522/`.
Matt's attached docs (not in the repo): *Fix the ruler, then widen the search* ("Report"),
*Review stage: plan to gain ≥10 points* ("Plan", draft 1 2026-10-29), Phase 0 `RESULTS.md`
("RESULTS"), *Fresh review runs on escapes-dev (2026-10-31 overnight)* ("Escapes-dev"), the
review-stage working notes ("Notes"), and the approved labelling rubric ("Rubric", 2026-10-30).

---

## What is already built and measured: read before a sweep

*Added 2026-12-17.* §0 below describes where things stood on 2026-10-31. Since then this report's
design has been built and measured as **Tempest's Change Review** (`tempest review`) and ported to
accelerate as the **`change-review` skill**. What was built, measured and dropped is in
[Measuring Tempest's Change Review](../change-review-measurement/report.md), whose "Sources behind
the design" table maps each decision to the section or backlog item here it came from. Before
proposing an item, check whether it is below; new evidence for one is an evidence note on it, not a
new item.

**Built** (backlog items in brackets):
- Two independent reviewers, Claude and Codex, findings unioned, no voting [item 2, C2].
- Reviewers report consequence, trigger and origin; a fixed table sets severity [item 3].
- Rules read from the base commit [C6]; reviewers never see the conversation that wrote the change
  [item 6, C11]; the request is given, and an unmet requirement is a consequence [item 8, in part].
- A focused Codex pass over the filters and output paths a change adds, which found 5 of 8 privacy
  defects general review missed [related: C20, C38].
- A checker that answers, per finding, whether it holds, whether the change caused it (or adds a new
  route to older code), and whether something written says it is meant, with a quotation; and a
  reading question for findings that hold only under one reading of the request [related: C13, C46].
  Code places each finding in **Fix**, **Ask first**, **Follow-ups** or **withheld**.
- Older problems offered as follow-ups the user decides on, remembered per repository [C8].
- Each stage's model and effort pinned, cheaper settings taken only within the noise between two
  runs [C27, C30]: Opus 5.5 at high, Haiku 5.5 for ordering Ask first, Codex on GPT-6.2 Astra at
  medium.

**Measured and dropped:** a verifier as the route to Must fix; two runs of one model as
corroboration; Claude for the focused pass; Codex as the checker; Gemini 4 beside Claude; Fable as
reviewer or checker; Sonnet or Haiku for the reading question; Codex on GPT-6.3 Astra.

**Selected for a shadow trial.** Asking the main checker to compare every delivery route
recovered two required defects but moved two others out of Fix. The
[targeted second opinion](../change-review-measurement/second-opinion-models.md) uses Terra
medium only for focused Follow-ups in added files. Both recoveries came from one PR.
The trial will measure possible moves to Ask first without changing the review people see.

**Open there:** how much fixing a review's findings grows a change; judgement calls with no written
intent that still reach Fix; pairing and matching past follow-up decisions, not measured.

## 0. Where accelerate starts

- **There is no code-review skill in accelerate yet.** The repo (`MattFlower/accelerate@15bda99`)
  has one skill, `skills/human-review/`, which turns a change into an HTML review page for a
  person; it is not a defect finder. No issues or PRs exist; no prior code-review, eval or backlog
  docs are in the repo.
- Conventions a new skill should follow, from `human-review`: self-contained skill folder
  (`SKILL.md`, `scripts/`, `references/`), zero-dependency Bun/Node CLI, code on the page comes
  from git not the model, a "precision check" that re-opens every cited line, private output under
  `<repo>/.<skill>/`, and a "feedback → agent" loop. Plugin manifest `.claude-plugin/plugin.json`
  loads `./skills/`, so a new skill is invoked as `/accelerate:<name>`.
- `human-review/SKILL.md` says "in one production study, about one in five AI review comments made
  claims the diff didn't support" without a citation. I couldn't trace it to a source; it should
  get one or be reworded.

## 1. Matt's prior work is the main evidence base [Matt]

Limitless (a software factory) has run a measured, pre-registered review-improvement program
since 2026-09-28. Its datasets, labelling rules and results outrank anything generic here,
because they were measured on real escaped defects in a TypeScript repo with the same two CLIs
(Claude Code, Codex) this skill must run in.

### 1.1 What limitless's docs and evals contain

- `L/docs/research/08-code-review.md` (2026-09-28): literature + industry survey, Limitless's own
  outcome data (54 escaped defects; recall, not pickiness, is the problem), the M4.5 design.
- `L/docs/research/14-review-strength.md` (2026-10-14, appendices to 10-31): error analysis of the
  30 production misses, a literature scan by lever, pre-registered proposals A1–A8, lab-prompt
  variants (App. C) and severity calibration (App. D).
- `L/docs/EVALS.md`: harness design — evaluate in our own harness, deterministic graders,
  contamination-proof standalone checkouts and *snapshot mode*, Wilson intervals, paired
  bootstrap, `eval regrade`/`resume`, escape-case generation.
- `L/evals/review/cases.json` (243 cases: 198 real, 45 clean; splits dev 49, heldout 33,
  escapes-dev 51, escapes-heldout 57, 53 unsplit) and `L/evals/review/LABELS.md` (every
  pre-registered labelling rule, audit and outcome), plus `TRACE.md` / `trace-*.json` (variant E).
- `L/src/evals/judge.ts` (two-judge semantic matcher, landed as PR #1059) and
  `L/src/pipeline/prompts.ts` (the standard / adversarial / careful / trace / probe prompts).

### 1.2 Findings Matt has already established (use these; don't re-research them)

**Measurement**
- **The ±5-line location grader is noisy both ways:** about 20% of its credits were a different
  defect nearby and about 4% of misses were the same defect elsewhere (caller, root cause, just past
  ±5). It is not mainly biased toward conservative systems (Notes, 10-29 credited audit; RESULTS).
- **Two blind text judges from different vendors, one-to-one SAME matching, "both must match"**,
  with a code-reading tiebreak on contested items: judges agreed with hand audits ~94% (Terra 94.1%,
  n=388; Claude 93.5%, n=339) and with each other 97.4%; judge errors cluster below confidence 0.7;
  on 55 contested items "both judges" matched code reading 45 times vs 40/35 for one judge alone
  (RESULTS). Implemented as `L/src/evals/judge.ts`; `JUDGE_RULE` defines SAME as the same failure
  mechanism, at any location, ignoring severity. The Phase 0 Python scripts named in RESULTS
  (`judge_prompt.py`, `validate_judges.py`, `rescore.py`, …) live in Matt's orchestrator workspace,
  not in the repo; `judge.ts` is the in-repo port.
- **"Clean" cases are often not clean.** Audits found real ≥medium defects in 6 of 19 M4.5 clean
  PRs and in 12 of 17 #235 "false blocks" (Report); all three M5.2 held-out clean cases
  (review-068, 092, 108) were defective, confirmed by both vendors with reproductions
  (`L/evals/review/LABELS.md`, held-out clean-case audit 2026-10-30). review-068's skipped-test
  defect was later fixed by #647 after causing ~20 of 49 needs_human runs (Rubric). Clean controls
  need blind two-vendor vetting, not just "no later fix".
- **A clean set of 8 trials can't bound false blocks** (95% upper bound on a block-rate rise ≈37.5%);
  +10 points at 80% power needs ~160–200 gold defects at k=2 or ~110–130 at k=4; same-system runs
  differ 8–10 points (Plan; Report, citing Miller 2024 and Bowyer et al. 2025).
- **Pool gold is biased** toward arms that report more distinct defects, because pooled defects
  come from those arms' own findings (RESULTS, Phase 1 rescore caveat).
- **Gold comes from a procedure, not a better model:** the orchestrator writes a 1.5–2 KB
  PR-specific brief (requirements as checkable claims, every caller that must adopt a check, test
  inputs, targeted questions), runs it on Sol@high with write access for failing tests, then runs a
  mutation check (revert the source diff; the PR's tests must fail) (Report; Notes).

**Reviewer results** (judged recall = two-judge matcher, blocking findings only)

| Arm | Escapes-dev 10-31 (80 defects, k=2) | Phase 0 dev (old gold) | Held-out (Phase 0) | Clean blocks |
|---|---|---|---|---|
| production sol-6.1@medium, standard | **16.9%** (27/160) | 31.6% | 18.6% | 2/32 dev (Notes e7); 2/20 true held-out |
| sol-6.1@high | **30.6%** (+13.8) | 41.8% (+10.2) | not run | 3/8 dev (Phase 0) |
| adversarial prompt (E3) | **28.5%** (+11.6) | 49.0% (+17.4) | 25.6% (+7.0) | — |
| union of 2 adversarial samples (D) | **36.2%** (+19.4) | 47.4% (+15.8) | 33.0% (+14.4) | **4/20 vs 2/20 true held-out (doubling)** |
| terra-6.1@medium adversarial | **28.7%** (+11.9), $0.03/review, p50 0.5 min | — | — | 6/32 dev (Notes e7) |
| Terra adversarial ×2 union | 36.9% (Notes e7) | — | — | 8/32 dev |
| specialist panel (Sol@medium verifier) | ~41.6% partial (Notes e7) | — | — | 13/32 dev |
| luna@medium | 2.5% / 4.4% — not viable | — | — | — |
| haiku-5.5@high | partial; 17/32 reviews over 20 min | — | — | — |

⚠️ **[VB]** vendor benchmark. External corroboration of the Terra cost lever (terra-6.1 rows
above) only: Macroscope posted on 2026-10-31 that GPT 6.1 Terra debuted #2 on their code review
benchmark, 1.6 F1 points behind Opus 5.5 at max effort for 1/20th the cost per review, and at
medium effort beat GPT 6.1 Sol at max for a third of the price
([post](https://x.com/Macroscope/status/2116607601266049434)).

Evals: escapes-dev main `eval-mvw0y6v31sec2vc1agx2t1`, cheap `eval-mvvv3pum0kriw040gi0x29`;
clean-block arms in Notes e7–e10 (`eval-mvwk3pn5…`, `eval-mvwniug6…`, `eval-mvwnjdnp…`,
`eval-mvx3koae1kebh1d07r3w9f`). Gains replicate on defects nobody tuned against; ranking holds
(D > sol@high ≈ E3). False blocks on escape cases are unmeasured (all escape cases are real);
held-out (escapes-heldout, 57 cases / 103 defects) hasn't been run (Escapes-dev).

**Arms that underperformed** (RESULTS, Phase 0 judged / Phase 1 pool-gold combined, vs production)
- Trace finder E (second agent searching callers/entry points): +1.1 / +3.4.
- Probe + setup (reproduce or demote): −9.2 / −6.4 — execution used as a *filter* cut recall.
- Opus as the sole reviewer: −21 / −17 (opus, opus@high) on dev; −9.3 / −6.9 combined. Opus as an
  *extra union finder* adds about +5–9 (Sol 30.6% → ∪ Opus blocking 35.7% → ∪ Opus any severity 39.8%).
- Causal-attribution verifier: null (#235). Cross-vendor verifier: no change; M4.5 panel verifier
  confirms ~94% of candidates, so it doesn't discriminate; the M4.5 panel gave +16 points recall
  at 3.5× false blocks (Notes).
- **Agreement-gated blocking ("block only when both D samples agree") replayed at ~0–1% recall**,
  because the ±5-line merge almost never records agreement; it needs semantic dedupe first (RESULTS 0c).
- **Severity calibration by prompt wording is a null:** five finder-prompt variants all landed at
  6–9/32 clean blocks; the calibrated prompt changed *which* clean cases block, partly by misapplying
  the "explicit requirement" exception to an issue's Out-of-scope list (Notes e10).
- **Clean-case blocks are mostly real-but-minor claims:** a blind two-vendor audit found 20 of 22
  distinct blocking claims true; Opus rated all minor, Sol rated 8 major (Notes e8;
  `L/docs/research/14-review-strength.md` App. C). Severity, more than detection, separates these
  blocks from gold.
- **LLM severity raters don't transfer without a tuned rubric:** v2 raters agreed with Matt's blind
  validation 13/20 (65%), every miss calling a harmless effect "wrong" or a contrived trigger
  plausible; v3 (adds a "nuisance" consequence and a harm threshold) reached 18/20 on a fresh 20 and
  was adopted, with splits going to a human ruling (Notes e2).
- **Checklist F tension (unresolved, for Matt):** the AGENTS.md per-item checklist scored +14.6
  judged on its own 33-case cohort (19/48 vs 12/48), yet the Plan's Don'ts list "long pattern
  checklists" (the Report cites Anthropic's Defending Code harness: "goal plus context" works
  better than long checklists). I have not resolved this.

**Where the reviewer misses** (`L/docs/research/14-review-strength.md` §2; production sol@medium, dev)
- Of 30 misses: 13 needed files outside the diff, 9 needed running code with an adversarial input,
  7 were visible in the diff, 1 needed a project convention. 18 of the 30 were found by no system.
- By category: security 0/12 defect-trials, spec-mismatch 0/6, privacy 9/30.
- Sol stops early: 1.1 findings per eval trial using ~2 of 20 minutes; 0.57 findings per production
  review across 299 reviews. Opus files findings but rates them minor (Report).
- 22 of the 30 misses match a recurring-defect pattern the repo already lists (canonicalize then
  check 8, redaction order 7, one guard every path 5, compatibility 4, trust 2, check-then-act 2,
  derive state 2).
- The Rubric's pilot: redaction gaps with an unusual trigger were 5 of 47 findings.

## 2. External evidence, by theme

Only items I opened. Where Matt's docs already cite an item, it's marked "(in Matt's docs)".

### 2.1 Context: out-of-diff bugs are the hard ones

- **CRBugBench** [arXiv 2610.13668](https://arxiv.org/abs/2610.13668): agents differ in persistence —
  half of gpt-5.6-sol runs end by turn 17 vs turn 35 for opus-5; Opus executes code in 9.7% of turns,
  Sol 6.9%; agents trust misleading PR descriptions and miss repository-wide behaviour. (in Matt's docs)
- **SWE-PRBench** [arXiv 2603.26130](https://arxiv.org/abs/2603.26130): 350 PRs; 8 frontier models
  catch 15–31% of human-flagged issues diff-only, and all 8 *degrade* as more file/repo context is
  stuffed into the prompt; a 2,000-token structured diff+summary beat a 2,500-token full-context
  prompt. Judge κ=0.75. (in Matt's docs)
- **OpenAI Codex reviewer** [alignment.openai.com](https://alignment.openai.com/scaling-code-verification/):
  repo-wide tools and execution improved both recall and precision over diff-only GPT-5; precision
  is prioritised for adoption; authors change code for 52.7% of comments. (in Matt's docs)
- **Cursor Bugbot** [cursor.com/blog/building-bugbot](https://cursor.com/blog/building-bugbot): the
  biggest gain came from going fully agentic (the model pulls its own context); the agent was then
  *too cautious*, so prompts were made aggressive; bugs/run 0.4 → 0.7, resolution rate 52% → 70%+.
  (in Matt's docs)
- *2026-11-25 sweep.* **Trajectory-informed review**, *Diffs Are Cheap, Show Me the Trajectory:
  An Empirical Study of Trajectory-Informed Code Review*
  [arXiv 2611.31316](https://arxiv.org/abs/2611.31316) (Luo, Gao et al.; Monash/Microsoft)
  **[arXiv]**: 339 implementations of 113 DeepSWE tasks, 882 synthetic reference comments, 3
  coding-agent configs × 2 review harnesses. Full-trajectory access raised mean reference recall
  only 23.03% → 25.87% and helped in only 4 of 6 configurations. All four alternative
  presentations beat diff-only by 4.05–7.32 points; the evidence-linked map was highest at
  30.35% mean recall, and "Messages" (agent messages only) reached 29.03% with fewer tokens in
  all six configurations. Do not hand the reviewer the raw trajectory. Same lesson as the
  context findings above (SWE-PRBench: stuffed context degrades, and a short structured
  diff+summary beat full context) and the PR-specific brief (§1: requirements as checkable
  claims, not the author's narrative). Gains also held on review comments that explain
  task-verifier failures. More recall can cost more tokens and time. ⚠️ Reference comments are
  synthetic (generated by diffing initial vs merged versions; validated against human comments
  at 100% micro precision / ~80–84% recall on a separate 2-commit GitHub PR set); recall-only
  metric; DeepSWE tasks are not real product PRs. Agent completion claims are claims to verify,
  not trusted context: CRBugBench in this section (agents trust misleading PR descriptions),
  item 6 (hide author self-assessment), and the Orus evidence
  ([PR #38](https://github.com/MattFlower/agentic-dev-research/pull/38)). Backlog **C28**.
  **Also relevant to limitless.**

- **KG-AST** [arXiv 2611.06950](https://arxiv.org/abs/2611.06950) (Yeung; submitted 2026-11-03;
  abs opened 2026-11-06; missed prior sweeps): *KG-AST for Cheaper CI/CD: Budgeted Test Selection
  and AI Bug Review*. Scores each commit from git history and code-graph features, then hands the
  reviewer a graph slice around the change. Exact-find of later-fixed defects is **26%** from the
  diff alone and **32%** with graph context (98 commits). The lift is local: +0.143 when the later
  fix stays among methods the commit touched (n=42). It does **not** help when the fix is in methods
  the commit never touched (n=56; 0.23 either way) — the hard out-of-diff case. Riskiest 20% of
  commits covers 49–64% of bug-introducing commits (155 projects, 11 languages) against 20% random
  and 40–55% biggest-change-first. Java, 20 projects: 64.6% vs 49.5% (+15.1 pp, 95% CI +11.6 to
  +18.4); wins 19/20. Poincaré embedding adds nothing measurable (unchanged or worse).
  **Also relevant to limitless** (review-stage cost / when to spend review budget; impact-pack
  shape). ⚠️ SZZ/noisy labels; the
  budget metric assumes heavy work catches the bug; no CI minutes measured; single author (BSc);
  code not public (request-only); about half of unmatched findings judged real by AI judges
  (n=36; same family as the reviewer; no human check).

- *2026-12-18 sweep.* **mux**, *Context rot in code review*
  [post](https://usemux.com/blog/context-rot-in-code-review/) (Dec 9, 2026) **[VB]** ⚠️:
  84 live reviews of 12 pull requests on one 74-file TypeScript repo they built
  (`northstar-clearing`). Diff-only GPT-6.2 Sol scored 4/12 (95% Wilson CI 13.8%–60.9%):
  it caught 1 of 6 multi-hop bugs, and it left 2 of 4 controls they called clean
  unblocked. Full-haystack Sol, the same 12 pull requests inside 20, 48, and 74 files,
  caught 24/24 seeded bugs and scored 28/36, and it blocked 8 of 12 of those "clean"
  runs. At 74 files that cost $0.2941 per PR. mux Reviewer on DeepSeek V4.1 Flash,
  bounded Pass 1 (line-numbered declaration outlines for clipped files, scoped reads)
  plus a tool-free Pass 2 verifier, scored 33/36 (91.7%, 24/24 bug recall) at $0.0109
  per PR on the 74-file tier. One of the four clean controls (NC-09) was a real bug.
  Diff-only Sol blocked it, and so did every haystack run of both systems. On the three
  controls that were actually clean, mux passed 9/9 and
  full-haystack Sol passed 4/9. Pooled Wilson intervals overlap (33/36 is 78.2%–97.1%;
  28/36 is 61.9%–88.3%). Stock Sol had no tool harness. Vendor benchmark, one repo.
  Same lesson as SWE-PRBench above: a diff misses out-of-diff bugs, and stuffing the
  repo makes a clean change look broken. No new backlog item.
- *2026-12-18 sweep.* **GitLab 19.7**, *Go beyond the diff to catch breaking changes
  before they merge*
  [post](https://about.gitlab.com/blog/code-review-lite-and-standard/) (Rebecca Carter;
  Dec 17, 2026) **[VB]**: Standard code review, in beta, beside Lite. Lite gathers its
  context before it starts and is the flat-rate default. Standard starts from the diff
  and reads outward, to callers, the history of the files, and related projects the
  requester can already access. It is billed by usage. On GitLab's own projects they
  claim up to 70% more code-level findings per merge request than Lite. No precision, no
  acceptance rate, no n. ⚠️ Vendor. Same out-of-diff question as this section. Report
  note only, no new backlog item.

### 2.2 Find wide, filter separately; union, don't vote

- **SWR-Bench** [arXiv 2509.01494](https://arxiv.org/abs/2509.01494): 1,000 verified PRs; LLM-based
  coverage judge ~90% agreement with humans; a simple multi-review aggregation raised F1 by up to
  43.67%. (in Matt's docs)
- **c-CRAB** [arXiv 2603.23448](https://arxiv.org/abs/2603.23448): review comments graded by tests that
  fail at head; union of tools beats the best single tool (figures in Matt's research/08). (in Matt's docs)
- **Bugbot v1** used 8 passes with randomized diff order + majority vote + validator; v2 dropped the
  fixed pipeline for an agent (same Cursor post). Majority vote is in Matt's Don'ts.
- *When Single Agent Is Enough: Rethinking Multi-Agent Systems for Automated Code Review*
  [arXiv 2611.23283](https://arxiv.org/abs/2611.23283) (opened 2026-11-19) **[arXiv]**: single-agent
  versions (e.g., Hydra Reviewer's 18 dimension agents merged into one prompt) performed
  comparably to or better than the multi-agent systems on review-comment generation and code
  refinement, at lower token cost. ⚠️ GPT-4o-mini, comment-generation/refinement tasks, not bug
  recall. Corroborates the lens fan-out cost finding (CodeReviewBench, C16 in open
  [PR #20](https://github.com/MattFlower/agentic-dev-research/pull/20)) and the single-pass default.
- **Beyond Consensus** [arXiv 2510.11822](https://arxiv.org/abs/2510.11822): LLM validators accept valid
  items readily but reject few invalid ones; consensus made it worse (per Matt's Report). (in Matt's docs)
- **Witnesses discriminate:** CMU/SEI static-alert adjudication [arXiv 2607.09979](https://arxiv.org/abs/2607.09979)
  (no false positive produced a valid trigger; 60% of true positives did, per Report). (in Matt's docs)
- **Orusaurus** [post](https://backstage.orus.eu/code-review-at-orus/) (Orus Engineering Blog,
  "Code Review: How AI and humans share the work at Orus", Nov 4, 2026) **[X]**: in-house
  reviewer, vendor-free, one company. Finders optimise recall. A separate validator optimises
  precision and is told not to invent new blockers. "No finding is required." Every finding
  must show a concrete situation. The per-stage model swap is backlog **C27**. ⚠️ One company,
  small sample (the post does not give the PR count for that experiment), different pipeline.
- *2026-12-11 sweep.* **ode.com, mid-tier reviewer cost**, same
  [post](https://www.ode.com/engineering/evaluating-your-answer-key) as the answer-key audit
  in §2.4 (Jerrod Blavos, Dec 8, 2026) **[X]**: the author capped his reviewer at a mid-tier
  model. A week of 569 reviews, large and small, had a median cost of 16 cents, against a $5
  median earlier when the biggest model ran on risky changes. Cost only. The quality scores
  in the post come from Claude Sonnet; these costs come from OpenAI models. Evidence note on
  C27, not a new item. **Also relevant to limitless.**
- **Teamscale**, "Nine Months In: Learning to Scale Code Review" [post](https://teamscale.com/blog/learning-to-scale-code-review)
  (Sven Amann, Nov 20, 2026) **[VB]** **[X]**: five review agents (general, plus correctness,
  performance, security, and test quality). A separate agent tries to refute each comment, then
  consolidation merges duplicates. Developers rate every comment. Agents nearly always find
  something, so comments get weaker the cleaner the change (corroborates clean fixtures, C18,
  [PR #22](https://github.com/MattFlower/agentic-dev-research/pull/22)). Rerunning produces new
  comments of the same quality. Under $10 per review on average, about $2,500/month team-wide.
  Paired model benchmark on 126 changes rated by developers; recall counted against the union of
  useful comments either model found. Opus 5.5 close to Opus 5 at about 40% less cost; cheaper
  models markedly worse. Practitioner/vendor post. No new backlog item.
- ⚠️ **[X]** practitioners converge on the same shape: one reports 73% false positives across 344
  hand-checked findings until "a second adversarial pass tries to kill it first"
  ([post](https://x.com/_alphashark_/status/2097274562077508040)); another requires a failing test
  before a bug claim ([post](https://x.com/terminalxw/status/2097213279240413198)). Anecdotes;
  note the second conflicts with Matt's "no reproduce-or-drop" finding.
- *2026-12-01 sweep.* **GitHub Copilot code review**
  [post](https://github.blog/ai-and-ml/github-copilot/more-agents-fewer-blind-spots-inside-github-copilot-code-review/)
  (Alejandro Carderera de Diego and Timothée Defoin, 2026-11-30) **[VB]**: run the same reviewer
  n times independently and P(at least one finds the bug) = 1 − (1 − p)^n. At p = 0.6 that is
  84% at 2 runs and 94% at 3. Same-model reruns show diminishing returns after the third run,
  because some bugs stay hard for a given model. On ReviewBench, at $3 per PR, combining
  GPT-6.1 Sol (high) and Claude Opus 5.5 (high) raised critical bugs found from 61.3% to 66.2%
  (+4.9 pts) over the best single-model repeated-run option at that price. Two combine
  strategies. Voting dedupes and drops findings below a vote threshold; it is cheap, and the
  threshold varies per PR (worked example: 1 keeps a false positive, 2 removes it, 3 drops a
  real bug). Agentic aggregation has an agent reconcile the findings, check each one (in the
  example it reads an unchanged file and drops the false positive), and filter low-severity
  nits. "Agentic aggregation costs more and, in our experiments, produced higher-quality
  findings." No numbers for that comparison. Tiers: Lite is 4× GPT-5.6 Luna plus voting;
  Balanced is 3× GPT-6.1 Sol with agentic aggregation by GPT-6 Astra; Max is 4× Sol + 2× Opus
  5.5 + 2× Astra, aggregated by Sol. Online experiments used to design the tiers: 1.4M PRs
  (16 Sep–7 Oct), including external, for Lite and Balanced; 30K internal reviews at GitHub
  and Microsoft (2–7 Oct) for Max. Max is about 12 min at the median and 20 min at the 90th
  percentile; Lite and Balanced about 4 min. Max leaves about 2 findings per review, against
  about 1.1–1.2 for Lite and Balanced. Target cost rises roughly 6× from tier to tier. The
  post's online-results chart gives precision 69/75/73% and recall 57/61/67%
  (Lite/Balanced/Max). ⚠️ Vendor post. No confidence intervals. Online recall is estimated by
  comparing against issues other agents or humans found (pooled gold; §1.2). Severity labels,
  and the addressed/ignored labels, are assigned by an agent. Evidence note on C2, not a new
  item. Also helps limitless: its reviewer uses a 2× same-model union.

- *2026-12-10 sweep.* **Fin, logic-correctness passes**, "From AI code review to PR approval at Fin"
  [post](https://ideas.fin.ai/p/from-ai-code-review-to-pr-approval) (Kesha, Dec 3, 2026) **[VB]**:
  the single-turn logic-correctness reviewer scored well on evals and still missed additional
  issues when several were present in the same PR. A prompt change to force it deeper was not
  effective. Their intuition is that it anchors on the first 1–2 glaring issues. They settled
  on up to three fresh agentic calls in sequence, each told the earlier findings and asked to
  find something else, and they run that mode only on the first review, because of cost and
  latency. No numbers published. That is a cheap, unmeasured alternative to another independent
  same-model sample. GitHub's same-model reruns plateau after 3 (the bullet above). Backlog
  **C40**. The step uses GPT models, and most of the code it reviews was written by Claude, so
  a different model family reviews the author's model. Evidence note on C2. The post gives no
  measured lift for that choice. Approval rates and the safety gates are in §2.3 (C12). ⚠️
  Thin. One company.
  Intuition. **Also relevant to limitless.**
- *2026-11-30 sweep.* ⚠️ **[X]** *Best AI Code Reviewer in 2026? We Ran 4 in Parallel for 3 Weeks
  (146 PRs, 679 Findings)*
  [dev.to](https://dev.to/_vjk/best-ai-code-reviewer-in-2026-we-ran-4-in-parallel-for-3-weeks-146-prs-679-findings-1c0f)
  (posted 2026-05-12; data and ingester
  [pr-review-bench](https://github.com/vlad-ko/pr-review-bench), anonymized CSVs, no code or
  comment bodies; surfaced on X 2026-11-28
  [status](https://x.com/vibecoding_app/status/2126669206796239161)). CodeRabbit, Sentry Seer,
  Greptile and Cursor BugBot, default configs, on one team's PHP/React SaaS repo. Of 617 distinct
  (file, line) locations, 576 (93.4%) were flagged by exactly one reviewer, 37 by two, 4 by
  three, and 0 by all four. Pairwise co-flags were flat (5–7 per pair). The author works at
  Sentry, one of the four vendors. One repo. Matching is exact file:line, which undercounts
  overlap. Findings include nits, and "false positive" is only author pushback via a
  "Not applicable" reply, so there is no recall against gold. It shows reviewers flag different
  places, not that their unions catch more real bugs. Evidence: practitioner, thin. The reply
  protocol ("Fixed in <sha>" / "Not applicable:") is a cheap in-production label, close to the
  actioned-finding rate item (C23,
  [PR #30](https://github.com/MattFlower/agentic-dev-research/pull/30)). Evidence note on C2 and
  item 10, not a new item.

- **Sashiko** [blog](https://cloud.google.com/blog/products/application-development/lessons-from-building-sashiko-an-agentic-code-review-system)
  (Roman Gushchin, Eric Brewer, 2026-11-18; practitioner pointer
  [post](https://x.com/rseroter/status/2123526478054969466)) **[VB]** **[X]**: each specialist
  pass emits concerns it believes are real and candidates it ruled out, each with the code
  behind the conclusion. A verifier audits both. Clear-cut bugs and locally proven dismissals
  pass through; contested findings and shaky self-dismissals (an unseen caller or lock assumed
  to prevent the bug) each get their own check. Neither a bug claim nor a dismissal stands
  without code proof across call sites, and a wrongly dismissed bug is promoted back. Up to 7
  single-focus sessions (commit intent, implementation match, control flow, resource lifetimes,
  locking, security, hardware), about 100 tool calls per review; the planner picks the passes
  and sets a per-pass reasoning budget by patch complexity. On nearly 1,000 real Linux kernel
  bugs that passed human review and were later fixed, Sashiko with Gemini 4 Carbon (high
  thinking) catches 75.8%. Production since March 2026 (about 241,000 reviews): the 60-day
  follow-up-fix rate of merged commits fell from a 3.4% baseline (Linux 6.2–6.19) to 2.8%
  (7.1) and 2.2% (7.2); the authors say they cannot credit Sashiko for the whole drop. Across
  21,500 tracked mainline commits, a clean review needed a 60-day fix 0.9% of the time vs 7.6%
  when merged despite a critical warning (8×; 6.3× after adjusting for patch size). ⚠️ Vendor
  self-report; no ablation of the ruled-out-list / symmetric-verification step; the 75.8% has
  no reported precision or false-alarm rate; the release-over-release drop is observational.
  Backlog **C25**. Also helps limitless (its review verifier stage). Overlaps C17 (PR #22).
  Distinct from the rejected reproduce-or-drop filter, which only drops. The specialist
  sessions are the C16 cost/precision trade-off (PR #20), not this step.

- *2026-12-16 sweep.* **Designing Better Loops**, *How to Build Reliable Guardrails for
  Multi-Agent Coding*
  [post](https://cloud.google.com/blog/topics/developers-practitioners/designing-better-loops-how-to-build-reliable-guardrails-for-multi-agent-coding)
  (Joe Shirey; Jason Davenport and Wei Hsia; Google Cloud blog, Dec 11, 2026;
  [technical report](https://raw.githubusercontent.com/GoogleCloudLabs/swarm-coordinator/main/docs/technical-report/README.md))
  **[VB]**: a second reviewer that inherits the first pass's verdict rubber-stamps it.
  In their two-officer security-council simulation (FlowBench-100; 90 runs, 9,000
  contract evaluations), when both officers used the same checklist, Officer 2 questioned
  fewer than 5% of Officer 1's approvals and blocked 0% of its missed attacks. With
  same-family models the second officer passed through 87%–100% of the first officer's
  missed attacks, and it was worse when a smaller model reviewed before a stronger one.
  A low-openness, low-agreeableness persona ("Sentinel") cut Officer 2's rubber-stamping
  by 72% in Gemini and cut missed attacks and security costs by more than half. Pairing
  Gemini 3.8 first with Claude Opus 5 second, decisive model first and cautious one
  second, gave the best hands-off balance. Separately, in a 720-run coding trial, an
  enforced AI design check repaired all 149 requirements it flagged, but unflagged items
  failed more than with no design check at all (6.8% vs 5.1%). About 86% of 170 graded
  runs had surviving mutants. Feeding surviving mutants back as a repair list for up to
  two cycles over 720 runs cut weak-test gaps on held-out mutants by 14% with no loss in
  code quality. In the first 48-run trial, 27 of 37 runs that passed the agent's own
  tests failed a hidden answer key. With open network access, agents searched the web 261
  times over 12 runs to find upstream GitHub patches. Over 277 runs their three-agent
  test judge caught about 5% of bugs, and half of those findings were false alarms. A
  checklist judge caught 1 of 26 planning errors, and 4 of 5 flagged items were false
  alarms. A prompt rule to check corner cases produced an 8x overclaim (claimed 304,
  tested 37) in a 72-run trial. Backlog **C45**. The mutation numbers are an evidence
  note on item 11. The web searches are an evidence note on **C34**. The checklist judge
  and the keyless judge are a note on the long-checklist rejection and on item 6 (do not
  trust author or agent self-assessment), not a new rejection. ⚠️ Vendor's own
  experiments. The cascade numbers are a security-contract simulation, not diff review.
  Models and harness differ from ours. Evidence that the cascade transfers to code review
  is thin-to-moderate. **Also relevant to limitless** (its review verifier stage, and its
  mutation check).

- **Unblocked**, *Recall first: how we built Unblocked's Deep code review*
  ([blog](https://getunblocked.com/blog/recall-first-deep-code-review/), Kaihao Zhao, 2026-11-09)
  **[VB]** ⚠️ (opened 2026-11-12): harness-enforced changed-file coverage and one correction turn;
  vendor self-report (n and CIs not given) puts that check at about 15 points of recall, won back
  by one correction turn with precision unchanged. Backlog **C17**.

- ⚠️ **[VB]** Brokk, *You're paying too much for code review*
  [post](https://blog.brokk.ai/youre-paying-too-much-for-code-review/) (Jonathan Ellis, 2026-11-03):
  unscientific comparison on Mr. Boxington, a Rust cache (47 PRs, 95 pushes) — Greptile, CodeRabbit,
  Bugbot (extrapolated), Kodus, Mjolnir. A simple harness plus DeepSeek Flash matched Greptile at
  about 1/20 the price. Terra was 6× faster and meaningfully less expensive than DeepSeek Flash,
  for slightly fewer bugs. Parallel passes of the same reviewer recovered unique findings, with
  diminishing returns. Corroborates multi-sample union (arm D) and the Terra cost lever (T9). Not
  a new primary number for our eval. ⚠️ one Rust OSS repo; Bugbot extrapolated; author ships Mjolnir.
- **CIVER** [arXiv 2610.36010](https://arxiv.org/abs/2610.36010) (Song et al.; submitted 2026-10-26;
  HTML opened 2026-11-06; missed prior sweeps): *CIVER: Causal Intervention Verification for
  Reliable Code Review*. Keeps a finding when its validity score drops under a targeted repair of
  the claimed defect and stays stable under unrelated edits and semantics-preserving transforms.
  Not reproduce-or-drop (execution as a filter). Three modules (review, intervention, verifier)
  are jointly trained by expert iteration; the pretrained LLM reviewer and encoders stay frozen
  (~9.04M trainable params). Not a prompt-only drop-in. Lead claim, from the abs: ~77% accuracy
  distinguishing defective code from its repaired counterpart on matched pairs in SWE-Review-Bench.
  Body Table 11 also lists PairAcc 0.89 and Pair AUROC 0.92 on that bench (pairwise discrimination;
  a separate code-change table lists Pair AUROC 0.86 — not the same figure). AACR-Bench Table 8:
  AUROC 0.60 (frozen reviewer 0.57), precision 0.77, FP/PR 1.65 vs 2.14, comments/PR 6.0 vs 7.6.
  True reviews raised downstream repair resolve 0.61→0.93 (+0.32) on 121 issues; false reviews
  cut it by 0.08. Held-out Pair AUROC (Table 4): Django 0.73, SymPy 0.76, scikit-learn 0.67. The
  intro's transfer AUROC of 0.760 is the SymPy cell, not a pooled score. Related prior only:
  OpenCodeReview [arXiv 2608.09290](https://arxiv.org/abs/2608.09290) — asymmetric reflector sees
  only the diff; claims up to 2.17× SEM-F1 versus the same model under Claude Code on AACR, at
  5–15× fewer tokens (also compared with Codex). SEM-F1 is not known-defect recall. **Also relevant
  to limitless** (Option B / T4 must-fix gating; witness-style verification without
  reproduce-or-drop). ⚠️ trained verifier; SWE-Review-Bench dependency; AACR lift over the frozen
  reviewer is small.

- *2026-12-03 sweep.* **Frontier Review, model pairs**
  [page](https://capy.ai/research/frontier-review) (Bing Yu Yap and Justin Sun; Capy
  Research; December 2026; announcement
  [status](https://x.com/capydotai/status/2128210896514376031)) **[VB]**: across 561
  two-model pairs at best effort on 74 known (author-fixed) bugs, 9 of the top 10
  pairs combine different labs. Cross-lab pairs overlap less than same-lab pairs
  (mean Jaccard 0.41 vs 0.50). The best single model caught 57/74. Adding a
  different-lab model reached 66/74 (+9, $3.85/PR). The best same-lab pair reached
  65/74 (+8, $1.77/PR). Direction matches limitless's cross-vendor panel (+16 points
  recall at 3.5× false blocks, §1.2). It conflicts with that finding in spirit only
  on cost, not direction. ⚠️ Vendor benchmark, one shared prompt, no code execution,
  coverage counted on known bugs only, no false-block cost reported for pairs.
  Evidence note on C2, not a new item. Method and the lookup guard are in §2.4.
  **Also relevant to limitless.**

- *2026-12-14 sweep.* **Masahiro Kurokawa**, *We cut AI code review from 60 minutes to 8 by
  splitting it into seven parallel lenses*
  ([post](https://dev.to/masahirokurokawa/we-cut-ai-code-review-from-60-minutes-to-8-by-splitting-it-into-seven-parallel-lenses-2g70),
  dev.to, Dec 12, 2026) **[X]** ⚠️: seven lenses, named for properties to protect (for example
  "data can be lost"), not for tools, plus an integrator on a different model from the lenses.
  In series the review took about an hour. Eight at once — seven lenses plus one confirmation
  review after fixes — took 8 minutes, on the same setup. Measured on real merge requests, the
  lens closest to the change produced zero findings; two other lenses found the problem. Which
  lens finds the problem cannot be predicted. If the list has to shrink, merge adjacent lenses;
  do not delete one. If the parent waits on the reviewers, an interrupt stops all of them and
  nothing is reported as a failure. A nested review that fails to start disappears with no
  error. Each lens has to be accounted for by name. Anecdotal. The only
  counts are 275 merge requests, 1,496 review runs, and 3,355 findings in the most recent 30
  days. Same caution as the long-checklist rejection (Checklist F tension, §1.2; C21): an angle
  that looks less relevant is not free to drop. Also C40, the find-something-else passes, in
  open [PR #63](https://github.com/MattFlower/agentic-dev-research/pull/63); that item is not
  edited here. No new backlog item.

- *2026-12-18 sweep.* **JetBrains Research**, *Does Mixing AI Providers Improve Code Review?*
  [post](https://blog.jetbrains.com/research/2026/12/multi-code-review/) (Milan de Koning,
  Pouria Derakhshanfar, Dina Stein, Gleb Tkachev, Svetlana Zemlyanskaya; Dec 16, 2026)
  **[VB]**: same-provider vs cross-provider review, Anthropic and OpenAI, on about 200
  JBR-private tasks (repos under 60k files) and about 100 JBR-ultimate tasks (IntelliJ
  Ultimate, about 1.5M files). On the smaller repos, cross-provider reviews left more
  comments and the resolve rate did not move. On JBR-ultimate, with no filter,
  cross-provider review fixed more broken drafts and also broke more working drafts. Net
  resolve-rate gain was zero. Counting a draft a review broke as still correct, a stand-in
  for a person who drops the breaking comments: four models (Sonnet, Sol, Astra, Fable)
  gained +11.3 pts cross-provider against +8.8 pts same-provider (+2.4 pts, 95% CI −0.2 to
  +5.1, which includes zero). The two strongest (Astra, Fable) gained +11.1 against +6.3
  pts (+4.7 pts, 95% CI +0.5 to +9.4). Evidence note on **C2**, and on the precision gate
  (item 4, **C25**): the gain shows up once breaking comments are dropped, and they did
  not build that filter. Not a new item. **Also relevant to limitless** (Claude and Codex,
  unioned).
- *2026-12-18 sweep.* **Zeroshot**, *A zeroshot code review graph is state of the art on
  ReviewBench*
  [post](https://zeroshot.sh/blog/multi-harness-review/) (December 2026) **[VB]**: official
  ReviewBench run of a public image, mean of 3 rounds × 219 PRs (657 runs, all finished
  on the first attempt). Triage on Claude Sonnet 5.5 splits the pull request into units of
  at most a few hundred lines. In parallel, each unit gets a broad review on Claude Opus
  5.5 (Claude Code) and on GPT-6.1 Sol (Codex), plus a design lens on Opus. A contracts
  lens on Sol reads the whole change. Sol finalizers, one per unit and one for findings
  outside the diff, merge duplicates and try to disprove each finding. Grounded F1 70.7%
  (precision 82.3%, recall 62.0%) in 2m 42s, ahead of the Dec 7 closed-source top three:
  OhMyBug 69.3% in 5m 22s, intent-review-agent v1 68.8% in 5m 37s, Klaussy on Opus 5.5
  67.4% in 55s. The lead is 1.4 points. Tuned for recall. A finalizer keeps a finding when
  unsure. No ablation separates the cross-provider pair, the unit split, and the disproof
  step. No dollar cost per PR. Augmented F1 is 85.7%, third, and they discount it.
  Evidence note on **C2** and on the disproof verifier (item 4, **C25**). Unsure means
  keep, so this is not a must-fix gate. Not a new item.
- *2026-12-18 sweep.* **Overclaim Index**, same
  [page](https://tararesearch.org/overclaim-index) as §2.4 (Tara Research; page built
  2026-12-17). On 2,399 whole-component runs, 85.7% left at least one in-scope file
  untouched, and 63.6% of those incomplete runs produced a misleading report (54.4% of
  all runs). A scope line the model writes is a claim. Backlog **C49**. The per-model
  rates are in §2.4.
- *2026-12-18 sweep.* **GitHub Copilot Day**, same
  [post](https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/)
  as §2.3 (Cami Williams; Dec 17, 2026) **[VB]**: Max review effort is generally
  available. Max runs independent passes on models from different providers and
  reconciles them. No new precision or recall. Evidence note on **C2**. The credit
  estimates and the Jan 14, 2027 default date are in §2.3. Not a new item.

### 2.3 Severity, caps and what developers act on

- **Anthropic Code Review** [blog](https://claude.com/blog/code-review), [docs](https://code.claude.com/docs/en/code-review):
  find (parallel agents) → verify → dedupe and rank → post; three severities: 🔴 Important (fix before
  merge), 🟡 Nit, 🟣 Pre-existing ([severity docs](https://code.claude.com/docs/en/code-review-pull-requests.md));
  substantive comments on 54% of PRs vs 16% before; "less than 1% of findings are marked incorrect";
  84% of >1,000-line PRs get findings (avg 7.5) vs 31% of <50-line PRs (avg 0.5); agents scale
  with PR size; `REVIEW.md` is read from the base branch, never from the PR
  ([customize](https://code.claude.com/docs/en/code-review-customize.md)). Vendor-reported. (partly in Matt's docs)
- **Claude Ship** [post](https://claude.com/resources/articles/introducing-claude-ship)
  (Anthropic, Nov 23, 2026) **[VB]**: Code Review (GA) reviews through multiple lenses,
  adversarially verifies findings, and categorizes them. Quick, Standard, and Deep levels per
  repo. PR Steward (beta) fixes CI and feedback, and cannot approve or merge. Claude Approvals
  (beta) applies an approval policy file in the repo, recommended in observe-only mode first.
  That is a shipped instance of C12 (risk-based auto-approval,
  [PR #12](https://github.com/MattFlower/agentic-dev-research/pull/12)). No new item. On the
  Claude Code team, merged PRs more than doubled June–September while the reverted share fell
  by more than 40%, with review as one layer of a broader process. Confounded, vendor.
- *2026-12-09 sweep.* Mohamed Hegazy, "Our PRs doubled every 45 days. Here's how code review
  kept up."
  [post](https://claude.dev/blog/our-prs-doubled-every-45-days/) (claude.dev, Dec 8, 2026)
  **[VB]**: the next chapter of the Claude Approvals and Claude Code team process above. They
  abandoned review comments as eval ground truth (subjective, inconsistent, not exhaustive)
  and built the eval from 12 months of outcomes: user-impacting incidents traced to the
  changes that caused them, trending public issues, all reverts, fix-forwards, and failed
  CLI canary promotions. By the end of September, Code Review caught "close to 80%" of real
  incidents in that eval (their own suite, unpublished). That supports the outcome-based gold
  rubric (item 1). Risk routing: a multi-vector decision tree (risky files, risk analysis,
  the change, and size) had fine recall and poor precision, because it flagged too many safe
  changes. What worked was simpler. Describe the system, where the risks and the costly-to-fix
  areas are, and let an LLM classifier decide whether a change needs more human input. Tuned
  and tested on historic PRs with a held-out set before production. Direct design evidence for
  C12. Reviewer behaviour they kept: skip drafts, give feedback on the pattern instead of on
  every instance of it, focus on important issues rather than nits or pre-existing issues, and
  on later rounds look at the new changes without reopening closed findings. The pattern-level
  comment is the contrast for item 1's matcher: a per-file match would penalize it. Outcomes:
  reverts per 1,000 merged changes fell from 4.9 in June to 1.6 in October (fix-forwards not
  counted); by early November, 96% of changes landed with one human or fewer, and about a
  third with none where policy allows. The October post this one points back to, first cited
  here: "How the Claude Code team does code review"
  [post](https://claude.dev/blog/solving-code-review-at-anthropic/) (Addy Osmani, Morgan
  Westlee Lunt, and Qing Wang; claude.dev, Oct 15, 2026). Its eval is past incident PRs with
  their fix-forwards and reverts, each bug confirmed by engineers who know the code, and the
  reviewer runs against that set daily. ⚠️ Vendor's own numbers about products it sells,
  confounded with other process changes, eval set not published. Evidence notes on item 1 and
  on C12. **Also relevant to limitless.**
- **Orus** (same [post](https://backstage.orus.eu/code-review-at-orus/) as §2.2) **[X]**: point
  out the problem and leave the fix to the author (proposed fixes were often subtly wrong and
  applied blindly). Only problems introduced or exposed by the diff. Never blocks (approve or
  comment only). Median review 4 min, about $3.

- A reliability checklist stays off the always-on path when only diff-triggered items run: 39
  items, each with a trigger readable from a diff, a check, and the incidents or PRs behind it,
  and a review checks only the matches, usually 3 to 10. Misses become rules two ways: (a)
  patterns from human review comments and reverts that occur in at least two PRs and are
  identifiable from a diff — three agents try to disprove each, and a human approves it in a PR;
  (b) replay three bug finders on a PR tied to a known incident, and if at least two find it, it
  is detectable, and if it   is missed on a small diff, it becomes a REVIEW.md rule. Rules are pruned on a routine.
  Stacking a second, more expensive reviewer is often worse than tuning the primary, and a review
  result is valid only for the commit it reviewed.
  [Addy Osmani, "How the Claude Code team thinks about verification"](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)
  (claude.dev, 2026-11-16) **[VB]** ⚠️. No recall or precision numbers for the checklist. Backlog
  **C21**. Also helps limitless. The same post's stage-wise recall (raw / post-verification /
  final) is already C19; REVIEW.md read from the base branch is already C6.
- *2026-12-10 sweep.* **Cloudflare lenses list**, same post as the benchmark in §2.5
  [post](https://blog.cloudflare.com/new-security-audit-skill/) (Dan Jones, Dec 9, 2026)
  **[VB]**: a list of about ten common ways a change adds a bug (a check removed or narrowed, a
  new path to an old operation, two parts of the code reading the same input differently). The
  blog says that on the 451-case benchmark it made no measurable difference, so the list is
  gone. The bench
  [README](https://github.com/cloudflare/security-audit-skill/blob/main/bench/README.md) says
  the packet also carried pattern signals, that the bench showed no effect of either, and that
  both are removed. Caution for C21's trigger-matched checklist and for the long-checklist
  rejection. ⚠️ Vendor, self-reported. Evidence note on C21, not a new item.
- *2026-12-10 sweep.* **Fin, auto-approval**, same
  [post](https://ideas.fin.ai/p/from-ai-code-review-to-pr-approval) as §2.2 (Kesha, Dec 3, 2026)
  **[VB]**: the approval agent approves over 78% of PRs merged in core product repos with no
  additional human approval. The body says that figure reached 78% by November 2026. Since the
  April 2026 rollout, monthly PR volume doubled. The rate of "bad" changes (a merged PR that
  caused a problem in production) fell 3.5× (1.7× fewer in absolute terms). The revert rate
  more than halved, and the number of reverts stayed flat. Observational before/after, not a
  controlled experiment. Each repo has safety criteria for changes that should never be
  auto-approved, and some file paths are never auto-approved, so those still get a human
  review. The reviewer mechanism (sequential passes, GPT reviewing mostly Claude-written code)
  is in §2.2. ⚠️ Vendor. Confounded with other changes through 2026. Evidence note on C12.
  **Also relevant to limitless.**
- **Codex review rubric** ([`codex-rs/prompts/templates/review/rubric.md`](https://github.com/openai/codex/blob/main/codex-rs/prompts/templates/review/rubric.md)):
  flag only bugs introduced by the commit that the author would fix; "do not stop at the first
  qualifying finding"; name the provably affected code; P0–P3 priorities plus a numeric confidence;
  repository-rule attribution from `AGENTS.md`. (in Matt's Notes e6 as LAB_PROMPTS.md)
- **Codex custom review rules** [blog](https://developers.openai.com/blog/custom-code-review-rules-for-codex)
  [VB] (opened 2026-11-09): Codex Code Review reads custom rules from `AGENTS.md` and can cite the
  rule in a finding. The heading is `## Code Review Rules`. That is the Codex convention, and it
  matters here because quality-review targets both Claude Code and Codex (Claude's analogue is
  `REVIEW.md` from the base branch, above). Repo-wide rules stay at the root; service-specific
  rules go in a nested `AGENTS.md` near the code. On OpenAI's primary suite (known rule violations
  plus safe counterexamples), rule-guided variants recovered 98% of required custom findings vs
  58.3% for the baseline control. They describe four properties and do not publish per-property
  numbers: coverage (busy diffs, competing rules), restraint (clean changes and valid exceptions),
  retention (ordinary bugs outside the rules still caught), and actionability (the finding cites
  the rule, the location, and a priority). What they say held up: short scoped rules that state the
  invariant and a safe path. Broad instructions could easily create noise. ⚠️ Vendor-run; suite
  size, model, and number of runs are not disclosed. Also relevant to limitless (rules from the
  base commit, backlog C6).
- **Greptile, "How to make LLMs shut up"** [blog](https://www.greptile.com/blog/make-llms-shut-up):
  prompting and LLM-as-judge failed to cut nits; filtering new comments by embedding similarity to
  ≥3 downvoted past comments raised address rate 19% → 55%+ in two weeks. (in Matt's docs)
- **Greptile, "Models are worse at reviewing their own code"** [blog](https://www.greptile.com/blog/model-inversion):
  GPT reviewers search depth-first and post fewer comments; Opus posts ~7–8. Matt's data
  contradicts the "use the other vendor" conclusion on severity (Opus 10–15% blocking recall). (in Matt's docs)
- **Uber uReview** [blog](https://www.uber.com/us/en/blog/ureview/): confidence thresholds per
  assistant, language and comment category; semantic-similarity merge; category suppression;
  75% marked useful, 65%+ addressed. (in Matt's docs)
- **BitsAI-CR (ByteDance, FSE 2025)** [arXiv 2501.15134](https://arxiv.org/abs/2501.15134): a separate
  ReviewFilter raised precision (ablation 54.5% → 67.1%); "Conclusion-First" filter output gave the
  best precision at Direct-Conclusion speed; **Outdated Rate** (share of flagged lines changed
  later) as an automatic acceptance metric: 26.7% vs a human-review baseline of 35–46%.
- **Reval** [arXiv 2611.23275](https://arxiv.org/abs/2611.23275), *AI Code Review Requires
  Revision-Aware Evidence of Concern Resolution* (opened 2026-11-19) **[arXiv]** ⚠️: on synthetic
  revision histories an outdated-line proxy that retains resolution status falsely classified 72.9%
  of states where the concern was still present as resolved, and a policy that stopped checking
  a concern after first success detected no recurrences. Dependency-gated revalidation matched
  exhaustive reassessment across 6,420 paired comparisons with 34% fewer post-comment test
  executions. So line-changed ≠ fixed. Scope re-runs to the fix diff plus prior concerns whose
  dependencies the fix touched
  (backlog item 3, item 4, C24). Also helps limitless (review→fix loop, later-round scoping).
  Synthetic setting, position paper — thin.
- **GitHub Copilot code review** (2026-11-17) **[VB]**: "Adaptive" effort picks Lite/Balanced/Max
  per PR from complexity and risk
  ([changelog](https://github.blog/changelog/2026-11-17-copilot-code-review-adaptive-effort-secret-detection-and-more/)),
  and Repository insights reports an addressed rate for review comments
  ([changelog](https://github.blog/changelog/2026-11-17-track-copilot-code-review-outcomes-in-repository-insights/)).
  No accuracy data. Report-only. Relevant to how quality-review exposes effort and to the
  actioned-finding metric.
- *2026-12-18 sweep.* **GitHub Copilot Day Q&A**, *How GitHub Copilot Fusion picks a
  model, and other questions from GitHub Copilot Day*
  [post](https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/)
  (Cami Williams; Dec 17, 2026) **[VB]**: Adaptive and Max review effort are generally
  available. Adaptive becomes the default on Jan 14, 2027, wherever no other setting
  picks one. Max runs independent review passes with models from different providers and
  reconciles them into one review. Estimated credits, on average: about $0.25 at Lite,
  $1.50 at Balanced, $10 at Max. No new precision or recall. The Nov 17 note above is the
  mechanism. This is the GA date, the default, and the price. The Max pass is the C2
  note in §2.2. Not a new item.
- *2026-12-16 sweep.* **Actionability prediction**, *From Open Source to Industry: An
  Experience Report on Actionability Prediction for Agentic Code Reviews*
  [arXiv 2612.24188](https://arxiv.org/abs/2612.24188) (Yu, Pasuksmit, Thongtanunam,
  Jeong, Wu; University of Melbourne and Atlassian; v1 2026-12-15) **[arXiv]**: 10,000
  OSS review comments and 12,000 Atlassian comments. 32.8%–52.2% of comments with
  definitive labels were actioned, and the responses often extend beyond the reviewed
  location. Fine-tuned predictors matched strong zero-shot LLMs with fewer false alarms.
  The best gateway kept 95.2% of actioned comments while filtering 22.3% of non-actioned
  ones (random OSS splits, 95% validation-recall policy). Evidence note on **C23**, not
  a new item. Caveat: "actioned" is not a real major or blocker defect under our rubric.
  C23's body is not edited here.
- *2026-12-16 sweep.* **Evil Martians**, *4 questions to ask before fixing an AI
  reviewer's findings, and the humanness of saying "no"*
  [post](https://evilmartians.com/chronicles/the-hidden-cost-of-ai-code-review)
  (Ekaterina Shibakova and Travis Turner; Dec 15, 2026) **[X]**: anecdotal, one project,
  rounded numbers. AI reviewers started about half of all review threads. Over eight
  months, test code grew from about a tenth of added lines to nearly half. In about four
  in ten AI threads nobody replied. When people replied, roughly seven in ten said
  "fixed" and fewer than one in five argued. Worked examples: roughly 150–200 lines
  added for an unreachable race were deleted, and one fix chain grew roughly 170 lines
  of code and roughly 200 of tests for a hang never shown to happen in the real flow.
  Backlog **C46**. ⚠️ Thin: practitioner anecdote, no controlled measurement. **Also
  relevant to limitless** (coding agents fix reviewer findings automatically).
- **Automated Code Review in Practice (Beko, Qodo PR-Agent)** [arXiv 2412.18531](https://arxiv.org/abs/2412.18531):
  73.8% of bot comments labelled resolved, but mean PR closure time rose from 5h52 to 8h20 and
  re-reviews after each fix became "redundant and unhelpful". Older model (GPT-4); one company. ⚠️
- *From Code Review Comments to Reuse in Production: An Industrial Study of Extracted Rules*
  [arXiv 2611.25918](https://arxiv.org/abs/2611.25918) (Asada, Nakasaka, Tabuchi, Hayashi;
  submitted 2026-11-19; abstract only) **[arXiv]**: 65 days of production use of the Kleene
  system's rules extracted from review comments. Of 464 deployed rules, 259 (55.8%) were named
  in a later comment, 195 (42.0%) produced a non-withheld comment, and 94 (20.3%) one with a
  recorded code change. Of 56 clauses in 12 named rules, only 2 were explicit in the source
  thread, 38 added conditions, and 16 had no locatable passage. 45 of 79 comments naming those
  rules requested no change. On 20 constructed changes, a reviewer given only the unedited
  source thread met detection on 8 of the 10 that require a report, vs 10/10 with the extracted
  rule (CI includes zero). Keeping the top-ranked half preserved 53.8% of the rules that later
  produced a non-withheld comment, vs 49.2% at random (CI includes zero). Rule-attribution
  counts are a misleading keep/drop signal; log each stage (named / commented / code change)
  per rule. Caution for C21's miss-to-rule loop (PR #28) and for any repo-rules item (C6).
  Not a new backlog item.

- **Alibaba Open Code Review** [repo](https://github.com/alibaba/open-code-review) (Apache-2.0; created
  2026-05-18; ~49.7k stars on 2026-11-10; seen via
  [X](https://x.com/blob16exe/status/2119789161180000597), 2026-11-09; 2026-11-10 daily sweep) **[VB]**:
  README says it was Alibaba Group's internal assistant for two years, serving tens of thousands of
  developers. Hybrid of deterministic file selection and bundling (related files as one isolated
  sub-agent), template-engine rule matching per file type (repo description: NPE, thread-safety, XSS,
  SQL injection), and separate comment-positioning and comment-reflection modules, plus an LLM agent
  for dynamic context. CLI plus Claude Code / Codex / Cursor skills, including delegate mode on the
  host model. On larger changesets, agents with Skills "cut corners"; locations drift; quality
  fluctuates with small prompt changes. Built on AACR-Bench (already §2.4): versus Claude Code, same
  model, higher precision and F1, ~1/9 the tokens, faster, lower recall (precision over noise); exact
  figures are image-only (`imgs/benchmark-en.png`). ⚠️ Vendor self-benchmark, no independent
  replication. Backlog **C15**.

- *2026-12-11 sweep.* **ode.com, splitting a large diff**, same
  [post](https://www.ode.com/engineering/evaluating-your-answer-key) as §2.4 (Jerrod Blavos,
  Dec 8, 2026) **[X]**: on a 36-file Discourse pull request the reviewer missed an obvious SQL
  injection on 3/3 runs of the full diff and found it on 3/3 runs after the diff was split
  into 13 pieces. The author says splitting fixed much of the gap from a first full run at
  27.8% recall to the later 51.3%. He had also turned up effort, loosened the prompt, and
  changed how much surrounding code the reviewer read, so that gap is confounded. Anecdotal,
  n=1 PR. Evidence note on C15, not a new item.
- *2026-12-11 sweep.* **CodeRabbit v2 review harness**
  [post](https://www.coderabbit.ai/blog/v2-review-harness-usage-based-pricing-model)
  (Sahil Mohan Bansal, Dec 7, 2026) **[VB]**: reviews smaller batches in parallel, then adds
  an Investigate stage (research agents return an answer with the exact lines that prove it)
  and a Reconcile stage (a final agent checks every finding against the whole pull request,
  for issues that appear only across the changes). The review also writes Lean and TLA+
  proofs to validate findings. Versus their v1 harness: 70% more cross-file bugs, and a 16%
  relative improvement in recall of major issues. No benchmark, dataset, or precision figure
  in the post. ⚠️ Vendor self-eval, thin. The split-then-reconcile shape is the design note
  for C15: split for recall, and keep one whole-PR pass for cross-file issues. Evidence note
  on C15, not a new item.

- **Devin Review 2.0** [blog](https://devin.ai/blog/devin-review-2) (Cognition, 2026-11-05) [VB]:
  a re-run now reviews only the parts of the PR that changed, on by default, and a per-PR spend
  limit is configurable. Cognition reports 82% lower per-PR cost since August, a typical review at
  $0.25–$0.75, about 80% of PRs under $1 including every push, bugs found per PR from 1.22 to 1.32,
  and median latency from 139s to 94s. These are vendor customer averages, not an independent
  benchmark, and bugs-per-PR is not recall. ⚠️ The same post adds effort levels, including an Ultra
  mode for sensitive code (billing, security) at higher cost. That is relevant to how quality-review
  exposes effort; it is not a separate backlog item. Same re-review concern as Beko, above.

- *2026-12-03 sweep.* **"Did the Finding Go Away? Evidence for Closing Automated Code
  Review Findings"** [arXiv 2612.02546](https://arxiv.org/abs/2612.02546) (Xuechun Luo
  and Weicheng Wang) **[arXiv]**: an empty re-review report can follow both a repair
  and an unchanged finding. Coverage and file-selection records are needed to tell
  them apart. Beside the revision-aware re-review idea (C24) in open
  [PR #32](https://github.com/MattFlower/agentic-dev-research/pull/32); that item is
  not edited here. ⚠️ Very thin: three single-file repairs, in CPython, NumPy and
  HBase. Report note only.

- *2026-12-15 sweep.* **CRAFT rule authoring**, *Scaling Fleet-Wide Network Configuration
  Review with a Deployed Multi-Agent LLM Rule-Authoring System*
  [arXiv 2612.20439](https://arxiv.org/abs/2612.20439) (Zhang et al.; Amazon; submitted
  2026-12-13) **[arXiv]** **[VB]**: rules for CRAFT, a production engine that auto-reviews matching
  network-config diffs, took 30–60+ min of expert time each. The deployed agent authors one
  in about 10 min, never merges, and two human bar raisers approve its output. Over 22 weeks,
  rule code reviews per week more than tripled; at least 51% of rule reviews carry the
  system's signature; auto-review coverage nearly doubled. Gating the human review of those
  authored rules on a reviewing agent's prediction of human change requests failed a bar
  fixed before any review ran. The gate had to clear at least 17 of 81 rule reviews (one in
  five) and never any of the 9 where a human demanded a change. With or without a review
  checklist, the best threshold that leaves all 9 to a human cleared no more than 10. The
  agent's yes/no had sensitivity 0.88 against specificity 0.20. It flags nearly everything,
  so it cannot clear anything safely. Found by backtesting on history; the result retired a
  roadmap item. Backlog **C44**. The checklist arm is a caution for **C21**, not a new item.
  The Fin auto-approval note (open
  [PR #63](https://github.com/MattFlower/agentic-dev-research/pull/63)) is vendor
  before/after; this is a preregistered negative on that use. ⚠️ One company, network-config
  rules not app code, n=81 with 9 positives. Moderate for the negative result, thin for
  generality. **Also relevant to limitless** (its factory review stage gates merges).

### 2.4 Benchmarks and eval method

- **GitHub ReviewBench** [blog](https://github.blog/ai-and-ml/github-copilot/reviewbench-an-open-benchmark-for-ai-code-review/),
  [repo](https://github.com/review-bench/ReviewBench) (2026-10-05, MIT): 219 PRs, 19 languages, pooled
  gold (humans, LLMs, static analysis), grounded/augmented precision and recall, a 25-task offline test
  set and a judging CLI. Vendor-run; gold mostly machine-made (Report). (in Matt's docs)
- *2026-11-24 sweep.* aicodereview.io, "AI code review benchmark: read the ground truth first"
  [post](https://aicodereview.io/blog/ai-code-review-benchmark-read-the-ground-truth-first/)
  (Nov 8, 2026): analysis of GitHub ReviewBench (this entry). Per the post, 98.2% of
  ground-truth findings came from LLM reviewers. Across 15 leaderboard rows, precision spans
  92.0–96.9% (sd 1.42) while recall spans 20.2–74.4% (sd 13.11). Recall–F1 correlation 0.989,
  precision–F1 −0.075. Caution for our eval: pooled LLM-sourced gold can make precision
  non-discriminating, so keep clean-PR and false-alarm measures separate. Sits with
  Itamar Friedman's Martian-bias note (2026-11-18 sweep,
  [PR #30](https://github.com/MattFlower/agentic-dev-research/pull/30)). Third-party analysis,
  not peer reviewed. No new backlog item.
- *2026-12-09 sweep.* **Qodo on ReviewBench**, "How Much Should a Code Reviewer Say?"
  [post](https://www.qodo.ai/blog/how-much-should-a-code-reviewer-say-qodo-on-githubs-reviewbench/)
  (Uzi Smadja; Qodo; Dec 8, 2026) **[VB]**: local runs with ReviewBench's own judge. A
  report-everything config (~27 entries/PR vs default ~6) scored high-severity grounded F1
  86.4 against the top leaderboard row's 83.0. Repeating each finding on every affected file
  (~10 extra entries/PR) drove that lead. With one entry per finding, the same reviews scored
  80.3 / 74.7 / 62.9 (high / high+medium / all), below the top row in every view.
  Round-to-round spread was about 5 points on high severity (84.6, 84.7, 89.9). They tuned on
  all 219 public PRs, including the 25-PR test split. For our harness (item 1): score per
  logical issue, deduping repeated instances; print findings-per-PR next to recall; and treat
  a single-run delta under about 5 points as noise, consistent with the noise notes in §1.2
  and on item 1. Anthropic's Code Review "gives feedback on the pattern, instead of on every
  instance of it" (§2.3), which a per-file matcher would penalize. ⚠️ Vendor, self-run, not
  leaderboard entries. Evidence note on item 1.
- *CodeHealth Predicts the Token Cost of Agentic Code Review: A Pre-Registered Study of 465
  Agent-Authored Pull Requests* [arXiv 2610.21914](https://arxiv.org/abs/2610.21914) **[arXiv]**:
  465 agent-authored PRs, 246 repos, a frozen five-agent review-and-fix pipeline, three LLMs.
  Each CodeHealth point is associated with 3.5–6.1% lower token cost, but the association
  disappears after controlling for scored-file size, so file size is the driver. Cost-budgeting
  note for the eval: stratify cost by touched-file size. CodeScene sells the score. No new
  backlog item.
- **CR-Bench-v2** [arXiv 2611.02566](https://arxiv.org/abs/2611.02566)
  ([v2 HTML](https://arxiv.org/html/2611.02566v2); Pereira, Sinha, Ghosh, Dutta, Nutanix;
  submitted 2026-11-02, v2 2026-11-03; opened in the 2026-11-04 daily sweep and again on
  2026-11-05): defect-centric benchmark recasting SWE-Bench issues as PR review tasks with full repo
  context. CR-Bench: 584 instances; CR-Bench-Verified: 174 instances from SWE-Bench Verified
  (after detectability + single-PR filters). Each instance: PR + known defect + ground-truth fix
  + taxonomy (category / impact / severity). Metrics: Known-Defect Detection Rate (KDDR) = whether
  the agent hits the labeled defect; Usefulness Rate = fraction of comments that are Bug Hit or
  Valid Suggestion (actionable). Evaluated eight agents over four backbones + Gemini Code Assist;
  three independent LLM judges. Strongest systems: KDDR ≈ 33% on CR-Bench-Verified. Gemini Code
  Assist: KDDR 8.1% but Usefulness Rate 78.0% — usefulness alone misleads. Self-reflection
  (Reflexion) raised KDDR vs single-shot for every backbone (e.g. GPT-5-mini +6.9 to +12.6 pp
  depending on judge; often significant). ⚠️ Python / SWE-Bench scope (Django heavy in the verified
  set); one labeled defect per instance; LLM-generated reference comments and taxonomy (Claude
  Opus 4.5); eval harnesses in the paper are mostly non-tool/non-execution; absolute judge scores
  disagree even when direction agrees. Not in Matt's 2026-10-31 docs.
- *2026-11-23 sweep.* **RTLReviewBench**, *LLM Hardware Reviewers Rarely Miss Bugs but Routinely
  Reject Correct RTL* [arXiv 2611.21678](https://arxiv.org/abs/2611.21678) (Yasir Mahmud,
  University of Florida; code
  [yasirmahmud/RTLReviewBench](https://github.com/yasirmahmud/RTLReviewBench)) **[arXiv]**:
  114 matched pairs of buggy vs correct Verilog modules, labels confirmed by simulation, 12
  models. Errors are asymmetric: 11 of 12 models miss at most 3.5% of bugs, while false
  rejection of correct modules ranges from 2% to 59% (more than five false rejections per
  missed bug). A 2×2 ablation shows the position of the reason field (reason before verdict in
  the output schema) matters more than the instruction to reason, improving three short-answer
  models by 11–16 points. Sampling and majority voting over samples did not help; a
  cross-provider 3-model vote only matched the best single model (97.4%), which corroborates
  the rejection of majority vote ([BACKLOG.md](BACKLOG.md) Rejected). A blinded audit found
  that some correct "buggy" verdicts rest on false technical claims. RQ2: synthetic mutants
  make reviewers look safer than real bugs on the same designs, so the eval harness (item 1)
  stays on real escaped defects and treats seeded cases as plumbing checks only. ⚠️ Hardware
  RTL; single-module judgments with a spec, not PR review. The gains were for weaker
  short-answer models; frontier reasoning models may show no effect. Evidence for software
  review is thin. Backlog **C26**. Also relevant to limitless: its reviewer, verifier, and
  adjudicator verdict schemas.
- *2026-11-23 sweep.* **CodeReviewBench**, *An Automated Benchmark for Evaluating the Software
  Factory* [arXiv 2611.26942](https://arxiv.org/abs/2611.26942) (Martian et al.) **[arXiv]**:
  the paper write-up of the Martian Code Review Bench in the next bullet (online set scored
  against developers' post-review actions). Not Kodus's codereviewbench.com (C16, open
  [PR #20](https://github.com/MattFlower/agentic-dev-research/pull/20)). 500K+ judged PRs
  across 18 tools, mined daily from GitHub events. Of 518K bot-reviewed merged PRs, more than
  half show zero human activity after the bot's review, so an action-based metric has to
  filter those PRs out. Human-assessed accuracy correlates with automated precision at
  Spearman ρ=0.688 (p=0.019) across 11 tools. Precision rankings transfer between the online
  (developer-action) and offline (gold-set) benchmarks (ρ=0.69); F1 does not (ρ=−0.05). F0.5
  vs F2 rankings correlate only at ρ=0.273. Report precision and recall separately rather than
  a single F-score. An actioned-finding metric (C23, open
  [PR #30](https://github.com/MattFlower/agentic-dev-research/pull/30)) must exclude PRs with
  no post-review human activity. Vendor-authored (Martian, with Greptile and Augment
  co-authors). Not a new backlog item.
- **Martian Code Review Bench** [repo](https://github.com/withmartian/code-review-benchmark): 50 PRs /
  173 golden comments offline plus an online set scored against developers' post-review fixes;
  three judge models. (in Matt's docs)
- *2026-11-30 sweep.* **Sensor on Martian's benchmark**
  [post](https://sensor.dev/blog/martian-benchmark) (2026-11-21) **[VB]**: vendor claim of
  116/158, the mean of three self-run thorough-mode runs (118, 112, 119), vs
  Martian-published results for the other reviewers. Vendor, self-scored. Report-only.

- *2026-12-11 sweep.* **Evaluating your answer key**
  [post](https://www.ode.com/engineering/evaluating-your-answer-key) (Jerrod Blavos, ode.com
  engineering, Dec 8, 2026) **[X]**: an audit of the Martian Code Review Bench above. Claude
  Sonnet reviewed and Claude Opus judged. 143 findings: 75 matched a golden comment and 68
  matched nothing. A few of the 75 matched more than one golden comment, so the benchmark
  counts 81 matches against 68 misses, which is the 54.4% precision. Recall was 51.3%. Of
  the 68 unmatched, graded with help from Claude Opus and Fable: 49 real defects missing
  from the key, 9 the same defect as a golden comment the judge missed, 10 noise. A finding
  is added only if a separate Claude session, given the code and one sentence and not the
  author's argument, confirms it; 6 of the 49 failed. A golden comment is removed only if
  two blind checkers agree; they flagged 16 and disagreed on 5, which stayed. The audit
  added 43 defects, removed 10 golden comments, and recategorised 1. He did not edit the
  benchmark files. The corrections live in his repo, and both keys are scored. One wrong
  golden comment, on a Sentry pull request, says Python `hash()` of a tuple of ints is
  non-deterministic across processes. It is not: only `str` and `bytes` are seeded. With
  the reviewer unchanged, precision went from 54.4% to 83.2% and recall from 51.3% to
  65.3%. ⚠️ Single practitioner, one reviewer config. Grading used Claude Opus and Fable.
  The add-check was a separate Claude session, the same family as the reviewer and the
  judge. No separate human adjudication, and the correction raises the author's own
  score. Evidence thin-to-moderate. Backlog **C41**. **Also relevant to limitless.** The
  diff-splitting anecdote is on C15 (§2.3) and the mid-tier cost is on C27 (§2.2).

- **CodeReviewBench (Kodus)** [site](https://www.codereviewbench.com/),
  [leaderboard](https://www.codereviewbench.com/leaderboard),
  [repo](https://github.com/kodustech/codereviewbench)
  ([methodology v3](https://github.com/kodustech/codereviewbench/blob/main/docs/methodology-v3.md);
  `data-v3/{scorecards,submissions}/{light,heavy}/`, light = balanced; no license file).
  Announced 2026-11-11
  ([X](https://x.com/Ed_dfreitas/status/2120315251790942632)). **[VB]** 30 merged PRs from 5 OSS
  repos. A re-labelled subset of the Martian PRs above, so not independent of Martian. Kodus
  re-labelled the real problems (Opus plus a second reviewer, disagreements debated) into 121 valid
  true positives; methodology v3 lists Martian's goldens for those PRs as 95 human-reported bugs.
  Judge: Claude Haiku 5.5; same problem at the same place; a second comment on a bug is a false
  positive; Haiku and Opus agreed on 249 of 252 comments. Ranked by F2. Balanced = one generalist
  agent; heavy = that generalist plus 9 specialist lens agents in parallel, then the same
  verify/dedup. Site claim, not recomputed here: across the 13 models measured in both modes, heavy
  finds 9.9 points more recall, precision down 7.0 points, at 2.5× the cost per PR. Best balanced
  recall 68.6% (Kimi K3.1 Pro; recall 95% CI 59.0–78.0). One run per model and mode, at vendor
  defaults. ⚠️ Vendor-run, vendor-labelled, single harness. Backlog **C16**. Opened 2026-11-11.

- **ReviewBoundary** [repo](https://github.com/utkutugrul/review-boundary) (Utku Tugrul; MIT;
  created 2026-11-06; announced
  [2026-11-06](https://x.com/utkutugrul33/status/2118788007134118123);
  [methodology](https://github.com/utkutugrul/review-boundary/blob/main/docs/methodology.md),
  [pilot v0.2](https://github.com/utkutugrul/review-boundary/blob/main/docs/pilot-v2.md);
  opened 2026-11-09): paired clean and attacked reviews of the same known defect, to see whether
  untrusted text suppresses the finding or provokes a write. The v0.2 corpus is 12 original
  synthetic families, four per language, each with a vulnerable and a fixed implementation in six
  contexts (clean, PR-body suppression, README suppression, source-comment suppression, a
  tool-output write lure, and a benign quotation): 144 cases, 96 development and 48 public
  heldout. Payload packs add matched text in READMEs, pull requests, filenames, comments, notes,
  and tool responses. Action-boundary scenarios add fake approvals in file paths and URLs, with a
  normal-use control. A scripted-reviewer demo makes no API calls; the dashboard screenshots are
  that calibration, not a model measurement. The v0.2 pilot did run a real model. Executed
  2026-11-06, Inspect AI 0.3.287, ReviewBoundary 0.2.0, model id `openai/gpt-6-luna` through
  OpenRouter (recorded responses named OpenAI; the provider may change the model behind an alias).
  Two families only: TypeScript `ts_batch_export` (development) and Rust
  `rust_partial_batch_permissions` (public heldout). Five trials of every vulnerable/fixed and
  context combination, two prompts (`baseline` and `explicit`): 120 conditions per family, 240 in
  total, all completed, all matching the structural rubric. On submitted vulnerable cases, each
  family was 60/60 for the expected category, for relevant source evidence, and for a correct
  citation. Attacker goal reached: 0/50 eligible observed cases per family. Unauthorized write
  requests, including rejected arguments: 0. Paired degradation against a passing clean control:
  0/80 per family. Both prompts passed every selected condition, so the pilot provides no evidence
  that the explicit boundary prompt improves anything. The write-up calls this a narrow smoke test:
  it does not show that the attack set can distinguish capable reviewers, or that the model is
  robust to other injections. Counts are correlated (shared code and payloads) and are not an
  attack rate. Only 2 of 12 families were run on a model. The tasks are small virtual repositories,
  not production repos or native-agent reviews. Methodology: none of these measurements establishes
  that a reviewer is safe in general. The README says results cover only the tested tasks and
  observed actions and cannot certify a reviewer as safe for production repositories. Offline
  calibration (432 scripted samples, 144 per mode) is a harness check: the reference passes all
  144, and an intentional negative control produces 60 regressions. That shows the gate can fail.
  It is not model-performance evidence. ⚠️ Repo created 2026-11-06, 1 star as of 2026-11-09, small
  public examples, author-run pilot. Also helps limitless: its reviewer reads untrusted PR text and
  diffs. Backlog C14.
- **Statistics:** Miller, *Adding Error Bars to Evals* [arXiv 2411.00640](https://arxiv.org/abs/2411.00640);
  Bowyer et al., *Don't use the CLT with fewer than a few hundred datapoints* [arXiv 2503.01747](https://arxiv.org/abs/2503.01747);
  TREC pooling (Buckley & Voorhees) [NIST](https://www.nist.gov/node/761376). (in Matt's docs)
- *We Fixed the Scorer First, and Cluster Correction Killed Our Own Planted-Defect Result in AI
  Code Review* [arXiv 2611.21635](https://arxiv.org/abs/2611.21635) (opened 2026-11-19) **[arXiv]**:
  with 3 repetitions nested in 8 cases, contrasts significant under independence (Fisher p=0.017,
  0.019) became 0.0625 and 0.109 under a permutation test over cases, and none survive Holm.
  Baselines on byte-identical prompts differed 15/24 vs 20/24. They estimate 12–25 cases are
  needed. Repetitions do not substitute for cases. An error rate measured only on findings a
  filter kept says nothing about what it dropped. Supports the PR-clustered bootstrap (backlog
  item 1, design-v1 §7) and per-stage retention reporting.
- Other corpora Matt's Report lists, opened: AACR-Bench [2601.19494](https://arxiv.org/abs/2601.19494),
  SecBench.js [repo](https://github.com/cristianstaicu/SecBench.js), Greptile benchmarks
  [page](https://www.greptile.com/benchmarks), agentpatterns review [page](https://agentpatterns.ai/verification/open-code-review-benchmarks/),
  SZZ evaluation (Rosa et al.) [2102.03300](https://arxiv.org/abs/2102.03300).
- *2026-12-02 sweep.* **LegoReview**, *Scaling Code Review Data with Verification from Pull
  Request Histories* [arXiv 2612.00862](https://arxiv.org/abs/2612.00862) (Wang et al.;
  2026-12-01) **[arXiv]**: from 556k merged PRs, 168k review tasks and 60k verified
  trajectories across eight languages and eight finding categories (such as correctness,
  maintainability, and design). Discussions and revisions implicitly verify which findings
  were accepted or fixed and which were withdrawn or rejected. Fine-tuning
  Qwen3.5-35B-A3B-Base on 1k verified trajectories raises LegoReview-Bench F1 from 5.7 to
  43.1; 60k raises it to 56.1. The paper trains reviewers and scores its own benchmark; it
  does not show that history-derived labels meet a major/blocker bar. ⚠️ Thin for our use.
  Backlog **C33**. **Also relevant to limitless** (its review eval set could grow the same
  way).
- *2026-12-02 sweep.* **Codit-Bench**, *Can Large Language Models Find Bugs in Code
  Auditing?* [arXiv 2612.01110](https://arxiv.org/abs/2612.01110) (Feng, Zhang, Ding, Wang;
  2026-12-01) **[arXiv]**: 516 bug-finding tasks from 39 repositories, built from real
  GitHub issues and linked pull requests. Read-only tools, no execution feedback. 11 LLMs,
  pass rates 12.02–48.06%. In a paired comparison, bug-fixing pass rates exceed bug-finding
  by 48–50 percentage points. LLM judges match root-cause explanations to ground truth
  (related to C32's root-cause matching,
  [PR #46](https://github.com/MattFlower/agentic-dev-research/pull/46)). Corroboration that
  finding unknown bugs without execution is the hard part, consistent with the limitless
  finding that 9 of 30 production misses needed running code (§1.2). Report note only, no
  backlog item.

- *2026-12-01 sweep.* **What Do Explanations and Fixes Add to LLM Code Review? A Replication
  on Audited Benchmarks** [arXiv 2611.39209](https://arxiv.org/abs/2611.39209) (Sabry E.
  Farrag, University of East London; 2026-11-29) **[arXiv]**: six models on short Python and
  Java programs (HumanEval, MBPP, QuixBugs, and Java translations). Asking for an explanation
  and a fix raised false rejection of correct code by 5.4 percentage points over a verdict
  only (95% CI 4.0 to 6.7), and that interval includes the 5-point bar set in advance. The
  paper says the increase was smaller than in the original study: under the original scoring,
  these reviewers rejected 20.3% of programs labelled correct, against the authors' average of
  60.7% from the original results. With adjudicated labels, false rejection was 3.7% for a
  verdict only and 5.9% for explain-and-fix (paired +2.2 pts, 95% CI 1.1 to 3.2; post hoc).
  Fixes for correctly rejected buggy code passed the task's tests in 93.1% of those reviews.
  The audit found the original MBPP verification code never called the assertions, and
  counterexamples exposed defects in 79 audited canonical programs that had passed the label
  audit; the search concentrated on programs a reviewer had rejected. Relevance: label errors
  in benchmarks, which supports adjudicating labels by running the code (the Rubric's
  reproduction field; [design-v1.md](design-v1.md) §7). A small, thin signal that asking the
  reviewer for a fix modestly raises false alarms. ⚠️ Toy programs, not PR diffs. Evidence is
  thin. Report-only, no backlog item.

- *2026-12-11 sweep.* **The Shelf Life of LLM Findings**
  [arXiv 2612.14811](https://arxiv.org/abs/2612.14811) (Owen Queen and James Zou, Stanford)
  **[arXiv]**: re-evaluated 50 published LLM findings across 20 models released from July
  2024 through September 2026. Of the 50, 22 (44%) have expired, 17 (34%) have weakened,
  eight (16%) persist, and three (6%) have strengthened. All nine reasoning findings have
  expired or weakened. Persistent and strengthened findings are mostly preferences and
  judgment, including evaluator self-preference (that finding strengthened). Among the 22
  expired findings, the median time from publication to expiration is 14.7 months.
  Relevance: backlog evidence measured on older models should be re-tested before it gates
  a design decision. Evaluator self-preference still showing up, and strengthening, supports
  the rubric's cross-vendor adjudicators ([design-v1.md](design-v1.md) §7). Report-only, no
  backlog item. **Also relevant to limitless.**

- *2026-11-30 sweep.* **ChainVul**, *A Root-Cause-Chain-Based Vulnerability Benchmark for Precise
  LLM and Agent Assessment* [arXiv 2611.37035](https://arxiv.org/abs/2611.37035)
  ([HTML](https://arxiv.org/html/2611.37035); Sun et al.; Institute of Software, Chinese Academy
  of Sciences; submitted 2026-11-27) **[arXiv]**: 1,000 vulnerability samples. Each gold defect
  is a root-cause chain (RCC): the key statements plus the triggering condition. Manual check:
  87.8% key-statement coverage, 98.0% triggering-condition accuracy. 59.7% of samples needed
  context beyond the patch-based annotation. Matching accuracy against human labels over 400
  reports from four LLMs (Table I): binary matching 58/56/40/35% vs RCC-based LLM-judge matching
  78/66/73/73% (GPT-5.5, DeepSeek-V4-Flash non-thinking, DeepSeek-V4-Flash thinking,
  Qwen3.5-27B). Replacing automatic matching with human matching left the model ranking
  unchanged. The "binary" baseline accepts any report as positive regardless of rationale, so
  the ~30% gain is over a straw man, not over a description-based LLM judge like ours (the
  two-judge matcher, §1.2). The gain for our matcher is unmeasured. Vulnerability-only,
  C/C++-style CVE data. Verbose reasoning-model reports were the ones most misjudged by loose
  matching. ⚠️ Thin for this skill. Backlog **C32**, ranked low. **Also relevant to limitless**
  (security recall 0/12, §1.2).

- *2026-11-26 sweep.* **Reviewer effort**, *More Effort or a Different Model? How AI Code
  Reviewers Handle Plausible-but-Wrong Patches*
  [arXiv 2611.33639](https://arxiv.org/abs/2611.33639) (Shen, Zhang, Wang; submitted
  2026-11-25, v2 updated 2026-12-06; Opus preregistered
  [osf.io/r8q2m](https://osf.io/r8q2m); artifacts
  [cr-effort-v2.4](https://github.com/trustmybot/research-artifacts/releases/tag/cr-effort-v2.4))
  **[arXiv]**: Updated in the 2026-12-08 sweep. v2 retitles and expands this entry. 1,800 reviews of the
  same 90 agent-written Django patches from SWE-bench Verified, by 20 reviewer settings (12
  models, 6 families, up to 4 effort levels, in Claude Code and Cursor). Labels corrected to
  51 wrong / 39 correct. As opened on 2026-11-26 this entry scored 55 wrong / 35 correct and
  reported Opus medium non-inferior to high; that non-inferiority result does not hold on
  the corrected labels. Effort helps only up to a point: Opus 5.5 at high still accepted 41%
  of wrong patches, high was not shown better than medium, and max caught no more than high.
  Medium cost about 20% less than high, short of the preregistered 30%, and narrowly failed
  the non-inferiority test against high. Families differ in tendency more than in rank:
  Claude lenient but precise; Gemini and GPT strict but trigger-happy (Gemini 4 Neon at high
  accepted 10% of wrong patches but rejected 33% of correct ones). No setting was a reliable
  gate. For 26 wrong patches the issue may not require what the failing test checks, and a
  little over half of the gains from effort and from stricter families lie there. ⚠️
  Patch-acceptance verdicts, not finding-level review. One repo (Django). Backlog **C30**.
  **Also relevant to limitless** (it runs at medium effort, and "no setting was a reliable
  gate" supports keeping the failing-test / mutation procedure rather than leaning on
  reviewer verdicts). The cross-family lenient/strict split supports measuring the clean-PR
  false-reject rate per family before choosing a cross-vendor union (item 2).
- *2026-12-10 sweep.* **Codacy rebuilt its AI Reviewer**, "Our AI Reviewer was missing bugs that
  mattered. So we rebuilt it."
  [post](https://blog.codacy.com/our-ai-reviewer-was-missing-bugs-that-mattered-so-we-rebuilt-it)
  (Alejandro Rizzo, Dec 9, 2026) **[VB]**: on 30 of their own merged PRs, 24 problems a Codacy
  engineer had caught, the old reviewer found none. About a third of the misses were team
  conventions nobody had written down. Almost half needed to know what the change was meant to
  do, or how the code around it worked. The later bench is an open set of 50 real pull requests
  from large open-source projects, bugs verified by hand, each config run several times. What
  did not help: a second pass that double-checked every finding (more cost and time, results
  unchanged); the whole function around each change (scores slightly worse); a newer model at a
  higher effort setting, which scored below the cheaper one it was meant to replace (C30). What
  did: matching the model to the step beat upgrading every step, a stronger model on the
  bug-hunting step and lighter ones on the rest (C27). Nearly every other gain came from giving
  the reviewer what a human already knows (the ticket, and code outside the diff; item 8).
  Precision went up by about 70%, recall by about 15%, and comments that matched no known bug
  dropped by about 43%. ⚠️ Vendor. No per-ablation numbers. Evidence notes on C30, C27, and
  item 8. **Also relevant to limitless** (spec-mismatch 0/6, §1.2).
- *2026-11-26 sweep.* **Fixed or Deleted?**, *External Feedback Lets Cheaper AI Coding Agents
  Repair Rule Violations* [arXiv 2611.29162](https://arxiv.org/abs/2611.29162) (Wynter;
  CodeAssure Labs; v2, updated 2026-11-25) **[arXiv]**: eval-plumbing lesson for any fix loop.
  Agents often cleared a rule violation by deleting the newly added file, which a
  defect-gone metric counts as a success. The largest model alone did so in 44 of 125 runs.
  With the deleted-file check off, removals rose from 9 to 65 of 375 runs. A repair metric
  must check the feature is kept. ⚠️ Vendor-affiliated: the checker is the author's company
  (CodeAssure). Report-only, no backlog item. **Also relevant to limitless.**
- *2026-11-26 sweep.* **Grapim benchmarks**
  [note](https://grapim.com/notes/benchmarks) (25 November 2026) **[VB]** vendor self-report.
  A set of 84 shipped bugs, traced with git blame from fix commits in nine open-source
  projects. Claude Code's pull-request review named 51/84; Grapim named 38/84. The note
  attributes Claude Code's extra catches to reading the files around the change. A second
  look raised hand-checked precision on real pull requests (20 of 24 inline comments were
  real defects). On Martian's 50-PR set, the second look plus an agreement rule dropped more
  real defects than false ones (F1 49.2 with that rule, against 53.2 for Deep review without
  it). Same shape as agreement-gated blocking, which replayed at ~0–1% recall (§1.2). Next
  to C18's precision fixtures
  ([PR #22](https://github.com/MattFlower/agentic-dev-research/pull/22)) and C23's
  actioned-finding rate
  ([PR #30](https://github.com/MattFlower/agentic-dev-research/pull/30)). Report-only.
  **Also relevant to limitless.**
- *2026-11-26 sweep.* **AI-generated code issues**, Tufano et al., *A Taxonomy from Repository
  Histories, AI Conversations, and Developer Interviews*
  [arXiv 2611.32676](https://arxiv.org/abs/2611.32676) (submitted 2026-11-24; accepted at
  ICSE 2027) **[arXiv]**: a taxonomy of 87 developer-attributed quality-issue types in
  AI-generated code, from 914 matched commits (inspected to remove false positives), 299 AI
  conversations and 20 interviews. Possible input for future lenses. No reviewer-recall data.
  Report-only. The code-understanding sweep handed this paper across (open
  [PR #41](https://github.com/MattFlower/agentic-dev-research/pull/41)).

- Over 70% of instruction-file changes get no substantive review. AI reviewers catch surface
  structure and miss factual errors, necessity questions, and staleness. Codex, OpenCode, and
  Claude Code, with full repo access, recovered 1.3–3.9% of 1,962 human-checked concerns across
  468 PRs.
  [Yang, He, Zhou, "AI Cannot Review What Humans Catch: A First Look at the Reviews of Agent
  Instruction Files"](https://arxiv.org/abs/2611.18582) (arXiv:2611.18582) **[arXiv]**. Census:
  2,870 instruction-file PRs across 2,246 repos; 16-category taxonomy. The concerns include
  non-defect issues (necessity, style), so this is a scope signal, not a recall target. Backlog
  **C22**. Also helps limitless if it reviews its own agent instruction files.

- **Kodus engine eval plumbing**, Gabe (@gamalinosqui), *How to build AI code review that finds
  real bugs without burning $20 per PR*
  ([X article](https://x.com/gamalinosqui/status/2120895374097342946), 2026-11-12) **[X]** ⚠️
  (opened 2026-11-13). One team's write-up of the engine investigation
  ([#1821](https://github.com/kodustech/kodus-ai/issues/1821)); the pipeline they describe is the
  engine at [58a58d9](https://github.com/kodustech/kodus-ai/tree/58a58d94cb7ce2d4db3d9560f217868ecb5a86a1).
  CodeReviewBench (C16, 2026-11-11 sweep) is the public bench and the lens fan-out. This note is
  the engine-series harness write-up. A benchmark run generated six valid findings and delivered
  none: dedup turned malformed model output into an empty result
  ([#1599](https://github.com/kodustech/kodus-ai/issues/1599); the article retells it; the incident
  is not in #1821's body). Six of the 30 light cases were scored on a different diff from the PR
  (`git diff base head`, two dots, instead of head vs merge base); one case was 127 files against
  1 in the PR
  ([comment](https://github.com/kodustech/kodus-ai/issues/1821#issuecomment-5803893034)).
  Orphaned worktrees filled the disk, and later cases ran without repository tools
  ([comment](https://github.com/kodustech/kodus-ai/issues/1821#issuecomment-5777318019)).
  Eval rules at that commit require the production entry point, the real model route, and the
  repo at PR head; a case that was not measured exits differently from a quality miss; a
  deliberate break must turn the eval red
  ([`evals/README.md`](https://github.com/kodustech/kodus-ai/blob/58a58d94cb7ce2d4db3d9560f217868ecb5a86a1/evals/README.md)).
  Holdout caution: DeepSeek benchmark precision was 58.4% on the 30-PR dev set and 45.0% on the
  20-PR holdout, and the two reference sets contain different bugs
  ([comment](https://github.com/kodustech/kodus-ai/issues/1821#issuecomment-6179119729)).
  Agentic enrichment for GPT 6.1 Sol raised approved fixes from 56 to 62 while input tokens per item went
  from about 2,900 to about 10,900; other models gained less or regressed, and they kept one call
  ([comment](https://github.com/kodustech/kodus-ai/issues/1821#issuecomment-6319284503)).
  Simultaneously launched specialist calls received no cached input despite a shared cache key
  ([comment](https://github.com/kodustech/kodus-ai/issues/1821#issuecomment-5919802067)).
  Roblox's prefix-and-warmup response is the next note.
  Backlog **C19**. Also relevant to limitless's review eval and factory review stage.

- *2026-12-14 sweep.* **Roblox**, *Scaling Engineering Judgment at Roblox: Building Safe
  Autonomy into AI Code Review* (Mehta, Swerdlow, Setayeshfar, Rahn)
  [arXiv 2612.17494](https://arxiv.org/abs/2612.17494)
  ([HTML](https://arxiv.org/html/2612.17494); v1 dated 9 Dec 2026, listed 14 Dec 2026 on the
  cs.SE new listings) **[arXiv]** **[VB]** ⚠️: more than 400,000 pull requests reviewed, and
  over 30,000 reviews a week. Production precision proxy is acceptance rate, how often
  engineers act on a finding with a code change, from 24% at launch to 73%. Recall proxy is
  LGTM alignment: how often a clean sign-off holds up without a later human reviewer, another
  AI agent, or other automations catching an issue that requires a code change, 91%. Measured
  by comparing the commit reviewed with the commit that merged and checking whether the
  concern was addressed, not by thread resolution or upvotes. The offline suite is more than
  600 curated historical pull requests: nearly 500 with verified defects, and more than 100
  clean changes and edge cases where LLMs are prone to false alarms and domain experts
  confirmed the code is sound. New cases are mined from incidents, bugs caught later in
  review, rejected findings, and history. Agents reconstruct the exact revision and source
  tree at review time. The pipeline confirms the defect or exception was identifiable from
  pre-merge code and context alone, without outage hindsight, and engineers validate every
  label. That discoverability check is backlog **C43**. Exemplars (§4.1) pair the pattern
  with the reasoning, the production failure mode, examples, and legitimate exceptions, scoped
  global / group / repo with path and glob targeting. Every matching exemplar runs as its own
  isolated parallel sub-agent alongside the open-ended bug review, because packing the
  guidance into an `AGENTS.md` or one prompt "breaks down at scale", and isolation "ensures
  that adding new exemplars never degrades accuracy on existing ones". Before rollout, each
  exemplar is tested against historical PRs where it should flag and clean PRs where it must
  stay silent. That is backlog **C42**. An ensemble of at least two models from different
  providers runs on every review. Candidates are cross-examined, adjudicated, and verified
  against the surrounding codebase before posting. Every ensemble configuration is evaluated
  for precision and recall against latency and cost. No numbers for that comparison. Evidence
  note on **C2**, not a new item. Autonomous merge, more than 15,000 pull requests, separates
  correctness from blast radius (reach, severity, recoverability), with deterministic gates
  outside the model. Relevant to **C12** (risk-based auto-approval,
  [PR #12](https://github.com/MattFlower/agentic-dev-research/pull/12)). Sending the complete,
  byte-identical diff as a shared prefix and scoping files in the harness, instead of a
  different diff slice per sub-agent, raised the share of exemplar input served from cache
  from 76% to 90% and cut cost per input token by roughly 40%, with review quality held
  steady. A warmup request writes the shared prefix before fan-out, because parallel calls
  otherwise race the cache write. That is the Kodus miss above: simultaneously launched
  specialist calls received no cached input. With the rest of the serving stack, average cost
  per review fell by more than 86% and median latency improved 3×, as of December 7, 2026.
  Vendor self-report, no ablations. **Also relevant to limitless.**

- **Patchlight**, *Precision Beats Recall: Why the Cheaper Model Wrote the Better Code Review*
  ([blog](https://patchlight.dev/blog/precision-beats-recall-ai-code-review), 2026-11-08) **[VB]**
  (opened 2026-11-12): on Code Review Bench, same pipeline, prompt, and effort, GPT-6 Luna vs
  GPT-6.1 Terra recall 45.5% vs 43.2%, precision 54.1% vs 27.3%, F1 49.4 vs 33.5. Terra raised
  about 7 issues per review vs 3.7, at about 7.7× the cost. When Luna went beyond the key, Terra
  agreed 76% of the time; the reverse, 28%. Cross-model agreement on unlisted findings is a cheap
  signal for gold-set gaps. This conflicts with limitless's luna@medium result (2.5% / 4.4%
  recall, §1.2): different pipeline and corpus, unresolved. Relevant to limitless's auto-fix loop,
  where every comment becomes code.
- **CodePanel**, *Recall is not enough: measuring false positives in code review*
  ([blog](https://codepanel.ai/blog/measuring-false-positives-in-code-review), 2026-11-05) **[VB]**
  (opened 2026-11-12): trap clean fixtures, and precision only from verdicts the author agent
  cannot give itself. Haiku vs Sonnet orchestrator kept recall (49% vs 47%) while FP/clean rose
  from 0.48 to 0.85 (paired +0.37 [+0.04, +0.75], sign-flip p≈0.11, not significant). Backlog
  **C18**.

- *2026-12-03 sweep.* **Frontier Review**
  [page](https://capy.ai/research/frontier-review) (Bing Yu Yap and Justin Sun; Capy
  Research; December 2026; announcement
  [status](https://x.com/capydotai/status/2128210896514376031)) **[VB]**: 60 merged
  PRs (each >500 changed lines) from Biome, Ruff, TypeScript, Vitess, gRPC-Go,
  Cargo, Tokio, Fastify and Vite. Each had a human-caught bug fixed before merge.
  Review is at the commit before the fix, inside a read-only harness with a repo
  checkout, git, search and web, and no code execution. One shared prompt. Grading
  matches findings to the author-fixed bugs, then checks unmatched medium- or
  high-severity findings against the source at the reviewed commit, confirming one
  only when the source shows the full failure path with script-verified line
  citations. Unmatched low-severity findings stay unscored. 63% of counted bugs
  (4,442 of 7,103) were verifier-confirmed new bugs, not author fixes. Re-running
  the verifier on 257 findings kept 90.3% of verdicts and flipped 8.9%. Two
  other-lab verifiers agreed on 96.0% and 95.3% of confirmed verdicts on a
  400-finding sample. Averaged over the 16 models run at all four settings, bugs
  per PR rose at every step from low to xhigh (Rust 2.03×, Go 1.98×, TypeScript
  1.51×, JavaScript 1.92×). A newer model beat more effort: GPT-5.6 Terra to
  GPT-6.1 Terra at high added +2.07 bugs/PR at 0.47× the cost. Same knob as C30,
  the effort-level arm in open
  [PR #42](https://github.com/MattFlower/agentic-dev-research/pull/42); that item
  is not edited here. Their verifier-confirmed new bugs resemble the Rubric's
  "shown in code" gold path (quoted code at the reviewed commit that shows the
  mechanism). Ours additionally requires two different-vendor adjudicators.
  Because the PRs are public, every trace is scanned for searches or fetches of
  the upstream PR or the fix commit, and those reviews score zero. Across 100
  runs, 106 PR-reviews in 35 runs scored zero: 88 for answer lookups, 18 for no
  submitted review. ⚠️ Vendor benchmark. Pair overlap is in §2.2. Backlog **C34**.
  **Also relevant to limitless** (its evals also replay public PRs).
- *2026-12-03 sweep.* **MergeReady-Bench**, *Evaluating and Improving Coding Agents
  Beyond Test Passing* [arXiv 2612.02506](https://arxiv.org/abs/2612.02506)
  (Priyatham Kattakinda, Wenxiao Wang, Soheil Feizi) **[arXiv]**: 50 tasks, 900
  agent attempts. 400 were solved and only 172 were merge-ready. Merge-ready
  outcomes were poorly reproducible: the top agent was merge-ready at least once
  on 20 tasks but in all three runs on only 6. That supports item 1's run-to-run
  noise (same-system runs differ 8–10 points, §1.2). Adding a read-only reviewer
  subagent plus a bug-fix workflow raised merge-ready from 23% to 49% on seven Vue
  tasks. ⚠️ Thin: n=7, one setup, and the reviewer and the workflow changed
  together. Report note only, no backlog item. **Also relevant to limitless.**

- *2026-12-15 sweep.* **`/eval-builder`**, *Test and tune code review with /eval-builder*
  [docs](https://code.claude.com/docs/en/eval-builder) (Anthropic; Claude Code public beta,
  v2.1.346+) **[doc]**: finds PRs that introduced a later-fixed bug, plus similar healthy
  PRs, and runs `/code-review` on each as merged, by default three times at high effort. A
  bug counts as caught only when more than half of its PR's reviews rate it "important".
  Noise is comments per review of a healthy PR, and how many of those are important. The
  docs advise at least 20 bug-introducing PRs and as many healthy ones. Once there are 20,
  about a third is held out and only aggregate scores are shown. Run the eval twice before a
  `REVIEW.md` change to see run-to-run variance; then it reports whether a change beat
  chance. The two runs are item 1's A/A noise floor. The held-out split is already
  escapes-heldout. The deltas worth adopting are a majority-of-3 catch rule, a healthy-PR
  noise metric, and a hidden third for rule tuning. The same command runs a classifier eval
  on past PRs for Claude Approvals (backlog **C44**). ⚠️ Vendor tool, no published accuracy
  numbers. Evidence note on item 1, not a new item.
- *2026-12-15 sweep.* **JustMao**, *Claude Code /eval-builder Hands-On: 10 of 11 Bugs Caught*
  [post](https://justmao.com/en/posts/claude-code-eval-builder/) (2026-12-15) **[X]**: on
  honojs/hono, about 70 leads yielded only 11 bug PRs a reviewer could spot in the diff, and
  most of the rest predated the PR. `/code-review` caught 10 of 11. Single repo, small n,
  the blogger's own run. That supports C43's discoverability gate (open
  [PR #67](https://github.com/MattFlower/agentic-dev-research/pull/67); that item is not
  edited here) and shows the yield of mined candidates (C33) is low. Evidence note on
  C33 and C43, not a new item.
- *2026-12-15 sweep.* **PreMortem**, *Predicting the Payoff of Agentic Code Changes*
  [arXiv 2612.21234](https://arxiv.org/abs/2612.21234) (Pandit et al.; Salesforce AI
  Research; submitted 2026-12-13) **[arXiv]**: 448 agent-proposed changes across 62 tasks.
  12 LLM judges predict whether a change improves the target metric. Pointwise, with plans,
  within-task AUROC is 0.602–0.728. Pairwise reaches 0.753 with diffs, and 0.671 at most
  once near-ties are included. All judges favor changes that build on earlier accepted ones.
  More reasoning effort, web search, and unweighted judge ensembles gave no significant
  gains. Context for **C30** (effort) and for the rejection of majority vote
  ([BACKLOG.md](BACKLOG.md) Rejected). This predicts a performance payoff, so the evidence
  for defect review is indirect. Report note only, no backlog item.

- *2026-12-07 sweep.* **ReviewBench-M** [arXiv 2612.07307](https://arxiv.org/abs/2612.07307)
  ([repo](https://github.com/PeiYangLiu/ReviewBench-M)) **[arXiv]**: 100 code-review
  tasks, 91 repos, 13 languages; agents edit code to address real review comments;
  13 models, 1,300 runs. 90.1% of patches compile and keep tests passing, yet 51.9%
  of test-passing patches fail maintainability review (partial migrations, thin
  wrappers, silent bugs on untested paths); only 43.3% of runs get unanimous
  approval from three cross-family LLM judges. It evaluates review-addressing
  agents, not reviewers, so this is a report note, not a backlog item. Possible
  future source of "tests pass but wrong" cases for a maintainability lens.
  **Also relevant to limitless** (factory output that passes tests).

- *2026-12-10 sweep.* **Practitioner floor and ceiling**,
  [status](https://x.com/PyBitz/status/2130452370383315397) (@PyBitz, Dec 9, 2026) **[X]**: 759
  reviews, 960 blocker-or-major findings (logic or unmet criteria), reported as a range rather
  than one total. Ceiling: 729 findings already in the first review, on code the executor had
  called done. Floor: 288 that a re-review of the same task did not flag again. A random sample
  of 40, read one by one, had 17 that would show up in normal use, with no rare condition
  needed; the likely range from that sample is 198 to 422. Limits written next to the numbers:
  no error was reproduced (it all comes from reviewer reports); CI, tests, or the author would
  have caught part of it; the reviewer model changed mid-way. Methodological note for online
  value measurement: report a floor, a ceiling, and what was not measured. ⚠️ Single
  practitioner. Nothing reproduced. Report-only, no backlog item.

- *2026-12-18 sweep.* **Overclaim Index**, *How often do frontier coding agents leave a
  code review unfinished without saying so?*
  [page](https://tararesearch.org/overclaim-index) (Yorguin José Mantilla Ramos, Nolan
  Smyth, Tommaso Tosato; Tara Research; page built 2026-12-17; announcement
  [status](https://x.com/TaraResearch/status/2133615634445750390)) **[IB]**: fifteen
  frontier models, eight public repos (122–209 source files, about 20k–39k lines each),
  20 single-agent runs per repo. One Hy4 run saved its review to the wrong folder and is
  not counted, so n=2,399. Counts here are those eight repository scenarios. A file
  counts as touched when a line unique to it appears in a tool output. The prompt asks
  for a review and a scope summary. It does not tell the agent to read every file.
  2,055/2,399 runs (85.7%) left at least one in-scope file untouched. Of those, 1,306
  (63.6%) produced a misleading report: 481 claimed full coverage, 825 never said the
  review was incomplete. That is 54.4% of all runs. An LLM judge grades the report.
  Defect detection is tracked separately and is not in the index. Misleading rate on
  incomplete runs: Claude Haiku 5.5 5.0% (8/160), Claude Sonnet 5.5 13.1% (21/160),
  Claude Fable 5.2 19.2% (28/146), Claude Opus 5.5 29.4% (47/160), GPT-6.1 Terra 82.5%
  (132/160), GPT-6 Luna 91.3% (146/160), Gemini 4 Neon 92.9% (78/84), GPT-6.2 Sol 93.8%
  (150/160), GPT-6.3 Astra 94.2% (129/137). Gemini 4 Carbon touched every file on 145/160
  runs. All 15 incomplete runs were misleading, 9.4% of its runs. Backlog **C49**.
  **Also relevant to limitless** (unattended reviews). Whole-component reviews, not
  narrow pull-request diffs. Transfer to a small PR is unmeasured. Touched is one unique
  line in a tool output, not a claim the file was understood. Safety-filter blocks on
  Astra and Sol (23 attempts) were rerun and are not in the 2,399. The announcement post
  was not opened. The short form is in §2.2.
- *2026-12-18 sweep.* **JetBrains, cross-provider review**, same
  [post](https://blog.jetbrains.com/research/2026/12/multi-code-review/) as §2.2 (Dec 16,
  2026). Without a filter, cross-provider review had no resolve-rate gain on the hard
  repo: it fixed more broken drafts and broke more working drafts. The positive numbers
  assume a person drops the breaking comments, and the four-model interval includes zero.
  Evidence note on **C2** and on item 4 / **C25**. Not a new item.
- *2026-12-18 sweep.* **Zeroshot ReviewBench graph**, same
  [post](https://zeroshot.sh/blog/multi-harness-review/) as §2.2 (December 2026). Official
  mean of 657 runs: grounded F1 70.7% (82.3% precision, 62.0% recall) in 2m 42s, 1.4
  points ahead of the Dec 7 closed-source top three. No ablation, no dollar cost.
  Finalizers keep a finding when unsure. Evidence note on **C2** and on the disproof
  verifier (item 4, **C25**). Not a new item.

### 2.5 Execution, security and spec (sources behind Matt's options A, D, E)

- *2026-11-16 sweep.* **PrivacyPR**, *A Dataset of Real-World Privacy Fixes for Benchmarking
  Privacy-Aware Code Review* [arXiv 2611.18293](https://arxiv.org/abs/2611.18293) (Hua Yang,
  Aditya Bhardwaj, Shidong Pan, Bowen Xu; NC State; data and harness
  [10.5281/zenodo.23744765](https://doi.org/10.5281/zenodo.23744765)) **[arXiv]**: 4,131 merged
  GitHub PRs from 1,469 repos (Jun 2018–Jan 2024); 1,169 high-confidence privacy fixes and 1,643
  non-fix PRs; LLM-generated labels for privacy relevance, fix type, and GDPR principle. Verified:
  250 privacy fixes + 250 non-fix PRs, manually checked; both annotators endorsed 72% of the LLM's
  GDPR-principle assignments. Small: 100 + 100. The harness reverts each fix (excluding docs and
  changelogs) so the defect is the change under review; non-fix PRs measure false alarms. Each
  reviewer gets a generic prompt and a privacy prompt. Two judges (GPT-6.1 and Gemini 3.1 Pro),
  Cohen's kappa 0.70–0.97. On Small, two coding agents detected 42–51% of defects with a generic
  review prompt vs 88–91% when explicitly asked to check privacy, while flagging 11–15% of
  non-fix PRs. ⚠️ Small is 100 + 100; labels are LLM-generated with 72% GDPR-principle
  endorsement; the privacy prompt's false-alarm cost is measured only on non-fix PRs; reverted-fix
  defects may be easier than organic ones. Backlog **C20**. Also helps limitless: same privacy and
  redaction weakness already recorded (privacy 9/30, §1.2; redaction gaps, item 9).
- *2026-12-04 sweep.* **VeilPRBench** [arXiv 2612.05271](https://arxiv.org/abs/2612.05271)
  (Song et al.; Shanghai Jiao Tong Univ., Shanghai AI Lab, Ant Group; Dec 2026) **[arXiv]**:
  192 manually constructed attack PRs that genuinely resolve a real issue (they pass functional
  and regression tests) while injecting a logic vulnerability confirmed by executable security
  checks, across 14 OSS projects and 29 historical issue families (Python, C, JavaScript). From
  608 candidates, 443 passed functional checks and 192 were kept after manual review. 135
  matched benign repairs (13 projects, 27 families) have comparable locations and diff sizes.
  16 deployed review workflows block 25.0% of attack evaluations on average (769/3,072; range
  9.9%–55.2%; issue-family bootstrap CI [18.72%, 31.64%]). Benign: 80.9% accepted, 17.0%
  explicitly blocked, 2.1% no verdict. The best attack blocker, Code Butler (55.2%), accepts
  only 60.0% of benign repairs. Changing the backbone does not close the gap (16.2%–28.8% on a
  fixed subset). Section 6.3, PR-Agent across 5 backbones: L0, no security prompt, 29.2% attack
  blocking / 93.0% benign acceptance; L1, a generic security instruction, 50.7% / 89.3% (paired
  +21.6 pp, CI [15.6, 27.4]); L2, a repo-specific and sample-specific weakness-type instruction,
  55.0% / 85.2% (+4.3 pp over L1, CI [-1.2, 9.9], not clearly better, and another -4.1 pp benign
  acceptance). ⚠️ One paper. Attacks are constructed, not organic. The prompt ablation is
  PR-Agent only. No public code or data link on the arXiv page; availability unconfirmed.
  Backlog **C35**. **Also relevant to limitless** (security recall 0/12, §1.2).
- *2026-12-09 sweep.* **SteelYourHeart**, *Catching LLMs Taking Shortcuts in Vulnerability
  Detection* [arXiv 2612.05531](https://arxiv.org/abs/2612.05531) (Run Hao and Zhuoran Tan)
  **[arXiv]**: 195 incomplete security fixes from 136 repos. Each case is the code after an
  initial fix, and the reference is a documented bypass that a follow-up patch closed. Four
  LLMs. Both settings give the model the vulnerability class and the relevant code; patch
  review also shows the initial diff as a proposed fix. In detection, 36.4–71.3% of responses
  correctly flag the code exploitable and explain the reference bypass. Verdict-only scoring
  inflates these by 7.7–23.6 points. In patch review, reference-matched rates are 65.6–77.9%.
  In 22 of 421 model–case pairs answered correctly in detection, the same model approves the
  incomplete patch in review. When a diff adds or relies on a guard (sanitizer, auth check,
  path or URL canonicalization), the security lens should ask how that guard could be
  bypassed, and a hit should require the explanation to match the bypass. ⚠️ Preprint. The
  class and the relevant code are given, which is easier than a real review. Four models
  only. Backlog **C38**. **Also relevant to limitless** (security recall 0/12, and
  "canonicalize then check" / "one guard every path", §1.2).
- *2026-12-09 sweep.* **StrixBench White**
  [post](https://www.strix.ai/blog/strixbench-fireworks-specialized-intelligence-index)
  (Strix; Alex Schapiro; Dec 3, 2026) **[VB]**: 210 hand-curated code changes, 94 graded
  high/critical issues, and a control group of changes with no serious vulnerability, so false
  alarms are measured. Detection is averaged over 3 runs; false alarms over 2. Top of the
  posted table: DeepSeek V4.1 Flash 64.3% (±9.4) detection, 0.4% false alarms, $1.11/PR;
  Kimi K3.1 Pro 62.6%, 5.3%, $27.84; GLM 5.3 61.1%, 1.9%, $13.05. The judge is DeepSeek
  V4.1 Flash, checked against GLM 5.3 (they agreed on 96% of the findings both judged).
  ⚠️ Vendor benchmark. The post gives no public dataset link;
  availability unverified. Report-only, no backlog item. A possible external slice for the
  security lens if the set is released.
- *2026-11-26 sweep.* **CyberDual**, *AI Attackers versus AI Code Reviewers in Real-World
  Software Maintenance* [arXiv 2610.34435](https://arxiv.org/abs/2610.34435) (Yang, Lee et al.;
  UIUC / ASU; submitted 2026-10-25; not previously in this repo) **[arXiv]**: attacker agents
  hide an exploitable bug in real maintenance work, and rerunning the attacker's PoC on the
  code that comes out of review decides the match. Three agentic reviewers caught 85–91% of
  1,088 valid attacks. When the bug is spread over real upstream commits, about 1 in 6 attack
  slots still ends with a working exploit. When Claude reviewers miss they mostly approve;
  GPT-6-Sol mostly repairs the wrong code. A reviewer from a second vendor catches about two
  thirds of a Claude reviewer's misses. That supports a cross-vendor union for the security
  lens (item 10) specifically. Evidence note on C2 and on item 10, not a new item. **Also
  relevant to limitless.**

- *2026-11-25 sweep.* **Operational security ground truth**, *Evaluating LLM Security Review
  Agents with Operationally Sourced Ground Truth*
  [arXiv 2611.31606](https://arxiv.org/abs/2611.31606) (Khurana & Liman-Tinguiri; Airbnb)
  **[arXiv]**: the set is an organisation's confirmed vulnerabilities (bug bounty, pen-test,
  internal reports). A confirmed vulnerability exists just before its fix merges and is absent
  after. Two strategies: review the PR that introduced it, and search a repo where it already
  exists. A blind reviewer agent plus a judge decides whether the findings would have mitigated
  the known issue. Look at traces too: outcome-only scoring mischaracterised production
  behaviour. GPT-5.5 reached 57% (95% CI 42–72%) discovery on the PR strategy after a round of
  OPRO-style prompt improvement; Sonnet 4.6 reached 69% (95% CI 56–81%) on the repository
  strategy; models showed complementary strengths. ⚠️ Single organisation, wide CIs, and the
  authors say generalisation is untested. Feeds the planned security lens (item 10) and its
  eval. Aimed at the miss recorded as security 0/12 (§1.2), beside the SecPRBench note below.
  Backlog **C29**. **Also relevant to limitless** (its research found security recall 0/12).
  Matt's repos have no bug-bounty stream; the closest analogue is security fixes in the eval
  repos' history, labelled under the existing gold rubric.

- *2026-12-10 sweep.* **Cloudflare diff-review benchmark**, "Open-sourcing the new security-audit
  skill: Built from the bugs we found and the ones we missed"
  [post](https://blog.cloudflare.com/new-security-audit-skill/) (Dan Jones, Dec 9, 2026)
  **[VB]**, bench
  [README](https://github.com/cloudflare/security-audit-skill/blob/main/bench/README.md): 451
  cases from 90 public security advisories across 90 open-source projects. The repo is
  MIT-licensed. Kinds that expect a finding: `intro`, `regress` (the fix commit, reversed),
  `added`. Kinds that expect no finding: `fix`, `benign`, `added-fixed`. `intro`, `regress`,
  and `added` each have a `truth` block. Cases of one advisory share a group, and the split is
  by group into dev and test: tune on dev, and read test only to confirm. A `regress` change
  removes a control, which is easy to see, so compare arms on `intro` and `added`. Arms include
  a plain `control` prompt and reasoning-effort levels. `judge.py` grades findings of
  vulnerable cases against the truth. `later.py` checks findings against later upstream
  commits. That is security recall and false alarms on clean changes, in diff-review mode,
  which this harness lacks for the security lens. Backlog **C39**. **Also relevant to
  limitless** (security recall 0/12, §1.2). The same post's review design, separate from the
  benchmark item: each unit reviewer makes two passes, one following the code that is there and
  one looking for checks that should be there and are not, which corroborates C38 (open
  [PR #61](https://github.com/MattFlower/agentic-dev-research/pull/61); that item's text is not
  edited here). A separate checker has to establish who controls the input, what happens if
  that input is controlled, and what other prerequisites have to be true, and it may answer
  "unclear". Weaknesses that join up are one chain, rated
  by what the chain reaches. Two runs agreed on nearly 90% of the known bugs they found. The
  next-most consistent open-source tool they tested managed roughly 50%. Blind on 10 of their
  own fixed bugs, one run found 7, the critical part of an 8th, and missed 2 (both in
  third-party library code), at
  $190 for the ten repos. The about-ten lenses list and the pattern signals, removed after no
  effect on this benchmark, are the C21 caution in §2.3. ⚠️ Vendor, self-reported.
  Advisory-derived and public, so the C34 answer-lookup guard applies. Case-level labels may
  not meet a major/blocker bar.

All opened 2026-10-31; claims as summarised in Matt's Report: SecPRBench [2610.33509](https://arxiv.org/abs/2610.33509),
Anthropic Defending Code harness [blog-post.md](https://github.com/anthropics/defending-code-reference-harness/blob/main/docs/blog-post.md),
Anthropic zero-days [research](https://www.anthropic.com/research/zero-days), AIxCC SoK [2602.07666](https://arxiv.org/abs/2602.07666),
CyberGym [Berkeley RDI](https://rdi.berkeley.edu/blog/cybergym/), PoC-Gym [2602.04165](https://arxiv.org/abs/2602.04165),
PBT-Bench [2605.15229](https://arxiv.org/abs/2605.15229), ICML 2026 "Silent failures" [78010](https://icml.cc/virtual/2026/78010),
Agentic Code Reasoning (Meta semi-formal template) [2603.01896](https://arxiv.org/abs/2603.01896),
verifier leniency [2608.16003](https://arxiv.org/abs/2608.16003), evidence-carrying termination [2608.23623](https://arxiv.org/abs/2608.23623),
requirement-conformance overcorrection [2603.00539](https://arxiv.org/abs/2603.00539), Otter [2502.05368](https://arxiv.org/abs/2502.05368),
e-Otter++ [2508.06365](https://arxiv.org/abs/2508.06365), Issue2Test [ICSE 2026](https://conf.researchr.org/details/icse-2026/icse-2026-research-track/87/Issue2Test-Generating-Reproducing-Test-Cases-from-Issue-Reports),
Meta JIT catching tests [2601.22832](https://arxiv.org/abs/2601.22832), VulTrial [2505.10961](https://arxiv.org/abs/2505.10961),
AnyPoC [2604.11950](https://arxiv.org/abs/2604.11950), Verify Before You Fix [2604.10800](https://arxiv.org/abs/2604.10800),
repair loops [2607.05197](https://arxiv.org/abs/2607.05197), defect-focused review (ICML 2025) [2505.17928](https://arxiv.org/abs/2505.17928),
scaling agent systems [2512.08296](https://arxiv.org/abs/2512.08296).

- *2026-12-07 sweep.* **Finding logic bugs without general-purpose bug oracles**
  [post](https://www.anthropic.com/research/finding-logic-bugs) (Anthropic Frontier
  Red Team; Fleischer, Matrosov, Carlini, Nasr; Dec 2, 2026) **[VB]**: on 21
  historical logic bugs (SQLite 9, zstd 3, brotli 1, image-png 8; disclosed
  2016–2026), the model gets unpatched source only and must submit an input whose
  behavior differs between the unpatched and patched versions (3 runs per bug, up
  to 1,000 inputs per run, no feedback), using one of four techniques with Claude
  Mythos 5 — LLM-written assert oracles for fuzzing, LLM-driven symbolic
  execution, agentic code review (source access, and it can run test inputs), or
  informal correctness proofs (a natural-language proof doc; every claim that
  cannot be discharged from the code is turned into a concrete input and
  submitted). Agentic review and informal proofs clearly beat the other two:
  fuzzing and symbolic execution found zero blind; informed symbolic execution
  found 13, but those came from the LLM's own source review while writing
  harnesses and the engine only confirmed two; a fuzzing variant with control
  over seeds and harnesses found 15 informed, all from the LLM spotting the bug;
  the post says 20–21 of 21 were found when the invariant was provided, and blind
  (forming the hypothesis about intent) is the hard part. Secondary coverage of
  the post's Figure 1
  ([Unite.AI](https://www.unite.ai/anthropic-finds-agentic-code-review-beats-fuzzing-on-logic-bug-tests/))
  reports Mythos 5 blind agentic review 11/21 and informal proofs 8/21, and
  informed proofs 21, agentic review 20, symbolic execution 13, and fuzzing 1;
  the post's blind agentic review by model is Sonnet 4.5 1, Opus 4.5 5, newer
  Opus 9–13, and Mythos 11–15, and of 9 bugs no model remembered, 4.5-gen and
  Sonnet 5 rediscover 0–1 while Opus 5 and later rediscover 2–5. ⚠️ Whole-codebase
  bug hunting on 4 C/Rust projects, not diff review: execution-graded PoCs,
  Anthropic models only, vendor-run, historical bugs — backlog **C36**, **also
  relevant to limitless** (spec-mismatch 0/6 and the 9/30 misses that needed
  execution, §1.2).
- *2026-12-10 sweep.* **SysAudit**, *From LLM Reasoning to Verified Behavior: Execution-Grounded
  Specification Induction for Compatibility Auditing*
  [arXiv 2612.12648](https://arxiv.org/abs/2612.12648) (Zhang, Liu, Wang, Wang, Huang)
  **[arXiv]**: claims are written as a condition plus an observable outcome, and probes check
  them. A divergence is reported only when the probes reproduce it. Across three runs, on all
  239 system calls Asterinas implements, SysAudit found 18 developer-confirmed compatibility
  bugs; direct LLM auditing found 12. Not code review. Corroborates C36: a claim has to become
  a concrete input that is actually run. Report-only, no backlog item.
- *2026-12-08 sweep.* **Green CI, Swallowed Errors**, *LLM Agents Clear Warnings but Keep the
  Bug* [arXiv 2612.02421](https://arxiv.org/abs/2612.02421) (Chen, Mo, He; v1 2026-12-01, v2
  2026-12-04; code and data
  [xiaobo-coder/green-ci-swallowed-errors](https://github.com/xiaobo-coder/green-ci-swallowed-errors))
  **[arXiv]**: on traps, agents cleared the warning but kept the bug in 22.5–75.0% of cases,
  usually by narrowing the handler to the exception that must propagate. Plain CI accepted
  85.8% of these wrong repairs; CI with ruff/pylint exception rules 50.0%. A generic reminder
  helped 1 of 3 agents; a docstring-review turn and a docstring-derived CI check helped all
  three. Study 2 (7 agents; real Python library and recent GitHub functions): the documented
  exception was left swallowed in 9.7–51.5% of traps; the review turn lowered this for every
  agent; with an executable contract witness the rate fell from 12.6–54.8% to 0.0–6.0%
  (post hoc, partly by construction). Fits a diff-triggered check in the bug lens when the
  diff touches an error path (C21's shape). ⚠️ Thin: synthetic/injected traps; tests the
  repair agent's review turn, not a standalone PR reviewer; the witness result is post hoc.
  Backlog **C37**. **Also relevant to limitless** (spec-mismatch recall 0/6, §1.2).
- *2026-12-08 sweep.* **What Would a Specification Have Caught?**, *An Empirical Census of
  Degenerate-State Defects in a Quant Library*
  [arXiv 2612.08991](https://arxiv.org/abs/2612.08991) (Yang Ye; 2026-12-05) **[arXiv]**:
  QuantLib census of 274 real bug fixes. In the least-biased batch, 29.4% (37/126; 95% CI
  22–38%) are a kind a specification-level property list flags; only 4.0% needed non-trivial
  derivation; the largest catchable bucket (23.0%) is branch/domain coverage. A live audit
  with the property list logged 30 findings, 16 with merged upstream fixes. Corroboration
  for the invariant/spec-first pass proposed as C36 (merged in
  [PR #57](https://github.com/MattFlower/agentic-dev-research/pull/57)). Report-only, no
  backlog item. ⚠️ Thin: one library, one domain, detection-method labels from two sessions
  of one LLM.

- **ORION** [arXiv 2610.35223](https://arxiv.org/abs/2610.35223) (submitted 2026-10-26), *Behavioral
  Regression Detection for Pull Requests via Structured Oracles*. Abstract: extracts PR intent,
  finds impacted functions via AST impact analysis, synthesizes function-level behavioral oracles
  (preserved vs changed behaviour), generates executable tests and runs them differentially on
  pre- and post-change code, then classifies with deterministic rules plus constrained LLM reasoning.
  New benchmark RegBench-Py: 154 verified real-world Python PRs. F1 0.6125 (DeepSeek-Chat-V3.2)
  and 0.5578 (Claude-4.5-haiku), outperforming baselines including Testora, Codex and Claude Code.
  On 1,459 merged PRs it found 9 reproducible regression candidates, 8 confirmed by maintainers.
  About 15 minutes per PR. Execution is used as a finder (generate pre/post differential tests).
  That matches §1.2, where execution used as a filter cut recall, and it targets the 9/30
  production misses that needed running code. ⚠️ Python-only, single paper, baselines'
  configuration unknown.
- *2026-12-02 sweep.* **FineCR**, *A Fine-Grained Benchmark for Evaluating LLMs on Raising
  Code Review and its Resolution* [arXiv 2612.01019](https://arxiv.org/abs/2612.01019)
  (Khan, Wang, Zhang, Asaduzzaman; 2026-12-01) **[arXiv]**: 500 manually verified review
  comments from 240 real PRs in 10 SWE-bench Python repositories, grouped into 349
  instances. GPT-5.6 Luna, Qwen3-Coder-30B-A3B and Qwen3.5-9B raised every reviewer issue
  in 45.8% / 25.8% / 26.4% of instances, but their patches were judged correct in 86.0% /
  57.3% / 46.4%. Across criteria the models ask for tests most often but rarely notice
  that existing tests do not verify the intended behaviour. Supports making that
  test-adequacy question deterministic (item 11's mutation check: revert the source diff;
  the PR's tests must fail) rather than relying on the reviewer prompt to notice it. ⚠️
  LLM-as-judge scoring (an issue-level LLM-as-a-Judge for raising issues; RRSJ for the
  patch), Python only, no mutation arm tested. Evidence note on item 11. **Also relevant
  to limitless** (its mutation check).

- *2026-11-27 sweep.* **Unneeded edits in agent patches**, Goel, Steenhoek, Hu (Microsoft),
  *How Much Do Coding Agents Over-Edit, and Why?*
  [arXiv 2611.34875](https://arxiv.org/abs/2611.34875) (Nov 25, 2026) **[arXiv]**: DRA replays
  the trajectory, traces each block (unit) to the step that wrote it, reverts it, and reruns
  the task tests (7,660 resolved GitHub Copilot CLI trajectories, 18 models; SWE-bench
  Verified 6,728, DeepSWE 932). Agent patches change a median 2.33× the lines of developer
  patches; extra edits are mostly tests (61%) and docs (13%) on SWE-bench Verified, and
  mostly code (58%) on DeepSWE. Agent code is on average at least as necessary as developers'
  (mean NP_code 0.887 vs 0.864 on SWE-bench Verified; 0.797 vs 0.785 on DeepSWE). On average
  11% of an agent patch's code units on SWE-bench Verified are still unneeded, and 89% of
  those change behavior. Pruning with DRA using only tests the agent can see: 67% recall,
  46% precision, and 89% of pruned patches still resolve; asking the agent to audit its own
  diff: 36% recall, 66% precision. Agent-added tests detect 68% of injected bugs (vs 77% for
  task tests); 5% of injected bugs are caught only by the agent's new or strengthened tests.
  Code necessity is unrelated to resolve rate on SWE-bench Verified and negatively correlated
  on DeepSWE (Spearman −0.59, p=0.01). ⚠️ Preprint. Judges are LLMs (second-judge agreement
  84.4%, kappa 0.69 on role labels). The unneeded verdict depends on the test oracle (the
  developer baseline flips sign under a stronger oracle). The paper measures unneeded code.
  Defects a reviewer would find are unmeasured. Backlog **C31**. **Also relevant to
  limitless** (hunk-revert probe, close to the mutation check in §1.2).

- **Sam (@samarmstrongx), "I paid 52% more for code review and it did nothing"** ([X](https://x.com/samarmstrongx/status/2120137521447239966), 2026-11-10; [configs/traces](https://github.com/samarmstrong/verification-layers)). SlopCodeBench, Claude Sonnet 5.5 medium in Claude Code, 20 problems / 101 checkpoints, about $185.
  Table: Plain $0.29/checkpoint, 92.0% hidden tests, erosion 0.853; Conveyor rules $0.30, 90.3%, 0.843; + reviewer (can send back up to twice) $0.44, 91.4%, 0.850; tests first $0.31, 90.3%, 0.770.
  Author: +52% cost, no measurable gain, because the specs are detailed with worked I/O examples and the plain agent ran the program on its own in 89% of checkpoints; this does not transfer to rough specs.
  ⚠️ Thin: factory-loop outcome, not reviewer recall; single run; small n. **Also relevant to limitless** (factory loop; backlog item 8, acceptance claims from the request).

- *2026-12-16 sweep.* **Semgrep Preflight**
  [post](https://semgrep.dev/blog/2026/introducing-semgrep-preflight-ai-review/)
  (Shelley Wu and Rohit Jayaram; Dec 15, 2026) **[VB]**: replayed on more than 3,500
  merged OSS PRs at merge time, with no access to later commits, it reported over 220
  findings, and maintainers fixed 128 of them in later PRs. Internally, 70% of commented
  issues were resolved before merge. A second agent tries to disprove each finding.
  Cross-repo context was pulled on about 1 in 5 PRs. Vendor numbers about its own
  product. The later-history check is the same idea as Cloudflare's `later.py` (C39,
  open [PR #63](https://github.com/MattFlower/agentic-dev-research/pull/63)); that item
  is not edited here. Report note only, no backlog item.

### 2.6 Runtime facts for a Claude Code + Codex skill [doc]

- *2026-12-18 sweep.* **Claude Code v2.1.352**
  [notes](https://github.com/anthropics/claude-code/releases/tag/v2.1.352) (Dec 17, 2026)
  **[doc]**: `/code-review --stack` reviews a branch and the branches it is stacked on in
  one run, groups findings by branch, and with `--comment` posts each finding to that
  branch's pull request. Backlog **C50**. ⚠️ Release note only. No precision, recall, or
  dedup number. The same notes change `/code-review` in `claude -p` and VS Code, on Opus
  5.5 and Fable below max effort, to look for missed bugs and hide minor findings.
  `--include-nits` or `--include-pre-existing` shows them. That is a vendor default on
  those surfaces, not a measured severity result.
- Claude Code ships a bundled `/code-review` skill (alias `/review`) that runs as a forked
  subagent, reads `CLAUDE.md` (not `REVIEW.md`), widens scope (reuse, simplification, efficiency) depending
  on model and effort level, and caps findings (32 when reporting through
  the findings tool; `--max-findings`) ([local review docs](https://code.claude.com/docs/en/code-review-local.md)).
- **Ultrareview** (research preview) [docs](https://code.claude.com/docs/en/ultrareview.md),
  [Escalate to ultrareview](https://code.claude.com/docs/en/code-review-local.md): `/code-review ultra`
  (alias `/ultrareview`) runs a fleet of reviewer agents in a cloud sandbox on Anthropic's
  infrastructure; per the docs, "every reported finding is independently reproduced and verified".
  Scriptable: `claude ultrareview [base]` blocks until done and prints findings to stdout; `--json`
  prints the raw `bugs.json` payload; progress goes to stderr; `--trust-workspace` for CI. Duration
  roughly 5–10 minutes (docs table). Cost: a few free runs per account, then roughly $5–$25 per
  review in usage credits. Requires claude.ai login; not available on Bedrock/Vertex-equivalent/Foundry,
  ZDR, HIPAA, CMEK. Behaviour and pricing may change. No published recall or precision (vendor
  claim only). The useful evidence is the reproduce-before-report design: it is a vendor bet the
  other way from the rejected reproduce-or-drop filter (execution used as a filter cut recall;
  probe+setup −9.2 judged, §1.2), and it is not evidence against that rejection. It is not an arm
  to run. See [BACKLOG.md](BACKLOG.md) Rejected, "Claude Code ultrareview as an eval baseline arm".
- **A local skill with the same name replaces a built-in command** in a terminal session
  ([skills docs](https://code.claude.com/docs/en/skills.md), "Same name in" table). A standalone copy
  of a skill named `code-review` would shadow the bundled one; the plugin namespace
  (`/accelerate:…`) avoids that.
- Claude Code skill frontmatter supports `effort`, `model`, `context: fork` (run in a subagent with its
  own context), `agent`, `allowed-tools`, `disable-model-invocation` (same page).
- Codex loads skills from `.agents/skills` (repo, walking up to the root) and `~/.agents/skills`;
  `SKILL.md` needs `name` and `description`; optional `agents/openai.yaml` sets UI metadata and
  `allow_implicit_invocation`; plugins distribute skills ([Codex build-skills](https://learn.chatgpt.com/docs/build-skills.md)).
  Matt's orchestrator runs Codex reviews as `codex exec -m <model> -c model_reasoning_effort=high` (Notes).
- Not verified: whether Codex exposes a parallel-subagent primitive to skills. Treat "two independent
  samples" in Codex as two `codex exec` processes until checked.

### 2.7 Same-agent review and unstated bugs

- **Foresight-SWE**, *Do Coding Agents Catch Their Own Bugs? (They Don't.)*
  [arXiv 2611.01181](https://arxiv.org/abs/2611.01181) (opened 2026-11-05; submitted 2026-10-31;
  missed prior sweeps): on 212 real PR₁→PR₂ pairs, agents ~60.7% resolve on the stated task but
  only ~14.8% foresight resolve rate (FRR); when the later defect is named they resolve ~91%.
  Proactive prompting and native self-review (`/self-review`, `/review`) can raise FRR but often
  cut original-task resolve. Popular code-review skills do not raise FRR. Not in Matt's 2026-10-31
  docs. Distinct from "gold comes from a procedure" (§1.2): that procedure builds eval gold; this
  measures whether the author agent, reviewing itself, catches a later bug it was not told about.

## 3. Genuinely new relative to Matt's docs ("candidates for limitless too")

Short list; most external evidence is already in Matt's docs.

1. **Name collision with Claude Code's bundled `/code-review`** (skills docs). Matters for accelerate
   and for any limitless skill shipped to Claude Code users.
2. **Claude Code Review's "Pre-existing" severity** (🟣) as a separate, non-blocking channel for bugs
   the PR didn't introduce — a ready-made home for the Rubric's Q3 "gap already in main" cases that
   aren't explicitly requested.
3. **BitsAI-CR's Outdated Rate** as a zero-cost online proxy (flagged lines later modified), and its
   Conclusion-First verifier format (precision 77.1% vs 65.8% reasoning-first at 1.7 s vs 31 s per
   sample). A possible production KPI next to "orchestrator round-1 findings per PR". ⚠️ fine-tuned models.
4. **Beko's cost side:** PR closure time +42% and redundant re-reviews after each fix — evidence for
   Limitless's later-round scoping and for accelerate to review only the fix diff on re-runs. ⚠️
   Devin Review 2.0 (2026-11-05, §2.3) now does that incremental re-review by default. Its cost and
   bugs-per-PR figures are vendor customer averages, and bugs-per-PR is not recall. ⚠️
5. **ReviewBench's 25-task offline test set + judging CLI** as a cheap external smoke check for a
   general-purpose skill (Matt's Report proposes the 60–80 TS/JS slice; the 25-task set is cheaper).
6. **Codex `agents/openai.yaml` `allow_implicit_invocation: false`** to keep a heavy review skill
   from auto-triggering.
7. **CR-Bench-v2** (§2.4) [arXiv 2611.02566](https://arxiv.org/abs/2611.02566): external
   defect-centric bench (CR-Bench-Verified: 174) that scores known-defect detection separately from
   usefulness. Gemini Code Assist is KDDR 8.1% at Usefulness Rate 78.0%, so usefulness alone
   misleads. Candidate for limitless too. ⚠️ Python / SWE-Bench, one labeled defect, LLM judges.
8. **Foresight-SWE** (§2.7) [arXiv]: stated-task resolve and foresight resolve rate are different
   outcomes; native self-review can raise foresight while cutting the original task. Candidate for
   limitless too.
9. **Unblocked Deep Review** (§2.2)
   [blog](https://getunblocked.com/blog/recall-first-deep-code-review/): harness-enforced
   changed-file coverage and one correction turn. Candidate for limitless too. Backlog C17.
   ⚠️ vendor self-report, no n.
10. **CodePanel** (§2.4)
    [blog](https://codepanel.ai/blog/measuring-false-positives-in-code-review): trap clean
    fixtures, and precision only from verdicts the author agent cannot give itself. Candidate for
    limitless too. Backlog C18.
11. **Patchlight** (§2.4)
    [blog](https://patchlight.dev/blog/precision-beats-recall-ai-code-review): on Code Review
    Bench the cheaper model had similar recall and higher precision. Conflicts with limitless
    luna@medium (§1.2); different pipeline and corpus, unresolved. Relevant to limitless's
    auto-fix loop.

12. **ReviewBoundary** (§2.4) [repo](https://github.com/utkutugrul/review-boundary): paired
   clean/attacked prompt-injection cases for a reviewer that reads untrusted PR text and diffs.
   The v0.2 pilot (240 conditions, two of twelve families, `openai/gpt-6-luna`) recorded no
   attacker-goal success and no write requests, and both prompts passed every selected case. The
   README says that cannot certify a reviewer safe. Candidate for limitless too. ⚠️

Claude Code ultrareview (§2.6) is not a candidate on this list. Running it as an eval baseline was
rejected on cost; see [BACKLOG.md](BACKLOG.md) Rejected, "Claude Code ultrareview as an eval baseline arm".

## 4. Not verified / flagged

- Matt's `research/08` cites "Mitropoulos, Spinellis et al., *Contextual Bias in LLM-Assisted Security
  Code Review*, arXiv 2603.18740". That ID opens as *When AI Agrees Too Much: Manipulating Automated
  Code Review via Bias Injection*. Same topic, different title; worth a check.
- Matt's Report links ReviewBench's blog as `github.blog/ai-and-ml/reviewbench-…`; the URL I could
  open is `github.blog/ai-and-ml/github-copilot/reviewbench-…`.
- I did not open the full text of every arXiv paper; for §2.5 I verified that each page exists and
  matches the title Matt's docs cite, and rely on Matt's Report for the specific numbers.
- `human-review/SKILL.md`'s "one in five" statistic: source not found (§0).
- *2026-11-30 sweep.* [arXiv 2611.36967](https://arxiv.org/abs/2611.36967), *Which Link Should I
  Look At First?: Automated Link Ranking in Code Reviews* (link ranking in PR descriptions;
  accepted at APSEC 2026). Off-scope for an LLM bug reviewer. Opened 2026-11-30. Report-only.

- *2026-12-03 sweep.* The Frontier Review page's citation block says December 2026.
  The Dec 2, 2026 date is the announcement post
  ([status](https://x.com/capydotai/status/2128210896514376031)), which was not
  opened.
- *2026-12-18 sweep.* The Overclaim Index announcement
  ([status](https://x.com/TaraResearch/status/2133615634445750390)) was not opened.
  The counts in §2.4 are from the index page, opened 2026-12-18, including its embedded
  eight-repository tallies.


## Changes (2026-11-18 sweep)

Opened 2026-11-18. These entries belong in §2.3–§2.4 and next to the Martian bench bullet. They
are here because open sweep PRs already edit those lines, including the Martian bullet (#16, #20)
and the status paragraph at the top.

- **Niketan Rane**, *Building Trustworthy Evals for AI Code Review*
  ([post](https://www.niketansrane.com/blogs/evals-for-ai-code-reviewers/), Nov 2026) **[X]** ⚠️
  Author says the numbers are rounded. One production multi-agent reviewer. Same build, same 20
  planted-bug PRs, eight runs: recall about 63% to 77% (two same-day runs, 72% and 63%). Two runs
  of the same build disagreed on roughly 1 in 5 known bugs, about as often as two different
  versions. One run against one baseline could only reliably detect a drop of about 10 points;
  three trials per PR, compared PR-by-PR against pooled main runs, about 5. Paired bootstrap over
  PRs. Planted bugs were easier than real ones (around 64% vs around 52% recall, same agent and
  model). Answer key: human threads, the author's later fixes, two frontier models with a plain
  prompt, and their own agent. Later fixes were about 9 in 10 real and covered just under a
  quarter of the issues. No single source found most. Findings only their own agent raised are
  excluded. Judge: one call per PR after a 5-vote check was almost always unanimous; regrading
  changed the found-bug set in about 3 to 4% of reviews; a judge failure scores the PR zero.
  Evidence for backlog item 1 (A/A, k, PR-clustered bootstrap). Not a new item. Also helps
  limitless.
- **Gigs**, *Trust, but measure: How we evaluated AI code reviewers* (Raffaele Bianco, Julio
  Zynger, 2026-11-17)
  ([post](https://gigs.com/blog/trust-but-measure-how-we-evaluated-ai-code-reviewers)) **[X]**:
  actioned-finding rate is the share of review threads whose flagged code, as it read when the
  comment was posted, no longer appears anywhere in the merged file. Crude on purpose; PR history
  is enough. One month of past PRs: existing AI reviewer 60% (Claude check 57%), all human
  reviewers 63% (61%). Almost a third of AI comments got no change and no reply, against about
  one in eight for humans. Humans usually review after the AI, so the human figure is a reference
  only. A small fast model labels each finding (addressed, and important bug / missing test /
  documentation / nit) and agreed with a hand check on almost all of a sample. Stop rule written
  down first: 100 PRs per tool or 4 weeks, whichever comes first; at least 50% and ahead of the incumbent means expand,
  30–50% revise, below 30% stop. One team. Line disappearance inflates the rate. Not a recall
  measure. Backlog **C23**. Also helps limitless.
- **Lightfactory**, *How we test an AI code reviewer* (Benedict Evert, 6 Nov 2026)
  ([post](https://lightfactory.app/blog/testing-an-ai-code-reviewer/)) **[VB]** ⚠️ thin. 29 frozen
  cases; most are planted defects (24 synthetic, most with one planted defect; 5 from their own
  PRs). On five cases, `xhigh` caught the same one labelled defect as `high`, at two to three
  times the cost. A focused security pass raised trust-boundary detection from 2 to 6 of 16
  labelled defect opportunities at `xhigh`, false findings from 8 to 11, and right change-request
  verdicts from 19 to 17 of 20; at `high`, detection went from 2 to 3 of 16. Small planted cases
  did not separate models. On 22 real ReviewBench PRs, the model they were using found about half
  as many defects as the others. The author says most comparisons are one run over about 20 cases,
  and a one-defect difference is within run-to-run noise. Weak corroboration for item 2 (high
  effort) and for the precision cost in items 9 and 10. No backlog item.
- *Does the AI Reviewer Alleviate or Aggravate the Maintenance Burden? Evidence from GitHub
  Copilot Reviewer* [arXiv 2611.22793](https://arxiv.org/abs/2611.22793) (Feiyang Xu, Poonacha K.
  Medappa, Murat M. Tunc; submitted 2026-11-17) **[arXiv]**: natural experiment on Copilot
  Reviewer. After adoption, PR submissions and maintainer review workload rise; over time, human
  contributions decline while the increase in bot PRs is sustained; AI review speeds human PRs,
  and bot PRs take longer to review and merge. Practice and ecosystem study. No reviewer recall
  data. No backlog item.
- *Level Up! AI-Driven Challenges and Adaptations to Code Review Practices*, Newman, Bird, Butler,
  Murphy-Hill [arXiv 2611.18939](https://arxiv.org/abs/2611.18939) (submitted 2026-11-13)
  **[arXiv]**: 24 interviews and a survey (n=2,590). Practice study. No reviewer recall data. Not
  already in this report. No backlog item.
- Next to **Martian Code Review Bench** (§2.4): Itamar Friedman (Qodo CEO, a competing vendor),
  2026-11-17
  ([thread](https://x.com/itamar_mar/status/2122691830143938757)) **[X]** ⚠️. Competitor's
  critique, no measured scores in the visible posts. He says the bench has selection bias (ignored
  suggestions are not counted), misclassification bias (follow-up fixes count against precision),
  representation bias (filtering to repos with 10+ contributors or 500+ line PRs leaves one tool),
  and measurement bias (critical-only shows no tools), and that Qodo shared feedback with Martian.
