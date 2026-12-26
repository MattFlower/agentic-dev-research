# Can ranking explanations survive renumbering?

2026-12-17 · [Evidence audit](evidence-audit.md) · [Paired answers](ranking-replay.json) · [Scorer](tools/decision_study.py)

**Make each harm explanation stand on its own and check the output before saving it.**
Tempest numbers findings again after ranking and after carrying earlier findings into a
new round. A sentence referring to another number can silently point to a different
problem. The model can state the consequence without knowing the final order.

## What the replays cover

I selected the six PRs in the second Opus xhigh plus Codex 6.2 run with a finding
number in an Ask first harm explanation. These were reviews 053, 097, 099, 103, 106
and 128. I replayed Haiku 5.5 high twice per prompt, with the same keys and batches
within each comparison. The [experimental prompt](tools/experiment_prompts.py)
requires a concrete, self-contained reason and reserves keys for the structured field.
I checked the free text for a standalone F followed by digits, case-insensitively.
That measures the opportunity for a stale reference. It does not prove a particular
number later changed or that an explanation is otherwise correct.

**The stock replay misses 21 of 51 Ask first findings.** In Tempest `308c163`,
`change_review/replay.rs::to_weigh` calls `before_questions`, resetting the reading
to One. Twenty entries reached Ask first through an open reading. One more
(review-099 F11) depended on the original placement before checking, which cannot
be reconstructed from its final Ask tier alone. Four of the seven original Ask
explanations with references dropped out. The problem is still present in the
snapshot inspected at `d65b477`.

The stock input therefore has 30 Ask entries and 13 Follow-ups. I repeated the
experiment on every saved entry with a harm explanation, covering all 51 Ask entries
and 13 Follow-ups. These are overlapping samples. Neither recreates the original
pre-sort keys or batch order. A durable harness fix should record which findings were
actually sent for ranking, with their original order, input IDs and unanswered entries.
Selecting only completed explanations would bias future comparisons with incomplete runs.

## Results

| Selection | Prompt | Findings per pass | ID mentions, passes 1 / 2 | Serious, passes 1 / 2 |
|---|---|---:|---:|---:|
| All ranked | Baseline | 64 | 5 / 3 | 35 / 36 |
| All ranked | Standalone | 64 | 0 / 0 | 37 / 37 |
| Stock | Baseline | 43 | 0 / 1 | 27 / 26 |
| Stock | Standalone | 43 | 0 / 0 | 28 / 28 |

Across the full comparison, six distinct entries generated the eight references.
The revised prompt eliminated all eight in these replays. The total of 128 answers
per prompt includes repeated findings on six deliberately selected PRs. It cannot
estimate the frequency or reduction on future reviews.

On the full set, ratings changed on two entries in the first paired comparison and
one on the repeat. Rerunning the baseline changed one and rerunning the variant
changed two. One Follow-up, review-103 F13, was limited in both baselines and
serious in both variants. The new explanations described an unredacted object key
without establishing a reachable input. Preserve the requirement for a realistic
trigger when making the explanation self-contained. A change in rank affects
attention, not permission to fix. The experiment does not show better ranking accuracy.

The stock comparison changed three ratings on the first pass and two on the second.
The two baselines differed by three and the two variants by two. Stock would have
made the referencing problem look much rarer. Both the selection and the composition
of batches changed when the missing entries were restored, so the difference cannot
be attributed to the omitted entries alone. All 76 batches completed and all 428
answers were scored. Claude's estimate across both selections was $1.13.

## A fallback that preserves the decision

The [preview](tools/decision_study.py) omits only the explanation when it contains an
ID token. It preserves the finding, tier, harm rating and any carried identity. Across
the 119 archived reports it would omit 36 of 699 Ask explanations and 14 of 191
Follow-up explanations, including 26 of 240 and 12 of 106 serious ones respectively.
That checks the rule's reach on historical outputs. It is not an estimate of how
often the fallback would be needed with the revised prompt.

Apply this check before saving new answers. If a reason is omitted, render the
seriousness label with the existing claim and evidence. Avoid a dangling heading or
a guessed cross-reference. The token check can also suppress a legitimate code
identifier such as a keyboard key. If that matters, use opaque batch keys with a
distinct namespace and reject references to those keys. A deliberate cross-link
needs a stable identity resolved at display time. A regenerated display number is
not a stable identity.

## Reproduction

Build Tempest's `stage_eval` example in an isolated source copy at `308c163`.
Use pristine source for the stock baseline. For the new prompt, run
`python3 -B tools/experiment_prompts.py PATH_TO_PROMPT_RS standalone` and put its
output in the copy's prompt.rs. For both full-input variants run the same generator
on a pristine replay.rs with the `ranked` option. Both files live under
`crates/tempest-core/src/change_review/`. Build separate binaries and restore
pristine input before each build.

For each arm and repeat, the following command uses the configured Claude account
and a private dev-only run directory. BIN selects the binary and OUT must be distinct.
The stock directories are harm-base1, harm-standalone1, harm-standalone2 and harm-base2.
The full directories are fullharm-base, fullharm-standalone, fullharm-standalone2 and
fullharm-base2. I used two jobs for stock and one for full. The full baseline and
variant ran concurrently.

```sh
"$BIN" --stage harm --agent claude --model claude-haiku-5-5 --effort high \
  --reports data/models/opus-xhigh+codex-6.2-run2/reports --labels data/labels.json \
  --ids review-053,review-097,review-099,review-103,review-106,review-128 \
  --cases "$RUN/dev.json" --repo "$REPO" --out "$OUT" --jobs "$JOBS"
```

After the runs, `python3 -B tools/decision_study.py "$RUN" ranking | cmp - ranking-replay.json`
checks the paired outputs without any model calls. Run the unit tests from this
directory with `python3 -B -m unittest discover -s tools`.
