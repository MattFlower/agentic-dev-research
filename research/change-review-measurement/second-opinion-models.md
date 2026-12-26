# Which model should give the second opinion?

2026-12-17 · [Prior experiments](live-results.md) · [Per-finding results](second-opinion-models.json)

**GPT-6.1 Terra at medium effort is the choice for an opt-in shadow trial.** It was the only setting that answered every saved question and made the same escalation decision twice on all 15 findings. It surfaced both known defects in every wording. Its median batch took 15 seconds. Low effort saved about 1.6 seconds and surfaced one additional judgement call on the repeat.

This recommendation covers one step. Leave discovery, pairing, the main checker, scope reading and ordering unchanged. A disagreement about whether an issue belongs to the change warrants a human decision. Never turn that disagreement into an automatic fix.

## The decision the models made

The first checker confirmed the behaviour and assigned it to older code. For a focused finding in a newly added file that would become a Follow-up, the [route prompt](tools/experiment_prompts.py) independently compares entry point, recipient, guard and observable effect at base and head. The second checker sees the request and the claim without the first checker's verdict. It receives the ordinary check prompt plus the route question.

Count a recommendation for **Ask first** when the second checker confirms the claim and attributes it to the change or a new route. Both raw Fix and raw Ask map to Ask first. Otherwise leave the entry in Follow-ups. Missing answers are counted separately. A batch failure must be visible. Never suppress an existing finding or change a Fix entry. The simulation measures escalation only, before matching old decisions or applying fixes.

## Saved Follow-ups

The same 15 claims in seven batches went to each setting twice, with batch groups in reverse order for the repeat. Four are presentations of two required defects from review-070. Three describe the status issue and one the digest issue. Two others are genuine non-required findings, eight are judgement calls and one predates the change. Reused claims and reruns are correlated. Counting all eight required presentations across two runs as independent defects would exaggerate the evidence.

| Model and effort | Required presentations surfaced | Extra real entries¹ | Judgement calls | Older | Unanswered | Median / slowest batch | Claude estimate² |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.1 Terra medium | 8/8 | 4 | 4 | 0 | 0 | 15.2 / 23.3 s | — |
| GPT-6.1 Terra low | 8/8 | 4 | 5 | 0 | 0 | 13.7 / 21.5 s | — |
| GPT-6.2 Sol medium | 8/8 | 4 | 6 | 1 | 0 | 36.3 / 68.8 s | — |
| Sonnet 5.5 high | 8/8 | 4 | 4 | 0 | 1 | 29.9 / 57.8 s | $5.65 |
| Haiku 5.5 high | 8/8 | 4 | 7 | 0 | 0 | 61.8 / 119.1 s | $0.38 |
| Opus 5.5 high | 7/8 | 4 | 4 | 0 | 0 | 22.7 / 63.6 s | $7.75 |

¹ Counts over two runs. The other two real entries describe the same truncation issue. Simply showing all 15 entries twice would surface all eight required presentations, all four extra real entries, 16 judgement calls and two older entries. Keeping all Follow-ups where they are creates no extra Ask entries but recovers none of these defects.

² Totals for the 14 saved batches per setting. Claude CLI estimates exclude whole reviews, transfer, controls and judging. Codex did not return a price through stage_eval. A dash means unknown. Timing is wall time for one checker batch under concurrent local load. It does not measure the entire review. No comparative dollar ranking across providers is supported.

All settings recovered the two unique required defects somewhere in each pooled set of 15. That masks a practical miss. Opus left the status issue in Follow-ups on the first five-entry digest batch, so that particular review would still miss it. Sonnet skipped one debatable control on review-106. Sol escalated an older issue on the first run. Haiku was the lowest-priced Claude setting but took the longest and added three more judgement calls than Terra medium over two runs. On a Claude-only installation I would test Sonnet first when latency matters and Haiku first when minimizing Claude spend.

## Seven additional reviews

I ran the unchanged Tempest 308c163 pipeline once on each of review-051, 052, 056, 069, 076, 101 and 119. These were deliberately chosen dev cases with newly added source files across different features. They include related revisions, and all have recorded defects. This sample cannot estimate the frequency of the extra step on a typical PR. The held-out split remained excluded.

Across 135 findings, 16 were Follow-ups. Only review-069 F22 qualified. Every setting escalated it on both passes. Neither independent judge matched it to a recorded defect. Both traced the same code. Claude classified it as older because the existing feed already sent unredacted titles to agents. Codex called it real because an optional hook now delivers them automatically when a session starts. I recorded it as disputed. This is a good example of what an owner might need to decide. It contributes zero confirmed additional required defects.

That leaves the same limitation as before. The demonstrated recall gains all come from the digest and status change in review-070. The other six fresh reviews had no candidate, and review-069 is related to review-070. A more expensive checker cannot address missing candidates upstream.

## Can they reject a plausible but invalid claim?

I ran one diagnostic pass on 31 previously shown, checked findings from the first saved 6.2 arm. These were all focused claims in added files outside review-070. They came from seven other dev snapshots. The first checker had already accepted them, so this deliberately selects mistakes that are difficult for that checker. They would never trigger the actual second opinion. Results below count the decisions each model would make if asked anyway.

| Setting | Required retained / 4 | Invalid escalated / 5 | Debatable escalated / 10 |
|---|---:|---:|---:|
| Terra medium, Terra low and Sol medium, each | 4 | 5 | 10 |
| Opus high and Sonnet high, each | 4 | 4 | 10 |
| Haiku high | 3 | 4 | 10 |

All settings surfaced all 11 other real findings and one older finding. Haiku missed review-103 F8. Every model accepted review-044 F10, even though the only caller able to supply the missing field checks it first. The three Claude settings rejected the same invalid origin claim, review-078 F3. Terra and Sol recommended surfacing every control. This limits the recommendation to deciding whether to revisit a confirmed Follow-up. The current prompt is a weak independent filter for false claims.

## Decision and limits

The 144 replay batches requested 378 per-finding decisions and received 377. Across the saved comparison, transfer and diagnostic batches combined, the CLI estimated $13.51 for Opus, $9.74 for Sonnet and $0.69 for Haiku. No cross-provider dollar comparison or complete account cost is available. The extra low-effort Terra comparison was added after seeing the first medium-effort runs. Margins of one or two entries are exploratory.

## Implementation plan for Tempest and Accelerate

Tempest merged the opt-in trial in PR #165 (`aa5b21a`), included in 0.51.0.
The Accelerate port started from `9e43711` after re-review merged. The following plan
records the research decision. Use the merged Tempest behaviour and tests for parity.

1. **Select after the normal review settles.** Start with first reviews only. In Tempest use
   the result of `decide::settle` in `change_review/mod.rs`. In Accelerate use the result of
   `settle` in `skills/change-review/scripts/change-review.mjs`. Respect prior owner decisions.
   Skip incomplete reviews, re-reviews, carried findings and architecture checks.
2. **Use the [tested eligibility rule](tools/screen.py).** Require a focused Follow-up with
   `holds=yes`, `cause=before` and no stated intent. The file must be added in the reviewed
   diff, with rename detection enabled. Exclude untracked files outside that diff. All 15
   saved candidates had the same three original answers (yes, before, none).
3. **Ask independently.** Give `gpt-6.1-terra` at medium effort the same read-only snapshot,
   request and claims, with the [route question](tools/experiment_prompts.py) added to the
   standard checker prompt. Omit the original verdict. Use normal checker batch limits and
   timeouts. Skip the call when nothing qualifies.
4. **Record a possible move only.** A confirmed new route or faulty edit that the checker
   would place in Ask first or Fix counts as “would ask”. Keep the Follow-up in place.
   Log missing or malformed answers, stale snapshots, timeouts and unavailable models
   separately from negative decisions. Never retry with a different model automatically.
5. **Test parity.** Cover a new recipient, an equivalent renamed route, a prior dismissal,
   explicit intent, an empty batch and a partial response. Compare the two implementations'
   candidate IDs and proposed moves. With the trial on or off, the same baseline inputs must
   produce identical visible lists, ordering, saved decisions and instructions to the fixing agent.

## Evidence needed before showing recommendations

Keep a separate local record of review and finding IDs, model and effort, route classification,
proposed action, elapsed time, failures and subsequent owner decisions. Avoid copying source,
requests or raw responses into the research data. Count reviews with no eligible findings too.

Use unrelated PRs that add new recipients or effects and matched controls where an existing
route is only renamed or moved. Of the 49 dev cases, 25 were outside the 17 diagnostic and
seven additional reviews in this sequence. Check for related revisions before treating any as
independent. Keep held-out cases excluded.

Have two readers judge claims without seeing the model's answer or the original tier. Compare
to the unchanged review on the same findings. Count additional required defects once per PR
and mechanism, extra Ask entries by judgement, owner decisions, missing answers and added
review time. Report disagreements separately. Repeat the comparison after removing the most
productive PR. A user-facing trial needs a gain across unrelated changes and an acceptable
burden of extra questions on unchanged routes. Even then, the proposed ceiling is Ask first.

## How to repeat the comparison

The [scorer](tools/second_opinion.py) checks batch membership, model IDs reported by Claude, missing responses, repeated decisions and cost coverage. The Codex IDs are the pinned command arguments. The Tempest harness does not echo the resolved Codex model in the result. The scorer consumes local reports and stores only decisions, labels, timing, costs and identifiers in the research results. In the results, raw fix and ask both mean escalation to Ask first. The changed list compares final actions and counts missing responses separately.

Use an isolated Tempest 308c163 source copy with [the route variant](tools/experiment_prompts.py) of prompt.rs. Build the stage_eval and review_eval examples. Keep the review_eval copy used for first reviews on the original prompt. The private run root contains dev.json with only dev cases and the pilot's current/reports. Select the finding IDs listed in [route-rescue.json](route-rescue.json) for check-A, base-repeat and base-current from the first and second saved 6.2 arms and the fresh pilot respectively. Use the entire candidate list, regardless of the cached boolean. Keep the original order within each case and put the filtered reports under targeted-GROUP.

For fresh reviews, the source folder is tier-transfer/reports. Use the scorer's --prepare REPO to select eligible entries. Generate independent judging packets with [prepare_judging.py](tools/prepare_judging.py) in transfer mode. Judge the claims on base and head with Opus 5.5 high and GPT-6.2 Astra medium, hiding the model decisions and first review tiers. Use --controls REPO on the scorer for the diagnostic set. These preparation steps require the local case repository.

Each live command below uses the configured model account. MODEL, AGENT and EFFORT come from settings in the results. Use unique output folders per setting and repeat. Run the three saved groups and transfer twice, and controls once. The second saved pass reverses the group order.

```sh
"$RUN/stage-route" --stage check --agent "$AGENT" --model "$MODEL" --effort "$EFFORT" \
  --reports "$RUN/targeted-$GROUP" --out "$RUN/tier-$NAME-$REPEAT-$GROUP" \
  --cases "$RUN/dev.json" --repo "$REPO" --labels data/labels.json --jobs 1
```

To check the aggregates from existing local outputs without calling a model, use the following commands from this directory.

```sh
python3 -B tools/second_opinion.py "$RUN" --transfer --diagnostic | cmp - second-opinion-models.json
python3 -B -m unittest discover -s tools
```
