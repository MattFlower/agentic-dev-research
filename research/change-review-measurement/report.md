# Measuring Tempest's Change Review

*2026-12-04 to 2026-12-05. Written 2026-12-05 from the session that built and measured it.*

Tempest's Change Review (`tempest review`, branch `code-review-skill` of tempest3) runs two headless
agents over a change before a pull request, has them report facts (consequence, trigger, origin) and
no severity, and lets code decide what is shown: **Must fix** (both reviewers, major or worse),
**Worth a look** (one reviewer, at most five) and **withheld**. It was designed from
[automated code review](../automated-code-review/report.md). This topic records what measuring it on
Limitless's review cases showed. Most of what we learned is about the measuring, not the tool.

The data is not in this repository, because it describes Limitless code: it is on Matt's machine in
`~/tempest/change-review-eval/` (reports per arm, `labels.json` with every judgement and both judges'
evidence, the focused-pass and verifier outputs). The harness is
`crates/tempest-core/examples/review_eval.rs` in tempest3; `AI_DOCS/change-review.md` there describes it.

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

## Open

- Whether a list built for an agent to fix (real, caused by the change, not against stated intent,
  with the intent quoted where there is one) can be made reliable enough to hand over unread. Nothing
  measured here was designed for that goal.
- How much fixing a review's findings grows a change: not measured. It needs the fix applied and the
  diff compared, round over round.
- Whether Claude's thin focused-pass output is a property of the model as deployed. A direct test
  needs the same cases on a model without the dual-use safety measures.
- The by-claim judgements cover 17 cases from one repository, and the judges are the same model
  family as one reviewer.
- The recorded defects embed Limitless's own (strict) privacy standard, and judges were told to accept
  a recorded defect at its recorded severity, so "required" against "judgement call" partly reflects
  the labels' authority.
