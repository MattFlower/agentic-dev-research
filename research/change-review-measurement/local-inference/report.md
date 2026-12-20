# Local models for Change Review

December 19–20, 2026 · [Measurements](results.json) · [Prompt templates and schema](prompts.json) · [Offline check](check.py)

**Test Qwen4 8-bit on Splash with reasoning off on more reviews.** For
ordering findings it returned all 80 ratings and finished every batch
faster than Qwen4 oQ6h. Both put the same findings in the top three of
each report. Only five findings had an agreed serious outcome. This
pilot leaves [Change Review](../report.md) defaults unchanged.

We studied three supporting tasks. Harm ranking orders findings that
need an owner decision. Pairing joins two reviewers' descriptions of a
defect. An experimental pass after checking looks for repeated findings
between general and focused reviews. These tests say little about whether
a model can discover a defect or implement a repair.

## What ran

| Short name | Local model | Engine | Loaded memory reported by oMLX |
|---|---|---|---:|
| Nemo | `mlx-community/NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp` | oMLX MTP | 57.14 GiB |
| Q6 | `Jundot/Qwen4-35B-A3B-oQ6h-mtp` | oMLX Lightning MTP | 47.47 GiB |
| Q8 | `mlx-community/Qwen4-35B-A3B-8bit` | Splash 1.8.0 via oMLX | 49.73 GiB |

A 128 GiB Apple Silicon Mac ran oMLX 0.8.7 with one model loaded
and one request at a time. Q8 used the original weights, DFlash2
drafting, BF16 activations, int8 KV cache and persistent caching.
Memory is server accounting, not peak system use. Q6 and Q8 changed
checkpoint and engine together. The study cannot isolate the gain from
either. Cold loading took 7.21 and 18.48 seconds respectively, including
a memory adjustment restart for Q8. Tables exclude loading. A build
overlapped part of Q6 low pairing and early Q6 off ranking.

The direct tests used Chat Completions, temperature zero, a limit of
16,384 output tokens and saved development inputs without repository
access. The server reported zero reasoning tokens on every off call.
Nemo used low because its thinking could not be disabled. Each of the
five model and effort combinations ran the same 80 calls. Each Qwen
off run also included 16 calls with a reminder after the data. This
gives 80 calls for Nemo and 176 per Qwen checkpoint (80 low and 96
off), for 432 direct calls in total. The Q8 follow-ups added 144
Responses calls, four thinking-budget retries and 32 native-schema
calls. These counts exclude synthetic setup probes.

## Which findings would reach the top?

Two independent automated readers assessed the impact of leaving each
finding unresolved. They agreed on five serious findings across three
PRs and 42 limited ones. They split on 33. Keep those 33 in the ranking
but out of the false-alarm denominator. One of 17 reports had no
eligible findings. We moved serious items first within each report,
preserving the archived tie order. Four of the five serious items were
already in their first three positions without ranking. Each run below
brought the fifth into view.

| Deployment | Ratings returned | Strict batches /18 | Serious called /5 | Limited called serious / answered limited | Median / p95 seconds |
|---|---:|---:|---:|---:|---:|
| Nemo low | 80 | 18 | 5 | 4/42 | 19.9 / 113.0 |
| Q6 off | 80 | 18 | 5 | 1/42 | 5.5 / 9.0 |
| Q6 low | 69 | 16 | 5 | 3/35 | 17.4 / 104.8 |
| Q8 off | 80 | 17 | 5 | 1/42 | 3.0 / 5.0 |
| Q8 low | 55 | 14 | 5 | 4/24 | 14.3 / 66.9 |

Q8 off repeated one ID with the same rating. The strict scorer flagged
the batch. Tempest's native parser recovered all 80 ratings. Q8 off
took 53.8 seconds compared with 98.1 for Q6 off. Only two ratings
changed, both on split cases. Against a separate older set of nine
introduced serious defects, each off run flagged five and each Qwen
low run flagged six. That label answers a different question from
the impact of leaving a finding unresolved.

### Why a separate thinking budget helped

Q8 low used all 16,384 tokens thinking on four batches, leaving no
answer for 25 findings. None of those findings was agreed serious.
With a request-level `thinking_budget` of 4,096 inside the same
output limit, all four retries finished, returning 25 ratings in
108.6 seconds. They matched Q8 off on 24. Two retries reached exactly
4,096 reasoning tokens. Repeated outputs varied even at temperature
zero, so the budget alone may not explain every recovery. For these
short decisions, reasoning off remains the first choice.

## How much did the harness matter?

We used the same Q8 model and the Responses endpoint for all three
arms, with reasoning off. The 48 texts comprised 18 ranking batches,
seven independent pairing reports in each of two orders and 16
duplicate-detection reports with the original prompt. The direct and
Codex arms alternated which ran first. The third arm followed afterward.

| Client | Valid ranking /18 | Valid pairing /14 | Valid duplicates /16 | Requested a tool /48 | Input tokens | Total seconds |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 18 | 14 | 1 | 0 | 137,729 | 52.2 |
| Codex with six tool definitions | 4 | 7 | 0 | 35 | 510,404 | 139.2 |
| Codex with tool definitions removed | 18 | 14 | 8 | 0 | 349,778 | 210.6 |

A tool request consumed the single allowed call. We blocked execution.
On ranking alone, this happened 14 times, leaving ratings for only
13/80 findings. Removing tool definitions restored coverage, with
five serious hits and two false alarms versus five and one directly.
Median ranking times were 4.48 seconds without tools and 2.54 directly.
The server portions of the three totals were 51.8, 94.1 and 153.9 seconds
in table order. Earlier direct prompts benefited from cache reuse.
Failed calls often ended early. These times include different output
lengths and a fresh launcher per Codex call.

The earlier local runs sent prompts straight to oMLX. The coordinating
agent supplied no system instructions to the model. For this experiment
we used the macOS oMLX Codex launcher and Codex CLI 0.159.2, an empty
temporary home, read-only sandbox and loopback-only network access.
A local relay checked the text and model, restored trimmed whitespace and
pinned effort, temperature and output limit. We kept Codex instructions
and environment context. The third arm removed tools, tool choice and
parallel tool settings at the relay.

During setup a synthetic greeting reached the default cloud endpoint
and received HTTP 401. We repeated provider and catalog overrides after
`exec`, restricted the launcher and its children to loopback, and verified
routing with a mock and a synthetic request before supplying review data.
The test measures one-call behavior. Multi-turn agents could recover.
It cannot explain differences between vendors on end-to-end review.

## Does a pairing survive reordering?

Seven development reports supplied 45 findings from one reviewer and
139 from the other, including 43 from a focused pass. None of the 954
candidate pairs had identical wording. We ran the same deterministic
shuffle on each deployment and mapped the labels back before scoring.

| Deployment | Recorded links retained /30, original then shuffled | Extra links | Same link set /7 reports | Jaccard across orders | Median seconds by order |
|---|---:|---:|---:|---:|---:|
| Nemo low | 30, 25 | 1, 7 | 3 | 0.703 | 29.6, 31.6 |
| Q6 off | 29, 27 | 3, 4 | 4 | 0.750 | 3.1, 1.4 |
| Q6 low | 27, 27 | 4, 4 | 5 | 0.879 | 10.3, 13.2 |
| Q8 off | 27, 25 | 4, 6 | 3 | 0.676 | 1.3, 1.0 |
| Q8 low | 27, 28 | 4, 3 | 5 | 0.824 | 6.0, 5.7 |

Jaccard divides links shared across orders by their union, including
new links. Recorded links measure agreement. A stable choice can still
lose a scenario. Both Qwen low runs retained the recorded partner in
both orders for all 19 links without same-line competition and seven
of 11 with competition. Each ordering ran once, so sampling and order
effects remain mixed.

A separate archive control repeated identical wording across reviewers.
Nemo low and Q6 low recovered 87/87 mirrored links. Q6 off recovered 80,
Q8 off 86 and Q8 low 85. The scorer drops both links when a slot is
reused. Tempest accepts the first available valid pair. The native replay
therefore recovered one more recorded link for Q8 off in original order
and accepted two extra links on the archive control. Q8 off also joined
two independently repairable behaviors. Preserve the original descriptions
through checking before considering any replacement.

## Can a schema fix duplicate detection?

The 16 reports deliberately included eight known conflicts between
Fix and Ask first, partial matches and controls. A match should require
one repair that fully addresses both findings. Partial links leave work
undone. We did not establish labels for every possible pair.

| Deployment and prompt | Valid replies /16 | Conflicts found /8 | Partial links |
|---|---:|---:|---:|
| Nemo low, original twice | 16, 16 | 7, 7 | 5, 5 |
| Q6 off, original twice | 1, 1 | 1, 1 | 0, 0 |
| Q6 low, original twice | 13, 13 | 6, 6 | 3, 3 |
| Q6 off, example after data | 16 | 6 | 4 |
| Q8 off, original twice | 3, 1 | 2, 1 | 0, 0 |
| Q8 low, original twice | 12, 12 | 6, 5 | 5, 5 |
| Q8 off, example after data | 16 | 6 | 4 |
| Q8 off, native schema only | 16 | 4 | 5 |
| Q8 off, example and native schema | 16 | 6 | 4 |

Reasoning Parser remained at None. The server already separated
reasoning from final content. The original prompt said to use an empty
list and the parser required an object containing a list. Bare arrays
often failed. An explicit example after the data or Splash's native
JSON Schema made all 16 Q8 replies readable. Each still proposed a
partial match on a same-line conflict. Keep ID validation and avoid
automatic consolidation. The supplemental schema conditions ran once
each with warm caches.

## Checking the results

Run `python3 check.py` here with Python 3.10 or newer. It reads the
anonymous export offline and recomputes ranking coverage, top-three
membership, batch wins, pairing agreement and harness totals.
`reference` and each `ratings` list follow the same 16 nonempty reports
in tie order. S means serious, L limited, ? a split reference and -
a missing answer. Batch times in milliseconds follow the same input
order across deployments. The 95th percentile uses sorted zero-based
index `round((n - 1) * 0.95)`. Counts of links and schema outcomes
are aggregate observations.

The templates use synthetic findings. For duplicates, append general
and focused lists labeled G1, G2 and X1, X2, then the optional reminder.
Use the supplied schema as `response_format` only in schema conditions.
Raw examples, model replies, tool traces and private capture paths are
excluded. The export supports checking the arithmetic. Repeating inference
on the original inputs requires access to the private development cases.

Next, expand the serious cohort with fresh, independently testable
examples. Score unanswered items and unintended joins separately.
Measure which scenarios reach the checker before changing a live stage.
