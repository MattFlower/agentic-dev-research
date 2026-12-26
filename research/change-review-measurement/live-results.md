# Change Review live dev experiments

2026-12-17 · [Subsequent model comparison](second-opinion-models.md) · [Plan](next-experiments.md) · [Offline screens](offline-results.md) · [Paired answers](live-results.json) · [Uncertainty](stage-deltas.json)

**Keep both production implementations unchanged.** No prompt met the predeclared gates. The best lead is a second opinion on selected Follow-ups with an Ask first ceiling. It recovered two required defects from a single PR. Establishing whether this generalizes needs additional independently labelled PRs with new delivery routes and equivalent older routes as controls. I did not advance a candidate to full-suite confirmation or agent-applied repairs. At this stage 32 dev PRs were outside the diagnostic set. The subsequent model comparison used seven of those. The held-out split stayed excluded.

## What the reviewers actually found

I ran the production configuration end to end on two diagnostic PRs using Tempest 308c163. Both reviewers and the focused pass finished on both PRs. I gave all 33 findings, including hidden entries, to two independent judges. Claude Opus 5.5 high and Codex GPT-6.2 Astra medium saw the request, base and head snapshots, recorded defect summaries and claim text. They did not see the tier, prior checker answer or reviewer identity. Both judges matched the same four required defects.

| Two fresh dev PRs, four required defects | Reported | Shown | Fix |
|---|---:|---:|---:|
| Harness with historical labels and location fallback | 4 | 4 | 3 |
| Independent claim matches | 4 | 3 | 1 |

Only 3 of the 33 titles already had a judgement. The location fallback credited two defects to a single Fix entry on review-050. That entry concerned interrupted delivery. The other defect, checkout trust, was in Ask first. In review-070, the digest issue was in Ask first and the status issue went to Follow-ups. All 11 Fix entries were called real by both judges, including several related status claims. These two PRs were selected because of known problems. Their percentages should never stand in for the product's average precision or recall.

Two additional previously unnamed claims in the second historical 6.2 run were confirmed by both judges. Review-050 F9 matches required index 0 and review-070 F27 matches index 0. This closes the gap between the offline lower bound of 11 reported and the historical 13 reported for that run. The new judgements are separate from the frozen historical labels.

## What the checker changed

Across 258 identical candidate findings from 17 dev PRs, all four checks answered every item. Required counts are unique defects among 13 named required matches that reached this stage. This is before the reading question.

| Checker | Required shown | Required Fix | All Ask first | Judgement calls in Fix | Older in Fix |
|---|---:|---:|---:|---:|---:|
| Baseline A | 11 | 7 | 68 | 43 | 8 |
| Baseline B | 11 | 7 | 61 | 44 | 9 |
| Compare routes | 13 | 5 | 83 | 39 | 9 |
| Check intent against recipient | 11 | 7 | 63 | 46 | 9 |

**Reject the broad route change.** It moved review-070 F31 and F33 to Ask first, but moved required defects in review-073 and review-099 out of Fix. The intent prompt changed which defects reached Fix without increasing recall. Its nominally unchanged count hides a swap between review-099 and review-103.

On the five-PR repeat, route comparison increased Ask entries from 18 to 28. The original labels show one additional required defect. The additional independent judgements confirm a second, review-070 F27. Both improvements belong to the same PR. On the fresh pilot replay the missing status issue moved into Ask first, too. The gain disappears when that PR is removed.

**A narrower option is worth testing on more PRs.** After seeing the broad results, I simulated a second opinion only for focused Follow-ups in newly added files. A confirmed new path can move only to Ask first. Apply this to [the cached route answers](route-rescue.json) and the two baselines gain the same two required defects while keeping all seven in Fix. This costs five or six extra Ask entries, including two or three judgement calls. The repeat and the fresh review each regain the status issue. The repeat's explicitly withheld digest finding stays withheld. This simulation reuses answers from full batches. Calling the checker on selected entries alone might change the answers, and there is still only one PR with a recall gain.

### Running the second opinion by itself

I reran 15 selected entries in seven smaller batches. The model still flagged both required issues on the first saved review, but it changed its explanation for F33 from a new route to a directly faulty edit. The same switch occurred for F22 on the fresh pilot. Requiring exactly the new_path answer therefore recovered just one of the two on the first review, one on the repeat and zero on the fresh pilot.

If either a confirmed new path or a directly faulty edit triggers **Ask first only**, the first baseline gains four Ask entries. Two are required, one is another real finding, and one is debatable. The repeat gains two Ask entries, one required. The fresh pilot gains one, required. No Fix entries change by construction. This alternative was identified after observing those answers. All its gains are still on review-070. The targeted rows in the JSON show the raw decision and a boolean for the strict new_path rule. No automatic fix is authorized by this experiment.

## Checking scope independently

The reading question received 143 findings. One baseline omitted review-053 F30. The table uses the 142 findings answered by every arm. There were seven unique required defects here.

| Reading prompt | All Fix | Genuine Fix | Judgement calls in Fix | Non-defects in Fix | Required Fix |
|---|---:|---:|---:|---:|---:|
| Baseline A | 101 | 77 | 17 | 2 | 6 |
| Baseline B | 98 | 72 | 17 | 4 | 5 |
| Remove prior endorsement | 99 | 77 | 13 | 4 | 6 |
| Repeat without endorsement | 100 | 73 | 19 | 3 | 5 |
| Also ask about narrowest repair | 86 | 68 | 10 | 3 | 5 |

Every arm left five older findings in Fix. **The first improvement failed to repeat.** Removing the endorsement averaged one fewer judgement call, with a paired interval spanning four fewer to 1.5 more. The longer scope prompt shifted more work to Ask. Against the baseline mean it removed 7 judgement calls and 6.5 genuine entries from Fix. It also lost half a required Fix on average. No change here clears the decision gates.

## Recovery and duplication

- **Recovery.** The checker would put six of the nine selected claims into Fix before reading, two in Ask and one in Withheld. The experiment allowed at most Ask. Both judges called five real. The other four split between real and older or invalid. The only required matches were two versions of the interrupted prepare issue, already covered under the same recorded defect. This screen offers no measured increase in unique required recall. The missing checkout-trust claim falls outside the screen.
- **Overlap.** Of 40 pairs across 119 saved reviews, 35 received two “same” judgements, two received two “partial” judgements and three split. Neither judge marked a pair distinct. All 40 retain both entries in the [preview](tools/group_report.py). Merging automatically would risk hiding additional failures in five pairs. Repeated reports share PRs and are not independent trials.

## Measurement details

The main comparison replays the same historical first-run 6.2 findings with Opus 5.5 high. The check stage runs before the separate reading question. Reading uses the saved checker decisions, so it has a different input set. Do not add the two stages' movements together. Outcomes use the [strict audit](tools/claim_audit.py) and the original named judgements. Unknown claims get no recall credit. Real means labelled real and introduced, which can differ from the official grader's treatment of recorded defects. Baseline A and B are separate invocations. A stage result does not measure discovery, final report precision or downstream repair quality.

Paired deltas compare trial means to baseline means with each PR as one cluster. The [bootstrap](tools/stage_deltas.py) resamples 17 PRs with replacement 10,000 times, keeping repeats together and counting unique required indices per PR and run. Each output triple is the change in total entries or unique defects over 17 PRs and the lower and upper 95% percentile limits. These describe this development sample. They do not correct for choosing the experiments after inspecting it.

The [prompt generator](tools/experiment_prompts.py) produces the experimental copies. Tempest compiled all five variants and Accelerate's corresponding prompt bodies matched. Production files were unchanged. The extra output-route replay used repeat reports on review-044, 070, 073, 103 and 106. These five overlap the original sample. The current-default pilot also had the baseline and route check replayed on identical claims. No held-out cases were used.

The 347 successful replay batches reported $236.92 in Claude usage estimates, including the extra repeats and targeted batches. The successful Claude judge packets reported another $9.22. These amounts exclude the two end-to-end reviews and Codex judging. They are model-reported estimates, not a bill. One individual reading answer was missing despite a successful batch.

Raw responses and scratch inputs remain local outside the repository. The research outputs contain only finding identifiers, classifications and aggregate statistics. The sandboxed credential failure and model selection failures produced no usable answers. For standalone judging, the older Codex CLI on PATH rejected the requested model and its own default. The installed Homebrew CLI 0.178.0 accepted the original 6.2 pin. Two Claude packets returned extra keys, which were discarded after checking that every requested key appeared once.

## Recomputing the comparison

The local run root is a temporary directory. The JSON files here hold the compact, non-source results. With the raw runs available, run the following from the measurement directory. Set RUN to the run root and REPO to the private evaluation clone. The first two commands also check that paired batches refer to the same finding IDs.

```sh
python3 -B tools/route_rescue.py "$RUN" "$REPO" | cmp - route-rescue.json
python3 -B tools/live_summary.py "$RUN" | cmp - live-results.json
python3 -B tools/stage_deltas.py | cmp - stage-deltas.json
python3 -B -m unittest discover -s tools
```

The last two commands require only the research checkout. The paired rows are indexed by case and finding. Their first two fields are the frozen label and required index, followed by placements in the order specified in columns. A null required index confers no credit. The separate gaps section records the additional judge decisions without silently changing the original labels.
