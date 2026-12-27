# A second run shows about half the same bugs

2026-12-26 · [Plan](repeat-plan.md) · [Data](repeat-results.json) ·
[Research guide](research-guide.md)

The goal for Change Review is a complete and repeatable list: every real
bug the change introduced, the same on every run, and nothing out of
scope. We measured that on saved reviews. **Two identical runs shared 55%
of the bugs they showed. Among bugs that two judges confirmed, a run lost
more by hiding them than by failing to raise them.** Simply showing the
hidden ones did not meet the bar we set, because the judges could not
agree on whether half of them are bugs.

## Repeatability

Two models grouped the findings of both runs by bug. A pair counts when
both models made it.

| | Nine changes, shipped settings | 17 older changes, real bugs of the change |
|---|---:|---:|
| Shown by either run | 84 | 114 |
| Shown by both | 46 (55%) | 82 (72%) |
| Shown once, raised but not shown by the other | 14 | 14 |
| Shown once, never raised by the other | 24 | 18 |

Using either model's groups alone moves the first column to 55% or 57%
and the second to 74%.

## Are the hidden bugs real, and in scope?

On the nine changes the two runs raised 154 different bugs and showed 84.
Opus 5.5 and Codex on GPT-6.2 Astra read the code before and after each
change and judged all 154, without knowing which were shown.

| Both judges say | Shown (84) | Hidden (70) |
|---|---:|---:|
| Real and in scope | 57 (68%) | 25 (36%) |
| Real but out of scope | 0 | 0 |
| Not a bug | 1 (1%) | 9 (13%) |
| Unsettled | 26 (31%) | 36 (51%) |

**The bar was two thirds of the hidden bugs in scope, and the result was
36%.** The other half of the bar, no more scope creep than in today's
list, was met. So this does not support showing every hidden finding.

## Completeness

The judges agreed that 82 bugs are real and in scope. Each run did this
with them:

| | Run 1 | Run 2 |
|---|---:|---:|
| Shown | 50 (61%) | 38 (46%) |
| Raised, then hidden | 23 | 27 |
| Never raised | 9 | 17 |

Hiding caused 50 of the 76 misses. Of the 25 bugs that neither run
showed, 23 were hidden as minor. Showing everything raised would lift the
overlap between runs on these 82 bugs from 54% (31 of 57) to 68% (56 of
82). These shares are upper limits, because a bug that neither run raised
is not counted.

## Scope

In the older judged runs, 5% of Fix findings were real bugs the change
did not cause, 3% were not bugs, and 75% were real bugs it introduced. In
Ask first those shares were 7%, 14% and 22%, and the judges called 57%
debatable.

## The obstacle is deciding what is a bug

The judges disagreed on whether 57 of the 154 are real. Codex said yes to
142 and Opus to 89. The disagreements we read were mostly of three kinds:

- the request names specific cases, and the claim is about a neighboring
  case it does not name
- the failure needs an operator or a process that the code's own comments
  say it does not defend against
- a judge granted the behavior but called it moderate or unrealistic,
  which is a rating and not an answer to the question

Change Review's own check cannot settle these. It
[confirmed 734 of 740](coverage-results.md) of what it was asked about.

## Limits

- The nine changes come from one repository, and two runs is a small
  sample.
- The judges are the same model families as the reviewers. Codex called
  95% of the bugs only Codex raised real, and 68% of those only Claude
  raised.
- Two judges agreeing is not proof. Nothing here was run.

## What to try next

Settle the question by running the code. For each claim, have an agent
write a reproduction and run it on the code before and after the change.
That shows what happens and whether the change caused it.

**Correction, 2026-12-27.** This page first said that a reproduction that
fails only after the change also proves a bug. It does not, because an
intended change behaves the same way. The [next study](settle-results.md)
ran all 154 claims and judged the expected result separately.

## Reproduction

`tools/repeat_match.py` and `tools/repeat_judge.py` each take `plan`,
`run` or `report`, then the private study folder and the evaluation
folder. Only `run` contacts a provider. The Opus judge calls cost $13.28
at list price. The Codex judges and the grouping calls are not included.
