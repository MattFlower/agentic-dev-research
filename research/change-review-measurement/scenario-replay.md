# What the checker sees after two reviewers agree

2026-12-18 · [Pairing study](conflict-context.md) · [Experiment and scorer](tools/scenario_replay.py) · [Decisions](scenario-replay.json)

**Test separate explanations in shadow mode. Keep the lead decision and
fix instructions unchanged.** When another reviewer described extra work,
an explicit second assessment preserved the trigger and consequence in
seven of eight blind comparisons. The readers split on the eighth. Feeding
the second scenario to the existing checker without asking about it
preserved three. The baseline preserved none. These are four triggers
repeated twice across two requests. They measure information available to
a reader, not the number of defects a developer would fix.

## What we changed

Tempest picks one account when two reviewers report the same failure.
The checker sees that account's scenario, even if the other reviewer
described another way to trigger the problem. I compared three versions
of the first check with Claude Opus 5.5 high.

| Version | Input | Output |
|---|---|---|
| Baseline | Current lead account | Current checker fields and explanation |
| Both scenarios | Lead plus the other account's scenario | Same as baseline |
| Separate assessment | Same two scenarios | Lead decision plus a separate explanation and a label for the other account |

The third prompt asked for a narrow repair of the lead and a trace of what
would still fail. The extra assessment could say the repair covered both
scenarios, more work remained, the other allegation was unsupported, or
the answer was uncertain. The checker still decided whether the lead held,
where it came from and whether it was intended. The extra fields never
went into the placement rules.

Each version ran twice on the same 21 visible matches from four dev
reviews. I preserved the lead's title, file, line, evidence, severity and
reviewer credit. Only the second scenario was added. A second account at
another location therefore still relied on the description to identify
that location. I selected the paired findings in saved report order, one
batch per review. This reconstructs the checker inputs for the comparison.
The original production batches also contained unpaired findings.

## Which claims require more work?

Opus 5.5 high and GPT-6.2 Astra medium independently inspected base and head
in isolated dev snapshots with the request and both original accounts.
They did not see checker outputs or tiers. The question was directional.
After the narrowest natural fix for the **lead**, would any supported
trigger in the other account still fail? A broader lead can cover a
narrower one even where the reverse is false. This explains why the
[earlier three partial matches](conflict-context.md#what-went-missing)
yielded two lost triggers in the pilot.

The pilot used the same two deliberately selected reviews. I picked two
additional dev reviews for their high number of previously corroborated
findings, then ran discovery again with Opus high, Astra medium and Codex's
focused pass. Their original lists yielded 13 visible pairs. Inspection of
the dev definitions and Git history showed that review-052 and review-053
use identical requests. The head of 052 is an ancestor of the head of 053.
There are only **three distinct requests** here. Treat the CI cases as
related revisions. No held-out cases were used.

| Review | Visible pairs | Lead covers both | Additional work | Readers split |
|---|---:|---:|---:|---:|
| 053, pilot CI | 6 | 4 | 2 | 0 |
| 106, pilot output handling | 2 | 2 | 0 | 0 |
| 052, earlier CI revision | 6 | 4 | 1 | 1 |
| 069, status and digest | 7 | 6 | 1 | 0 |
| **Total** | **21** | **16** | **4** | **1** |

## Does the explanation preserve the extra trigger?

I shuffled each version's explanations and removed model, run, tier and
decision labels. Readers received both claims, the request and access to
the two revisions. To count as retained, the explanation itself had to
describe the additional supported trigger and consequence. For the
separate assessment I combined the ordinary explanation with the extra
one. The latter is longer and can give away which treatment it came from.
The checker and one judge also share a model family.

| Agreed extra trigger, saved report ID | Baseline | Both scenarios | Separate assessment |
|---|---:|---:|---:|
| 053 F2, crash after claiming a retry but before sending it | 0/2 | 0/2 | 1/2 plus one split |
| 053 F16, a missing check name clears an outage | 0/2 | 1/2 | 2/2 |
| 052 F1, a rate-limited request consumes the retry | 0/2 | 2/2 | 2/2 |
| 069 F4, advice to resolve an already successful run | 0/2 | 0/2 | 2/2 |
| **Both readers counted it** | **0/8** | **3/8** | **7/8** |

On 053 F2 the disputed explanation traced the crash, the stuck claim and
the missing notification. It then called keeping the claim deliberate.
Opus treated that as dismissing the problem. Astra counted the mechanism
as preserved. This is a reason to keep the factual trace separate from
permission to change a retry policy.

On 069 F4, fixing which status takes precedence after a PR closes still
leaves a different instruction telling an agent to resolve a run that
cannot be resolved. This is the only confirmed example outside the CI
request. Both readers also inspected 052 F2, where they disagreed on
whether fixing unavailable job logs would naturally handle a stale
default branch. Both variants with the extra scenario mentioned that
path twice. It is excluded from the four confirmed examples.

The **label alone is unreliable**. The structured checker marked seven
of eight confirmed examples as requiring more work. These are different
seven from the text result. In one 053 F16 answer it traced the separate
missing-name branch but labeled the repair shared. Conversely, it marked
053 F4 as requiring additional work twice. Both readers found that letting
the existing logic run instead of returning early addressed both effects.
On the 16 covered pairs it therefore flagged two of 32 observations,
both on the same pair. The one disputed pair was marked shared twice.

For two further controls I replaced only the additional scenario with a
false assertion in a private copy. The actual code records the retry claim
before the request and explicitly excludes cancelled checks from main
failures. The checker rejected both inverted claims on both passes while
accepting the original leads. Four answers to two constructed examples
cannot estimate a production false-positive rate.

## What happened to permission to fix?

I graded the first-stage placement with Tempest's own rules. All 126
regular answers and four controls parsed and passed the original grader's
batch and input checks. Regular results below cover two passes over all
21 pairs. Timing is per batch across eight batches per version, with
concurrent jobs, load and caching. Dollar amounts are Claude CLI estimates
for these checker calls alone.

| Version | Fix | Ask first | Changes on repeat, out of 21 | Median batch | Estimated USD |
|---|---:|---:|---:|---:|---:|
| Baseline | 35 | 7 | 3 | 64.7 s | $5.84 |
| Both scenarios | 36 | 6 | 2 | 58.3 s | $5.72 |
| Separate assessment | 37 | 5 | 3 | 91.7 s | $6.92 |

All three versions agreed on every placement on the first pass. On the
second, the structured version put 052 F1 and 069 F6 under Fix where the
baseline put them under Ask first. The first concerned whether a comment
justifying consumption of an uncertain retry also justified a definite
refusal. The second concerned whether omitting reviewer identity was
deliberate. The simpler variant moved 069 F15 from Ask first to Fix.
The disagreements concerned intent. The unchanged baseline also changed
three decisions on repeat. These data do not separate ordinary variation
from a prompt effect. They do show that a shared call cannot guarantee
identical placement merely by instructing the model to keep the fields
independent.

This is the stage before the reading question and final placement. For
example, 053 F16 was in Ask first through an open reading in the saved
report. All six first-stage replays put it under Fix. No final tier or
agent permission actually changed. The experiment never applied patches
or measured required-defect recall.

## Implementation boundary

**Follow-up on 2026-12-19.** The [offline repair trial](fix-outcomes.md)
tested what fixers did with these explanations on two dev cases. Expand
the executable checks before starting a live trial. A later shadow run
can measure operational costs and frequency without owner ratings.

The existing parser in `change_review/mod.rs::parse_checks` reads the
ordinary check fields. The separate explanation is available in the
experimental raw response only. The report renders `check.why` in
`page.rs::found_by_alone`. Inspecting the four structured pilot responses
for 053 F2 and F16 confirmed that their ordinary explanations omitted the
extra trigger. Shipping just a prompt change would discard the useful part.

The next test should preserve both accounts in memory while Pairing still
has them, then run the extra assessment after the normal decision on
visible corroborated pairs. Keep the settled report immutable. Use a stable
association with the pair through renumbering. Failure or cancellation
should leave the original review usable. Record aggregate outcomes and
latency. Keep source text and model explanations out of telemetry. Never
assign both reviewers' credit to the additional trigger automatically.

Measure how often the trace changes what an owner or fixer would do, how
often it adds unsupported work, and whether the actual fix resolves both
triggers. Include unrelated requests and re-reviews. This study measured
an augmented checker in the same call. A separate post-review call still
needs its own cost and accuracy measurement. No product code changed.

## Reproduction

Use a private run directory outside this checkout, the evaluation clone
and definitions containing dev cases only. Keep prompts, source, unredacted
provider replies, snapshots and explanations private. Run the Python tools
from this directory. The saved [results](scenario-replay.json) contain
classifications, identifiers, timing and cost estimates.

1. Start with the [captured reviews](pairing-after-check.md#reproduction)
   in `$RUN/fresh` and `$RUN/lists`. Use the same instrumented
   `review_eval` binary to capture review-052 and review-069 under
   `$RUN/scenarios/new/{fresh,lists}` with two jobs. Use Tempest `5203e33`.
2. For each of `pilot`, `new` and `negative`, run
   `python3 -B tools/scenario_replay.py "$RUN" --prepare COHORT`.
   It matches the actual lead to an original account, checks the request,
   both reviewers, visibility and one-to-one coverage, then selects the
   visible corroborated findings in report order. Preserve the saved IDs.
3. Build the baseline `stage_eval`. In a disposable copy only, run
   `python3 -B tools/scenario_replay.py "$RUN" --instrument "$PROMPT_RS"`
   into a separate file and replace the copy of `change_review/prompt.rs`
   with its output. Rebuild the example for the other two arms. The
   experiment encodes both scenarios in an intermediate report field.
   The modified prompt builder decodes them before sending the original
   fields plus `additionalScenario`. Never feed the intermediate file to
   an unmodified live checker. The grading command is offline.
4. For each cohort set `DIR=$RUN/scenarios/COHORT`. For each mode
   `base`, `plain` and `separate` run the following with `N=1` and
   `N=2`. Use the baseline binary and `INPUTS=single` for base, the
   modified binary and `INPUTS=paired` for the other two. Run only
   separate for negative. Each execution uses the configured account.

```sh
SCENARIO_MODE="$MODE" "$BINARY" --stage check --reports "$DIR/$INPUTS" \
  --cases "$RUN/dev.json" --repo "$REPO" --labels data/labels.json \
  --out "$DIR/$MODE$N" --agent claude --model claude-opus-5-5 --effort high --jobs 2
```

5. Generate independent judging packets with
   `python3 -B tools/prepare_judging.py "$RUN" "$REPO" MODE`. Use
   `direction-pilot` and `direction-new` first, then `retention-pilot`
   and `retention-new`. Use the [blind procedure](decision-study.md#reproduction-and-cost)
   with Claude Opus 5.5 high and GPT-6.2 Astra medium. If no additional
   trigger qualifies in the new sample there are no retention packets to
   send for it. The scorer reconstructs each packet from the private data
   before accepting its response.
6. Check the saved runs with an unmodified binary and the following
   commands. New calls can change the cases, verdicts, costs and timings.

```sh
python3 -B tools/scenario_replay.py "$RUN" --grade "$STOCK_STAGE_EVAL" "$REPO"
python3 -B tools/scenario_replay.py "$RUN" | cmp - scenario-replay.json
python3 -B -m unittest discover -s tools
```
