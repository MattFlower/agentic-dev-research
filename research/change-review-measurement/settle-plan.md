# Can running the code settle whether a finding is a bug?

2026-12-26 · [Research guide](research-guide.md) ·
[Repeatability study](repeat-results.md)

Written before any scored model call. Two judges who read the code could
not agree on 62 of the 154 bugs that two reviews raised. Hiding was the
largest cause of missed bugs, so an answer that does not depend on
opinion would let Change Review show them.

## What a run can and cannot show

A test can show what the program does in a situation, and whether it did
that before the change. **It cannot show that the result is wrong.** An
intended change also behaves differently before and after. The
repeatability study said that a test failing only after the change
answers both questions, and that was too strong. We therefore judge the
expected result separately.

## Writer

A writer gets the request, the diff, both versions and up to four
claims, without tier, rating, reviewer or whether the claim was shown.
For each claim it writes one test that takes the program through the
claimed situation and prints what it observed and what is correct. Two
writers: Opus 5.5 high, and Codex on GPT-6.2 Astra medium.

Every test runs in a sandbox with no network, on clean copies the writer
cannot reach. We run each final test three times on both versions. Only
those runs count, not what the writer says. A claim is:

- **reproduced** when all runs after the change are wrong, and all runs
  before it are right or show that the situation could not exist
- **older** when all runs on both versions are wrong
- **not happening** when all runs after the change are right
- **no result** otherwise

## Stage 1: known answers

- **Known bugs:** the 13 findings, one per change, that describe a
  recorded defect. A separate check confirmed each defect by running it.
- **Fixed code:** 11 of those claims against the version in which the
  defect is fixed. A claim reproduced there is a false reproduction,
  unless reading it shows a different real failure. We report both
  counts.
- We also run each test from the first group on the fixed version, where
  it should turn right.

A writer qualifies with at least 10 of 13 known bugs reproduced or found
older, and at most one false reproduction. The writer with more correct
answers over the 24 goes on. On a tie the faster one does.

## Stage 2: all 154 bugs

The chosen writer takes all 154. The other takes a random 40 of them, to
measure how often a second writer gets the same result.

Two judges, Opus 5.5 high and Codex on GPT-6.2 Astra medium, answer four
questions: does it happen, can the program get into that situation, is
the result wrong, and where does it come from? A bug is real when the
first three are yes. The wording says that likelihood and seriousness
are not part of any answer. There are two arms:

- **Words:** the claim only, for all 154. If this settles as much,
  running the code is not needed and a prompt change is enough.
- **Evidence:** the claim, the test and its results, for every claim
  with a result.

Verdicts follow the repeatability study: in scope, out of scope, not a
bug, or unsettled when the judges differ.

## Measures and bar

- **Settled:** unsettled verdicts with words and with evidence, on the
  same claims, against 62 of 154 before.
- **Repeatability:** agreement between the two writers on the 40.
- **Scope and completeness of a rule that Tempest could use:** show a
  hidden finding when it is reproduced.

We file a ticket for that rule only if all of these hold:

1. The writer qualified in stage 1.
2. Among hidden bugs that the rule would show, at least 75% are in scope
   and at most 8% are out of scope or not bugs. Those are the shares of
   today's Fix list in the older judged runs.
3. It shows at least half of the 25 hidden bugs that both judges
   confirmed in the repeatability study.

A claim with no result is not evidence against a bug. We count it as
still hidden, and so as missed.

## Before the freeze

We tried both writers on one known bug, to test the permissions and the
sandbox. Both got it right on the defective and the fixed version. That
bug is run again in stage 1. The prompt did not change afterwards.

## Amendments

**After stage 1 and before any stage 2 call:**

- Opus goes on. It reproduced or found older 12 of the 13 known bugs,
  with one false reproduction on the fixed code. Codex reached 9 with one,
  so it does not qualify. It wrote no test for four claims about getting
  around a check, and said it would not reproduce a bypass.
- The one false reproduction is the same for both writers. Reading it
  shows a real failure that the recorded fix does not cover: the page
  refreshes when a provider's cooldown or quota window ends, and not when
  a block on one model ends. Counting that, neither writer had a false
  reproduction. The strict count decides who qualifies.
- The one known bug that Opus did not reproduce is a disagreement about
  the right result. Its test shows the recorded behavior and calls it
  correct.
- **Added:** Opus also takes the random 40 a second time. The plan
  measured repeatability with the other writer only, and that writer
  declines some claims.
- The words arm finished during stage 1. It left 51 claims unsettled. We
  had seen that when stage 2 started. Nothing else in the plan changed.
