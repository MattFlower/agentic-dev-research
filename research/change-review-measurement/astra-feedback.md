# Comparing the same retry and discovery prompts across providers

2026-12-25 · [Selection plan](astra-feedback-plan.md) · [Codex results](astra-feedback-results.json) · [Reproduction](feedback-reproduction.md)

The local catalog did not list Neon. Tempest's configured GPT-6.2 Astra
returned a model access error on a synthetic request. After the catalog
refreshed, GPT-6 Astra was available and passed a synthetic smoke test.
We used **GPT-6 Astra medium** for this separate experiment. It cannot
tell us how Neon or Tempest's pinned reviewer would have performed.

Codex 0.159.2 ran in empty, temporary directories in read-only mode
with user config, shell tools, unified execution, subagents and web
search disabled. We verified the model, effort, sandbox and prompt
against the CLI transcript. Five requests received rate-limit errors
before producing answers. We retained completed replies, retried only
the unanswered requests and spaced starts at least 13 seconds apart
after the second interruption. Timing statistics exclude failed
transport attempts and deliberate pauses. Codex supplied no comparable
dollar estimate.

## Matched retries

Both editors received identical prompts with a failed Opus edit.
We selected the first three distinct edits by ID for each upgrade and
all three scheduling regressions. This was fixed before Codex calls.
We had already seen the Opus scheduling and discovery outcomes.
Each condition therefore covers just nine edits on three requests.

| Retry condition | Opus 5.5 high complete | GPT-6 Astra medium complete | Opus median seconds | Astra median seconds |
|---|---:|---:|---:|---:|
| Blind | 1/9 | 2/9 | 15.4 | 10.3 |
| Failure | 4/9 | 3/9 | 29.6 | 13.1 |
| Failure and test | 5/9 | 6/9 | 17.7 | 14.3 |

The [Opus upgrade](feedback-results.json) and [scheduling](feedback-wait-results.json)
scorecards use the same starting IDs. Adding the test to the message
recovered one more restore edit for Opus and three for Astra. Each
editor passed all scheduling cases with either form of feedback.
Neither solved an export case. The extra diagnostic checks did not
change any of these matched completion counts.

Astra received edits written by another model. Opus received edits
from its own family. Both used fresh contexts. Differences include
the editor, the CLI and effort settings. The observed gap is one edit
in either direction depending on the condition. This trial supplies
no basis for replacing an editor.

## Bounded counterexamples

On the [first discovery pilot](discovery-results.md#first-comparison),
Astra confirmed all five historical defects under both prompts. It
cleared four of five corrected versions and abstained on the corrected
output filter both times. Neither prompt led to a false accusation or
invalid response. The median was 4.7 seconds across 20 calls. Plain
Opus confirmed five and cleared five. The tracing prompt produced
four invalid Opus responses under strict scoring. We did not run
the separate original-request follow-up on Astra.
