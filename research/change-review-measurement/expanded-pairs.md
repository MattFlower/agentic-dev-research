# Does a second scenario help with the full review in view?

2026-12-21 · [Plan](expanded-pairs-plan.md) · [Reproduction](expanded-reproduction.md)

## Independent development requests

**Keep the extra scenario out of live repair instructions.** None of the
eight eligible pairs we could replay from native captures yielded a
new test. Recovering one incomplete capture surfaced a useful scenario,
but three edits that passed its check failed existing tests. Repair
success depends on keeping the rest of the behavior intact.

We rebuilt Tempest `4c0ff42b` after PR #179 merged. Its 14 validation
tests passed and the three earlier pilot captures reproduced the stored
scorecard exactly. We then ran stock Opus 5.5 high and Codex
(`gpt-6.2-astra` medium) reviews on all
15 requests from the [frozen selection](expanded-pairs-plan.md).
Ten had recorded defects and five were labeled clean. All came from
the development split. No held-out requests were used.

| Stage | [Native captures](expanded-pairs.json) | [Recovered subset](expanded-supplement.json) |
|---|---:|---:|
| Reviews collected | 15 | 1 of those 15 |
| Pairs accepted by Pairing | 30 | 4 |
| Visible after placement | 18 | 4 |
| Eligible paired Fix findings | 10 | 2 |
| Visible pairs verified in both runs | 14 | 4 |
| Eligible pairs verified in both runs | 8 | 2 |
| Additional in both runs | 0 | 1 |
| Additional in one run only | 0 | 0 |

Seven reviews had no visible pair. Seven had complete source and at
least one pair. Sonnet 5.5 high classified all 14 of those pairs as
covered both times. Four of those reviews had a single pair, so
reversing the order just repeated the question. All 14 verifier calls
passed native ingestion after allowing a single enclosing Markdown
fence. The [primary assignment screen](expanded-screen.json) therefore
had no proposals to compare. This measures opportunity after pairing.
It does not measure reviewer recall or show that all useful second
accounts were detected.

### Why a whole review went missing

In review 044, the second account of F1 cited an unchanged file absent
from the saved snapshot. Tempest's snapshot augmentation follows the
settled findings and their citations. A path that only appears on the
other side of a pair can be lost. The extractor correctly refused the
batch, which also excluded an unrelated same-file pair on F2. We kept
all four visible pairs in the denominator and scored none as negatives.

For a separate [recovery](tools/recover_pair_sources.py) we reproduced
the reviewed Git tree after excluding the evaluation directory, then
copied one regular text blob at that revision into a disposable copy
of the snapshot. The original files stayed intact. In both orders
the verifier marked F2 as additional and the other three as covered.
The [follow-up comparison](expanded-supplement-screen.json) returned
one vote for distinct behavior. The other reply included extra prose
after the JSON fence and failed validation. The result remains
incomplete. We ran a separate exploratory repair experiment to learn
what a successful comparison might have bought us.

## How much did the other Fix findings already cover?

The [assignment check](tools/assignment_screen.py) compares the two
proposals against the full Fix and Ask first lists. It requires the
proposals to describe the same behavior and checks both against every
assignment in both orders. A model can identify a potential overlap.
It cannot certify scope or award repair credit.

The four [prior comparisons](expanded-controls.json) are outside the
new cohort. In the [deliberately crossed example](pair-evidence.md)
both comparisons correctly identified F1 as already covering the test
attached to F2. On the earlier retry case both pointed to the same
pending decision. Both treated the poller test as distinct. The status
case received one unusable reply with commentary after a JSON fence
and one distinct vote. We did not count the invalid reply as a vote.

## Historical poller with all assignments visible

The [first test](reason-transfer.md) gave Opus one Fix finding and the
pending decision in the same file. A real report includes other tasks.
The new [poller trial](tools/assignment_poller.py) showed all 14 Fix and
11 Ask first findings and required all three fixes assigned to the
supplied file. Other files stayed out of scope. All arms received the
same source and scope instruction. The additional test and explanation
were separate from the original assignment.

| Opus 5.5 high input | All three assigned checks | Existing 59 tests | Both extra checks | Entire suite |
|---|---:|---:|---:|---:|
| Assignment only | 4/4 | 4/4 | 0/4 | 0/4 |
| Add test | 4/4 | 4/4 | 4/4 | 4/4 |
| Add same test and reason | 4/4 | 4/4 | 4/4 | 4/4 |

The assignment concerned a missing mergeability request, a failed
inspection blocking later pull requests in the same poll, and an
expired log being mistaken for lost repository access. The
[extra fixtures](tools/assignment_poller.ts) require the later PR
to be observed and a missing log to leave repository access intact.
All 12 proposals compiled and passed those obligations, the existing
suite, a real permission failure simulated with a fake client, and the
guard on repeated reads awaiting an owner decision. Only those given
the extra test cleared an obsolete warning both on an ordinary poll
and after an interruption.

The unchanged source failed five checks. Correcting only the two
neighboring findings left three failures. A reference patch restoring
all three assignments also cleared the interruption check, but missed
the ordinary stale warning. Fixing only the poller pair left both
neighboring failures. The complete reference passed all 66 checks.
These controls distinguish the behaviors and show why one example
of recovery cannot stand for all paths.

The [12 proposals](assignment-poller.json) are four attempts per arm,
using each of the two archived test wordings twice in the extra arms.
They concern **one previously studied request**. This strengthens the
evidence that the original result survives a larger task. It adds no
independent positive request.

## Exploratory scheduling repairs

The original Fix required a provider that had already consumed its
wait budget to stay skipped when an unrelated routing setting changed.
The second reviewer described a different moment in that operation.
Once a provider has a slot and its invocation has been recorded, an
unrelated edit can leave a spurious cancellation in the history.
The [hidden checks](tools/assignment_wait.ts) use a fake clock and
pause execution between recording and calling. A genuine change in
the active route must still redirect the call.

Opus saw all five Fix and eight Ask first findings, the one editable
file and two read-only routing dependencies. The assignment restricted
edits to the one Fix in that file. Each arm had four tool-free attempts.
We used each of the two verifier wordings twice for the extra arms.

| Opus 5.5 high input | Spent budget | No false cancellation | Genuine reroute | All 33 existing checks | All 36 |
|---|---:|---:|---:|---:|---:|
| Assignment only | 4/4 | 0/4 | 4/4 | 4/4 | 0/4 |
| Add test | 4/4 | 3/4 | 4/4 | 3/4 | 2/4 |
| Add same test and reason | 4/4 | 4/4 | 4/4 | 2/4 | 2/4 |

All [12 proposals](assignment-wait.json) compiled. Three baseline
replies produced identical source, so the suite ran on ten distinct
edits. For the test alone, both complete successes came from the
second wording. Adding the reason yielded one success per wording.
The original failed both target checks. Each single-behavior control
fixed just its own check. The combined control passed all 36 and
disabling revalidation broke both the hidden route guard and an
existing test. The archived routing group ran with its original
helpers and a temporary directory in place of unrelated Git setup.
The compiler checked the project without the injected tests.

### What the new check missed

Seven of eight edits given the additional test avoided false
cancellation. All eight still responded correctly to a direct change
of route. Yet three of the seven failed when an operator changed
provider preference during preflight. Two of those three also failed
when preference changed while waiting for capacity. These were existing
tests. Scoring only the lead, new scenario and direct reroute would
have credited three regressions.

After seeing those failures, we [replayed the same edits](assignment-preference.json)
with one extra check. It changes the preferred provider after admission,
at the same pause as the false cancellation check. The new guard caught
exactly the same three edits that broke existing tests. All four
previously successful edits passed all 37 checks. Disabling revalidation
failed the new guard as expected. This check was designed after observing
failures and adds no independent request or model calls.

## Decision and cost

Fix the collection gap in Tempest's development-only
`review_eval --capture-pairs` path first. Include the original file
from each side of every visible pair using the same reviewed bytes,
safe text rules and snapshot limits. Add a fixture with an unchanged
secondary-only path and a second, unrelated eligible pair. A missing
or over-budget source should remain explicit and prevent scoring.
Never substitute current working files or silently remove a pair.
The old capture makes a useful regression fixture for that change.

Keep the live Tempest and Accelerate prompts unchanged. For future
repair experiments require the complete relevant suite, including
changes that must still invalidate a choice. Score requests separately
and disclose the number of distinct edits. The two requests here are
a prior success and a recovered exploratory case. They cannot support
a production rate estimate or a preference for adding explanations.
The automated checks cover specific behaviors in isolated snapshots.
They cannot rule out regressions elsewhere in the project.

Claude Code reported about $6.32 across 50 follow-up calls. That
includes 16 native verifier calls, ten comparisons including the
controls, and 24 repair proposals. The extra scheduling check reused
the same replies. This estimate excludes the 15 full Change Reviews
and prior discovery work. It is a CLI usage estimate and may differ
from account charges.
