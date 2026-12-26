# Change Review offline experiment results

2026-12-17 · [Subsequent live results](live-results.md) · [Proposal](next-experiments.md) · [Per-case results](offline-screen.json)

**Keep the production settings for now.** The strongest immediate lead is the handling of incomplete checks. The output-route hypothesis still needs a model test. A closer look at the restart example changes the priority of that experiment.

These are offline analyses of saved dev reports, using the original Limitless case definitions and Git objects. I verified that all 98 base/head references for the 49 dev cases resolved. The offline comparisons use only the existing 17-case subset. No held-out cases were evaluated. The repeated whole reviews used Opus xhigh, while production uses high.

## What survives strict matching

| Codex run | Reported in saved score | Reported by named claim | Shown by named claim | Fix by named claim | Unnamed withheld entries |
|---|---:|---:|---:|---:|---:|
| 6.2 first | 13 | 13 | 11 | 5 | 99 |
| 6.2 repeat | 13 | 11 | 10 | 7 | 105 |
| 6.3 first | 14 | 11 | 9 | 4 | 110 |
| 6.3 repeat | 14 | 9 | 8 | 3 | 112 |

Each column except the last counts unique required defects out of 16. Shown includes Fix and Ask first. Reported includes all post-pairing tiers. The strict counts are lower bounds. Unnamed findings could be genuine. The difference between 13 and 11 on the 6.2 repeat comes from review-050 and review-070. Neither should be credited solely for being close to a known line. The original advantage attributed to 6.3 in discovery is unresolved.

The audit keeps two questions separate. A recorded match counts for recall. For attribution, it keeps the label's introduced flag even when the finding matches a recorded defect. Tempest's grader instead gives the recorded severity precedence. This explains why the audit counts 80 and 76 introduced real Fix entries on 6.2, against 83 and 78 in the original score. The first run's differences are review-050 F1 and review-103 F1 and F3. These deserve adjudication.

## Experiment results

### 1. Output route

I tested a cheap proxy for a newly exposed route. Select a focused Follow-up when its file is new relative to the base, Git did not detect a rename, the checker confirmed the behaviour, classified it as older and found no stated intent. Simulate putting those entries in Ask first, leaving Fix unchanged.

| Run | Additional Ask entries | Of which debatable | Additional named required defects shown |
|---|---:|---:|---:|
| 6.2 first | 13 | 9 | 2 |
| 6.2 repeat | 5 | 3 | 1 |
| 6.3 first | 8 | 5 | 1 |
| 6.3 repeat | 8 | 5 | 1 |

All gains disappear without review-070. Its digest and status files are both new. On the 6.2 repeat the helper-limit finding F27 was withheld with stated intent, so the proxy correctly leaves it alone. **Reject automatic promotion based on file creation.** Test the route and intent prompts separately on the same batches. Require evidence that the change introduced a distinct recipient or delivery route.

### 2. Independent scope reading

On 161 identical saved inputs from the older focused-built arm, the two xhigh reading runs disagreed on 12 placements. High disagreed with each xhigh run on 19. Each xhigh run moved seven judgement calls, one non-defect and six genuine entries out of high's provisional Fix list, while moving other entries back. No named required match changed sides. This compares existing effort settings. It cannot estimate the effect of removing the prior-check assertion. Compare baseline against blind, then blind against scope, with the same model and effort. Count both directions of movement.

### 3. Recovery

The narrow screen selects grounded, unusual-trigger minor findings with a recovery term in the title and a functional consequence. It selected four and five entries on the two 6.2 runs. None had named judgements. **The proposed example would not add a shown defect.** In the [repeat of review-050](data/models/opus-xhigh+codex-6.2-run2/reports/review-050.1.json), F8 is withheld but F6 already describes the interrupted prepare step under Ask first. F1 covers draft delivery under the same recorded defect. The other recorded defect concerns checkout trust. F9 describes that concern but its boundary-break category falls outside this screen. Investigate this separately before changing the trigger rule.

### 4. Related entries

I tested a display-only grouping rule across seven saved arms, 119 reports on the same 17 PRs. Both entries must be in the same tier, at the same file and line, with one focused and one general finding. Their titles must share at least three substantive tokens covering half the shorter title. The initial rule proposed 42 pairs. In the Fable review-070 report F9 matched both F1 (an active round) and F6 (a fresh approval). The latter is a different failure. Requiring a unique partner on both sides left 40 pairs, including 19 Fix pairs. The ambiguity guard was added after seeing this example.

The [preview](tools/group_report.py) retains every original entry with its evidence, reviewer identity and tier. Tests check preservation on all 119 reports. This establishes lossless presentation only. It does not establish that all 40 pairs need the same repair. Grouping can also change reading order. Keep production deduplication unchanged until independently judged.

### Additional observation about failed checks

Across the two 6.2 runs, six Fix entries had no completed check. All six came from review-093. Two were labelled older, two incorrect, one debatable and one genuine. On the original grading convention, sending those six to Ask first would change pooled genuine Fix share from 161/209 (77.0%) to 160/203 (78.8%) with no named required Fix lost. This is a retrospective simulation, concentrated on one PR. Test a single retry for missing answers followed by Ask first if still unresolved. Distinguish an outage from a successful check that concluded the claim was false.

## Reproduction and limitations

Use the existing private Limitless evaluation clone and case file. From this directory the following commands read saved data only.

```sh
E="$HOME/tempest/change-review-eval"
python3 -B tools/screen.py "$E/cases.backup.json" "$E/limitless-eval"
python3 -B tools/claim_audit.py "$E/cases.backup.json" data/models/opus-xhigh+codex-6.2/reports
python3 -B tools/group_report.py data/models/opus-xhigh+codex-6.2/reports/review-070.1.json
python3 -B -m unittest discover -s tools
```

In the JSON, route and recovery rows contain case, finding, class and any additional named required index. Overlap rows contain case, both IDs, tier and whether the partner is unique. Unchecked Fix rows contain case, ID, class and recorded index. A null index conveys no credit.

[The prompt generator](tools/experiment_prompts.py) takes a pristine Tempest prompt.rs or Accelerate change-review.mjs followed by route, intent, blind, scope or recovery. It prints an experimental copy. I built all five Tempest stage_eval variants at 308c163, checked JavaScript syntax and verified matching check and reading prompt bodies in Accelerate at the c610a4a tree. Stock stage_eval selects previously checked entries only. [The recovery input builder](tools/recovery_inputs.py) prepares separate inputs with explicit selection markers. I verified that the offline grader read all four and five candidates. Use those copies only for the check stage and cap any recovery recommendation at Ask first.

The first live pilot returned no answers because the CLI could not create its credential lock. No scores above use that batch. After authorization, the [live experiments](live-results.md) and [model comparison](second-opinion-models.md) ran on dev data. Whole-review confirmation of the proposed change and downstream repair tests remain open.
