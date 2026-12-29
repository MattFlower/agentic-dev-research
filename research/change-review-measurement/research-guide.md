# Change Review research and next experiments

Updated 2026-12-27. Start with the [original measurement](report.md) for the review stages and the [study that ran every claim](settle-results.md) for the latest result.

**The goal is a complete and repeatable list.** The owner wants Change Review to show every real bug the change introduced, whatever its severity, to show the same list on every run, and to leave out bugs the change did not cause. Most studies here counted recorded must-fix defects, which is a small part of that. The [repeatability study](repeat-results.md) is the first to measure the goal itself.

## What the evidence supports

| Decision | Evidence and limits |
|---|---|
| Keep the targeted second opinion in shadow mode. | [Terra medium](second-opinion-models.md) repeated the same routing decision on 15 of 15 findings. Both recovered defects came from one PR. A disagreement still needs a decision about scope. See the [original proposal](next-experiments.md) and [initial comparisons](live-results.md). |
| Check the source of a quotation and the scope of the proposed repair. | The [evidence audit](evidence-audit.md) separates unstable finding IDs from evidence added by the change. The [port checks](port-checks.md) cover citation and replay errors. Even when readers identified the same repair, they disagreed about authority to make it in [two of eight cases](decision-study.md). |
| Keep the current harm ranker. | The [port audit](port-audit.md) found missing Ask first entries. After [restoring them](corrected-ranking.md), the more expensive rankers raised fewer alarms but put no more of the five agreed serious findings near the top. Those five came from three PRs. |
| Preserve both accounts of a defect. | Pairing matches reviewers. It can leave two accounts from a general and a focused pass on the same side. [Post-check grouping](pairing-after-check.md) risks hiding different triggers. [Changing the pairing partner](partner-swap.md) can also change the instruction. |
| Preserve the code needed to check each account. | [Narrowing the source context](frontier-verification.md) hid a real failure. The [capture audit](capture-audit.md) checked the fix against 15 saved reviews. [Two selected examples](fix-outcomes.md) benefited from a second explanation. [Expanded replay](expanded-pairs.md) found little evidence for routinely adding a second scenario to repair instructions. |
| When a regression is reproducible, try the failure and enclosing test together. | On the same 26 failed restore edits, Opus repaired 23 with both, 16 with the failure alone and zero on a blind retry. All three approaches failed on nine export edits. [Retry results](feedback-results.md) and the [matched provider comparison](astra-feedback.md) give no reason to switch editors. |
| Check the original behavior independently of the selected test. | Existing tests caught only one of four deliberately over-broad edits with usable baselines. See [repair context](repair-context.md), [upgraded checks](upgrade-repairs.md) and [executable counterexamples](discovery-results.md). |
| Measure what a review raises, what it shows and what it can prove as separate numbers. | In the [unaided study](unaided-results.md), Codex reported every defect that was raised. All 84 first-pass findings withheld as minor went unchecked, including a correct one that both reviewers reported. Only 20 of 241 claims could be scored by running code. |
| Do not show a hidden finding only because a test reproduces it. | [72% of those were in scope and 12.5% were not bugs](settle-results.md#the-rule-and-the-bar), against a bar of 75% and 8%. A test shows what happens, not that it is wrong. |
| Do not add a pass that lists what the request governs. | On [37 defects from ten new requests](coverage-results.md) the pass added none with either agent. |
| Evaluate local models one stage at a time. | The [local pilot](local-models/report.md), [Splash comparison](qwen4-splash.md) and [anonymous harness results](local-inference/report.md) separate overlap, output validity and latency. Agreement with stored pairings cannot establish correctness. |

Retries from the same request are correlated. A rerun, a different model and a second patch for one defect do not add independent requests. Read the studies as development evidence. Earlier labels and model judgements remain useful for diagnosing disagreements, while executable checks can establish particular behaviors.

## Experiments to run next

These are proposals. Freeze the cohort, scoring rules, budget and stopping conditions before the first call. Keep the held-out split sealed.

1. **Write down the rules that the judges disagree about, then test a cheaper rule for showing hidden findings.** [Running the code](settle-results.md) showed that reviewers get the facts right in at least 146 of 150 claims. The open question is what counts as wrong, and four questions for the owner cover 25 of the 40 claims still unsettled. Put the answers where reviewers and judges read them. Then take the 34 reviews of the [coverage study](coverage-results.md), whose hidden findings nobody has judged, and show a hidden finding when two judges from different vendors confirm it. Fix the bar first and grade it with test runs. After that, repeat the reviewers until a run adds nothing, to recover the bugs a single run never raises.
2. **Find repairs that pass the selected test but leave the defect intact.** Starting from identical failed edits, compare a blind retry, failure plus test, and failure plus test plus a verified counterexample. Include edits that already pass the selected test. Reserve additional inputs and neighboring behaviors for scoring only. Require a build, the original defect check, existing regression tests and the reserved checks to pass. Count every attempt, including invalid output. Report new regressions and the fraction of apparently successful repairs rejected by the independent checks.
3. **Test pairing changes against repair outcomes.** Replay both reviewer orders with full source context. Compare the current instructions with a conflict warning that preserves both Fix and Ask first. Include same-line findings with different triggers. Run both behavioral checks after repair and record lost triggers, scope violations and extra calls. Retain both findings whenever the checks cannot distinguish them.
4. **Measure transfer before changing defaults.** Repeat the strongest result on independent requests and across verified frontier configurations. Pin model, effort, tools and harness. Vary one at a time where supported. Report unavailable models explicitly. Compare request-level gains, false alarms on clean changes, regressions, cost and tail latency. Set acceptable margins before collecting results. Only advance a candidate to an opt-in Tempest trial if the gain repeats within those margins. Check Accelerate against the same fixtures after the Tempest change merges.

The longer-term aim is a growing set of small behavioral checks that can run without asking owners to grade daily reviews. Keep each check tied to an exact snapshot, a reproducible failure and a passing control. Track how many claims the checks can represent so a narrower test suite cannot look better by silently dropping hard cases.

## Reproduction and privacy

Run these offline checks from this directory. They exercise the scorers, local harness and saved anonymous measurements. The redirect test opens a loopback socket.

```sh
python3 -B -m unittest discover -s tools
python3 -B -m unittest discover -s local-models
node --test tools/port_audit.test.mjs
python3 -B local-inference/check.py
```

For the experiments themselves, follow the [paired replay](expanded-reproduction.md), [repair handoff](handoff-reproduction.md) and [feedback and counterexample](feedback-reproduction.md) instructions. Historical snapshots, raw provider traces and detailed machine exports stay private. The [local pilot design](local-models/design.md) describes the inputs for that harness. Replaying model calls requires those inputs and may incur charges.
