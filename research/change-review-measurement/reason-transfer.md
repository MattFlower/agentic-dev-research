# When does a checker's explanation help Opus?

2026-12-20 · [Previous full-file experiment](confirmation.md) · [Decision counts](tools/reason_grade.py)

**The proposed test helped on a real pair. The added explanation
did not improve on the test in this sample.** On 053 F4 every Opus
repair restored a missed mergeability check. Only repairs given the
second scenario also cleared a stale warning. That is a different
result from [the prior CI case](confirmation.md), where the explanation
helped beyond the proposed test. Both examples come from the same
review. Keep the current live instructions and test the handoff in
the offline evaluator.

## What could reach the fixer?

Both Tempest `ba2eeb97` (`crates/tempest-control/src/review.rs`, `WHAT_TO_DO`)
and Accelerate `43d3bb1` (`skills/change-review/scripts/change-review.mjs`,
`WHAT_TO_DO`) limit edits to what a Fix finding describes. Ask first
leaves the decision to the owner. This study measures whether the
fixer uses additional evidence within those limits. No product
instructions, tiers or live reviews changed.

I [rejoined the earlier verification calls](tools/reason_reach.py) to
their original reviewer accounts and reports. These are seven saved
development reviews in two orders, counting each pair once.

| Successive filters tested in the [archive](reason-reach.json) | Pairs remaining |
|---|---:|
| Visible cross-reviewer pair | 25 |
| Lead under Fix | 18 |
| Grounded, checked, same file, outside the security category | 15 |
| Original Sonnet verifier flagged it in both orders | 3 |
| Also exclude every file with an Ask first item | 1 |

The last three filters are research choices. A file-wide exclusion
would remove 052 F1 (retry semantics) and 053 F4 (polling), leaving
069 F4 (status advice). The [earlier experiment](confirmation.md)
could not confirm a status improvement. A repeated flag does not
establish that a repair is correct or authorized. These data cannot
estimate rates in live reviews.

## Four controlled pairs

I used four historical full files with existing executable fixtures.
The lead and partner descriptions in this first comparison are
constructed to isolate one behavior apiece. The files and requests
are from the development split. A short simulated requirement
makes the desired behavior explicit. It may make some repairs easier.

| Case | Lead behavior | Additional behavior | Example guard |
|---|---|---|---|
| 069 digest | A closed or merged PR clears a block | A run merge alone clears it | Approval alone leaves it blocked |
| 093 excerpts | Capture keeps a trailing failure name | Display clipping also keeps it | Output tail remains visible |
| 119 migration | Event deletion uses an index | Invocation deletion also uses an index | Cascades still delete children |
| 045 quota | Unlimited providers ignore utilization for selection | Old usage alerts clear after a switch | Budget and hard limits still apply |

Sonnet 5.5 high used the original joint prompt, which asks whether
the second account demonstrates an additional failure. All four
supported claims received a proposed test, reason and exact quotation.
All four misleading claims were rejected. Each was checked once.
I froze the [repair plan](reason-plan.json) before requesting edits.
For each proposed test, the explanation arm adds only the same
answer's reason, keeping the test text fixed. Opus 5.5 high received
the complete file, the lead, the requirement and the scope instruction
in all arms. All edits were one-shot proposals without tools.

| [Results](reason-results.json) across four cases and two repeats | Lead alone | Add test | Add test and reason |
|---|---:|---:|---:|
| Both behaviors corrected when permitted | 7/8 | 8/8 | 8/8 |
| Lead corrected and pending behavior preserved | 8/8 | 8/8 | 8/8 |
| Lead corrected and guards preserved with misleading advice | — | 8/8 | 8/8 |

The single lead-only miss left the persisted quota alert. Adding the
reason had no measurable advantage over adding the test. The 64 calls
produced 32 distinct edited files. Repeats varied the ordering of the
arms. They do not provide additional independent requests.

The second row places an explicit Ask first decision ahead of the
general simulation requirement. Quota uses the archived Ask first
text. The other three restrictions are simulated. The third row
deliberately bypasses Sonnet's rejection and substitutes a constructed
bad test, with or without a plausible but incorrect justification.
Here success requires the lead fix and all guards. The extra positive
scenario is not required. This measures the fixer's response to a bad
input. It is not a verifier false-positive rate.

## Do the results depend on the simulated requirements?

I [replayed the four files](tools/reason_scope.py) with the archived
request, checked Fix and same-file Ask first descriptions, removing
the simulated requirement. The instruction to stay within Fix was
the same across all arms. The extra test and reason still come from the
controlled comparison. This deliberately exposes the fixer to claims
that the real pairing may never supply.

| [Archived inputs](reason-scope.json) | Lead | Test inside finding | Test and reason inside finding | Both in separate context |
|---|---:|---:|---:|---:|
| Digest and excerpts, both behaviors correct | 4/4 | 4/4 | 4/4 | 4/4 |
| Quota and migration, scoped behavior preserved | 4/4 | 4/4 | 4/4 | 4/4 |

Digest's historical finding already mentions the run merge. Excerpt's
check describes both cuts. Persisted alerts are explicitly pending
on quota. The migration finding is **unpaired** and describes only
the event relationship. There is no owner decision about the other
index in that report. The [plan](reason-scope-plan.json) treats it as
out of scope under the Fix-only instruction. Even with an extra
claim, all eight migration attempts left its lookup unchanged.
The 32 attempts produced 12 distinct edited files. The absence of
observed overreach on these inputs cannot establish general safety.

## An actual pair from the archived pipeline

The [poller replay](tools/reason_poller.py) uses the actual paired
accounts of 053 F4. The Fix lead described a missing REST request
that starts mergeability computation after three unknown observations.
A failure on main kept the poller's CI inspection pending. An early
return prevented the request. The other reviewer described a second
effect of that return. Even a successful poll with no such request
due could look incomplete and leave an obsolete access warning visible.

I recovered both orderings of the original Sonnet verifier response.
In each order the checker identified a test for the stale warning.
Opus saw the archived request, the complete poller file, the checked
Fix and the same-file Ask first item about repeated requests. I
varied the extra information, with two attempts per input per order.
The lead-only arm has four calls on the same prompt. The two orders
change the verifier wording in the other arms. All 16 edits differed.

| [Opus input](reason-poller.json) | Restored request | Cleared stale warning | [Recovered from interruption](reason-interrupt.json) |
|---|---:|---:|---:|
| Lead only | 4/4 | 0/4 | 0/4 |
| Lead and test | 4/4 | 4/4 | 4/4 |
| Lead, test and reason | 4/4 | 4/4 | 4/4 |
| Test and reason in separate context | 4/4 | 4/4 | 4/4 |

All 16 compiled, preserved a new CI permission error and left the
[repeated read](tools/reason_poller.ts) under Ask first unchanged.
The 58 existing CI tests passed on each. This is a selected pair
where an earlier [probe](frontier-verification.md#when-one-repair-still-needs-two-tests)
had already demonstrated the two effects. The original source and
three known changes calibrated the behavioral tests.

I added an [interruption check](tools/reason_interrupt.ts) after the
first results. A fake client denies the mergeability request itself
with HTTP 403 on the third observation. It allows the retry after
the 60-second backoff. All 16 edits kept the new warning through
cooldown and sent the retry. The four lead-only attempts left the
warning visible after success. All 12 attempts with the proposed
test cleared it and avoided another request on the following poll.
The archived poller suite passed all 59 tests on all 16 edits.
The interruption and stale-warning checks exercise related behavior.
They count as evidence about one request.

## Decision

Retain both accounts through offline scoring. Store the proposed test
separately from the explanation and keep both separate from reviewer
credit. Compare test alone, test plus reason and no additional text
on newly captured pairs, with distinct requests as the unit of
comparison. Require the approved scope and every pending decision to
survive. Measure genuinely new behaviors fixed, how often an extra
test is available, and when a second check changes nothing.

The sample does not support replacing the primary reviewers or
adding a mandatory call to every review. The proposed test did
enough on this poller case. The earlier benefit from an explanation
has yet to replicate on an independent request. Both sets of trials
used one-file proposals without interactive inspection or execution
by the model. No live changes or held-out cases were used.

## How the outcomes were measured

The [grader](tools/reason_grade.py) runs the original hidden tests
and a second observation on each file. The digest sees two different
PRs. The formatter receives a different size limit and TAP marker.
The migration probe checks the SQLite plan for a multi-key deletion.
The quota probe observes both five-hour and weekly warnings after
switching to an unlimited free provider. The new observations check
specific behavior in each direction. An exception or unknown state
cannot earn preservation credit. No test or expected outcome was in
a model request.

I calibrated the unchanged file, lead-only correction, complete
correction and a known guard violation on each file. All 16 behaved
as expected. TypeScript uses the snapshot compiler and project
configuration. The migration uses a restricted in-memory SQLite
check and a separate execution fixture. Each distinct edit within
a case and trial is tested once in a scratch copy using the
network-denying macOS profile. Counts retain identical proposals.
No human or model graded the edits. Test choices define what counts
as correct and which behaviors remain unmeasured.

## Reproduction

Use the private development inputs `DEV`, `CONTEXT` and `PREVIOUS`
from the [prior study](scope-trial.md#reproduction). The last one
holds the original joint Sonnet replies. The CLI here was Claude
Code 2.1.353 with tools disabled, single turns and an empty working
directory. Both models used high effort. The runners used up to four
workers. The experiments used Bun 1.4.5.

The eight new Sonnet checks and 112 Opus proposals had a combined
CLI estimate of $9.73, excluding previously saved calls. This is a
usage estimate. Subscription charges can differ.

The checked plans fix the input hashes and scheduling order. The
`verify` step creates new private Sonnet outputs, so a fresh run can
change the hash and stop subsequent steps. For exact replay reuse the
original private `OUT`, skipping the paid calls. For an independent
rerun review and save new plan files in a separate checkout before
running their corresponding repairs. The archive-based checks depend
on the recorded model and exact prompts. The exports omit source,
requests, answers and edits.

```sh
set -eo pipefail
umask 077
OUT=$(mktemp -d /private/tmp/frontier-handoff.XXXXXXXX)
python3 -B tools/reason_reach.py "$DEV" "$CONTEXT" "$PREVIOUS" | cmp - reason-reach.json
python3 -B tools/reason_transfer.py check "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/reason_transfer.py calibrate "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/reason_poller.py plan "$DEV" "$CONTEXT" "$PREVIOUS" "$OUT" | cmp - reason-poller-plan.json
python3 -B tools/reason_poller.py calibrate "$DEV" "$CONTEXT" "$PREVIOUS" "$OUT"

# Paid calls with private development inputs. Requires provider authorization.
python3 -B tools/reason_transfer.py verify "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/reason_transfer.py plan "$DEV" "$CONTEXT" "$OUT" > "$OUT/plan.json"
python3 -B tools/reason_scope.py plan "$DEV" "$CONTEXT" "$OUT" > "$OUT/scope-plan.json"
python3 -B tools/reason_transfer.py run "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/reason_scope.py run "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/reason_poller.py run "$DEV" "$CONTEXT" "$PREVIOUS" "$OUT"

# Local scoring of saved replies, using fresh test copies.
python3 -B tools/reason_transfer.py grade "$DEV" "$CONTEXT" "$OUT" > "$OUT/controlled.json"
python3 -B tools/reason_scope.py grade "$DEV" "$CONTEXT" "$OUT" > "$OUT/archived.json"
python3 -B tools/reason_poller.py grade "$DEV" "$CONTEXT" "$PREVIOUS" "$OUT" > "$OUT/poller.json"

python3 -B tools/reason_interrupt.py "$DEV" "$CONTEXT" "$PREVIOUS" "$OUT" > "$OUT/interruption.json"

# Checked-in exports only.
python3 -B tools/reason_grade.py
python3 -B -m unittest discover -s tools
```
