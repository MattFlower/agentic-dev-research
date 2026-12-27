# A pass that starts from the request found nothing new

2026-12-26 · [Plan](coverage-plan.md) · [Results](coverage-results.json) · [Ordering replay](order-results.json) · [Research guide](research-guide.md)

**On ten new requests with 37 known defects, the new pass found no
defect that an ordinary Change Review had missed.** The ordinary review
raised 32 and showed 29. We do not recommend adding the pass. A new
order for the list also failed when we checked it against saved reviews.

## The idea

The [unaided study](unaided-results.md) found that defects were mostly
lost because nobody looked for them. We wrote a pass that lists what a
request makes the change responsible for, finds every place that carries
it out, and traces the situation most likely to break each one.

## It looked good on the defects it was written for

| Of 13 required defects | Codex | Opus |
|---|---:|---:|
| Raised | 11 | 6 |
| Raised, of the two no ordinary review had raised | 2 | 1 |
| Findings on three clean changes | 8 | 1 |

The author of the prompt knew these defects, so this was only a filter.
The plan allowed six findings on the clean changes. Opus passed and
Codex did not. We ran Codex anyway as an exploratory arm and recorded
that as a deviation.

## It did not hold on new requests

Each of 34 snapshots got an ordinary review, the new pass, and a control
that ran the ordinary reviewer's prompt once more with the same agent.

| Of 37 required defects | Raised | Missed by the ordinary review | Findings on 11 clean changes |
|---|---:|---:|---:|
| Ordinary review | 32 | | 40, of which 19 shown |
| New pass, Opus | 17 | 0 | 12 |
| Control, Opus | 14 | 1 | 10 |
| New pass, Codex | 26 | 0 | 27 |
| Control, Codex | 25 | 0 | 24 |

The plan asked for at least three new defects from two requests, and for
more than the control. The new pass had none with either agent. With
nothing to gain, we did not run Change Review's check on its findings.

Within one agent the pass beat a plain second look by three defects for
Opus and one for Codex. The ordinary review already had all of those,
because it combines two agents and a focused pass.

The five defects the ordinary review missed come from four requests.
For four of them neither agent's pass helped. A plain second look by
Opus found the fifth.

## Would checking minor findings help?

The unaided study suggested checking a minor finding when both reviewers
report it. Saved reviews answer this without new calls.

Across all 60 reviews from both studies, a must-fix defect came up 63
times. It was shown 45 times, withheld 7 times and missed 11 times. Four
of the seven were withheld as minor. Only one of those four came from
both reviewers.

The check would not sort the good from the bad. It answered "yes, this
holds" for 734 of the 740 findings it was asked about. The 46 reviews of
changes that were not clean withheld 210 minor findings with a real
consequence, so checking them would add about four or five findings to
each review to recover four must-fix defects. That is a poor trade if only
must-fix defects count. The owner has since said that every real bug the
change introduced counts, so the question is open again and has its own
[study](repeat-results.md).

## Would a different order help?

A review of these changes shows about 15 findings. The first one that
described a must-fix defect sat in 8th place at the median. The top five
held 17 of 45 such defects, and a shuffled list would hold 15.

Agreement looked like the missing signal. Both reviewers reported 22 of
those 45 defects, but only 112 of all 692 findings shown. Tempest sorts
by tier, then harm, then agreement. We replayed two other orders. One
puts agreement before harm. The other puts everything both reviewers
found first, across Fix and Ask first.

| Must-fix findings in the top five | Today | Agreement before harm | Agreed group first |
|---|---:|---:|---:|
| Unaided study, 16 | 7 | 7 | 12 |
| New requests, 29 | 10 | 10 | 15 |
| Older run 1, present Codex model, 20 | 9 | 9 | 10 |
| Older run 2, present Codex model, 19 | 8 | 8 | 8 |
| Older run, Opus high, 21 | 9 | 9 | 9 |
| Older run 1, Codex 6.3, 20 | 10 | 10 | 11 |
| Older run 2, Codex 6.3, 21 | 8 | 8 | 9 |

The first two rows count defects on a known list. The older rows count
every finding that judges called serious, one claim at a time. The gain
from an agreed group almost disappears there, and in each older run more
cases got worse than better. A known defect tends to be one that is easy
to find, and two reviewers tend to agree on easy ones. **Keep the
present order.** The replay reproduced Tempest's saved order in all 126
reviews.

This is a warning for later studies too. Scoring only against known
defects would have made this change look like a clear win.

## Codex reads the owner's memories

Codex searched the owner's saved memories in 15 of 17 stage 1 passes and
11 times in the first 26 ordinary reviews. That file held nothing about
these changes. It still makes a review depend on whose machine runs it.
Stage 2 ran with memories off and no saved sessions, and nothing failed.
This is the one change we asked for in Tempest.

## What this does not show

- All of it is one repository. The new requests lean towards privacy
  defects, which Change Review's focused pass was built to find. That
  leaves a new pass less to add.
- The pass was run once per snapshot. Two readers matched its findings
  to the recorded defects, and they disagreed on one of the 148 matches.
- Many findings on clean changes may be real. Nobody has judged them.
- The older runs share 17 cases and one set of labels, so the five rows
  are not independent.

## Reproduction

`tools/coverage_trial.py` runs the passes, `tools/coverage_report.py`
compares them with the ordinary reviews and `tools/order_replay.py`
replays the order. They need the private study folders. The tests do
not:

```sh
cd tools && python3 -B -m unittest test_coverage test_order_replay
```

The 85 Opus passes cost $113.81 at list price. Codex reports no price.
That excludes the readers and the 34 ordinary reviews.
