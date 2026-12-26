# What the fixer learns from existing test names

2026-12-23 · [Frozen comparison](repair-context-plan.md) · [Previous trial](expanded-pairs.md)

**Opus produced three complete repairs in four attempts with the
extra scenario and existing test names together.** The scenario
alone produced one. This is a comparison on a single
previously selected development request. It supports testing the
combination on other requests before changing the live workflow.

| Added context | No false cancellation | Existing tests passed | Preference after admission | All 37 checks | Median seconds |
|---|---:|---:|---:|---:|---:|
| None | 0/4 | 4/4 | 4/4 | 0/4 | 12.3 |
| Test names | 0/4 | 4/4 | 4/4 | 0/4 | 20.9 |
| Extra scenario | 4/4 | 1/4 | 1/4 | 1/4 | 73.0 |
| Both | 3/4 | 4/4 | 4/4 | 3/4 | 95.2 |

All [16 proposals](repair-context-names.json) compiled, preserved
the spent budget and responded to an explicit change of route.
Three scenario-only edits missed a provider preference change during
preflight and after admission. One also missed the change while
waiting for capacity. The combination avoided those regressions,
though one attempt repeated a baseline edit that missed cancellation.
Five proposals across three conditions produced that identical edit,
leaving 12 distinct edits in total. The four complete repairs were
distinct. The combined condition succeeded with both verifier wordings.

The median CLI time was 12.3 seconds for the baseline, 73.0 seconds
with the scenario alone and 95.2 seconds with both additions. Calls
overlapped and each condition has only four observations. Claude Code
estimated $3.33 for the entire comparison.
The extra checks used the same replies and incurred no model usage.

## What changed

We tested the same scheduling assignment in four conditions. Each
contained all five Fix and eight Ask first findings, one editable file,
two read-only dependencies and identical instructions. The two optional
additions were the second reviewer's proposed test, as described by
the verifier, and the names of all 33 tests in the existing routing
group. We used the whole group because selecting only the three
previously broken behaviors would reveal the earlier results.

The [script](tools/repair_context.py) expanded the test parameters
from source. It supplied no new test code or feedback from the grader.
For one numeric parameter Bun prints the same literal template twice.
The prompts spelled out the zero and 20 second budgets. The grader
checks the printed inventory with its multiplicities, including both
copies of that template. The frozen prompt hashes still match.

We ran four new Opus 5.5 high attempts per condition. Each of the
two verifier wordings appeared twice in each condition with a scenario.
A successful repair had to compile and pass all 33 existing tests,
preserve the spent wait budget, avoid the false cancellation and still
reroute on a relevant change to either the active route or provider
preference. The [controls](tools/assignment_wait.py) and
[additional checks](tools/assignment_wait.ts) came from the prior trial.

## How far did the repair carry over?

We added two [exploratory checks](repair-context-transfer.json) after
scoring. While a small task is admitted, an operator changes the
setting for large tasks of the same role. The invocation must continue
without a cancellation. In the second check the operator immediately
changes the active small setting too. That change must redirect the
invocation. All seven edits that avoided the original cancellation
passed the inactive-setting check. The other nine missed it. All
16 reacted to the subsequent active edit. The four complete repairs
passed all 39 checks. These probes add no independent requests.

The original fixture-specific control ignores changes to one other
role. It fails the inactive-setting check. A control extending that
exception to the inactive setting while preserving an active override
passes all 39. Disabling revalidation fails the override check.

## Could a script have selected these tests?

After scoring we tried a [simple retrieval rule](tools/group_retrieval.py)
on the ten eligible paired findings. Starting at the source file stem
and then walking up its directories below `src`, take the first name
matching a changed `test/<name>.test.ts`. Within it choose the top-level
test group with the most added lines, abstaining on ties or no additions.
The scanner recognizes conventional literal `describe` blocks only.

The [rule](group-retrieval.json) found the same 33-test group on
the scheduling request. Across all ten pairs it returned a group
for only three, covering two of five requests. Six pairs had no
matching test file and one had no qualifying group. We did not
establish relevance for the two other matches. The rule used knowledge
of this repository and the example. These figures measure coverage
on the development set, and say little about precision elsewhere.

The next comparison should test the combination on a different
request with independently selected tests. It should also control
for prompt length. A production selector would need broader coverage.

## Reproduction

Use the private development archive and dependency directory described
in [the expanded study](expanded-reproduction.md). The selected 15-case
manifest in the archive is sufficient. This trial checks that selection,
the *prior* 12-job prompt fingerprint and its own 16-job fingerprint.
Use the original private results directory for offline grading. Keep
the test logs private because they can include names from the source.

```sh
set -euo pipefail
umask 077
# For a fresh collection only
RESULTS=$(mktemp -d /private/tmp/test-names.XXXXXXXX)
set -- "$REPO" "$PAIRS" "$RUN" "$CONTEXT" "$RESULTS"
python3 -B tools/repair_context.py plan "$@" | cmp - repair-context-plan.json
# Paid, requires approval for the private development input
python3 -B tools/repair_context.py run "$@"
# Offline with saved replies
python3 -B tools/repair_context.py grade "$@" 2>"$RESULTS/failures.log" | cmp - repair-context-names.json
python3 -B tools/repair_context.py grade --transfer "$@" 2>"$RESULTS/transfer.log" | cmp - repair-context-transfer.json
python3 -B tools/group_retrieval.py "$RUN" "$REPO" | cmp - group-retrieval.json
```
