# Can Pairing also find repeats within one reviewer's list?

2026-12-17 · [Earlier blind comparison](decision-study.md) · [Trial data](pairing-trial.json) · [Prompt and scorer](tools/pairing_trial.py)

**Use the existing Pairing call to propose links in a shadow trial. Keep the checks
separate.** Adding a second list of links found seven of eight known cross-tier
conflicts, close to Terra's eight on the first pass and seven on reversal. It also
linked findings that require different work. Neither a link nor a second account
from the same reviewer should grant corroboration or permission to edit.

## What was changed

Tempest `8db0553` and Accelerate `9e43711` append focused findings to the Codex
reviewer's list. Pairing identifies one-to-one matches **across** the two reviewers.
It does not compare Codex's general findings against its own focused pass.
Pairing happens before the checker decides Fix versus Ask first, so it cannot see
which findings will later disagree.

I kept the existing cross-reviewer instruction and added a separate `overlaps` array
for links between general and focused Codex entries. The prompt names the focused
keys, asks whether one minimal repair resolves both claims without a residual failure,
and excludes uncertain, partial and ambiguous matches. A finding can have one
independent match and one overlap. The scorer rejects nonexistent keys, reversed
roles and ambiguous endpoints. No predicted links were applied to a product.

## What the saved reports can measure

The [earlier 98 pairs](repair-decisions.json) came from 51 reports. One had an empty
reviewer list and production would skip Pairing. This leaves 97 previously judged
pairs in 50 reports from 13 dev PRs. The omitted same-tier pair was disputed.
These reports were selected for known overlaps. They do not measure prevalence.

Saved reports preserve the lead description of a corroborated finding. They do not
store both original accounts. I reconstructed 1,640 list entries from 1,394 findings,
putting the same lead text on both sides for 246 corroborated findings. Reviewer and
focused counts matched. I shuffled each list deterministically, kept it identical
between prompts, and included only title, path, line and failure scenario. No tiers,
checker answers, known pairs or judgement labels went to Pairing.

Mirroring makes the cross-reviewer task easier and sometimes changes which wording
represents Codex. Those 246 matches are an input consistency check. **This is not a
measurement of end-to-end recall or of original reviewer pairing accuracy.** Four of
the eight known conflicts had a mirrored member. The extended prompt detected all four
of those and three of the four with neither member mirrored.

## What matched

| Previously judged set | Pairs | Both judges said same repair | Extended Pairing found | Terra first / reverse found |
|---|---:|---:|---:|---:|
| Fix and Ask first, same line | 32 | 8 | 7 | 8 / 7 |
| Fix and Ask first, one to three lines apart | 26 | 0 | 0 | 0 / 0 |
| Same tier, selected for title similarity | 39 | 32 | 32 | 31 / 31 |

The two right columns count links among the agreed shared repairs. All three methods
avoided links to the other 24 same-line and all 26 nearby-line controls. Both extended
Pairing and reversed Terra missed review-106 P2, where two descriptions concern the
same final redaction step. Within the 39 same-tier controls, extended Pairing also
linked one partial and four disputed pairs. Terra linked four disputed pairs on the
first pass and three on reversal. Review-044 F2 and F5 in the Fable arm illustrate
the partial match. Restoring a wait budget and losing queue position overlap, but
the second effect can still matter after a budget fix.

The baseline matched all 246 mirrored entries. Extended Pairing retained 245
identical matches. In review-128 it paired the other reviewer's account with Codex
F3 instead of F1 and separately linked F1 to F3. Both code readers considered F1
and F3 one repair. Even that switch could change which evidence or location leads.
A link must not silently transfer a check or owner decision to a different entry.

## What happens outside the labelled candidates

Extended Pairing proposed 168 links. Of these, 44 had earlier judgements.
I sent all other 124 in 17 new packets to Claude Opus 5.5 high and GPT-6.2 Astra
medium for the same independent repair comparison with the request and both code
snapshots. They saw neither the proposed verdict nor the tiers. Both readers called
105 of the new pairs the same repair and six partial. They disagreed on 13.
The Claude estimate for this additional judging was $4.96. The original and new
judgements combined give the following breakdown.

| Where the two entries ended up | Links | Both said same | Both said partial | Disputed |
|---|---:|---:|---:|---:|
| Both Fix | 41 | 37 | 2 | 2 |
| Both Ask first | 42 | 34 | 1 | 7 |
| Fix and Ask first | 9 | 7 | 0 | 2 |
| At least one withheld | 59 | 50 | 3 | 6 |
| Other pairs involving Follow-ups | 17 | 16 | 1 | 0 |
| Total | 168 | 144 | 7 | 17 |

The two extra Fix/Ask links were both in review-093 and outside the three-line
window. The readers disagreed on both. They are included here but excluded from
the comparison with Terra, which was never asked to classify them. The judges
agreed on the same repair for 144 of 168 proposals (86%). This does not measure
how many true duplicates the model failed to propose outside the original controls.

Of 994 findings with saved checker answers, 107 proposed pairs had answers for
both members. Readers agreed on the same repair for 94 of those pairs. Even if
those 94 checks were redundant, eliminating one per pair would remove about
9.5% of answered entries on this selected sample. This is a retrospective estimate,
not a measured saving in calls, tokens or time. Reviewers work in batches and a
merged finding could change eligibility or consume a slot freed under a cap.

For example, in review-053 F2 and F16 of the second 6.3 run, both accounts
describe ordinary log text blocking a retry. F2 also covers a separate check
when a rerun fails. Changing only the first check misses the ledger entry.
Both readers called the link partial. Both descriptions match the same recorded
required index, so counting indices alone would miss the lost obligation.

### What a premature merge could cost

As a stress test, I held the downstream decisions fixed and deleted one member
of every proposed overlap. The [scorer](tools/pairing_trial.py) uses frozen named
claim matches and counts each required index once per report. It gives no credit
for matching a line alone.

| Simulated policy | Required shown | Required in Fix |
|---|---:|---:|
| Keep both | 38 | 20 |
| Drop every focused member | 37 | 20 |
| Drop every general member | 38 | 20 |

The lost match is review-050 F4, the only visible account of a required trust
issue in that report. Its partner F11 was withheld. The readers agreed that
both need the same repair. Correct identification alone therefore cannot decide
which finding to keep. These are report-level counts on overlapping PRs with
unchanged decisions. Dropping general entries did not lose a recorded index in
this test, but the partial matches make that policy unsafe too.

### Next implementation boundary

Keep the existing cross-reviewer matches and the general/focused links as separate
relations. Retain source identities through sorting. After normal checks, measure
same-tier grouping and cross-tier warnings independently. Do not expose a withheld
claim, count a same-reviewer overlap as corroboration, or let a link resolve either
decision. Before changing what the checker receives, capture the original two lists
in an isolated dev run and compare against a matched baseline using both accounts.
Check required recall, partial failures, actual batch counts, and whether an agent
acts on a disputed repair. The present experiment did not run repairs.

## Time and cost

Both arms used Claude Opus 5.5 high on all reports to isolate prompt effects.
Production chooses the first reviewer, which can differ. Each prompt was sent once
per report, alternating which was submitted first, with up to four CLI processes
active. Wall time includes CLI startup and contention.

| Pairing | Calls | Median | Slowest | Claude estimate |
|---|---:|---:|---:|---:|
| Existing | 50 | 2.56 s | 6.29 s | $3.66 |
| Extended | 50 | 5.87 s | 10.44 s | $4.15 |

The median paired increase was 3.03 seconds. The extended request took longer on
49 of 50 reports. Terra's earlier 7.1-second median measured a **packet** of supplied
pairs, sometimes from several reports. It received evidence in addition to the text
Pairing sees. A post-check screen can skip reviews without candidates. These numbers
cannot identify which approach is faster or cheaper per typical review. There is no
Codex dollar estimate.

## Reproduction

Run the following from this directory with a private run root outside the checkout.
It must contain dev.json with only dev cases. REPO points to the private evaluation
clone. No held-out case or new discovery run was used.

1. Run `python3 -B tools/pairing_trial.py "$RUN" --prepare`. The baseline prompt
   follows Tempest's `pairing_prompt` in `change_review/prompt.rs`. The two arms
   differ only in the within-reviewer instruction and output schema.
2. Run each numbered text packet in pairing-trial from its empty directory with
   Claude Opus 5.5 high, no tools, no MCP, safe mode and no session persistence.
   Save the CLI JSON and elapsed wall seconds beside each packet, replacing .txt
   with .out and .seconds. These calls use the configured account.
3. Run `python3 -B tools/prepare_judging.py "$RUN" "$REPO" overlaps`. Judge the new
   pairs like the [earlier comparison](decision-study.md#reproduction-and-cost),
   from the isolated snapshots in judge-overlaps.
4. With those outputs available, `python3 -B tools/pairing_trial.py "$RUN" | cmp - pairing-trial.json`
   checks the saved measurements. The offline tests need only this checkout.
