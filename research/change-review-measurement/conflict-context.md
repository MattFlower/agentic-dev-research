# Can nearby code distinguish a duplicate from a partial repair?

2026-12-18 · [Previous experiment](pairing-after-check.md) · [Results by pair](conflict-context.json) · [Experiment code](tools/conflict_context.py)

**Preserve both reviewers' scenarios through Pairing before trying to remove
duplicates.** A lead account can accurately describe the shared problem
while leaving out a second trigger. A later check of the displayed findings
cannot reliably recover it, even with the relevant code. This changes how
I interpret the [earlier Terra failure](pairing-after-check.md#can-terra-reject-incomplete-repairs).

## What went missing

Tempest `5203e33` asks Pairing about a common failure mechanism. It allows
one partner per finding. In `change_review/decide.rs::report_one`, the
reported severity, location, title and scenario come from one lead account.
A quotation can come from another. Both reviewers get credit. The requirement
for collapsing repair instructions is stronger. A narrow fix for either
finding needs to resolve everything the other one claims.

I gave two readers the original independent accounts of all eight visible
cross-reviewer matches on the [two captured reviews](pairing-after-check.md#original-reviewer-lists).
Claude Opus 5.5 high and GPT-6.2 Astra medium saw the request, base and
reviewed code without the tiers, partner selection rationale or each other's
answers. Both identified the same five shared repairs and the same three
partial matches. All three partial matches occurred on review-053.

| Original pair | Displayed lead | What a narrower correction leaves unresolved |
|---|---|---|
| A3/B2 | A3, Fix F2 | Handling a rejected request cannot recover a claim recorded just before a crash prevented sending it. |
| A7/B10 | A7, Ask first F16 | Keeping a pending check red still allows a separate path to clear a missing check. |
| A8/B13 | A8, Ask first F17 | Skipping repeated inspection during a pause can still leave repeated requests during an outstanding rerun. |

The first two leads omitted the extra scenario. The third retained it.
These are observations about what survived into the displayed account.
They do not establish that a real patch failed, or that either extra trigger
would independently pass the checker.

## A controlled comparison on the pending check

The earlier separate pass proposed linking Codex's general B10 and focused
B27. B10 explicitly covered an empty check list. After pairing with A7,
the displayed account covered the pending case. B27 also described only a
pending check. The earlier text filter therefore judged different material
from the two readers who assessed the original Codex claims.

I compared three inputs under identical instructions. For each I repeated
the test with packet order and sides reversed. The code condition included
the same numbered lines from the reviewed revision, up to 60 lines on
each side of every cited line in the packet. The text condition omitted
only those excerpts. No tools or repository access were available to Terra.

| B10/B27 input | Text, both orders | With code, both orders |
|---|---|---|
| Displayed findings | Same | Same |
| Original Codex scenarios | Partial | Partial |
| Displayed findings plus the original scenario | Partial | Partial |

For the third comparison the only change in this packet was appending
B10's original scenario to the lead. The title, evidence, locations and
other pairs stayed fixed. Both code answers identified the missing case.
This is a useful regression example. It is a single case selected because
it failed before. The seven visible pairs on these two reviews include
three shared repairs. Terra still missed some of those, including B3/B17
in every condition.

## Does code improve Fix/Ask warnings?

I applied the same prompt to the [98 earlier pairs](decision-study.md).
Each pair received a decision with and without code in both orders.
I then isolated the same-line conflicts into 23 packets, one per report,
keeping the first orientation. That version better resembles a real call.
Only a `same` answer counts as a warning. Disputes remain in the sample.

| Same-line Fix/Ask pairs | Text warnings matching the eight shared repairs | With code | Warnings on the other 24, either method |
|---|---:|---:|---:|
| Mixed reports, first order | 5 | 7 | 0 |
| Mixed reports, reversed | 6 | 6 | 0 |
| Mixed reports, required in both orders | 4 | 6 | 0 |
| One report per call | 7 | 6 | 0 |

The eight represent seven PRs. In the per-report comparison, text covered
six PRs and code five. Both missed review-106 P2. Adding code also missed
review-070 P1, one of the two pairs with [disputed permission to fix](decision-study.md#what-happens-if-a-checker-sees-both-claims).
Median time per report was 5.63 seconds with text and 5.61 with code.
Calls ran concurrently. The small difference does not establish equal cost.

Neither method flagged any of the 26 nearby-line Fix/Ask pairs. On the 40
same-tier examples selected by title, requiring both orders retained 22
of 32 agreed repairs plus two disputed pairs with text, or 26 plus one
disputed pair with code. These selected cases cannot estimate precision on
unfiltered production reports.

Seven additional dev PRs from the earlier Terra trial yielded one exact
conflict and one nearby control, both on review-069. Both readers identified
a shared repair for the answered question still appearing in a digest and
separate work for the two review status issues. Both Terra conditions
agreed in both orders. This is a small transfer check. There are still no
new positive examples of a conflict caused by a new path into older code.

## Would a stricter Pairing prompt fix this?

I replayed the two original reviewer lists twice each with the production
prompt, a requirement that either narrow repair cover both claims, and the
same requirement with a separate array describing residual work. Opus 5.5
high saw exactly the same reviewer lists and no code. The outputs agreed
across repeats on every originally visible pair. The residual array differed
on a withheld pair that is outside these counts.

| Per pass over both lists | Original shared pairs kept, of 5 | Original partial pairs linked, of 3 | New shared pairs | Median call |
|---|---:|---:|---:|---:|
| Production | 5 | 3 | 0 | 5.13 s |
| Strict | 4 | 0 | 1 | 8.93 s |
| Strict plus residual array | 4 | 0 | 1 | 11.66 s |

A7 switched from B10 to B27. Both readers independently confirmed A7/B27
as one repair. B10 remained independent with its additional scenario. This
substitution shows why comparing only the *number* of pairs hides changes
in what the reviewer corroborated.

Both stricter prompts dropped A9/B22. One account mentioned both a missing
reminder and an uncleared access warning. The other focused on the reminder.
Both readers found that removing the same early return and falling through
to the existing logic addressed both consequences. The model could instead
imagine moving only the reminder, leaving the warning unresolved. The code
readers' repair is plausible, though no patch was tested. Keep this as a
counterexample to requiring every conceivable narrow edit to work both ways.

I also gave Terra the eight original visible cross-reviewer pairs and the
new pair, using the same paired text and excerpt protocol. All three partial
matches were marked partial every time. Terra also marked A9/B22 and
A4/B6 partial every time. Requiring two `same` votes retained just two of
the five original shared repairs with either input. It accepted A7/B27
every time. These judgments are too conservative to veto corroboration.

## Decision and next experiment

The [checker replay](scenario-replay.md) subsequently tested preserving
the second scenario and asking for a separate explanation.

Keep the existing Pairing and tier decisions. Do not add a second code
reader for every candidate or automatically merge findings. The evidence
for a same-line conflict warning remains limited, and a warning alone
cannot recover information already lost when selecting a lead.

The next implementation worth testing is **a shadow comparison at the
point where independent accounts become one finding**. Retain both original
scenarios in memory for the experiment. Compare the existing checker input
with the same input plus the other scenario. Preserve the lead's severity,
source, evidence and reviewer count. Ask the checker to distinguish which
triggers are supported and which need independent checking. A second
reviewer's support for one trigger cannot establish support for the other.

Start with A3/B2 and A7/B10 for lost triggers, A8/B13 for a broader lead,
A9/B22 for a single repair with two consequences and A7/B27 for an alternate
partner. Measure supported triggers retained, new unsupported claims,
corroboration lost, changes to Fix/Ask and additional time on original
lists from unrelated dev PRs. This study never reran settlement, measured
required-defect recall, or changed either product. The two selected PRs
support regression tests only. The remaining archive lacks the second
account and cannot answer how often this occurs.

## Reproduction

Run from this directory using the private run directory from the
[original list capture](pairing-after-check.md#reproduction), a dev-only
`dev.json` and the corresponding evaluation clone. Use the original seven
[tier-transfer reports](second-opinion-models.md) under
`$RUN/tier-transfer/reports`. Keep raw materials and provider output private.

1. Prepare input packets with `python3 -B tools/conflict_context.py "$RUN"
   "$REPO" --prepare --folder NAME` for `context`, `isolated` and `supplement`.
   Use the [Terra CLI procedure](pairing-after-check.md#reproduction) for
   each directory in its own empty working directory. Save raw stdout as
   `.out`, stderr as `.log` and the parsed object with elapsed `seconds` as
   `.json`. Use GPT-6.1 Terra medium, read-only and shell tools disabled.
2. For each of `conflicts` and `corroborations`, run `python3 -B
   tools/prepare_judging.py "$RUN" "$REPO" MODE` and use the
   [blind procedure](decision-study.md#reproduction-and-cost) on each packet.
   The new readers judged two transfer and eight original cross-reviewer
   pairs. The earlier reader decisions supply the other labels.
3. Prepare `--folder policy`. Run only `compare/policy-*.txt` following the
   [Opus procedure](pairing-after-check.md#reproduction) in `compare/empty`.
   Per case, the numbered files run baseline, strict, residual, residual,
   strict, baseline, with up to two calls in flight. Claude estimated $0.63
   total across these twelve calls. The CLI did not give a comparable Terra
   price.
4. Prepare and judge `alternatives` as in step 2 for newly proposed partners.
   Then prepare `--folder cross` and use the Terra procedure as in step 1.
   In all there were 154 Terra calls. Results include repeated measurements
   of the same claims. The commands below check the saved runs. A new run
   can produce different decisions, partners and timings.

```sh
python3 -B tools/conflict_context.py "$RUN" "$REPO" | cmp - conflict-context.json
python3 -B -m unittest discover -s tools
```
