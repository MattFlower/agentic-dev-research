# Can a reviewer supply a reproducible counterexample?

2026-12-25 · [First design](witness-plan.md) · [Follow-up](witness-transfer-plan.md) · [Reproduction](feedback-reproduction.md)

**With an original request, one file and a defined search space, Opus
produced a verified example on nine of ten buggy implementations.**
It cleared four of five corrected controls and abstained on the other.
Giving it a precise requirement resolved both abstentions on the same
task. We can score these examples without asking a human or another
model to decide whether a finding sounds plausible.

This is a measurement technique. We already chose the behavior to check
and the inputs to try. We have yet to measure whether the reviewer
can identify the right behavior in a whole change without those clues.

## How scoring works

We selected five existing development tasks across four requests.
Two tasks concern the same request. The behavior checks cover block
removal in a digest, terminal status after a blocked landing, quota
availability, failure output clipping and filtering of ordinary text.
Each has a small table of possible inputs. For example, one table
varies what happens after a landing is blocked and whether the next
event concerns the same pull request.

For each input the harness computes the specified outcome and runs
the relevant function in a disposable historical checkout. It repeats
the table in reverse order with independent test state. A reviewer
sees a file and the input choices. It can give one input and predict
the observed and expected Boolean results, clear the file for this
domain, or abstain. A finding earns credit only when both predictions
match and the two outcomes differ. The model supplies data. The
harness executes only the implementation and local tests.

A clean control must pass the entire table. It might have unrelated
defects. The specification, input domain and corrected control all
reflect research decisions. This protocol checks whether a claim
reproduces under those assumptions. It cannot decide which policy
the owner intended.

## First comparison

The [frozen pilot](witness-plan.json) covered 43 inputs per version.
Fifteen inputs exposed a difference on the historical implementations.
The five corrected controls satisfied every input. Each arm received
one attempt per implementation, with explicit requirements.

| Opus 5.5 high | Confirmed historical | Cleared corrected | Both correct on same task | Invalid replies |
|---|---:|---:|---:|---:|
| Plain review | 5/5 | 5/5 | 5/5 | 0/10 |
| Trace normal and edge inputs | 4/5 | 2/5 | 1/5 | 4/10 |

The [strict parser](witness-results.json) rejects explanatory prose
outside the answer. An [exploratory last-line check](feedback-audit.json)
found correct answers at the end of all four invalid replies. That
accounts for the entire gap. It gives no evidence of better reasoning
from extra tracing instructions. We kept the primary scores unchanged.

**Calibration correction.** The original quota grid reused a store.
A utilization reading persisted into a later example. After observing
this during the follow-up, we reran both tables with independent inputs
in both orders and corrected two historical observations. This changed
the historical count from 17 to 15. No prompts or strict Opus scores
changed. The [plan](witness-plan.md#calibration-correction) records the
correction and original revision.

## Original requests and over-broad repairs

The [second experiment](witness-transfer-results.json) included the
historical file, a corrected version and a deliberately over-broad repair
per task. The third version fixes the initial issue but violates a
different condition. We added budget and output-tail examples to cover
those other requirements. [Calibration](witness-transfer-plan.json)
checked 55 inputs per version in both orders. The historical and
over-broad implementations each violated 15 inputs. The corrected
implementations violated none.

| Opus 5.5 high | Historical | Over-broad repair | Cleared corrected | All three correct |
|---|---:|---:|---:|---:|
| Original request and input interface | 4/5 | 5/5 | 4/5 | 4/5 |
| Same plus explicit requirement | 5/5 | 5/5 | 5/5 | 5/5 |

There were no invalid replies or incorrect accusations. Both unknown
answers concerned terminal status. The added requirement stated which
run and pull request combinations could still need a landing action.
It was supplied by the experimenter. Generating a trustworthy policy
statement automatically is a separate problem.

The [selected-file experiment](feedback-results.md#how-often-does-the-selected-file-catch-a-regression)
caught only one of four over-broad repairs with usable baselines.
The reviewer supplied a counterexample on all four in both conditions.
That comparison shows complementary evidence on these tasks. The
reviewer received a tailored input interface. A live file selector
does not have those hints.

Claude Code estimated $0.98 for the first 20 calls and $1.67 for the
30-call follow-up. Median elapsed call times were 7.4 and 6.5 seconds.

## What to test next

Freeze a first-pass review before revealing any test interfaces. Use
a different set of development requests. For each reported problem,
check whether the reviewer can identify a relevant observable and an
input that reproduces the stated outcome. Count defects the initial
review never reported, claims the harness cannot represent, wrong
predictions and false alarms on clean controls separately. Compare
with giving the interface up front. That separates the cost of finding
the right problem from the cost of verifying a suspected one.
