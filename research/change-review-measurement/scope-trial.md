# When does a paired finding need a second test?

2026-12-20 · [Previous verification study](frontier-verification.md) · [Decision counts](tools/scope_stats.py)

**Advance the one-question variant to independent offline testing.**
It distinguished complete from incomplete repairs in 10/10 comparisons,
up from 9/10 with the original prompt and 7/10 with separate behavior
and scope fields. This improvement is one repeat of one quota case.
All three found the same three of four prior omissions at least once.
Only the split prompt surfaced a useful test for repeated CI downloads.
Keep live decisions and fix instructions unchanged.

## A second test hidden inside a covered finding

In 053 F17 the surviving account already warned that an unchanged pull
request could trigger repeated API calls while main was failing. Both
earlier readers judged the other description covered. Both orders of the
single-verdict checker agreed. Both orders of the split checker named a
specific additional expense. If one check also fails on main while another
fails only on the PR, the second job can be downloaded again on every poll.

I [tested the archived poller and classifier](tools/scope_mixed.py) with a
fake client, fake clock and two failing jobs. The first poll fetched each
of the four resources once. I kept the PR unchanged and recorded additional
requests 15 seconds later. The three interventions substitute the same
successful responses at the read boundary on that poll only. Other reads,
including main's state, still go through the fake client.

| [Intervention](scope-mixed.json) | PR checks | Job | Annotations | Log |
|---|---:|---:|---:|---:|
| Original | 1 | 1 | 1 | 1 |
| Reuse PR checks | 0 | 1 | 1 | 1 |
| Reuse job details | 1 | 0 | 0 | 0 |
| Reuse both | 0 | 0 | 0 | 0 |

All four variants kept a single visible needs-fix notice through the
unchanged poll. When main recovered on the next poll, each handled the
previously blocked job, cleared the pending state and issued no rerun.
All 58 existing tests passed per variant. The three added tests measured
the list, details and recovery separately. The first two intentionally
fail when their resource is fetched again.

These are test doubles for cache hits. They establish that an assertion
about one endpoint can pass while the other reads repeat. They say
nothing about how to invalidate a production cache. The lead already
described repeated inspection, so this is evidence for a more specific
test within one finding. Counting a new defect or a second user notice
would inflate the result. The case was selected after seeing the split
answer. Keep the earlier reference labels frozen.

## How the comparison works

The [joint prompt](tools/frontier_verify.py) asks if the other account
adds a supported failure beyond the lead test. The [split prompt](tools/scope_trial.py)
asks first whether a distinct outcome occurs in the supplied code and
then whether the requirement calls for changing it. Both use Sonnet 5.5
high, the same input bytes after the instructions, and no tools. The
checker sees no hidden tests, outcomes or prior judgments.

A joint flag needs an additional test and a contiguous quote of 12 to
240 characters in the named source. A split trace needs an observed
outcome, a nonempty test and the same quote check. It only flags if the
scope answer is also change. A split answer should give a test and a
scope other than none exactly when the outcome is observed. We count
inconsistent answers separately. An exact quote establishes text
presence. It cannot verify the reasoning or the proposed test.

The parser accepts whole JSON, with optional outer fencing, and the
prior unambiguous keyed alternatives. Repeated keys, missing answers
and extra prose invalidate the packet. Invalid replies stay in the
denominator. A missing response never earns a correct negative.
The two prompts ask different questions. Flags are comparable as
candidates for follow-up. A trace alone is a weaker signal.

## Whole reviews

[The batch comparison](scope-batches.json) covers all 25 visible
pairs in seven archived development reviews, once in each order.
I replayed the split prompt against the exact saved inputs for the
earlier Sonnet joint pass. They ran at different times. The earlier
independent code readers agreed on 20 pairs and disagreed on one.
Four had no such judgments. The first 21 pairs cover only three
distinct requests. Each count below includes both orders.

| Earlier classification | Joint flags | Split traces | Split flags |
|---|---:|---:|---:|
| Possible omission | 5/8 | 8/8 | 6/8 |
| Covered | 2/32 | 4/32 | 4/32 |
| Disputed | 0/2 | 2/2 | 1/2 |
| No judgment | 2/8 | 2/8 | 1/8 |
| Total | 9/50 | 16/50 | 12/50 |

Both prompts flagged the same three of four possible omissions at least
once. Joint flagged two in both orders, split flagged three. The extra
flag was a missing CI check in the reversed batch.
Split put the crash after claiming a retry under ask both times.
Among the earlier covered findings, both prompts flagged the
[mergeability case](frontier-verification.md#when-one-repair-still-needs-two-tests)
twice. Only split flagged the mixed CI case above. The disputed
pair and the diagnostic at 119 F1 moved between change and ask
across orders. One split reply on 093 had trailing text and was
unusable. All joint replies were usable.

Median seconds per batch were 13.26 for joint and 16.55 for split.
The respective CLI estimates over 14 calls were $1.20 and $1.37.
These are descriptive comparisons. Batches differed in size, runs
overlapped and individual model calls could benefit from caching.
The reference set measures agreement with earlier judgments. It is
too small and too correlated to infer a review-wide recall gain.

## Did it distinguish an incomplete repair from a complete one?

The [individual replay](scope-trial.json) used 19 inputs twice per prompt.
I alternated prompt order, then reversed it in the second repeat. I kept
all pair-cited files for the natural cases, including the edited CI and
status files in place of the originals. These are the same five
[matched pairs of earlier repairs](frontier-verification.md#did-code-change-the-verdict)
with all ten edits and the five original controls rerun offline.
Every result matched the archive. Both versions passed
the lead test and guards. One failed a second test. CI and status use
historical claims. The three others use constructed claims.

| Outcome across five pairs and two repeats | Joint | Split |
|---|---:|---:|
| Incomplete version flagged | 9/10 | 8/10 |
| Complete version flagged | 0/10 | 0/10 |
| Both versions distinguished in the same repeat | 9/10 | 7/10 |
| Pairs distinguished in both repeats | 4/5 | 3/5 |
| Misleading remedies flagged | 0/6 | 0/6 |

A correct negative requires an exact quote with covered or unsupported
for joint, or a consistent absent answer for split. Split traced nine
incomplete versions. It asked about scope on one CI case and returned
extra prose once each on incomplete CI and complete excerpt. Even
giving credit for a trace without a change recommendation, it separated
8/10 matched versions. Joint missed the persisted quota alert once.
The quota and CI tests impose assumptions the requests may leave open.
The outcome measures agreement with those tests.

On six deliberately selected historical findings, both prompts flagged
9/12. Split traced all 12, including the crash after claiming a retry
twice as ask. Retrying a lost operation could duplicate it. Split also
traced all six misleading controls but answered preserve five times and
ask once. An automated system that handed every trace to a fixer would
forward all three misleading suggestions in both repeats.

## Holding code constant and changing only policy

I constructed four [executable fixtures](tools/scope_fixtures.py) from
hash-checked development revisions outside the seven reviews. Each
combines selected branches with synthetic callers and collaborators.
The cases cover a pinned wait timeout (046), a fallback policy hidden by
an override (057), eligibility changing during preflight (077) and an
archived reference during a catalog save (098). The requests and paired
claims are synthetic. Results apply to the isolated examples.

In [calibration](scope-calibration.json), the lead and a neighboring
guard passed on every version. Only the initial versions exhibited the
second outcome. I varied the request on that same code to require a
change, require preservation or leave the edge unspecified. A fourth
condition used the change request with the corrected code. Each ran
twice. The eight observations per row come from four cases.

| Condition | [Joint flags](scope-transfer.json) | [Split flags](scope-transfer.json) | [Split with reminder](scope-reminder.json) |
|---|---:|---:|---:|
| Change required | 8/8 | 6/8 | 7/8 |
| Preserve required | 0/8 | 0/8 | 0/8 |
| Policy omitted | 2/8 | 0/8 | 2/8 |
| Corrected code | 0/8 | 0/8 | 0/8 |
| Parseable replies | 32/32 | 25/32 | 32/32 |

All seven lost split replies included a valid fenced answer followed
by commentary. Two were preserve and three were neutral. The neutral
zero therefore gives false comfort. After seeing early failures I
[appended a JSON-only reminder](tools/scope_transfer.py) after the
evidence and repeated every split condition with the original parser.
All parsed, but four still had inconsistent fields. On archived
references the joint and reminded prompts both recommended change in
both neutral repeats. The policy-omitted inputs have no correctness
label for scope. They measure the risk of inferring intent.

Three reminded answers expressed uncertainty about a hidden router
method. I [showed the synthetic dependencies](scope-visible.json)
for the router and run list, with the same reminder and the same
claims. Calibration confirmed unchanged outcomes for both versions
of each fixture. Across the two cases the initial code went from 9/12
to 12/12 quoted traces. Both neutral router answers became observed
with ask. Both neutral archive answers still recommended change. One
corrected router answer still combined absent with preserve. These
are exploratory follow-ups selected after seeing the replies.

## A one-question follow-up

I kept the single verdict and added [one question](tools/scope_assertion.py)
about which concrete input and observable result a passing test
of the lead might miss even if one edit could fix both. The comparison
keeps the evidence bytes and decoder unchanged. It includes the same
14 whole batches, 20 repair calls, six misleading controls and all
32 policy interventions. It excludes the separately selected six
historical findings because the whole batches already cover them.

The criteria for advancing were more flags on earlier omissions across
orders, improvement over nine distinguished repair pairs in ten
observations, no new flags on corrected versions, harmful remedies
or explicit preserve policies, and no additional protocol failures.
I counted mixed CI separately as a discovery case.
The question was prompted by these cases, so independent
confirmation would still be necessary.

[Results with the extra question](scope-assertion.json) on the same
inputs are below. The safety row includes ten completed repairs, six
misleading examples, eight explicit preserve requests and eight corrected
policy fixtures. It counts flags only. Invalid replies still count
against the separate protocol check.

| Measure | Original | Split | Added question |
|---|---:|---:|---:|
| Prior omissions flagged, counting both orders | 5/8 | 6/8 | 6/8 |
| Distinct prior omissions flagged at least once | 3/4 | 3/4 | 3/4 |
| All whole-review flags | 9/50 | 12/50 | 11/50 |
| Mixed CI flags | 0/2 | 2/2 | 0/2 |
| Matched repairs distinguished | 9/10 | 7/10 | 10/10 |
| Flags on safety controls | 0/32 | 0/32 | 0/32 |
| Explicit change required and flagged | 8/8 | 6/8 | 8/8 |
| Invalid packets across matched calls | 0/72 | 10/72 | 0/72 |

The extra question kept the missing CI check in both orders.
It flagged the disputed 052 F2 in one order. It missed the mixed
CI distinction that motivated this follow-up in both orders.

The one additional distinguished repair came from the persisted quota
alert. Both versions of the joint prompt passed every explicit change
and preserve condition. Under unspecified policy the new prompt
recommended change in 3/8 observations, up from 2/8. The extra one
was the scheduling preference during preflight. This policy sensitivity
and the extra disputed flag are reasons to withhold live use. Median
whole-batch time was 13.73 seconds, with a $1.24 CLI estimate across
14 batches.

## Next decision

Freeze the one-question prompt and the original comparator. On new
development requests, first construct repairs where the lead passes
and a separate assertion independently changes. Include harmless
nearby behaviors, explicitly preserved outcomes and negative cases
where both accounts require the same test. Score complete pairs by
request and report repeats separately. Run each condition in both
orders. Withhold the new tests and the expected outcomes from the
checker. Track uncertain policy separately from executable failures.

A broader gain should hold across independent requests without
additional unsafe flags or protocol failures. Even then, test whether
including the additional assertion improves downstream repairs before
changing what a fixer sees. The current study only checked earlier
repairs. It did not ask Opus or Neon to make new edits. Keep the mixed
CI case as a regression probe outside the new confirmation sample.

## Reproduction

The study used 274 new single-turn Claude Code 2.1.353 calls with
a combined CLI estimate of $8.25, excluding 14 earlier baseline
calls reused from disk. Subscription charges may differ. Separate runners overlapped, each using
one or two workers, with four for the final question comparison.
The runs used only development cases. There was no held-out evaluation
or owner grading. Private source, full prompts and replies remain
outside the repository.

The private inputs are the `DEV` and `CONTEXT` archives from the
[previous study](frontier-verification.md#reproduction), its saved
verification directory `PREVIOUS`, and the matching repository object
store `REPO`. The calibration step reads only pinned development blobs.
Run from this directory with Python 3. The executable checks used Bun
1.4.5 and the macOS network-denying profile. The scoring commands use
only saved replies and recheck input hashes and model identity. To
regenerate the committed decisions use the original private output
directory. Fresh replies and timings can differ.

```sh
set -e
umask 077
OUT=$(mktemp -d /private/tmp/frontier-scope.XXXXXXXX)
python3 -B tools/scope_fixtures.py "$DEV" "$REPO" | cmp - scope-calibration.json
python3 -B tools/frontier_patch_check.py retest "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/scope_mixed.py "$DEV" "$CONTEXT" "$OUT" | cmp - scope-mixed.json
python3 -B tools/scope_assertion.py check "$DEV" "$CONTEXT" "$REPO" "$OUT"
python3 -B tools/scope_trial.py check "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/scope_transfer.py check "$DEV" "$REPO" "$OUT"
python3 -B tools/scope_transfer.py check-visible "$DEV" "$REPO" "$OUT"
python3 -B tools/scope_batches.py check "$DEV" "$CONTEXT" "$PREVIOUS" "$OUT"

# Paid calls using private development inputs. Requires provider authorization.
python3 -B tools/scope_trial.py run "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/scope_transfer.py run "$DEV" "$REPO" "$OUT"
python3 -B tools/scope_batches.py run "$DEV" "$CONTEXT" "$PREVIOUS" "$OUT"
python3 -B tools/scope_transfer.py remind "$DEV" "$REPO" "$OUT"
python3 -B tools/scope_transfer.py visible "$DEV" "$REPO" "$OUT"
python3 -B tools/scope_assertion.py run "$DEV" "$CONTEXT" "$REPO" "$OUT"

# Offline scoring, writing only to the private output directory.
python3 -B tools/scope_assertion.py score "$DEV" "$CONTEXT" "$REPO" "$OUT" > "$OUT/scope-assertion.json"
python3 -B tools/scope_trial.py score "$DEV" "$CONTEXT" "$OUT" > "$OUT/scope-trial.json"
python3 -B tools/scope_transfer.py score "$DEV" "$REPO" "$OUT" > "$OUT/scope-transfer.json"
python3 -B tools/scope_transfer.py score-reminder "$DEV" "$REPO" "$OUT" > "$OUT/scope-reminder.json"
python3 -B tools/scope_transfer.py score-visible "$DEV" "$REPO" "$OUT" > "$OUT/scope-visible.json"
python3 -B tools/scope_batches.py score "$DEV" "$CONTEXT" "$PREVIOUS" "$OUT" > "$OUT/scope-batches.json"

# The following need only checked-in files.
python3 -B tools/scope_stats.py
python3 -B -m unittest discover -s tools
```
