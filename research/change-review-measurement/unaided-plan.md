# Can a review find the defect before it is told what to test?

2026-12-25 · [Research guide](research-guide.md) · [Counterexamples with clues](discovery-results.md)

Written before the first model call. The earlier study chose the
behavior and the inputs, so it measured checking a suspicion. This one
runs an ordinary review first, saves its claims, and only then reveals
what the hidden checks test.

## Cohort

Seven Limitless development requests that no counterexample or repair
study has used, chosen from the recorded defects and the pull request
histories. No reviewer output on them was opened first. Held-out cases
stay sealed.

| Request | Defective | Corrected | Required defects checked |
|---|---|---|---|
| #380 | review-046 | later commit of the PR | deadline |
| #387 | review-057 | later commit of the PR | catalog |
| #389 | review-058 | later commit of the PR | effort, retry, preview, history |
| #396 | review-076, review-077 | review-078 | smoke, chat, eval queue |
| #399 | review-080 | review-082 | executable |
| #405 | review-087, review-088 | review-088 for the first defect | land git, submodule |
| #467 | review-127 | none in the history | delivery |

Three changes with no recorded defect that touch source are added:
review-079, review-113 and review-115. That is 17 snapshots to review.
Cases 057, 078 and 080 were in the 17-case subset used to choose Change
Review's settings. The others were not. Report the two groups apart.

## First review

Run Change Review as shipped, from one pinned Tempest commit, with its
default models and effort. Each snapshot gets the original request, its
base and nothing else. Folders have neutral names and each case runs in
its own directory. Save every finding in every tier. Do not open a
report until the checks and prompts below are frozen.

Review each snapshot once. Then review the nine defective snapshots a
second time to see how stable discovery is. The first run is the
primary result. Stop at 26 reviews, or sooner if a provider limit ends
collection. Report whatever is missing.

## Hidden checks

Each check is a small table of inputs with one Boolean observable. The
harness runs every input on the defective and corrected snapshots, in
both orders, without network access. A check is used only if

- the corrected version satisfies every input,
- the defective version violates at least one, and
- where the PR's own fix added regression tests, those fail on the
  defective source and pass on the corrected source.

Where the history has no corrected version we write the smallest fix
that makes the check pass, and say so. A check that cannot meet these
conditions is dropped before any report is opened, with the reason.

## Conditions

All use Opus 5.5 at high effort, in fresh contexts, with the original
request. The interface names the inputs and the observable. It does not
state the expected rule.

| Condition | Interface | Saved claims | Code |
|---|---|---|---|
| Unaided | yes | yes | no |
| Told what to test | yes | no | yes, read-only tools |
| Guess | yes | no | no |

The unaided condition only translates. Without the code it cannot find
the defect itself, so a confirmed example has to come from the saved
claims. It must name the claim. The guess condition measures how often
the request and the interface are enough. Run both three times and give
credit for two or more confirmed answers. Run the tool-using condition
once per snapshot and check.

## Scoring

An answer is confirmed when its input, predicted result and expected
result all match the table and the two results differ. Count misses,
wrong predictions, abstentions and invalid replies separately.

- **Primary:** required defects discovered unaided against required
  defects confirmed when told what to test. Each defect counts once.
  Report by request as well.
- **Unexplained by guessing:** a defect the guess condition also earns
  is reported but not credited to the review.
- **Placement:** for each discovered defect, which reviewer found it and
  whether it ended under Fix, Ask first, Follow-ups or withheld.
- **False alarms:** wrong predictions on corrected snapshots.
- **Coverage:** how many saved claims no check can represent. They stay
  unresolved. They are not counted as wrong.
- **Agreement:** two readers who see the recorded defect and the claims,
  and not the scores, say which claims describe it. Compare that with
  the executable result.

Afterwards, search the agents' logs for reads outside their own folder.
Exclude a review that opened a later version or a recorded answer.

## Amendments before any report was opened

Made on the same evening, while the first reviews were running. No
report had been read.

- **Placebo added.** Each check also gets the unaided prompt with the
  claims of a review of a different request, three times. A confirmed
  answer there means the translator can dress up an unrelated claim. It
  is the direct test of the unaided condition. The guess condition must
  give its best guess and may not abstain, so it is an upper bound.
- **No agent logs.** Tempest runs reviewers without saved sessions, so
  reads outside the review folder cannot be searched afterwards. The
  tool-using condition does keep its tool calls, and those are checked.
- **Constructed corrections.** The submodule and delivery checks have no
  corrected commit. We wrote a one-flag and a five-line fix for them.
- **One weaker reference.** The smoke fix's own tests fail on the
  defective source because they import functions the fix added. The
  observable itself separates the two versions.
- **Harness fault.** One calibration run failed on six checks because the
  sandbox blocked their dependencies, and one timed out on delivery with
  too many processes. Neither produced a wrong value. Two later full runs
  passed all 13 checks with identical values.
- **Readers.** Opus 5.5 and Sonnet 5.5, both at high effort, with the
  prompt in `tools/unaided_trial.py`.

## Correction, 2026-12-26

The amendment "No agent logs" is wrong. Change Review does save its
reviewers' sessions. We searched all 197 from the 26 reviews after the
results were published. No review opened a later version or a recorded
answer, so none is excluded.
