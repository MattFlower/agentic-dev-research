# Checking the second account against code

2026-12-20 · [Results](frontier-verification.json) · [Poller experiment](frontier-poller.json) · [Earlier screening study](frontier-screen.md)

**Keep source context when narrowing a review.** A second account described
incorrect advice to resolve a successful run. The screen selected it both
times. Dropping files cited by other pairs removed the definition of which
runs the API accepts. The checker then missed the failure both times.
Restoring the files recovered it in four of four matched calls. The same
effect occurred with an actual incomplete repair.

## Method

I replayed all 25 visible cross-reviewer pairs in seven saved development
reports. The earlier study had independent code-reading judgments from
Opus and Codex on 21 of these pairs. Four leads could omit a supported
scenario, 16 appeared to cover the partner, and one was disputed. The
remaining four pairs came from three other reports. Reviews 052 and 053
are related revisions of one request. These examples are a small selected
sample. Reversing a list does not create new defects.

I shuffled the pairs within each review, then reversed and relabeled them.
The [verification prompt](tools/frontier_verify.py) asked about a failure
a minimal regression test for the lead could miss. The verifier received
the request and both original accounts with complete source files at the
reviewed revision. Each file had to match both the Tempest snapshot and a
separate isolated checkout. No tools, other reports, answers, tiers,
owner decisions, test outcomes or screen explanations went to the verifier.

A positive needed an additional test, an explanation and an exact excerpt
of 12–240 characters in the named source. A matching excerpt validates
the quotation only. It cannot establish the proposed test's correctness.
The [scorer](tools/frontier_verify_score.py) preserves each raw verdict
separately from the quote check.

* **Check all** sent one verification batch per review. Opus 5.5 high
  ran first. I added Sonnet 5.5 high on identical batches after seeing
  the paired repair experiment below.
* **Screen then check** asked Sonnet 5.5 high the earlier regression
  test question without code. Opus 5.5 high then saw only the selected
  pairs and their cited files, skipping the call on empty selections.
  I alternated which verification batch ran first within a review.
  The comparator received all pairs even when none was selected.

Only one of 14 Sonnet screen replies used the requested answer array.
Six returned a keyed object and seven nested it under `answers`. After
the first three calls I added a lossless conversion for these two shapes,
retaining the original replies. All 14 covered every key exactly once.
Ambiguous or incomplete screen results forward the whole review in this
harness. This is a protocol finding and a change to scoring during the
trial. A strict array-only parser would have sent 13 batches to fallback.

## Selection and verification

| Verification path | Pairs checked, forward / reverse | Prior omissions flagged, of 4 | Total flags | Median seconds per review | CLI estimate, both orders |
|---|---:|---:|---:|---:|---:|
| Opus, all | 25 / 25 | 2 / 3 | 4 / 6 | 16.25 | $2.20 |
| Sonnet screen then Opus | 8 / 10 | 2 / 2 | 4 / 4 | 16.97 | $1.69 |
| Sonnet, all | 25 / 25 | 3 / 2 | 5 / 4 | 13.26 | $1.20 |

**Sonnet checking every pair is the next baseline.** It cost about 46%
less than checking every pair with Opus and 29% less than screening first.
Sonnet and Opus each flagged five of the eight repeated observations of
prior omissions. They each missed the same retry scenario twice and the
missing-check scenario once, in opposite orders. All three paths consistently
flagged the newly tested poller behavior below and the separate diagnostic
path in [119 F1](frontier-screen.md). All 118 natural verification answers
had an exact source quote, even when the verdicts differed.

Each path saw seven reviews twice. Timing is wall seconds summed across
the calls a review would require, including screening and excluding queue
time. Medians use 14 review observations. Concurrent jobs, cache reuse
and varying load make the timings descriptive. Estimates came from the
Claude CLI. They do not measure subscription billing. These are costs of
an extra verification stage in isolation.

Sonnet routed 8/25 and 10/25 pairs. All four previously identified
omissions reached Opus both times. No pair flagged by the full Opus pass
was filtered out before verification. Differences arose on pairs that
reached both calls. At 053 F2 the crash after claiming a retry was often
treated as a policy question because replay could duplicate the operation.
A possibly lost rerun and authorization to retry are different
questions. I kept the old reference labels fixed.

I separately tested three supported extensions, three paraphrases and
three misleading claims from the [prior transfer exercise](frontier-screen.md).
Each got its own verification call twice. Both code checkers received
all controls directly, so these measure the verifier alone. Both rejected all three
misleading examples, skipped all three paraphrases and flagged two of the
three supported extensions in both repeats. Both declined the persisted
quota alert because the request constrained new alerts without explicitly
requiring removal of an existing alert. The fixture assumes that removal.
A passing test of that assumption cannot grant permission to change policy.

## Did code change the verdict?

I selected five cases from the [prior repair study](handoff.md) with
two saved edits from the same generator. Both passed the primary
checks and guards. One failed the second test and one passed it. I
preferred a matching repair instruction, then the earliest pair of
job IDs. CI, status and quota matched on instruction. Indexes and
excerpts matched only on generator. Two cases use real paired claims.
Quota, excerpts and indexes use constructed accounts from the transfer
exercise. The CI test assumes a temporary absence of checks during
registration. The status scorer uses a conservative wording rule.

I rebuilt both edits from the private provider responses and verified
their hashes and archived test logs. All ten outcomes reproduced in
fresh disposable copies under the [offline sandbox](tools/repair.sb).
The [paired experiment](tools/frontier_patch_check.py) held each pair
of claims and the original request fixed and replaced the file with
one edited version at a time. Neither model saw which edit, outcome or
repair instruction it was evaluating. Each evaluated each edit once.
To distinguish a pair the verifier had to flag the incomplete version
and give a supported negative on the corrected one. Abstentions and
unverified citations cannot earn that credit.

| Case | Opus distinguished versions | Sonnet distinguished versions |
|---|---|---|
| Pending versus missing CI check | Yes | Yes |
| Advice after a run succeeds | No | No |
| Persisted quota alert | No | Yes |
| Excerpt clipped again during display | No | Yes |
| Second foreign key without an index | Yes | Yes |

Neither model flagged a corrected edit. The five-case result supports
testing Sonnet further. The models can reject a valid test assumption
as an unrequested policy, and a single patch pair cannot tell us how
often that happens. These are verification calls over edits produced
earlier by Terra and Sonnet. No comparison of Opus and Neon as fixers
was made.

## Holding the claims fixed and changing only the files

The [follow-up](tools/frontier_context.py) paired each selected batch
that had lost files with the same questions in the same order and
all the original pair-cited files restored. Each condition ran twice
in alternating order. The forward status batch went from one file to
four. The reversed batch went from three to four, isolating the file
with the API's resolution contract. A third batch, on 106, went from
one file to two without a change in selection.

| Opus calls on status advice | Files for selected pairs only | All original files retained |
|---|---:|---:|
| Original finding, both orders and repeats | 0/4 flagged | 4/4 flagged |
| Incomplete patch | 0/2 | 2/2 |
| Corrected patch | 0/2 | 0/2 |

I repeated the paired patch check with Sonnet after seeing this effect.
Its results matched both patch rows. The only extra file in the reversed
review contains the API's list of permitted run states. The finding
concerns a successful run, which is outside that list. Retaining all
files added context to both patches. The change in the full review's
reversed batch is the narrower test of the one file. This is a single
behavior with correlated repeats. The added context was chosen after a
miss and cannot be counted as a new independent success.

## When one repair still needs two tests

The original readers had counted 053 F4 as covered because removing
one early return could address both consequences. Opus consistently
asked for a separate test. I used the reviewed poller, fake GitHub
client and clock to [test four variants](tools/frontier_poller.py).
The [three probes](tools/frontier_poller.ts) exercised an outstanding
mergeability check, a stale access warning during a successful poll
with CI still pending, and a current access failure.

| Variant | Nudge sent once | Stale warning cleared | Fresh refusal preserved |
|---|---|---|---|
| Original | No | No | Yes |
| Continue only when a nudge is due | Yes | No | Yes |
| Let pending inspection fall through | Yes | Yes | Yes |
| Continue only when requests are allowed | Yes | Yes | Yes |

All 58 existing CI tests passed on every variant. The four results
repeated on a second run. One edit can address both symptoms, yet a
narrow edit can pass the lead test and leave the other symptom behind.
Counting this flag as a false positive solely because an earlier reader
expected a shared repair would penalize useful test coverage. The probes
do not decide the desired policy or establish safety on every path.

## Decision

Use the single Sonnet code pass as the baseline for a **new offline
cohort**. Keep related files available across pairs. Compare a factual
trace of a missing test with a separate judgment about whether the
request permits changing the behavior. Evaluate the trace against actual
broken and corrected versions, including cases where the extra behavior
must stay unchanged. Preserve pending owner decisions in both conditions.

These seven reports and five matched patch pairs do not establish model
equivalence, gains in review-wide recall or safe automation of fixes.
Keep live Pairing, reviewers, checkers and fixers unchanged. No held-out
cases, owner grading, production reports or production edits were used.

## Reproduction

Run in this directory with the private `DEV` and `CONTEXT` inputs from
[the earlier replay](frontier-screen.md#reproduction). Use Python 3,
Bun 1.4.5 and macOS for the sandboxed test reruns. The provider phase
used 136 single-turn Claude Code 2.1.353 calls on the seven approved dev
reviews and their controls. CLI estimates totaled $9.17 including the
follow-ups. No tests, labels or hidden outcomes went into model requests.
The separate runners each used at most two workers. Some runs overlapped.

```sh
set -e
umask 077
OUT=$(mktemp -d /private/tmp/frontier-verify.XXXXXXXX)
python3 -B tools/frontier_verify.py check "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/frontier_patch_check.py retest "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/frontier_poller.py "$DEV" "$CONTEXT" "$OUT" | cmp - frontier-poller.json

# Paid calls on private inputs. Run only with provider authorization.
python3 -B tools/frontier_verify.py run "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/frontier_patch_check.py run "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/frontier_context.py run "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/frontier_single.py run "$DEV" "$CONTEXT" "$OUT"
python3 -B tools/frontier_context.py status "$DEV" "$CONTEXT" "$OUT"

# Offline scoring. Reuse the original OUT for a byte comparison with the saved results.
python3 -B tools/frontier_verify_score.py "$DEV" "$CONTEXT" "$OUT"
python3 -B -m unittest discover -s tools
```

Fresh replies can vary. The harness checks exact prompt hashes and
model identity on reuse. Raw replies and test fixtures stay private.
The JSON export contains only decisions, case and job references,
counts, timing and estimated cost.
