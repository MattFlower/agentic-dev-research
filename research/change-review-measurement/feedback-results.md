# When does a failing test help repair a review finding?

2026-12-25 · [Frozen retries](feedback-plan.md) · [Transfer plan](feedback-wait-plan.md) · [Reproduction](feedback-reproduction.md)

**Give the editor the failure and the enclosing test when a regression
is reproducible. Keep an independent check for the assigned defect.**
This helped on two of three requests. One remained unsolved, and in a
broader check most selected files allowed deliberately over-broad fixes.
These results support further development evaluation. They do not justify
making a green test an automatic approval or adding retries to every review.

## Opus 5.5 high

Each cell counts complete repairs after exactly one retry from the same
failed edits. Empty responses, malformed proposals and compiler errors
stay in the denominator. No model graded the code.

| Starting edits | Retry without a failure message | Failure details | Failure and existing test |
|---|---:|---:|---:|
| Export, 9 | 0 | 0 | 0 |
| Restore, 26 | 0 | 16 | 23 |
| Scheduling, 3 | 1 | 3 | 3 |

For the [two upgrades](feedback-results.json), the automatic selector
located a file that passed before each edit. We sent a sanitized failure
message and optionally the enclosing test call. Every arm saw the same
failed code, diff, checked assignment and read-only dependencies for that
edit. We compiled each distinct retry, ran the existing file alone and
with the hidden behavior checks, and required matching regression counts.
The initial 35 edits represent only two failure locations. Treat them
as repeated attempts at the same two problems.

**Restore.** Adding source to the failure message rescued eight attempts
and lost one. Fifteen succeeded both ways, two failed both ways. Three
source-assisted attempts failed compilation. Ten blind retries declined
to edit and the other sixteen broke an existing check. With the extra
diagnostic cases, the counts were 0, 13 and 22. All four losses involved
the same retired model in a saved preference. Even the strongest arm
left one patch green on the existing file that failed this additional
guard. Starting with the six previously complete edits and retrying
the 26 failures would yield 29/32 complete by the original definition
and 28/32 on the extended checks.

**Export.** The existing test requires a collision for an explicitly
injected model. The assignment requires accepting an otherwise identical
definition after a stock export. The narrow calibration control can
distinguish the two sources. All nine source-assisted retries returned
empty edits. Eight of nine failure-only retries edited the code and
all eight still failed the collision assertion. Seven of them preserved
the two real-override guards. An empty edit is an unresolved finding.
These data cannot tell us why the editor abstained.

**Scheduling.** On this [different request](feedback-wait-results.json)
the earlier 16 proposals contained twelve distinct edits. Four passed
all checks. Three broke the existing routing group. Five passed that
group while missing required behavior. We kept the extra reviewer
scenario in every retry and used all observed failures, including a
timeout. All six retries with feedback passed the 37 original and two
extended checks. Two of three blind retries returned empty edits, which
the historical grader groups under invalid. The remaining one succeeded.
Even a perfect retry of the visible regressions can raise completion
only from 4/12 to 7/12 on this cohort. The earlier study had already
identified this routing group, so the comparison does not validate
automatic group selection.

The [offline audit](feedback-audit.json) records the abstentions and
extra failures. Across all three conditions the 105 upgrade attempts
produced nine distinct export edits and 68 distinct restore edits,
including edits that failed compilation.

### Time and usage

| Upgrade arm | Calls | Median CLI seconds | Estimated USD |
|---|---:|---:|---:|
| Blind | 35 | 16.6 | 7.58 |
| Failure | 35 | 28.2 | 8.65 |
| Failure and test | 35 | 15.6 | 7.84 |

Claude Code 2.1.358 estimated $24.07 for the upgrade proposals and
$3.09 for nine scheduling proposals, whose median was 30.9 seconds.
Trials overlapped. These are call durations. They exclude compilation,
selection, testing and any queue delays outside the CLI. They do not
predict production latency or subscription billing.

## How often does the selected file catch a regression?

The [original pilot](upgrade-repairs.md) found 35/35 distinct failing
upgrade edits. Those same files helped define success in that pilot.
We [tested the selector again](selector-transfer.json) on five tasks
from four other requests. This time we supplied a target path and a
behavior description from the discovery exercise, without an actual
checked lead. The selection is therefore a proxy. We used the first
ranked file, then tested independently calibrated versions of the code.
Each over-broad control solves the original problem and breaks a different
guard in the private suite.

| Task | Existing tests run on baseline | Corrected version | Over-broad version |
|---|---:|---|---|
| Digest | 8 | Passed | Passed |
| Failure excerpts | 69 | Passed | Passed |
| Quota | 18 | Passed | Passed |
| Status | 10 | Passed | Failed two tests |
| Output filtering | 84 | Skipped | Skipped |

The output filtering selection hit 70 failures before any change,
including sandbox denials on temporary directory access. We kept the
sandbox in place and excluded that file from the regression comparison.
Only one of the four usable files detected the injected regression.
These are controlled examples, with no estimate of how often such
regressions occur in practice. Silent misses and pre-existing failures
need separate handling.

## Implication for Change Review

For development trials, first require a reproducible pass-to-fail
transition. Preserve the original assignment and the failing edit.
Supply the exact assertion and existing test body as untrusted data
once. Recompile and rerun both the regression and an independent
behavioral check. A missing, timed-out or already failing baseline is
inconclusive. Never turn an owner's pending decision into an automatic
fix. The [discovery pilot](discovery-results.md) explores how to produce
an independently checkable example without asking an owner to grade it.
