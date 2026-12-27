# Does a second run show the same bugs?

2026-12-26 · [Research guide](research-guide.md)

Written before the first model call. The owner's goal for Change Review
is a complete and repeatable list: every real bug the change introduced,
whatever its severity, the same on every run, and nothing out of scope.
The earlier studies counted recorded must-fix defects, which is a small
part of that.

## Data

Two sets of saved reviews in which the same change was reviewed twice
with the same settings. No new reviews.

- **Shipped:** nine defective snapshots of the unaided study, with the
  settings Tempest ships.
- **Judged:** the 17 older development cases, reviewed twice by Opus 5.5
  at extra high effort and Codex on GPT-6.2 Astra. Two judges said of
  each shown finding whether it is real and whether the change
  introduced it.

## Matching

One prompt per change holds the findings of both runs, in every tier, in
a shuffled order without run, tier or reviewer. Two models group the
findings that describe the same bug. Two findings count as the same bug
when both models group them. Report the result with either model alone
as well.

## Measures

- **Repeatability:** bugs shown by both runs, over bugs shown by either.
- **Where the difference comes from:** a bug shown by one run was either
  raised and withheld by the other, or never raised.
- **On the judged set, the same for real bugs the change introduced.**
- **Scope:** the share of shown findings that are real but not
  introduced by the change, and the share that are not bugs, by tier.
- **Completeness:** with n1 and n2 bugs in the two runs and m in both,
  n1 * n2 / m estimates how many there are to find. It assumes every bug
  is equally easy to find, which is false, so it is a lower limit.

This describes the present behavior. It decides nothing about Tempest.

## Part 2: are the hidden findings real, and in scope?

Written after part 1 and before any judge call. In the shipped set the
two runs raised 154 different bugs and showed 84. The rest were
withheld, mostly as minor and unchecked. If they are real and the change
introduced them, the owner's goal counts each one as a miss.

Take one finding for each of the 154 bugs, preferring a shown one. Two
judges, Opus 5.5 high and Codex on GPT-6.2 Astra medium, get the
request, the diff and both versions of the code. They do not see the
tier, the reviewer, the rating or whether it was shown. For each finding
they answer whether it is a real bug, and where it comes from: the
change, an older bug the request asked to fix, or an older bug it did
not mention.

A bug is **in scope** when both judges call it real and neither says it
is an older bug the request did not mention. It is **out of scope** when
both call it real and both say that. Anything else is unsettled.

Report in-scope, out-of-scope, not-a-bug and unsettled for shown and
hidden bugs. The question for Tempest is whether showing checked minor
findings would add real bugs without adding scope creep. We set the bar
now: at least two thirds of the hidden bugs in scope, and an
out-of-scope share no higher than that of the bugs shown today.

## Amendments

- **After the judges replied:** the frozen script could not read replies
  with text before a multi-line JSON answer. We changed the parser to
  accept them. No prompt, reply or rule changed, and no call was
  repeated.
- **After seeing the verdicts:** the count of where each run lost the
  bugs both judges confirmed was not planned. It decides nothing here.
