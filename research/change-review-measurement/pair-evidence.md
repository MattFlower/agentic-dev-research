# A new regression test for one finding may already be in the review

2026-12-20 · [Plan](pair-evidence-plan.md) · [Previous repair experiment](reason-transfer.md)

**No new repair comparison qualified on the three additional requests.**
Two reviewers can describe the same test in different words. Both
natural pairs in this pilot did that. A controlled swap also showed why
a test that is missing from one finding can still be part of the work
already assigned to the fixer.

## Three fresh development reviews

Tempest `ba2eeb97` ran full reviews on three isolated changes with
Claude Opus 5.5 high and Codex 6.2 Astra medium, including the focused
pass. Each is a different request from the seven earlier captures.
The selection includes two changes labeled clean. The sample is too
small and deliberately selected to estimate a production rate.

| Dev request | Accepted pairs | Eligible Fix pairs | Pending owner decisions | Additional in both orders |
|---|---:|---:|---:|---:|
| 050 | 2 | 2 | 3 | 0 |
| 111 | 0 | 0 | 1 | — |
| 115 | 0 | 0 | 0 | — |

[The audit](tools/pair_evidence.py) used the original reviewer slots
and final settled IDs. It checked the lead against the finding and
compared every supplied source byte with the original development
commit. It kept only verified results from the two explicit orders
of the [joint prompt](tools/frontier_verify.py). All four Sonnet 5.5
high answers classified the second account as covered, with an exact
quotation from the named source. The two empty captures required
no verification calls. [Counts and timing](pair-evidence-results.json)
include all three requests.

The clean cases exercised two different paths. In one, only one
reviewer had findings. In the other the pairing step ran and found
no matches. That report had an unpaired Fix. These outcomes measure
how often this experiment had input. They say nothing about the
correctness of that Fix. The defect case's default grade was based
on line proximity alone. Neither the grade nor agreement with the
lead is independent evidence of a successful repair.

## Swapping the secondary accounts

After inspecting the natural results I added a [separate control](pair-evidence-control.json).
The two Fix leads describe interruptions at different points. Each
has a matching secondary account at its own line. Keeping both leads,
the request and source fixed, I exchanged just the secondary accounts
in memory. This intentionally creates incorrect pairings. The original
captures and the two real Fix assignments stay intact.

| Input | Covered | Additional with exact quote | Uncertain |
|---|---:|---:|---:|
| Original assignments, both orders | 4 | 0 | 0 |
| Exchanged accounts, both orders | 0 | 3 | 1 |

One exchanged account received an additional verdict twice. The second
received it once. Both scenarios were already assigned to another Fix
by construction. The verifier correctly noticed differences between
the accounts in three comparisons. Counting those votes as new work
would overstate the benefit. This is a control on two findings in a
single review. It supplies no estimate of natural pairing errors.

## Implication for a repair trial

Keep the evidence separate from reviewer credit and permissions.
Compare the next eligible repair against **the full set of assigned
Fix findings**, keeping all pending decisions fixed across arms.
Measure a benefit only when a behavioral check fails on the ordinary
repair and passes with the additional evidence, with existing checks
and scope preserved. An additional verdict is a reason to run the
experiment. It is insufficient to count a newly repaired behavior.

The four Sonnet calls cost an estimated $0.77 in CLI usage ($0.37
natural and $0.40 control). This excludes the three full reviews,
whose combined subscription cost was unavailable. No repair model
was called. No held-out inputs were used.

## What the offline evaluator preserved

The standalone Tempest example at `15296005` reads a report, dev pair
capture and matching snapshot. It exports the original accounts,
owner decisions and a verifier job, then ingests a saved reply bound
to that context. The three comparison arms keep the proposal and
its explanation separate. The example makes no model calls.

[An independent replay](tools/pair_evidence_replay.py) compared the
two job orders to the research inputs, checked every paired account
and all four pending decisions, and reimported the two saved answer
sets. The [result](pair-evidence-replay.json) includes two deliberately
planted additional verdicts, one per order. Each attached to the
intended final finding and produced the correct three variants. These
planted answers test the mechanics and receive no repair credit.

The initial build accepted duplicate verdict fields and old results
after a pending decision changed, and allowed overwrites. An interim
build changed permissions on an existing directory. All four failures
were reproduced on disposable files and corrected before the final
replay. The final binary rejected 23 inputs or operations as expected.

- Two reviews with no visible pairs could be extracted and produced
  no verifier job.
- For each nonempty order, nine checks covered stale job and snapshot
  identifiers, duplicate and missing answers, an incorrect quote,
  repeated fields in structured and raw JSON, altered pending context
  and a pre-existing output file.
- All three reviews refused a nonprivate output directory without
  changing its permissions.

All 13 original files remained byte-identical, including the grades.
The test did not observe requests, complete source files or original
failure scenarios in the binary's output streams.

## Reproduction

Use a private development-only case file `DEV`, a local Limitless
checkout `REPO` with the original commits, and the Tempest
`review_eval` and `pair_evidence` binaries as `REVIEW` and `PAIRS`.
Run from this directory on macOS with absolute paths. Choose a
private working directory outside the repositories. Use the
original private `fresh` and `answers` directories for exact replay.
The following first block is only for new collection. It makes
paid requests with private data and needs provider authorization.
Fresh captures can differ and invalidate the two-pair control.

```sh
set -eu
umask 077
RUN=$(mktemp -d /private/tmp/pair-evidence.XXXXXXXX)
mkdir "$RUN/answers"
"$REVIEW" --cases "$DEV" --split dev --ids review-050,review-111,review-115 \
  --repo "$REPO" --agent claude --agent codex --capture-pairs --jobs 2 --out "$RUN/fresh"
python3 -B tools/pair_evidence.py verify "$DEV" "$REPO" "$RUN/fresh" "$RUN/answers"
python3 -B tools/pair_evidence.py verify --control "$DEV" "$REPO" "$RUN/fresh" "$RUN/answers"
```

These commands use only saved replies. The integration check is
specific to the recorded outcomes and expects both natural pairs
to have been covered. All four replies wrapped their JSON in Markdown
fences. The research parser accepts a single enclosing fence, checks
for duplicate keys and passes structured answers to Tempest. Pasting
the original fenced text directly into a strict JSON parser fails.
The research runner hashes its own prompt.
The Rust binary serializes JSON differently. The integration check
compares the instruction text, ordered account mapping and decoded
payload before wrapping answers for offline replay. The saved answers
come from the research runner. The Rust importer runs offline.

```sh
set -eo pipefail
python3 -B tools/pair_evidence.py grade "$DEV" "$REPO" "$RUN/fresh" "$RUN/answers" | cmp - pair-evidence-results.json
python3 -B tools/pair_evidence.py grade --control "$DEV" "$REPO" "$RUN/fresh" "$RUN/answers" | cmp - pair-evidence-control.json
python3 -B tools/pair_evidence_replay.py "$PAIRS" "$DEV" "$RUN/fresh" "$REPO" "$RUN/answers" | cmp - pair-evidence-replay.json
python3 -B -m unittest discover -s tools
```
