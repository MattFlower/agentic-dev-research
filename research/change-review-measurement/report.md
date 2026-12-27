# Measuring Tempest's Change Review

*2026-12-04 to 2026-12-05. Written 2026-12-05 from the session that built and measured it.*

Tempest's Change Review (`tempest review`, branch `code-review-skill` of tempest3) runs two headless
agents over a change before a pull request, has them report facts (consequence, trigger, origin) and
no severity, and lets code decide what is shown. As first measured here the lists were **Must fix**
(both reviewers, major or worse), **Worth a look** (one reviewer, at most five) and **withheld**; the
intent check below replaced them with **Fix**, **Ask first**, **Follow-ups** and **withheld**. Accelerate's
`change-review` skill is a port of it. It was designed from
[automated code review](../automated-code-review/report.md). This topic records what measuring it on
Limitless's review cases showed. Most of what we learned is about the measuring, not the tool.

The results are in [`data/`](data/README.md): every arm's scorecard and saved reports, every stage
replay, and `labels.json` with every judgement and both judges' evidence. They are copied from Matt's
machine (`~/tempest/change-review-eval/`) by `tools/sync-data.py`, which leaves out the cases file and
refuses anything naming a held-out case. The harness is `crates/tempest-core/examples/review_eval.rs`
in tempest3; `AI_DOCS/change-review.md` there describes it.

Start with the [research guide and next experiments](research-guide.md)
for the decisions, strongest results and limits of each study.

## Results on 2026-12-27

**Reviewers get the facts right. What counts as wrong is the open
question.** An agent [ran the code](settle-results.md) for 154 claims
from two reviews of nine changes and got a result for 150. Two judges
agreed that 146 of those behave as claimed. They still disagreed on
whether 40 are bugs, and four questions about the owner's rules cover 25
of them. Showing every reproduced finding narrowly missed its bar, so
nothing changes in Tempest yet.

## Results on 2026-12-26

**A new review pass found nothing that an ordinary review had missed.**
The [coverage pass](coverage-results.md) lists what a request governs and
tests each part. It did well on the 13 defects it was written for. On 37
defects from ten new requests it added none, while the ordinary review
raised 32 and showed 29. Sorting by agreement between reviewers did not
help either.

**Two identical runs shared 55% of the bugs they showed.** The
[repeatability study](repeat-results.md) also had two judges read the
code for all 154 bugs those runs raised. They confirmed 82 as real and in
scope. One run showed 50 of them and the other 38, and most of the rest
were raised and then hidden. The judges could not agree on half of the
hidden bugs, so showing all of them is not supported yet.

## Results on 2026-12-25

**An existing test can help the editor repair a regression, but a
green run can leave the assigned bug in place.** On [one retry with
Opus](feedback-results.md), sending the failure plus the test recovered
23 of 26 restore edits, all three scheduling regressions and none of
nine export edits. On five further tasks the first ranked file detected
only one of four deliberately over-broad repairs with usable baselines.
One file failed before any edit.

On the [nine matched retries](astra-feedback.md), the failure plus
test led to five complete repairs for Opus and six for GPT-6 Astra.
The account did not offer Neon or the pinned GPT-6.2 Astra. Keep the
model comparison separate from the larger Opus experiment.

[Executable counterexamples](discovery-results.md) provided an
independent check. Given an original request, a file, an observable and
a bounded list of inputs, Opus reproduced nine of ten defects and
cleared four of five corrected controls. It abstained twice. The
remaining question is whether a reviewer can discover which behavior
to check without seeing that input list. Keep the live review unchanged
while testing that separately.

[That study](unaided-results.md) ran the same day. An ordinary review
raised 11 of 13 known defects and showed 9. A second run raised 9 and
showed 7. Two defects never came up in either run, though a reviewer
told what to test found both. Two more were found each time and
withheld. With only the request and the list of inputs, a model guessed
11 of the 13 without any code, so naming the behavior is much of the
work.

## Results on 2026-12-24

**The automatically selected test file caught every observed regression
on two upgrade requests.** In [64 repair attempts](upgrade-repairs.md),
58 edits broke an existing test. Running the first ranked file alone
caught all 35 distinct failing edits. The unmodified code also passed
both selected suites, so we still need independent checks of the
reported defect. Giving Opus the selected test body helped on one
request and produced no complete repairs on the other. The next
experiment should measure whether returning a failing assertion
helps a second attempt.

The [merged development capture change](capture-audit.md#verification-after-merge)
reproduced coverage of all 15 reports and all 18 visible pairs.

## Results on 2026-12-23

**The paired scenario and existing test names helped in different
ways.** In the [four-way scheduling experiment](repair-context.md)
the scenario alone produced four repairs that fixed the cancellation.
Three broke an existing behavior. Including the existing routing test
names with the scenario produced three complete repairs in four
attempts. Without the scenario, none of eight attempts fixed the
cancellation. This was one selected request. Keep the live workflow
unchanged while testing the combination on other requests.

The [capture audit](capture-audit.md) replays 15 historical reviews
and checks that paired source capture adds only the one missing file
from the exact reviewed tree. It tests the archive against conflicting
working-copy text and reuses the original verifier responses.

## Results on 2026-12-21

**Preserve both file paths in development captures before changing
repair instructions.** The [expanded paired-evidence study](expanded-pairs.md)
found no additional test among eight eligible pairs in 14 replayable
requests. An omitted source file blocked the fifteenth review. Replaying
that review with the exact missing Git blob surfaced one new scenario.
In an exploratory repair trial, seven of eight edits given the scenario
handled it, but only four passed all 36 checks. Three broke live changes
to provider preference. The earlier poller result held up when the
fixer saw the full assignment. Keep real reviews unchanged.

## Results on 2026-12-20

**Check the whole assignment before claiming a repair benefit.**
The [native pair replay](pair-evidence.md) found two visible pairs
across three more requests. Both were covered in both orders. In a
separate control I exchanged their secondary accounts. One looked
additional in both orders even though the other Fix already described
it. Keep both original accounts for offline comparison and measure
extra behavior against everything the fixer was already assigned.

**A second test improved one real paired repair.** In the
[full-file handoff study](reason-transfer.md), all four lead-only
Opus edits restored a missed poll but left an obsolete access warning.
All 12 edits given the extra scenario fixed both, including after
a failed request and retry. Adding the reason gave no further gain
here or on four controlled pairs. The earlier CI result and this
poller result share a request. Keep testing on independent changes
before altering live behavior.

**Test whether the explanation helps the fixer.** In the
[confirmation study](confirmation.md), the extra question changed
none of 60 matched Sonnet decisions on six more requests. On a
separate full-file CI case, Opus passed a stronger second check in
3/4 attempts with Sonnet’s explanation and 0/4 with the test alone.
A second full-file case showed no verified improvement. Keep the
original verifier and live fix instructions unchanged.

**Test one extra question about what a passing lead test might miss.**
In the [scope and behavior study](scope-trial.md), the added question
distinguished 10/10 matched repair versions, up from 9/10 with the
baseline. The difference came from one repeat. Both found the same
three of four prior omissions. Separating behavior and scope revealed
a useful CI test but distinguished only 7/10 repair versions. Freeze
the one-question variant for confirmation on new development requests.
Keep live decisions unchanged.

**Keep source context when checking paired accounts.** In the
[code verification follow-up](frontier-verification.md), Sonnet checking
all 25 pairs cost less than screening first and sending selected pairs
to Opus. Filtering also dropped a file needed to spot incorrect status
advice. Restoring it recovered the finding in four matched Opus calls.
A separate poller test demonstrated that one repair can cover two
symptoms while a narrower repair leaves one behind. Use Sonnet on all
pairs as the next offline baseline. Keep live behavior unchanged.

**Ask which test the lead description would miss.** In the
[frontier pairing and screening study](frontier-screen.md), shuffling
reviewer lists exposed none of four known omissions. Sonnet and Opus
both flagged all four in both orders when asked about regression tests.
Both also flagged all three misleading controls. Try Sonnet for offline
triage followed by code verification. Keep live decisions unchanged.

**Prefer direct Qwen4 8-bit on Splash with reasoning off for the next
offline harm trial.** All 18 batches ran faster than oQ6h, preserving
the top three findings on every report. One response repeated an ID.
Offering Codex tools made the model request actions on 35/48 one-shot
tasks. Removing those tools restored complete harm coverage.
[The paired study](qwen4-splash.md) also measures the effect of
separate thinking budgets and native JSON Schema enforcement.
Keep the live reviewers unchanged.

## Results on 2026-12-19

**Qwen4 oQ6h with reasoning off merits another harm-ranking trial.**
It returned all 80 ratings in 18 batches, flagged all five agreed
serious findings and promoted one of 42 agreed limited findings.
Low reasoning left 11 ratings missing. The [pairing and parser replay](qwen4-pairing.md)
also found different handling of conflicting pair proposals in the
benchmark and Tempest. These results support further offline evaluation.
Keep the current live models.

**Measure which account survives Pairing.** In a [local model replay](partner-swap.md)
all 30 originally paired Claude findings kept partners across two
orders. Five changed Codex partners. One extra pairing joined two
independently reproducible behaviors. Preserve both descriptions in
evaluation and measure what actually reaches the checker.

**Check what a proposed duplicate would lose.** In the
[two-stage excerpt replay](pair-excerpt.md), 13 distinct patches
preserved a test name but lost diagnostic detail. All came from
constructed prompts about names. All 40 attempts using actual Fix
findings preserved both. This supplies a test for lost information
before experimenting with consolidation.

**Show why a review received credit.** Tempest credited all three fresh
dev reviews at Fix on location alone. In one case a nearby clipping
bug earned credit for a missing failure marker. All eight repairs fixed
clipping and missed the marker. The [native prototype](tools/credit_probe.rs)
preserved the existing scores on 20 reports while separating named and
location-only matches. Add this breakdown to offline grading first.
The [repair study](handoff.md) found gains from supplying an extra
scenario under controlled conditions, but the real reports gave no
reason to change what the fixer sees.

**Verify the extra claim before extending a fix.** In the
[five-case stress test](repair-stress.md), supplying misleading advice
caused seven regressions in 20 attempts. Asking the fixer to check it
against the code produced none in 20, though verified repairs on
supported inputs fell from 18 to 14. A separate Terra screen suppressed
nearly every useful extension. Test the verification instruction with
relevant code context on fresh requests before changing live behavior.

**Test whether the fix works on both reported scenarios.** In the
[offline repair trial](fix-outcomes.md) all 32 edits passed the existing
focused tests and fixed the lead scenario. All 16 lead-only edits failed
the additional scenario. With the other reviewer's checked explanation,
12 passed both and four had unscored wording. These were two selected
dev cases. Expand to unrelated cases and misleading extra explanations
before changing live instructions. The scorer requires no owner ratings.

## Results on 2026-12-18

**Keep Haiku high for harm ranking.** The [corrected comparison](corrected-ranking.md)
restored 45 Ask first entries, including four of the five findings both
readers rated serious. Haiku, Sonnet and Opus put all five in the first
three positions on their respective reports. Readers split on 33 of 80
entries. The Accelerate port of Tempest #168 and #169 mapped all 451
ratings across reconstructed inputs and two fresh reviews.

**Keep duplicate detection separate from corroboration.** The
[post-check trial](pairing-after-check.md) found seven of eight known
Fix/Ask conflicts, matching the extended Pairing prompt. On fresh inputs
both approaches and a repeated Terra check linked two findings that
needed different repairs. Keep each finding visible and test conflict
warnings against code before changing the report.

The [code-aware comparison](conflict-context.md) traced one apparent
duplicate to an omitted scenario. Both readers judged three of eight
visible cross-reviewer matches on two selected PRs to be partial. The
lead account left out an extra trigger in two. Restoring the missing
scenario solved the pending-check example in all four trials. A stricter
Pairing prompt also dropped a valid match. Test preserving both accounts
for the checker before adding a warning or changing corroboration.

The [checker comparison](scenario-replay.md) tested 21 visible pairs
from four dev reviews covering three requests. Both readers identified
four extra triggers that a narrow lead repair would miss. Across two
passes they agreed that a separate explanation preserved seven of eight,
compared with three when merely including the other scenario and zero
with the original input. Two first-stage Ask decisions moved to Fix
against the repeat baseline. Keep any additional assessment in shadow
mode, independent of the normal fix list.

## Decision on 2026-12-17

**Implement an opt-in shadow trial of GPT-6.1 Terra at medium effort in Tempest and Accelerate.**
The [model comparison and implementation plan](second-opinion-models.md) cover one question.
When a focused check finds an older problem in a newly added file, does the change give that
problem a new way to reach someone? Record when Terra would recommend **Ask first**.
Leave the visible report and the agent's fix list unchanged.

Tempest merged the trial in PR #165 (`aa5b21a`). It is off by default in 0.51.0.
The Accelerate port started after re-review landed in `9e43711`.

The [original plan](next-experiments.md) and [offline screens](offline-results.md) led to
[paired checker experiments](live-results.md). Across 17 dev PRs, asking the main checker to
compare routes increased required defects shown from 11 to 13 but reduced required defects in
Fix from seven to five. A targeted replay recovered both while preserving all seven. Both gains
came from one PR. Seven additional dev reviews yielded one eligible claim and the judges
disagreed about it. Evidence from unrelated changes is still needed before promoting findings.

## When Fix and Ask first disagree

The [cross-tier investigation](tier-conflicts.md) found 32 candidate pairs in 23 of 119
saved reports. The [blind comparison](decision-study.md) identified eight shared repairs.
Terra medium flagged eight in one order and seven in reverse using the finding text alone.
Two decisions about whether the agent could safely fix those shared problems were disputed.
Test conflict warnings separately from the Follow-up trial. Preserve the original entries.

The [extended Pairing trial](pairing-trial.md) tested identifying overlaps during the existing
call. It identified seven of the eight known conflicts on reconstructed reviewer lists.
Treat a proposed link as a lead. One description can include an additional obligation
and a required finding can be paired with one that would stay hidden. Keep the checker
inputs and the count of independent reviewers unchanged while testing this.

The [evidence audit](evidence-audit.md) also found that an explanation can point to the
wrong finding after sorting. In the [ranking replay](ranking-replay.md), requiring each
explanation to stand alone reduced ID mentions from eight to zero over two full passes
of 64 findings. The replay at the time missed 21 of 51 Ask first entries in those
reviews. Tempest and Accelerate now record the inputs for new reports. Treat
reconstructed older inputs separately. On [45 citation checks](decision-study.md#does-the-quotation-justify-the-exact-behaviour)
the readers agreed on the action just 12 times. Keep the owner involved when evidence
is unavailable or disputed.

After Tempest shipped the explanation and replay changes, the
[Accelerate port checks](port-checks.md) found two ways an incomplete replay can
appear to agree and a quotation that can hide a pre-existing issue. The saved dev
reports contained no verified quotation with that particular omission.
The [expanded audit](port-audit.md) preserved all 2,024 citation results under
the proposed rule. It also found that the historical harm experiment covered
only 35 of the 80 findings in the current reconstruction of its input reports.

## Local inference

The [local model study](local-inference/report.md) compares NemoChonk and Qwen4
on ranking and pairing. It also tests Codex tool availability, thinking budgets
and structured output on the same local model.

## Sources behind the design

What Change Review took from [automated code review](../automated-code-review/report.md) (§ is a
section of that report; item and C numbers are its [backlog](../automated-code-review/BACKLOG.md)),
and what it measured for itself. Where a choice came from measuring here, the section below is named.

| Decision in Change Review | Came from |
|---|---|
| Two independent reviewers, findings unioned, no vote among them | §2.2 "Find wide, filter separately; union, don't vote"; item 2 (union of two adversarial samples, shipped in Limitless); Rejected: majority vote, multi-round debate |
| The second reviewer from another vendor (Claude and Codex) | C2 (other-vendor sample); measured here: "Codex is the finder", and two runs of one model corroborate almost everything |
| Reviewers report consequence, trigger and origin; code sets severity from a table | item 3 (rule-guided severity); Rejected: severity calibration by prompt wording; measured here: "Severity is the weak point" |
| Repository rules read from the base commit, never from the change | C6 (repo rules from the base commit) |
| Reviewers see the diff, the rules and the request, never the conversation that wrote it | item 6 (hide author self-assessment); C11 and §2.7 (same-agent review) |
| The request goes to the reviewers, and an unmet requirement is a consequence | item 8 (acceptance claims from the request), in part: no separate claims list |
| Withheld findings kept in the report and counted, a cap on one reviewer's unchecked findings | item 4 (two-tier channel); §2.3 (severity, caps and what developers act on) |
| No running code to filter findings | Rejected: reproduce-or-drop filter (§2.5) |
| Older problems offered as follow-ups, not fixed in the change | C8 (pre-existing channel); measured here: "A new route to an old weakness" and the follow-ups count in `AI_DOCS/change-review.md` |
| The focused pass over filters and output paths, by Codex | measured here: "The missed defects, and the focused pass"; related to C38 (guard completeness) and C20 (privacy slice) |
| The intent check and the reading question deciding Fix against Ask first | measured here: "What the owner actually needs" and "The intent check"; related to C13 (causal check for must-fix) and C46 (fix proportionality) |
| A separate verifier as the route to Must fix: not built | measured here: "The verifier"; also Rejected: causal-attribution and cross-vendor verifiers |
| Each stage's model and effort pinned, cheaper settings taken only within the noise between two runs | C27 (per-stage tiering within the A/A noise floor) and C30 (effort-level arm); measured in Tempest's `AI_DOCS/change-review.md`, "Models and effort", and here, "Codex model" |

## Setup

- **Cases:** Limitless's `evals/review/cases.json`, dev split only (49 cases: 33 with recorded
  defects, 16 "clean"). Held-out cases were never loaded. Most numbers below are from a fixed
  17-case subset (11 with 16 required defects, 6 clean), one review each.
- **Arms:** Change Review with Claude + Codex, Codex + Antigravity (Gemini 4 Neon) and Codex + Codex;
  `codex review` and Claude's `/code-review` as they ship, graded by their own ratings (Codex P0/P1
  and Claude "important" standing for Must fix).
- **Judging:** every finding an arm showed (443 distinct), every finding the Claude + Codex arm
  withheld (133) and every finding of the focused pass (94) was judged by two independent read-only
  agents that traced the code: real, not real or debatable; severity; whether the change introduced
  it; and whether it is one of the recorded defects.

## Findings about the instrument

1. **"Clean" means no serious defect, not no defect.** Read closely, the six clean cases held ten
   real defects the change introduced, all minor or smaller. A Must fix on a clean case is a severity
   error, not an invention. Counting findings shown on clean cases as noise is wrong.
2. **Matching a finding to a recorded defect by place doubles apparent recall.** The harness matched
   on same file and within five lines. In 33 instances a finding sat on a recorded defect's lines and
   described a different problem. By place, Codex + Codex put 11 of 16 required defects under Must
   fix and `codex review` showed 11; by claim both are 5 and 6. By claim, all five arms show 4 to 6 of
   16. The Limitless review-stage work already required two judges to match a finding to a gold
   defect; this is the same lesson, relearned.
3. **A finding where there is no defect and a real defect rated wrongly are different failures** and
   need separate statistics. The grader now counts every finding by what it turned out to be (serious,
   small, real but older than the change, judgement call, not a defect, not judged) against where the
   report put it.
4. **Judgements must name the finding, not the place.** Several claims often sit on the same lines
   with different verdicts. A judgement keyed by file and lines cannot be applied to a new finding
   there; one keyed by the finding's title can.
5. **Two judges agree on the class of 78% of findings and never split real against not-real.** Most
   splits are "small defect" against "judgement call". Where either judge said debatable, the finding
   is counted as a judgement call.
6. **A harness that builds trees with `git archive | tar` must check the commit exists.** A missing
   commit silently produced an empty tree for 16 cases, and the reviewers dutifully reviewed "the
   change deletes the repository".

## Findings about reviewers

7. **Reviewers almost never invent defects.** Of shown findings, 2% to 4% were not defects for the
   three Change Review arms and `codex review`, and 12% for `/code-review`.
8. **About a third of what any arm shows is a judgement call:** the code does what the finding says,
   and whether that is a defect depends on intent the reviewer cannot see (a documented limit, a
   deliberate choice). This, not invention, is what "nitpicking" mostly is.
9. **Severity is the weak point, and it differs by tool.** Small defects rated as top priority:
   `codex review` 13%, Change Review Claude + Codex 27%, Codex + Antigravity 38%, Codex + Codex 73%,
   `/code-review` 94%.
10. **Two runs of the same model corroborate almost everything.** Codex + Codex blocked all six clean
    cases. Agreement between two runs of one model is not evidence.
11. **Codex is the finder.** In every pairing, Claude and Gemini 4 Neon found no recorded defect that
    Codex missed. All three find non-security defects about equally; only Codex found more than one
    of the ten security or privacy defects.
12. **The withholding rules are mostly right.** Of 134 findings the Claude + Codex arm withheld, 4
    were serious. Loosening the unusual-trigger rule or the cap of five would release about 25 small
    defects and judgement calls for each serious one recovered.
13. **The gap is finding.** That arm's reviewers reported 8 of the 16 required defects. Across all five
    arms, 8 were found by some arm and 8 by none.

## The missed defects, and the focused pass

Seven of the eight defects nobody found are privacy leaks (privacy is the largest category in
Limitless's dev split: 15 of 51 required). They are of two kinds: an input that defeats a filter (a
short secret embedded in other text, a credential in JSON-escaped form, text truncated before it is
filtered, a terminal escape split across chunks), and a new output path that skips a filter other
paths apply. Reviewers were in the right code and reported other real problems there; they did not
try hostile inputs.

A **focused pass** asks for exactly that: find each filter and output path the change touches; for a
filter, say what it must stop and construct inputs that get past it; for an output, list what it
emits and whether any of it skips a filter; report only with a concrete input and a traced path. The
prompt names nothing about the cases.

- **Codex, focused: 5 of the 8 previously missed defects**, both judges agreeing on each match. With
  the general review that is 13 of 16 reported. It reported 89 findings over 12 cases (about 12 per
  defective case, 3 per clean one); 5 were not defects, most of the rest small or judgement calls.
- **Claude, focused: none of the 8**, and 6 findings in 12 runs. It listed the filters and outputs
  each time and then reported little. Whether that is a weaker inclination to construct attacks or a
  stricter reading of "report only what you traced" this cannot tell.

So for Codex the prompt was the limit, not the capability.

## The verifier (tried, and it does not do what was hoped)

Since a focused finding has one reviewer, it cannot be corroborated. We tried verifying instead: a
second agent follows the stated path with the stated input, answers confirmed or refuted, and gives
consequence, trigger and origin; Change Review's table then rates it.

- **As a route to Must fix it fails.** Codex as verifier confirmed 82 of 89 and sent 43 to Must fix,
  5 of them required defects. Claude as verifier sent 19, with 2 of the 6 required, and refuted 3.
- **The facts do not separate them.** Every required privacy defect was "secret leak, unusual
  trigger", and so were a dozen judgement calls; the table rates any secret leak as major.
- **The refutations of recorded defects were disagreements about policy, not tracing errors:** "a
  comment says gate redaction covers literal values only", "the feed tool already returns this text",
  "a test establishes whole-field matching for short credentials". Limitless's own review ruled those
  serious anyway. What a filter must guarantee is the owner's standard, not something in the code.

Read against a different goal, the same data looks better (see below).

## What the owner actually needs (2026-12-05)

Matt's correction to the framing: he rarely reads the list; he hands it to an agent to fix. He does
not mind small defects being fixed, provided they are genuine. What worries him is:

- **surface growth:** fixing findings that are adjacent to the change, so each round widens what the
  change touches;
- **fixing against intent:** a finding that is true of the code and wrong about why the code is
  written that way.

Under that goal, severity matters much less than three questions about each finding: is it real, did
this change cause it, and does the fix contradict a stated intent. The judged classes line up with
that: "judgement call" is the fixing-against-intent risk and "older than the change" is the
surface-growth risk. Re-scoring the verifier as a filter for "real and introduced" over the focused
findings:

| | Kept | Fix-worthy among kept | Fix-worthy removed | Not fix-worthy removed |
|---|---|---|---|---|
| No verifier | 82 | 37 (45%) | 0 | 0 |
| Codex verifies | 67 | 33 (49%) | 4 | 11 of 45 |
| Claude verifies | 51 | 32 (63%) | 5 | 26 of 45 |

(Seven findings where the judges split on severity or origin are left out.) Claude's refutations are
mostly "this is documented as intended" and "this was there before", which is the check this goal
asks for. It is not yet good enough: 19 of the 51 it keeps are still not fix-worthy.

## The intent check (2026-12-06)

Built on that goal. A checker takes each finding and answers three questions from the code: does it
hold for the stated input; did this change cause it, or does `main` behave the same; and is there a
**stated** intent: a comment, a test that asserts the very behaviour, the repository's docs or rules,
or the request. It must quote what it finds with file and line; its own view that the behaviour is
reasonable does not count. Then: **fix** (holds, caused by the change, no stated intent against it),
**ask** (holds, caused by the change, and something written says it is deliberate: the quote goes to
the owner) or **drop**.

Run over all 211 findings the Claude + Codex arm reported, scored against the two-judge verdicts
("genuine" = real and caused by the change):

| Findings shown by that arm (77) | Handed off to fix | Genuine | Judgement calls | Older than the change | Not a defect |
|---|---|---|---|---|---|
| No check | 77 | 43 (56%) | 29 | 1 | 2 |
| Claude checks | 48 | 36 (75%) | 10 | 0 | 0 |
| Codex checks | 62 | 38 (61%) | 20 | 1 | 1 |

Over all 211 (shown and withheld; 107 genuine, 88 judgement calls, 7 older, 4 not defects), Claude's
check hands off 143, of which 95 are genuine (66%, from 51%), removes all 7 older ones and 46 of the
88 judgement calls.

- **Cost:** 12 of 107 genuine findings held back. Nine went to "ask" with a quote, and those are the
  cases where the request or a comment states an intent the finding says is wrong (one is a recorded
  blocker: the request asserts something about a confined agent that the code shows to be false).
  Three were dropped as older than the change. Of the 8 required defects that arm reported, 5 go to
  fix, 3 to ask, none is dropped.
- **Requiring a quote is what makes it safe.** The checker never marked a genuine finding as not
  holding; it could only withhold on something written.
- **Codex finds, Claude checks.** Codex as checker marked 167 of 199 as fix and found a stated intent
  for 22. The roles are the reverse of finding.
- **What it cannot catch:** 42 judgement calls still reach the fix list. For 19 the judges themselves
  split between "small defect" and "judgement call". For 23 both judges called it a judgement call
  and nothing written states the intent (hardening against an unlikely setup, test hermeticity):
  there is no quote to find. "Is this worth doing at all" is a different question from intent.

The data is in `~/tempest/change-review-eval/intent/`.

### Built in, on fresh runs (2026-12-06)

The check was then built into Change Review (Fix / Ask first / withheld, the cap of five removed when
the check answers) and the 17 cases were reviewed again. Every finding the check saw (125) was
judged by two readers as before:

| Where the check put it | Findings | Genuine | Judgement calls | Older than the change | Not a defect | Judges split |
|---|---|---|---|---|---|---|
| Fix | 82 | 54 (66%) | 25 | 0 | 1 | 2 |
| Ask first | 20 | 5 | 12 | 0 | 2 | 1 |
| Withheld: behaved so before | 21 | 1 | 16 | 4 | 0 | 0 |
| Withheld: not confirmed | 2 | 0 | 0 | 1 | 1 | 0 |

- Without the check, 60 of these 125 were genuine (48%). The Fix list is 66% genuine, the same as
  the offline figure over all findings and below the 75% for the capped list, because the cap is gone.
- Nothing older than the change reached Fix, and one non-defect did.
- Of the 54 genuine findings under Fix, 42 are minor, 7 major, 4 are recorded defects and 1 a nit.
- Six genuine findings were held back: five to Ask first and one as older. Two of the five are the
  two required defects of one case, both asked about because the request states an intent.
- The Fix list is uneven: 14 to 16 findings on three cases, none or one on five.
- 25 judgement calls still reach Fix (next section).

Data: `~/tempest/change-review-eval/arms/checked/`, judgements merged into `labels.json`.

### The judgement calls that reach Fix (2026-12-06)

Reading the judges' reasons for those 25: about 11 rest on **one reading of the request** where
another is defensible (the request leaves the UI to a later part; "one notification for the
repository" against one per failing check), and about 14 are **true but hardly worth doing** (a
millisecond window that loses a log line, old and new versions running together, a diagnostic
missing from an error). Reviewers had labelled most of them "normal use".

Two further questions of fact were put to Claude about each of the 82 findings under Fix:

- **Is it a defect only under one reading of the request?** (quote the passage, state the other
  reading). Asked alone, in the wording now built in, it sends 28 to Ask first: 17 judgement calls,
  1 non-defect, 1 split and 9 genuine (7 minor, 2 major, one a recorded defect). Fix becomes 54
  findings, 45 genuine (**83%**), 8 judgement calls. It is noisy: a first run with both questions in
  one prompt moved 15 (12 judgement calls, 3 genuine; Fix 76% genuine), and the two runs agreed on
  67 of 82.
- **Does the program do something wrong or is only a message affected, and does it need a rare
  condition?** This does not separate them. Withholding "rare" removes 28 genuine findings for 19
  judgement calls; withholding "diagnostic only" removes 14 for 10. Rejected. Likelihood and cost
  are not what distinguishes a judgement call from a small real defect, at least as a checker
  reports them.

So the first question is built in as a second pass over what would otherwise be fixed; an open
reading goes to Ask first with the passage and the other reading. The "hardly worth doing" half of
the judgement calls is still open.

### The focused pass built in, with both checks, on fresh runs (2026-12-06)

Change Review now runs Codex's focused pass beside the two reviewers and sends everything through
the check and the reading question. The 17 cases were reviewed again and all 247 checked findings
judged by two readers:

| Where it ended | Findings | Genuine | Judgement calls | Older | Not a defect | Split |
|---|---|---|---|---|---|---|
| Fix | 116 | 76 (66%) | 34 | 1 | 4 | 1 |
| Ask first: written intent | 35 | 8 | 18 | 1 | 8 | 0 |
| Ask first: open reading | 45 | 12 | 29 | 2 | 1 | 1 |
| Withheld: behaved so before | 46 | 7 | 29 | 5 | 5 | 0 |
| Withheld: not confirmed | 5 | 0 | 2 | 0 | 3 | 0 |

- **Reach:** findings matching 13 of the 16 required defects now get to the check (5 in the run
  without the focused pass). Seven of those 13 come only from the focused pass.
- **But only 5 of the 16 are under Fix.** Five more are under Ask first and three are withheld.
- **The three withheld are one mistake.** Each is a new output path that carries a value past a
  filter, and the checker answered "the code behaved this way before" because the weak filter, or
  other paths with the same hole, already existed. The path is new; the leak through it is the
  change's. The `cause` question as worded does not separate "the helper is old" from "this route
  to the problem is old".
- **The Fix list is no cleaner:** 66% genuine, as in the run before. The reading question took 45
  findings out, 12 of them genuine; without it Fix would have been about 55% genuine in this run.
  The 83% from the replay did not carry over to fresh runs.
- Focused findings do about as well as general ones under Fix (63% against 67% genuine).
- The lists are long: 121 under Fix and 80 under Ask first over 17 reviews; 23 and 15 on the
  largest change.

Data: `~/tempest/change-review-eval/arms/focused-built/`.

### A new route to an old weakness (2026-12-06)

The three withheld required defects, and four of the five findings the judges called genuinely older,
have the same shape: the change adds a new way to reach code that was already weak. Limitless's review
counts that as the change's defect; independent judges call it pre-existing. No wording of "did the
change cause it" can satisfy both, and fixing one means changing older code, which is the surface
growth the owner worries about.

- Telling the checker that a new route counts as the change's: of the 46 findings withheld as older,
  17 went to Fix (4 genuine, 9 judgement calls, **4 older**) and two required defects came back.
  Rejected: it lets fixes spread.
- A three-way answer (the change wrote it / older code reached by a new route / behaved so before),
  with the middle one sent to Ask first: nothing older reaches Fix; 16 findings move to Ask first
  (4 genuine, two of them required; 9 judgement calls; 2 older; 1 not a defect); Fix is 100 findings,
  71% genuine. One required defect moved from Fix to Ask first and one from withheld to Ask first;
  two stay withheld because older paths already emit the same text. Chosen by the owner and built in.
- The replay also moved 7 findings from Fix to "written intent" with no change to that question:
  run-to-run variation in the checker is of that size.

### Ordering Ask first (2026-12-06)

Ask first held 80 findings over 17 reviews, 20 of them genuine, including 6 of the required defects.
Nothing in the report separated those from the rest: 77 of 80 were "major" by the reviewers'
consequence table, and reviewer count, focused or general, stated intent or open reading all split
evenly. The judges' severity did: every required defect there was major or blocker, 11 of the 13
other genuine ones minor.

The checker (Claude) was asked, of those 80 only, what the worst realistic outcome is if the code is
left: serious (leak, lost data, money or irreversible action, a safety check passed, work silently
skipped) or limited; and how it is reached (ordinary, unusual, deliberate).

| Called | Findings | Required defects | Other genuine, major | Other genuine, minor | Judgement calls | Older | Not a defect | Split |
|---|---|---|---|---|---|---|---|---|
| Serious | 24 | 4 of 6 | 2 | 2 | 8 | 2 | 6 | 0 |
| Limited | 56 | 2 of 6 | 0 | 9 | 39 | 1 | 3 | 1 |

- Serious is 30% of the list and holds 6 of the 8 findings that matter most. As an ordering it is
  worth having; as a filter it would lose two required defects, so it only orders.
- Reach separated nothing and is not used.
- Built in: serious findings come first under Ask first and say why. One sample, one checker run.

## Codex model: GPT-6.2 Astra against 6.3 (2026-12-12 and 2026-12-15)

Codex's own default moved from `gpt-6.2-astra` to `gpt-6.3-astra`, and Change Review followed it,
since only Codex's effort was pinned. Each model reviewed the 17-case subset twice beside Claude
(Opus 5.5 at `xhigh` reviewing and checking, Codex at `medium`), the second time as an exact repeat of
the first. Every shown finding was judged by two judges (`data/models/opus-xhigh+codex-6.*`).

| | 6.2 run 1 | 6.2 run 2 | 6.3 run 1 | 6.3 run 2 |
|---|---|---|---|---|
| Required defects shown (of 16) | 11 | 10 | 9 | 8 |
| Required defects under Fix | 5 | 7 | 4 | 3 |
| Required defects reported by anyone | 13 | 13 | 14 | 14 |
| Fix judged genuine | 79% | 75% | 77% | 75% |
| Serious defects under Fix | 14 | 15 | 12 | 14 |
| Small defects the change brought, under Fix | 69 | 63 | 45 | 42 |
| Judgement calls under Fix | 16 | 19 | 14 | 16 |
| Findings shown | 210 | 218 | 169 | 162 |
| Codex's findings (focused pass) | 208 (125) | 207 (119) | 186 (96) | 184 (87) |

- The two runs agree: 6.2 shows 2 more required defects and puts more of them under Fix, with a Fix
  list as clean. 6.3 reports about 10% fewer findings and a quarter fewer in the focused pass.
- 6.3's reviews still report the required defects (14 of 16): fewer of them reach the shown lists.
- Tempest now pins Codex's model to 6.2 for reviews, as it pins Claude's, so a new Codex default does
  not change reviews before it is measured.

## Open

- The intent check lifts the fix list to 66% to 75% genuine. The rest are judgement calls with no
  written intent to find; nothing measured here addresses those.
- How much fixing a review's findings grows a change: not measured. It needs the fix applied and the
  diff compared, round over round.
- Whether Claude's thin focused-pass output is a property of the model as deployed. A direct test
  needs the same cases on a model without the dual-use safety measures.
- The by-claim judgements cover 17 cases from one repository, and the judges are the same model
  family as one reviewer.
- The recorded defects embed Limitless's own (strict) privacy standard, and judges were told to accept
  a recorded defect at its recorded severity, so "required" against "judgement call" partly reflects
  the labels' authority.
