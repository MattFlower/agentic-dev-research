# Change Review experiments for safer fixes and fewer missed defects

For current priorities, see the [research guide](research-guide.md#experiments-to-run-next). This page preserves the initial plan.

Proposed 2026-12-17 before running new evaluations. See the [results](live-results.md) and [decision](second-opinion-models.md) for what followed. The starting trees match GitHub main at agentic-dev-research `b83a23e`, tempest-rs `308c163` and accelerate `c610a4a`.

**Start with how the checker distinguishes an old problem from a new way to expose it.** Then test whether an independent check of the requested scope can keep more judgement calls out of Fix. These changes can be tested on saved candidates before paying for another discovery run.

## What the existing numbers support

The [measurement report](report.md) covers a repeatedly examined slice of 11 changes with serious defects and six without. The following are the saved JSON summaries, which supersede the initial console logs. For example, the first 6.2 log had judgements for just 39 of 210 shown findings when printed.

| Codex beside Opus xhigh | Reported / 16 | Fix or Ask first / 16 | Fix / 16 | Genuine in Fix | Judgement calls in Fix | Older / non-defect in Fix |
|---|---:|---:|---:|---:|---:|---:|
| [6.2 first](data/models/opus-xhigh+codex-6.2/summary.json) | 13 | 11 | 5 | 83/105 | 16 | 2 / 4 |
| [6.2 repeat](data/models/opus-xhigh+codex-6.2-run2/summary.json) | 13 | 10 | 7 | 78/104 | 19 | 4 / 3 |
| [6.3 first](data/models/opus-xhigh+codex-6.3/summary.json) | 14 | 9 | 4 | 57/74 | 14 | 1 / 2 |
| [6.3 repeat](data/models/opus-xhigh+codex-6.3-run2/summary.json) | 14 | 8 | 3 | 56/75 | 16 | 2 / 1 |

Genuine includes small defects the change introduced. The 6.3 first run also has one unjudged Fix. Across the 6.2 runs, 35 of 48 Fix entries outside the genuine category were judgement calls. This counts entries across repeats, not independent defects. A serious defect in Ask first can be correctly placed when fixing it requires an owner decision.

Two cautions affect the experiment order.

- **Reported is provisional.** Tempest's `change_review/eval.rs:220–233,388–405` matches unnamed claims by proximity and counts all final report tiers, after pairing. In the first 6.2 summary only 253 of 352 findings have named matches. Follow-ups and withheld findings share an outcome column. We cannot infer raw discovery or the exact number lost at a particular stage from the totals.
- **The current default needs its own baseline.** Both implementations use Opus 5.5 high for review, pairing, check and reading, Haiku for ordering, and GPT-6.2 Astra medium for Codex. The repeated comparison above used Opus xhigh. Keep the model pair fixed. Tempest's architecture policy and the re-review port are outside this first-review comparison.

## Ranked experiments

### 1. Compare the same output route at base and head

In [review-070](data/models/opus-xhigh+codex-6.2/reports/review-070.1.json), F31 and F33 match both recorded defects in [the labels](data/labels.json). Both became Follow-ups because other interfaces already emitted the same data. In the [repeat](data/models/opus-xhigh+codex-6.2-run2/reports/review-070.1.json), F24 again cites older exposure and F27 cites a deliberate limit in a helper. A deliberate helper limit does not establish what a new consumer should emit. Both runs scored 0/2 shown here. These two defects share one PR, so this is a diagnosis to test, not evidence of broad benefit.

Change only the cause question first. Ask for the entry point, recipient, output or side effect, relevant guard, and base and head evidence for the same input. Did the same audience get the same result through an equivalent route before? Distinguish a rename from a new delivery channel. If a new route reaches an unchanged weakness, use the existing new_path → Ask first rule. Keep genuinely old behaviour in Follow-ups or withheld as appropriate. Leave Fix eligibility unchanged. When evidence is incomplete, record uncertainty separately and prevent automatic promotion.

Test separately whether an intent quote applies to the disputed output or only to a helper. Preserve explicit product decisions. Include controls for renamed commands, identical wrappers, unchanged recipients, and explicit exclusions. Audit every changed placement. Reject an increase in older defects under Fix. Count extra Ask entries per recovered required defect. The earlier experiment treating new paths as change-caused let four of five old findings into Fix.

### 2. Check the scope of the proposed repair independently

The checker already sees the claim without reviewer votes. The later reading prompt explicitly tells it the claim holds and the change caused it. Test removing **only** that assertion first. In a separate arm, ask for the narrowest behaviour that would have to change, the rule or invariant it restores, and a defensible alternative under which the current behaviour is correct. Require evidence for the alternative. A concrete contradiction in code can stand without a written requirement. Keep placements deterministic and preserve Ask first for genuine ambiguity.

This adapts [C45 and C46](../automated-code-review/BACKLOG.md) to the actual prompts. Measure judgement calls removed per genuine defect displaced, required Fix losses, and Ask volume. Inspect wrong automatic fixes separately. Avoid likelihood and diagnostic-only filters, which already discarded too many real bugs.

As a diagnostic, pair real claims with plausible invalid versions that change one fact, such as whether a guard runs before the side effect. Have independent readers validate them and present one version per batch. [CRJudgeBench](https://arxiv.org/abs/2609.37216) used expert-verified perturbations to study technical trustworthiness. This tests checker sensitivity, separately from real-PR recall.

### 3. Give supported recovery paths a narrow second look

In [review-050](data/models/opus-xhigh+codex-6.2/reports/review-050.1.json) F2 reached Fix. The [repeat](data/models/opus-xhigh+codex-6.2-run2/reports/review-050.1.json) describes the same interrupted checkout in F8, withheld as minor for unusual timing. The second title lacks a named judgement. Confirm the match independently first.

For findings downgraded solely for timing, try a bounded check for an explicit recovery contract, a reachable persisted state and a failing next operation. Send supported cases through the ordinary checker with an Ask first ceiling during the pilot. Include controls for impossible checkpoints, unsupported upgrades and idempotent retries. Do not lift the general unusual-trigger rule.

Only if the discovery audit shows missing candidates, test a separate [C36/C37](../automated-code-review/BACKLOG.md) reviewer arm. Trace one changed lifecycle invariant through interruption, retry and cancellation. Compare with an equal-budget ordinary repeat. Keep the existing filter/output pass. Count unique additional defects outside privacy and cost per additional genuine finding.

### 4. Remove repeated work without manufacturing agreement

The focused answers join the same Codex list before one-to-one pairing across reviewers. In review-070 F13 and F20 both describe a resolved run still being told to land again. F20 adds a digest consequence and F13 covers a closed PR. Dropping either wholesale loses information.

Start after placement. Group only the shared cause and affected behaviour, retain distinct examples, locations and decision tiers, and preserve reviewer identity. Never award corroboration for two passes by one reviewer. Blind-audit proposed merges against distinct defects on the same line. Measure repeated actions removed, incorrect merges and lost evidence. Consider earlier grouping for cost only after proving preservation and recording raw candidate IDs.

## How to decide

1. **Make the score trustworthy.** Keep the 17 cases for diagnosis. Freeze the other dev cases for confirmation before tuning. Use two independent readers blind to arm and tier to match claims by mechanism and outcome. Resolve disagreements about recorded matches explicitly. Preserve uncertain classifications. Judge every shown entry and all plausible hidden matches, including Follow-ups. Exclude proximity-only credits from decision metrics. Mark incomplete coverage as provisional. Record candidate IDs before pairing and every placement reason through the final report.
2. **Run the cheapest discriminating comparison first.** Repeat the current checker twice on identical saved batches with Tempest's `stage_eval`, then change one factor at a time. Replay reading separately. Stage replay cannot evaluate unseen candidates, pre-check exclusions or pairing. Those need extra instrumentation or full reviews. Record missing answers, failed batches and unchecked Fix entries separately. An incomplete run cannot count as clean.
3. **Confirm on whole changes.** Use `review_eval` in full-review mode, current defaults, two interleaved baseline and candidate runs per case across the 49 dev cases. Report the 17 and remaining 32 separately. Pair by PR, keep repeats together in bootstrap intervals, show raw counts and leave-one-PR-out sensitivity. Flag any effect that disappears without review-070. Keep held-out cases sealed. Unaudited Tempest PRs can show burden and portability only.
4. **Proposed decision gates.** Require the targeted improvement to beat baseline repeat variation and persist on the remaining dev cases. For recall, require more unique required defects shown with no loss in required Fix count or genuine Fix share. For precision, require fewer judgement calls per PR in Fix without losing required Fix or shown recall. For either, reject new automatic fixes that undo explicit intent or repair unrelated older code. Report clean-case serious mistakes, Ask volume, genuine small defects displaced, elapsed time and available cost. If evidence is mixed, keep the baseline. A clean case can contain small bugs.
5. **Check the actual fixes before rollout.** On a small matched sample, apply each arm's Fix list in isolated copies with the same fixing agent. Blindly assess whether the original failure is gone, unrelated behaviour changed, or a regression appeared. Track files and lines added across rounds. [Selvanayagam and Lam](https://arxiv.org/abs/2612.25697) found that only 15 of 55 claimed or implied repairs in their security PR sample were supported as repairs by the merged code. Their sample motivates checking outcomes, not a predicted rate here.

## Keeping the implementations aligned

In Tempest, start in `crates/tempest-core/src/change_review/` at `prompt.rs` (check and reading), `decide.rs` (severity, pairing and placement), and `mod.rs` (batch selection and ordering). In Accelerate the corresponding functions are in `skills/change-review/scripts/change-review.mjs`. Compare both with shared fixtures for identical inputs, prompts, model settings, missing answers, tiers and output ordering before porting a winner. Test re-review separately on multi-round histories once the port lands. A repeated full review cannot validate whether a fix reopened a defect.
