# Harm ranking with the missing Ask first findings restored

2026-12-18 · [Previous audit](port-audit.md) · [Ratings and blind decisions](corrected-ranking.json) · [Scorer](tools/corrected_ranking.py)

**Keep Haiku 5.5 high for now.** The more expensive models put fewer findings
in the serious group. They did not put any more of the agreed serious findings
near the top of an owner's list. Sonnet high is the next model to compare if
owners say Haiku raises too many alarms. There are only five agreed serious
findings on three PRs. This experiment cannot establish equivalent accuracy.

## What changed

The [audit](port-audit.md#what-does-the-old-harm-comparison-still-tell-us)
found that the historical replay had 35 of today's 80 Ask first entries and
35 entries now withheld. I reran five passes across three models on the
same 17 focused-built dev reports with Tempest `5203e33`. All 45 newly
included entries reached Ask first through an open reading. Four of the five
agreed serious outcomes came from this group. One report had no eligible
entries. All five passes covered the same 18 batches with the same keys,
including the empty report in the comparison. The original input order
cannot be recovered from these historical reports.

I asked Claude Opus 5.5 high and GPT-6.2 Astra medium to read the base and
reviewed code independently. Each received the request and shuffled claims
without the tier, checker decision, harm rating or other reader's answer.
They graded the impact of leaving the issue in place. The earlier defect
labels ask whether the change introduced a bug. A judgment call can still
expose a user to harm. I kept the two measures separate.

| Inputs | Both serious | Both limited | Readers split |
|---|---:|---:|---:|
| Shared 35 | 1 | 16 | 18 |
| Restored 45 | 4 | 26 | 15 |
| All 80 | 5 | 42 | 33 |

All 33 splits ran in one direction. Astra called each serious, while Opus
called 32 limited and disputed one premise. For example, the readers
disagreed over whether defaulting an unspecified reviewer to a human was a
misleading label or corrupted review history. A model from the same family
also served as a reader. The agreed cases are a narrow subset, and neither
reader can substitute for an owner's judgment.

## What the owner would see

For each report I used Tempest's tie order (corroboration, severity, grounding,
file and line), moving serious entries to the front within Ask first. With no
harm ranking, four of the five agreed serious entries were already in the
first three positions on their respective reports. Every run brought the
fifth into view. I left disputed entries in the queue when counting positions.

| Model and effort | Marked serious | Of 5 agreed serious | Of 42 agreed limited | Of 33 split | Median batch | Est. USD |
|---|---:|---:|---:|---:|---:|---:|
| Haiku high | 32 | 5 | 4 | 23 | 27.5 s | $0.27 |
| Haiku high repeat | 29 | 5 | 2 | 22 | 27.8 s | $0.27 |
| Sonnet high | 20 | 5 | 0 | 15 | 14.8 s | $3.81 |
| Opus xhigh | 16 | 5 | 0 | 11 | 53.4 s | $11.83 |
| Opus xhigh repeat | 15 | 5 | 1 | 9 | 55.1 s | $11.87 |

Each of the three middle columns counts entries the ranker called serious.
Haiku's first run placed 12 more entries in that group than Sonnet. Eight
were disputed and four were agreed limited. With Astra alone as the reference
Haiku's first run matched 28 of its 38 serious calls and Sonnet matched 20.
With Opus alone both matched all five. This sensitivity is why reducing the
size of the serious group alone is a poor objective.

Haiku changed nine ratings on repeat, five shared and four restored.
Opus changed seven, three shared and four restored. The first Haiku and
Opus runs differed on nine shared and nine restored entries. Sonnet had
the shortest median batch time here but only one full pass.

Across the five runs, only four reports changed which findings were in
the first three positions. Of the 16 entries moving in or out, seven were
agreed limited. **Nine disputed cases could change the choice of model.**
Start owner adjudication with these, using IDs from the focused-built
reports. The JSON records which runs showed each under `top3_changes`.

| Review | Disputed entries moving in or out of the first three |
|---|---|
| 044 | F12, F13, F14 |
| 053 | F31, F33, F34 |
| 073 | F28 |
| 103 | F8, F10 |

The standard grader's older defect labels tell a different story. Of nine
labelled serious defects, Haiku and Sonnet marked six serious per run and
Opus marked five per run. No ranking model decided whether a finding should
be fixed, withheld or shown. A better position is not an additional detection.

## Exact inputs and port verification

I kept [two fresh dev reviews](pairing-after-check.md#original-reviewer-lists)
separate. One supplied 11 Ask first entries, the other six Follow-ups. All
17 original prompt keys differed from their final finding IDs. All three
models reproduced the recorded six serious and eleven limited ratings on
three batches. These 51 answers verify that transport and replay worked on
renumbered inputs. They provide no independent accuracy labels.

I regraded all eight runs offline with unmodified Tempest and mapped the raw
answers with the [Accelerate port check](tools/check_rank_port.mjs). Both
implementations accounted for all 451 ratings. Accelerate also flagged a
deliberately added expected ID in every comparison. The earlier
[explanation check](ranking-replay.md) found no blank reasons or literal
finding ID tokens in the 451 answers. It cannot verify the prose.

The Antigravity port of Tempest #168 and #169 used Accelerate `43d3bb1` as
its base. The tested script's Git blob was `851cc03f982dec61815fc73d983aeba0ac21816c`.
Its 89 tests passed. The [archive audit](tools/port_audit.mjs) preserved
2,024 citation results, caught wrong keys in all 186 nonempty check and
reading runs, and flagged shared omissions in all 186.

## Reproduction

Run from this directory using private dev-only definitions, an evaluation
clone and a private directory outside the research checkout. Keep prompts,
provider replies, logs, source and snapshots there. The exported JSON has
only IDs, classifications, batch mappings, counts, timings and estimates.

1. Copy the 17 `data/arms/focused-built/reports/*.1.json` files to
   `$RUN/inputs`. Use the [fresh pilot](pairing-after-check.md#reproduction)
   for `$RUN/fresh/reports`. Build Tempest's `stage_eval` example.
2. Run the command below with `REPORTS=$RUN/inputs` and an output directory
   under `$RUN` named `haiku1`, `haiku2`, `sonnet1`, `opus1` or `opus2`.
   Use model IDs `claude-haiku-5-5`, `claude-sonnet-5-5` and `claude-opus-5-5`.
   Use high effort for Haiku and Sonnet and xhigh for Opus. Repeat only the
   first pass per model under `$RUN/exact` with the fresh reports.

```sh
"$STAGE_EVAL" --stage harm --reports "$REPORTS" --cases "$RUN/dev.json" \
  --repo "$REPO" --labels data/labels.json --out "$OUT" --agent claude \
  --jobs 2 --model "$MODEL" --effort "$EFFORT"
```

3. Use the same inputs and output with `--grade-only --compare "$CONTROL"`,
   dropping agent, jobs, model and effort. Use the corresponding Haiku first
   pass as the control. For the live repeats and exact runs I shortened the
   queue lock in a temporary build so each worker released it before running
   a case. The original loop held it through the case. The stock binary
   handled final grading. Batch times include tool use and vary with load
   and caching. Dollar amounts are Claude's estimates for ranking only.
4. Prepare `python3 -B tools/prepare_judging.py "$RUN" "$REPO" harm` and
   follow the [blind judging procedure](pairing-trial.md#reproduction).
   Verify the private runs with the commands below. New calls can differ.

```sh
python3 -B tools/corrected_ranking.py "$RUN" | cmp - corrected-ranking.json
node tools/check_rank_port.mjs "$PORT" "$RUN"
python3 -B -m unittest discover -s tools
node --test tools/port_audit.test.mjs
```
