# When two findings would lead to the same edit

2026-12-17 · [Candidate screen](tier-conflicts.md) · [Repair decisions](repair-decisions.json) · [Citation decisions](intent-support.json) · [Subsequent Pairing trial](pairing-trial.md)

**Test a warning before an agent acts on conflicting instructions.** Keep the original
findings and their evidence. In 32 same-line Fix/Ask pairs, two independent readers
identified eight shared repairs across seven PRs. When asked whether the agent could
make those edits, the readers disagreed on two of the eight. A matcher can find the
conflict. It cannot grant permission to fix it.

## How to find a conflict

The [screen](tools/tier_conflicts.py) requires a general and a focused finding that
both credit Codex, one in Fix and one in Ask first. The primary sample uses the same
file and line. I added every otherwise eligible pair one to three lines apart and the
40 same-tier pairs from the previous title-based study. Those 40 were selected for
similarity. Their match rate cannot be applied to unselected findings.

Opus 5.5 high and GPT-6.2 Astra medium independently examined each pair with the request
and both revisions. They saw neither the tiers nor the previous decisions. They had
to identify a minimal repair for each claim and what would still fail after the other
repair. I checked the agreed matches for compatible proposed repairs. Disagreements
stay in the denominator. These are reader judgements, not patches tested on the PRs.

| Sample | Pairs | Same repair | Partial | Distinct | Readers disagreed |
|---|---:|---:|---:|---:|---:|
| Fix/Ask, same line | 32 | 8 | 2 | 16 | 6 |
| Fix/Ask, one to three lines apart | 26 | 0 | 0 | 20 | 6 |
| Same tier, selected by title | 40 | 32 | 3 | 0 | 5 |

All 98 pairs came from 13 dev PRs across seven configurations. Repeats overlap.
Among the 40 same-tier pairs, 31 had two “same” judgements in both the earlier
study and this one. The earlier count was 35. Keep separate obligations visible even
when presenting related findings together.

### Can a small model find the same repairs?

Terra medium saw only each finding's title, file, line, scenario and evidence, in
an empty directory with shell tools disabled. It received no request, repository,
citations, tiers or judge answers. The repeat reversed both the order of the pairs
in a packet and the order of the two claims. A change between runs could reflect
either ordering or ordinary model variation.

| Screen on the 32 exact-line conflicts | Pairs selected | Agreed same | Agreed distinct | Agreed same missed |
|---|---:|---:|---:|---:|
| Same line alone | 32 | 8 | 16 | 0 |
| Earlier title threshold, ignoring tier | 6 | 5 | 1 | 3 |
| Terra medium, first pass | 8 | 8 | 0 | 0 |
| Terra medium, reverse pass | 7 | 7 | 0 | 1 |

The line-only rule also selects two partial matches and six disputed pairs. The
title threshold requires at least three shared substantive words covering half
the shorter title. It misses the shared Bun header repair in review-093 and the
terminal formatting repair in review-103. It incorrectly joins different timeout
diagnostics in review-053. These counts apply the title threshold alone, before
the earlier unique-partner requirement.

Terra selected no nearby-line pairs. On the same-tier sample it selected 33
pairs in both orders, including three on which the code readers disagreed. Even
repeated agreement is insufficient for destructive deduplication. Median elapsed
time was 7.1 seconds per packet across 34 text calls, with up to ten pairs per
packet. This does not estimate the added time on a typical PR.

The positive cross-tier results came from four reading disputes, two stated-intent
decisions and two applications of the location rule. The two location pairs were
repeat reports on the same PR. None of the five cases attributed to a new path
earned two “same” votes. The original Tempest race that motivated this work
involved a new path and is outside these dev results. Include that mechanism in
independent validation before treating the screen as reliable for it.

## What happens if a checker sees both claims?

In fresh calls, the same two readers saw all 32 exact-line pairs with their supporting
quotations pooled and the original decisions hidden. Neither received the earlier
judgements. They were asked to keep separate obligations distinct and decide what a
fixing agent could safely do about a single shared repair. This second task used the
same model families and snapshots, so it is a consistency check. One omitted answer
was obtained in a single-item retry.

| First task | Joint decision | Pairs |
|---|---|---:|
| Distinct, partial or disputed | Both kept separate | 24 |
| Same repair | Both recommended Fix | 6 |
| Same repair | Claude recommended Ask, Codex recommended Fix | 2 |

The two splits concern whether a runner image version includes the weekly build
(review-053 P17) and whether a digest must redact an additional class of configured
secrets (review-070 P1). Both Fix entries were historically labelled debatable.
Five of the six joint Fix recommendations had a historical real Fix label. In
review-106 P2 the historical labels were older and invalid. Both readers identified
a shared edit after streams are joined, yet that does not settle whether the change
introduced the failure. This was also the only shared repair Terra missed on reversal.

Two shared pairs had no saved original check on the Fix side. The eight conflicts
therefore cannot all be attributed to inconsistent checker answers. Neither a primary
Fix nor a claim of corroboration should silently win. No original Fix in the eight
matched a recorded required index. This sample cannot establish the effect on
required-defect recall.

### Policy to evaluate next

* The current review leaves eight shared repairs with conflicting instructions.
  Grouping entries only on the page leaves the agent's instructions unchanged.
* Automatically routing every match to the owner would delay six edits both readers
  recommended fixing, including two reports of the same repair. Automatically fixing
  all eight would bypass the two unresolved choices.
* In a shadow trial, screen exact-line conflicts after settlement, including unchecked
  Fix entries. For Terra matches, record whether joint inspection finds one repair
  and whether scope is disputed. Retain both immutable identities, checks, evidence
  and owner decisions. Record disagreement separately from a missing answer.
  Do not infer corroboration from two Codex passes.
* Compare an unchanged fixing agent with one given a single owner question for
  unresolved shared repairs. Require evidence that it refrains from the disputed
  edit, still performs independent required repairs and does not re-ask resolved
  questions on re-review. Use unrelated PRs, including known new routes and ambiguous
  near misses. No fixing agent ran in this experiment.

## Does the quotation justify the exact behaviour?

The [evidence audit](evidence-audit.md) found 119 file quotations that only matched
the reviewed version at the cited path. To avoid giving repeated findings on a PR
most of the weight, I sampled one verified entry per PR and source class by stable
hash of case, configuration and finding ID. I also included every failed lookup.
The 45 entries cover 15 dev PRs. The readers saw the citation and request with both
revisions. They did not see the lookup result, source class, historical verdict or
original tier. I asked separately about support for the exact effect and the
safest action. The citation itself can reveal its origin.

| Evidence | Entries | Both found direct support | Both found only related support | Both chose Fix | Both chose Ask | Both chose leave | Action disputed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Head only at the named path | 12 | 2 | 8 | 1 | 2 | 0 | 9 |
| Present at base and head | 8 | 0 | 3 | 1 | 1 | 0 | 6 |
| Request | 10 | 1 | 2 | 1 | 1 | 3 | 5 |
| Unverified intent | 9 | 0 | 1 | 0 | 0 | 0 | 9 |
| Unverified alternative reading | 6 | 0 | 1 | 2 | 0 | 0 | 4 |

Other support judgements were contrary or disputed. In review-044 Q4 a new test
expressly checks the CLI default. In review-099 Q3 a new comment governs validation
of previously valid references but does not cover an edit that breaks restart. Both
citations were present only at head. Presence and relevance answer different questions.

The readers agreed on an action for only 12 of 45 entries. Claude recommended six
fixes and Codex 29. Of the five joint Fix choices, three were historically real, one
debatable and one older. Of 15 unverified quotations, 13 produced different actions.
The remaining two joint Fix choices included the historically older issue.
**Do not turn a head-only or unverified citation into automatic Fix permission.**
Show the source revision and whether the cited text could be checked. Keep the
worktree boundary and distinguish missing external context from a contradicted quote.
Use owner decisions to calibrate relevance before changing placement.

## Reproduction and cost

[Packet preparation](tools/prepare_judging.py) and [scoring](tools/decision_study.py)
use the frozen reports. The private run directory holds dev.json, snapshots, requests,
explanations and CLI output. Keep it outside this checkout. No held-out cases were used.

From this directory, prepare fresh packets with the following commands. These steps
do not call a model. Use a separate empty run directory with the dev definitions.
The repository argument points to the private evaluation clone.

```sh
python3 -B tools/prepare_judging.py "$RUN" "$REPO" repairs
python3 -B tools/prepare_judging.py "$RUN" "$REPO" joint
python3 -B tools/prepare_judging.py "$RUN" "$REPO" intent
python3 -B tools/prepare_judging.py "$RUN" "$REPO" text
```

For each text packet in judge-repairs, judge-joint and judge-intent, send the packet
independently to each judge from its isolated case directory. Claude was limited to
Read, Grep and Glob. Codex ran read-only without user configuration or subagents.
Save parsed answer objects beside each packet, replacing .txt with .claude.json
and .codex.json. Preserve the original Claude JSON as .claude.out. The scorer can
combine an omitted answer in .retry.out with the original and rejects missing or
duplicate keys. For judge-text run only GPT-6.1 Terra medium in the empty directory
and store each answer object with elapsed seconds in the matching .json file.

Claude reported estimates of $5.52 for repair matching, $2.57 for joint decisions
including the retry and $3.72 for evidence checks. Codex supplied no dollar cost.
Use an absolute RUN path. The following checks use existing results only. The unit
tests can run without private data.

```sh
python3 -B tools/decision_study.py "$RUN" repairs | cmp - repair-decisions.json
python3 -B tools/decision_study.py "$RUN" intent | cmp - intent-support.json
python3 -B -m unittest discover -s tools
```
