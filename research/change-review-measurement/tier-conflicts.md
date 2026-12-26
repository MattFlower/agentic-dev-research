# When the same repair appears in Fix and Ask first

2026-12-17 · [Measurement report](report.md) · [Earlier grouping study](live-results.md#recovery-and-duplication) · [Results of the blind comparison](decision-study.md)

**Investigate conflicting instructions before trying to shorten the review.** An agent can
act on a Fix before the owner sees the same repair under Ask first. Combining titles for
display would leave that problem in the instructions sent to the agent.

## What happens today

Tempest at `d65b477` appends focused findings to the Codex list before pairing the two
reviewers' lists (`change_review/mod.rs`, lines 1311 and 1345). Pairing in `decide.rs`
is one-to-one across lists. Two Codex accounts of a problem can survive even when one
also matches the other reviewer. Both can then receive separate checks and placements.
Re-review tracks prior findings by identity, so it can carry both forward.

I inspected two rounds of the Tempest shadow trial implementation locally. In round one,
the [existing grouping rule](tools/screen.py) found a duplicate Fix and a duplicate Ask
first. The latter remained two Ask entries on re-review. A third pair described the same
lost decision during a race. One check attributed it to a new edit and the other to a new
route through older code. The titles shared only two substantive tokens. Removing the
same-tier restriction alone still missed it. These observations motivated the screen below.
Neither round is included in its counts.

## How often is there something to check?

The [offline screen](tools/tier_conflicts.py) looks for a Fix and an Ask first on the
same file and positive line number. Both credit Codex and exactly one has the focused
flag. It includes entries corroborated by another reviewer. No title match is required.
Run `python3 -B tools/tier_conflicts.py` here to print counts and all candidate IDs.
It needs only the checked-in dev reports and makes no model calls.

| Observation | Count |
|---|---:|
| Reports with candidates | 23 of 119 |
| Distinct PRs with candidates across seven runs or configurations | 11 of 17 |
| Candidate pairs | 32 |
| Pairs with only one possible cross-tier partner for each finding at that line | 28 |
| Pairs with at least one corroborated finding | 14 |
| Pairs passing the earlier title threshold when tier is ignored | 6 |

The Ask entry cited stated intent in 17 pairs, a reading of the request in eight,
a new path to older code in five and the line-location rule in two. Both checks can
agree on cause and still produce different instructions. The Terra trial looks only at
Follow-ups, so it would see none of these pairs.

**These are candidates, not 32 verified duplicates.** The same 17 PRs recur across
configurations. One finding can appear in multiple pairs. Different line numbers or
two focused findings fall outside the screen. A focused flag describes a final finding
and can survive cross-reviewer pairing. The scan cannot recover every original claim.

Three examples show why matching by location alone would be unsafe.

| Saved report | Findings | What to distinguish |
|---|---|---|
| [review-128](data/models/codex-6.3+gemini-4-carbon-high/reports/review-128.1.json) | F1 Fix, F3 Ask | Both describe a late lookup failure reactivating the same deferred draft. Both checks attribute it to the change. Only one account has corroboration to overcome the location rule. |
| [review-053](data/models/opus-xhigh+codex-6.2-run2/reports/review-053.1.json) | F22 Fix, F25 Ask | Both describe a rejected rerun leaving a claim pending. One also covers a 403 affecting repository access. A shared repair may leave part of that claim unresolved. |
| [review-050](data/models/opus-xhigh+codex-6.2/reports/review-050.1.json) | F3 Fix, F5 Ask | Redacting a path and ensuring an event survives interruption require different edits. Keep both instructions. |

## Can we reuse the saved judgements?

Of the 32 cross-tier pairs, 12 have matching individual verdicts, 19 have different
verdicts and one has an unknown verdict. Only one pair shares a recorded defect index,
the rerun example above. Neither a matching verdict nor a shared index establishes that
one edit resolves both claims. The matching counts come from the frozen labels using
the file and title lookup in [claim_audit.py](tools/claim_audit.py).

I prepared 98 pairs across 13 dev PRs for independent assessment. The comparison mixes
the 32 exact-line pairs with all 26 otherwise eligible pairs one to three lines apart
and the 40 same-tier pairs from the prior study. Three lines is an exploratory window
to test sensitivity to the line anchor. The same-tier pairs were selected for similar
titles and cannot estimate how often arbitrary claims coincide. None of the three
groups has an assumed answer.

The [packet builder](tools/prepare_judging.py) shuffles pairs and which claim goes
first. Readers see the request, base and head snapshots, both titles, locations,
failure scenarios and evidence. The packet omits reviewer names, tiers, checker
answers, recorded defect summaries and earlier judgements. The key stays outside
the snapshots. I verified all 98 pairs in 17 local packets. The subsequent
[blind comparison](decision-study.md) found eight shared repairs in the 32 same-line
conflicts and none confirmed in the nearby-line group.

To reproduce, use a fresh private run directory containing `dev.json` with the dev
cases only, and the local evaluation clone as REPO. Keep both outside this checkout.

```sh
python3 -B tools/prepare_judging.py "$RUN" "$REPO" repairs
python3 -B -m unittest discover -s tools
```

## Experiment plan

1. **Label repair equivalence.** Give two independent readers the claims, evidence, request
   and code with tiers and reviewer identities hidden. Ask whether the same minimal edit
   resolves both triggers and outcomes. Record same, partial, distinct, invalid or unknown.
   Preserve disagreements. Count a confirmed match only when both readers say same and
   identify compatible repairs. Report the three groups separately. Compare exact-line
   and title screening with the confirmed pairs in that sample before choosing a rule.
2. **Compare three policies on identical inputs.** Replay current behaviour, display-only
   links, and a joint check for likely conflicts after normal settlement. For the joint
   check, require a specific shared repair and evidence for any difference in cause, intent
   or scope. If the repair is the same and permission remains disputed, simulate asking the
   owner once before any edit. Keep distinct, partial and uncertain pairs separately
   visible. Preserve both IDs, sources, evidence and decision history. Two passes by the
   same reviewer must never create corroboration.
3. **Check the action actually taken.** Inspect the fix agent's proposed work and replay a
   second round. Count conflicting automatic edits prevented, required fixes unnecessarily
   delayed, distinct defects lost, repeated questions, reappearing resolved findings,
   extra calls and latency. Count repairs once per PR. Compare the same-tier grouping
   separately. Validate on unrelated changes before changing visible behaviour.

No production grouping, tier change or extra checker call follows from this screen.
