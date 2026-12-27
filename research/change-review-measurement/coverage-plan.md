# Can a pass that starts from the request find what a review misses?

2026-12-26 · [Research guide](research-guide.md) · [Unaided discovery](unaided-results.md)

Written before the first model call. The unaided study found that most
lost defects were never looked for. A reviewer who was handed the
behavior to test found them quickly. This study asks a model to write
that list itself, from the request, and then to test each entry.

## The pass

One read-only agent gets what an ordinary reviewer gets: the opening
used by Change Review, the request, the repository's rules, the diff and
the output format. One section is new. It asks the agent to list the
behaviors the change is responsible for, find every place in the
repository that carries each one out, and trace the situation most
likely to break it. The reply holds that list and the findings. The
prompt is `COVER` in `tools/coverage_trial.py`.

The author of the prompt knew the 13 defects from the unaided study. Two
of its hints describe the kind of defect that was missed. Results on
those defects are therefore development results and prove nothing on
their own.

## Stage 1: development

Run the pass once on each of the 17 snapshots of the unaided study, with
two agents: Codex on GPT-6.2 Astra at medium effort and Opus 5.5 at
high. That is 34 calls. Two readers match findings to the recorded
defects with the prompt already used in that study. They also say which
list entries would expose each defect if tested properly. That separates
a behavior nobody listed from one that was listed and judged wrongly.

An agent goes on to stage 2 if it

- raises at least one of the two defects that neither ordinary review
  raised, the smoke check and the submodule filter, and
- reports at most six findings in total on the three clean changes,
  which is what the ordinary review reported.

If both qualify, take the one that raises more of the 13. On a tie take
the one with fewer findings on the clean and corrected versions. If
neither qualifies, stop and report that.

## Stage 2: confirmation

Freeze the prompt. Use the other development cases: 22 defective
snapshots from ten requests that the unaided study did not use, and 11
clean changes. Case 056 is left out because its request was used.

Each snapshot gets an ordinary review, the new pass, and a control. The
control is the ordinary reviewer's prompt run once more with the same
agent as the new pass. Any second look finds something, so the new pass
has to beat that.

- **Primary:** required defects that the ordinary review did not raise
  and the new pass did, against those the control did. Both readers must
  agree on a match.
- **Noise:** findings on the clean changes, before and after Change
  Review's own check.

Recommend a trial in Tempest only if the new pass adds at least three
defects from at least two requests, adds more than the control, and
leaves at most two more findings shown across the 11 clean changes.
Otherwise record the result and leave Tempest alone.

Stop at 34 calls in stage 1 and 99 reviews and passes in stage 2, or
sooner if a provider limit ends collection. Held-out cases stay sealed.

## Amendment before any reply was read

Counting mistake. Stage 2 has 23 defective snapshots with 37 required
defects, not 22 snapshots. With the 11 clean changes that is 34
snapshots, so the limit for stage 2 is 102 reviews and passes.

## Stage 1 result and what changes for stage 2

Written after stage 1 and before any stage 2 call.

| Of 13 required defects | Codex | Opus |
|---|---:|---:|
| Raised | 11 | 6 |
| Raised, of the two never raised before | 2 | 1 |
| Findings on the three clean changes | 8 | 1 |

By the rule above Opus goes on and Codex does not, because it reported
eight findings on the clean changes against a limit of six.

- **Deviation: Codex runs too, as an exploratory arm.** It found far more
  than Opus, and the limit compared one raw pass with a review whose
  duplicates had been merged. It gets the same control. Changing the rule
  after seeing the result means its stage 2 result cannot by itself lead
  to a change in Tempest. We would report it and ask. This adds 68 calls.
- **Codex memory is turned off.** In stage 1, 15 of 17 Codex passes
  searched the owner's saved Codex memories. We repeated the searches.
  None returned anything about these changes. Stage 2 passes
  `--no-read-memories` and `--ephemeral` everywhere, including in the
  ordinary reviews, which needs a one-line change to our private copy of
  Tempest. The ordinary reviews then leave no Codex log to search. A leak
  there could only help the baseline.
- The prompt is unchanged.
