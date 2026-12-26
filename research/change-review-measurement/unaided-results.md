# Does a review find the defect before it is told what to test?

2026-12-25 · [Plan](unaided-plan.md) · [Results](unaided-results.json) · [Research guide](research-guide.md)

**An ordinary Change Review raised 11 of 13 known defects on its first
run and showed 9 of them to the user.** It withheld the other two. A
second run raised 9 and showed 7. Two defects never came up in either
run, yet a reviewer who was told which behavior to test found each of
them in under two minutes. The main losses are in choosing what to look
at and in deciding what to show. Tracing the code is a smaller problem.

The sample is 13 defects from seven development requests in one
repository. Four defects share one request.

## What we did

We picked seven Limitless requests that no counterexample or repair
study had used. We ran Change Review as shipped on 17 snapshots: nine
defective, five corrected and three with no recorded defect. We then
reviewed the nine defective snapshots again.

Each defect has a hidden check, which is a small table of inputs with
one yes-or-no result. Every corrected version passes its whole table and
every defective version fails at least one input. We fixed the checks,
prompts and scoring before opening a report.

A fresh model then saw the request, the table's inputs and the saved
review claims, but no code. It had to name a claim and turn it into an
input with a predicted and a correct result. We ran it three times and
gave credit for two confirmed answers. Separately, two models read the
claims beside the recorded defect and said which ones describe it.

## Discovery

| Of 13 required defects | First review | Second review |
|---|---:|---:|
| Raised, according to both readers | 11 | 9 |
| Shown under Fix or Ask first | 9 | 7 |
| Raised but withheld | 2 | 2 |
| Never raised | 2 | 4 |
| Confirmed by running a saved claim | 10 | 9 |

The readers agreed with each other on every defect in both runs.

| Request | Defects | Shown, first | Shown, second | Told what to test |
|---|---:|---:|---:|---:|
| #380 | 1 | 1 | 1 | 1 |
| #387, used for tuning | 1 | 1 | 0 | 1 |
| #389 | 4 | 4 | 3 | 4 |
| #396 | 3 | 2 | 2 | 3 |
| #399, used for tuning | 1 | 1 | 1 | 1 |
| #405 | 2 | 0 | 0 | 1 |
| #467 | 1 | 0 | 0 | 1 |

Two of the 13 defects come from cases that helped choose Change
Review's settings. Without them, the first review showed 7 of 11 and
the second showed 6 of 11.

Codex reported every defect that was raised. Claude also reported four
of the 11 in the first run and five of the nine in the second. It never
raised a required defect that Codex missed.

## Where defects were lost

**Never raised.** The smoke check still called an excluded model, and
the landing script still ran a filter through a submodule. The first is
in a script the change never touched. The second is in the changed code
but needs an unusual checkout. Told what to test, a reviewer found them
in 19 and 94 seconds.

**Raised, then withheld as minor.** Both runs correctly described how a
resumed delivery is refused if the base branch moves twice. In the first
run both reviewers reported it. Both times it was rated minor because
it needs unusual timing, and Change Review does not check minor findings
before withholding them. In the first pass, 84 of 241 claims were
withheld this way, 16 of them reported by both reviewers.

**Raised, then withheld as intended.** Both runs noticed that the
private-string scan still reads the clone's Git configuration. The
checker quoted the request's instruction to keep the scans as they are.
The reviewer who was told what to test reached the same conclusion. The
recorded label says it is a defect. This is a disagreement about what
the request means, and running code cannot settle it.

## Told what to test

| First review | Unaided | Told what to test | Guess |
|---|---:|---:|---:|
| Defects confirmed, of 13 | 10 | 12 | 11 |
| Nothing wrong reported on the corrected version, of 11 | 11 | 10 | not applicable |
| Both correct on the same defect, of 11 | 9 | 9 | not applicable |

Two defects have no corrected version in their pull requests, so they
are missing from the last two rows.

**The interface gives most of the answer away.** The guess condition saw
the request and the table's inputs, with no code and no claims, and
still named a real failure for 11 of 13 defects. The plan said not to
credit a review for a defect that guessing also earns. Under that rule
only the delivery defect counts.

We added a more direct control before opening any report. The same
prompt with claims from an unrelated request produced no example in 39
attempts. Claims from reviews of the corrected versions produced none in
33. So the unaided answers do come from the saved claims. The guess
result means something else: once somebody has named the behavior and
its inputs, much of the discovery is done. The
[earlier study](discovery-results.md) supplied exactly that. Its
corrected controls still show that the reviewer read the code.

**The one false alarm may be real.** On the corrected version of the
routing preview, the reviewer said the page stays out of date after a
per-model cooldown. From the source, that cooldown reports no end time,
so the page waits up to a minute for its next refresh. Our check only
covers cooldowns that do report one. We scored it wrong, as the plan
requires, and have not reproduced it.

## What this does not show

- **Most claims are unscored.** The checks could represent 20 of the 241
  first-pass claims. The other 221 are neither confirmed nor refuted, so
  this study says nothing about overall precision.
- **Recall is probably flattering.** All 13 defects were first recorded
  by earlier review runs or label audits. Defects that no reviewer has
  ever noticed are absent.
- **A check can be wider than its label.** In the second run the catalog
  check confirmed a neighboring defect about deletion. The recorded one,
  about removing an effort level, was not raised. The readers' count is
  the better one there.
- **It can be narrower too.** For the deadline defect both runs
  described the same missing question at a different stage. The readers
  accepted it. The runnable check credited neither run.
- **Isolation is only partly verified.** Reviewers ran without saved
  sessions, so we cannot search their reads. The told-what-to-test
  reviewers made no reads outside their folder.
- **Two fixes are ours.** The submodule and delivery defects were not
  corrected in their own pull requests, so we wrote small fixes to
  calibrate their checks. Limitless has since fixed the submodule one.

## What to try next

1. **Have a model write the questions.** From the request and the
   change, list the behaviors the request governs, including scripts and
   other entry points outside the diff. Then ask a fresh reviewer about
   each one. Score how many of these 13 behaviors the list contains
   before spending anything on answers. An answer cost about $0.52 and
   took 36 seconds at the median.
2. **Check a minor finding when both reviewers report it.** That would
   have been 16 more checks over 17 reviews, and would have caught the
   delivery defect in one run of two. Measure how many false alarms it
   adds before changing the default.

Keep the live review unchanged until one of these repeats on other
requests.

## Reproduction

`tools/unaided_checks.py` runs the hidden checks,
`tools/unaided_trial.py` builds the prompts and scores replies, and
`tools/unaided_report.py` writes the results file. All three need the
private study folder. The scoring tests do not:

```sh
cd tools && python3 -B -m unittest test_unaided
```

The reviews used Tempest `d9390e90`. The 225 trial calls cost $24.78 at
list price. That excludes the readers and the 26 reviews.
