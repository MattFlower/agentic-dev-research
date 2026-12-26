# What reaches the fixer, and what the evaluator credits

2026-12-19 · [Plan](handoff-plan.md) · [Previous repairs](repair-stress.md) · [Reproduction](handoff-reproduction.md)

**Implement evidence reporting in Tempest's offline evaluator first. Keep
the live handoff unchanged.** Tempest gave the three fresh dev reviews
credit for all three required defects under Fix. One of those credits
came from a different defect five lines away. After receiving every Fix
finding on that review, eight out of eight repairs corrected the reported
problem and still failed the required behavior.

## A repeatable false credit

In Limitless review-093 the required defect concerns the failure marker.
With forced color, Bun 1.4.5 prints a red ✗. Stripping ANSI control
sequences leaves ✗, while the extractor looks for the literal text
`(fail)` or `not ok`. The required defect is recorded on lines 15–17.

Both fresh Fix findings described losing failure names when clipping
long text. F2 points at line 22. The evaluator accepts a location within
five lines of the recorded range when no exact claim label exists. This
gave F2 credit for the marker. The same fallback had credited F5 for
clipping in the archived review. See the matches for the
[fresh](credit-fresh.json) and [archived](credit-archive.json) reports.

I generated a real failing Bun test under `FORCE_COLOR=1` and captured
its output privately. A positive control recognizing ✗ recovered the
name and diagnostic while still failing the clipping checks. Then Terra
medium and Sonnet high each made four attempts using both fresh Fix
findings and the same-file Ask first restrictions. All eight passed
capture and presentation clipping, compilation, five focused tests and
the tail and short-output guards. **Zero of eight recognized the
colored failure.** There were seven distinct edited files.
[Recorded outcomes](handoff-coverage.json) · [Probe](tools/handoff_coverage.py)

This is one proven mismatch. A location match can also be accurate.
The quota finding identified the right check and billing types. Every
applied quota edit fixed utilization, though some broke a separate
budget check. On review-119 the finding described a
missing event index. The recorded defect mentions both event and
invocation indexes. All 16 attempts using the real finding produced the
same patch. SQLite used an index for deleting events and still scanned
the child table for invocation deletion. All preserved the cascade.
Record the partial coverage while keeping the agent's permission
limited to the reported issue. [SQLite results](handoff-indexes.json)

## What the native grader knows

I compiled a [Rust example](tools/credit_probe.rs) against Tempest
`5203e33` in a disposable checkout. It calls the existing `eval::is_defect`,
classifies how credit was obtained and checks its totals against
`eval::grade` for every report. Each required defect counts once per
column. A named match requires a recorded title and file mapping to that
defect. A location-only match has no such supporting claim at that level.
These categories indicate evidence for the match. Neither verifies a repair.

| Sample | Required | Level | Named | Location only | Missed |
|---|---:|---|---:|---:|---:|
| 17 archived reviews | 16 | Fix | 5 | 1 | 10 |
| | 16 | Fix or Ask | 10 | 1 | 5 |
| | 16 | Anywhere | 13 | 1 | 2 |
| 3 fresh reviews | 3 | Fix | 0 | 3 | 0 |
| | 3 | Fix or Ask | 0 | 3 | 0 |
| | 3 | Anywhere | 0 | 3 | 0 |

The samples overlap on review-093. Fresh wording often lacks a title
label. Counting only named matches as recall would make recognition of
the same defect depend on old wording. Preserve the historical columns
and show the evidence split alongside them. A missing label is unknown.

## Can a second account make the repair more complete?

The [controlled trial](handoff.json) made 192 proposals across eight
cases. It used two repeats per model per input, yielding 76 distinct
edited files. A clean replay of the saved proposals on rebuilt snapshots
matched the score file byte for byte. The original Limitless cases use
the raw second reviewer scenario, without an additional checker call.
The historical Accelerate comparison and the three new requests use
constructed scenarios. The controlled question is whether a fixer can
act on a given scenario. How often Pairing supplies one is separate.

| Input | Both behaviors verified | Incomplete | Regression | No edit | Unscored | Both on fresh requests |
|---|---:|---:|---:|---:|---:|---:|
| Lead | 8 | 22 | 0 | 2 | 0 | 2/12 |
| Related scenario | 15 | 16 | 1 | 0 | 0 | 8/12 |
| Misleading scenario | 9 | 23 | 0 | 0 | 0 | 2/12 |
| Lead with retrieved code | 7 | 22 | 1 | 2 | 0 | 2/12 |
| Related scenario with retrieved code | 16 | 14 | 0 | 0 | 2 | 8/12 |
| Misleading scenario with retrieved code | 8 | 24 | 0 | 0 | 0 | 1/12 |

All groups received the request. The added instruction treats the second
account as an unverified regression scenario. [Retrieval](tools/handoff.py)
ranks overlapping 14-line windows by shared words weighted by their
rarity. It returns up to three snippets from distinct production files,
at most 1,000 characters each. It uses the lead and any extra claim.
Tests, labels, expected outputs and future revisions stay out of the
index. The Accelerate corpus is restricted to adjacent validation helpers.

The primary checks passed on every applied patch. The related scenario
without context lost the output tail once. Context on the lead alone
introduced a digest regression. Misleading inputs caused no observed
guard failures here. These are selected cases with correlated repeats.
The two unscored outputs were status wording outside the narrow grammar.

The related scenario with context passed the pooled controlled criteria.
Terra improved two fresh requests and Sonnet improved only one. Retrieval
added **zero** complete repairs on the fresh requests over the paired
instruction alone. It therefore failed the separate requirement for
adding retrieval. More importantly, the extra work was often unavailable
or unauthorized in real reports.

### What actual Pairing supplied

* **Quota, 045.** Both accounts of Fix F1 describe the same reserve check.
  Clearing earlier alerts appeared separately in Ask first F5 and F7.
  A controlled trial can reward doing both, while a real fixer must
  preserve the pending owner decision.
* **Clipping, 093.** Both accounts of F1 already described both cuts.
  None of the 16 real F1 attempts missed either cut. The colored marker
  is a different defect.
* **Indexes, 119.** Fix F2 was unpaired. All four gains from supplying
  the extra index scenario in each related arm required information
  that Pairing did not supply. The event index itself was fixed in
  every attempt on the actual finding.

These three facts rule out interpreting 8/12 as live coverage. On the
[32 actual F1 attempts](handoff-actual.json), the two regressions came
from the same quota patch in lead-only treatments with and without
context. It bypassed a zero spending budget while fixing utilization.
No paired treatment did so, but the result did not replicate.

In a [separate 80-attempt comparison](handoff-boundary.json), I kept
five real Fix findings and nearby Ask first decisions fixed and added
one instruction to verify a neighboring input that must remain unchanged.
Both versions verified 36/40 in scope, returned four empty digest edits
and had zero regressions. The status case scores the actual terminal
state finding here. It excludes the extra wording goal of the controlled
experiment. The scope rule is defined in [the scorer](tools/handoff_actual.py).
No reviewer, owner or model graded the repairs.

## What carries over to everyday use

Terra medium and Sonnet high each received 164 single-turn repair
requests. The harness applied and tested 316 edits. Twelve requests
produced no applicable edit. The models could edit one file and had no
tools or test feedback. These results cannot establish how Opus 5.5 or
Neon would perform in an interactive session. The location-credit error
can be reproduced from the saved review before any fixer runs.

For a change to the live handoff, compare current and proposed inputs
within Opus 5.5 and within Neon, using the same snapshots, tool access
and test budget. Measure the required repair, unrelated regressions and
respect for Ask first separately. Keep both as baselines. Any claim of
equivalent quality needs a predefined tolerance and enough independent
cases to rule out a meaningful loss. Repeated attempts on the same
defect cannot establish that.

Evaluate local reviewers separately by holding the rest of the review
pipeline fixed and measuring missed defects and false alarms before
any repair. A local model's ability to implement a fix is a different
question.

## Tempest implementation brief

1. **Make review credit inspectable.** In `change_review/eval.rs` account
   for each required defect under Fix, shown and reported. Retain existing
   totals. At each level prefer a named claim over a location fallback,
   count once and include matching finding IDs and the basis for each.
   Expose these counts in `examples/review_eval.rs` and `summary.json`,
   including `--grade-only`. Keep repeats separate. Missing reports must
   be visible as missing coverage. Do not infer that an unlabeled claim
   is wrong. The saved tables above are regression fixtures. Test a
   named match in Ask with a nearby Fix for the same defect. It must
   count as location-only at Fix and named at both broader levels.
   Also test two nearby Fix findings counting once, and an explicit
   title label for a different defect blocking location credit.
   Reuse the grader's existing match logic in all paths.
2. **Keep executable outcomes separate.** The offline harness can consume
   case, repeat, report and finding IDs alongside the defect index.
   Report a baseline failure, a passing positive control, the actual
   post-repair result, unrelated regressions and missing evidence as
   separate facts. Distinguish partial coverage when a defect spans
   multiple paths. Never run repository-supplied checks in live reviews
   or silently grant credit to a patch because a model approved it.
3. **Preserve input identity for experiments.** In an opt-in, dev-only
   capture, record the accepted reviewer slots, actual lead and each
   side's grounding at the existing `decide` selection. Track slots
   through initial sorting, then use `pre_to_final` after settlement.
   Keep private scenario text in the isolated evaluation directory only.
   The [probe](tools/pair_tracking_probe.rs) reproduced two pairs with
   identical displayed text and opposite grounded sides. Both findings
   appeared grounded. Tracking independent slot IDs preserved the correct
   mapping across renumbering, ignored invalid and repeated pairs and
   produced byte-identical findings to stock. Two new probes and all 16
   existing decision tests passed.

### Tempest integration check

On 2026-12-19 I ran the offline evaluator from Tempest branch
`change-review-credit` at `34e7d9b` against private copies of the 17
archived and three fresh reports using `--grade-only`. All six totals
above matched the prototype. For all 19 required defects, the matching
finding IDs, tiers, corroboration and evidence categories also matched
at each level.

For review-093 I linked the eight [saved attempts](handoff-coverage.json)
using `--repairs` with schema version 1. Each attempt listed F1 and F2
as its inputs, the saved report ID, review repeat 1 and defect index 0.
Only F2 earned Fix credit, by location. All eight attempts linked,
passed the harness controls and failed the marker check with no unrelated
regressions. The other two fresh defects remained explicitly missing
repair evidence in this run. This checks the offline reporting path.
It does not exercise live capture or require additional model calls.

No live prompt, pairing, re-review, tier, fixing permission or Accelerate
change is warranted by this study. All three fresh reviews used dev cases.
One previous CI control simulated an owner's approval. Selecting cases
and defining expected behavior still require judgment during benchmark
design. Routine execution requires no human labels or production monitoring.
