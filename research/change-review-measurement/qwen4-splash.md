# Qwen4 on Splash in Change Review

2026-12-20 · [Previous Qwen4 study](qwen4-pairing.md) · [Paid reference runs](corrected-ranking.md)

**Take direct 8-bit Splash with reasoning off into a larger offline
harm-ranking study.** Preserve the paid reviewers and pairing step.
Use a clear output example and validate IDs and coverage independently
of any schema. [Paired measurements](qwen4-splash.json) and the
[original replay results](local-models/report.md) are available here.

## What changed

The earlier run used Jundot Qwen4-35B-A3B-oQ6h-mtp with oMLX Lightning MTP.
The second used mlx-community/Qwen4-35B-A3B-8bit with Splash 1.8.0 through
the same loopback oMLX service. The runtime log confirmed original weights,
BF16 activations, int8 KV cache and a DFlash2 draft model. oMLX reported
49.73 GiB for the loaded 8-bit setup and 47.47 GiB for oQ6h. These figures
are server accounting, not a measurement of peak system memory. Cold
loading took 18.48 seconds including a restart to adjust the memory
allocation, versus 7.21 seconds for oQ6h.

Both the checkpoint and serving engine changed. Timings compare the two
deployments on this Mac. They cannot isolate the benefit of Splash at a
fixed quantization. The calls ran sequentially after loading. Caches,
request order and a concurrent build during part of the earlier run
can affect latency. Each stage used the same development examples,
temperature zero and a 16,384-token output limit.

## Harm ranking

With reasoning off, Splash finished all 18 batches faster. They took
53.8 seconds combined versus 98.1 seconds for oQ6h. The two setups
disagreed on two of 80 ratings. Both disagreements were on findings
where the independent readers split. The same findings remained in
the first three slots on all 16 nonempty reports, using the archived
tie order. Each setup put all five agreed serious findings in view and
called one of 42 agreed limited findings serious. Five positives on
three PRs still leave substantial uncertainty.

The 8-bit run returned a repeated F8 on one five-item batch. Both
answers said serious. The strict scorer accepted 17/18 batches.
Tempest applies answers in order, while the benchmark retains the
first occurrence when computing item counts. The duplicate did not
change the rating. Comparisons restricted to fully valid batches
exclude the entire affected report from top-three comparisons.

With low reasoning, the 8-bit model spent its entire answer budget
thinking on four batches. It returned 55/80 ratings, compared with
69/80 for oQ6h. The 25 missing ratings included 18 agreed limited
and seven disputed items. Among the remaining 24 agreed limited
items, it called four serious. All five agreed serious items were
answered. A smaller median time per batch (14.3 vs 17.4 seconds)
does little to compensate for these omissions.

### A separate limit for thinking

The context window was ample. The harness capped the entire response at
16,384 tokens. Each truncated call consumed all of them in reasoning
and yielded no visible answer. The four failed batches alone were
replayed with a request-level `thinking_budget` of 4,096, leaving the
output limit unchanged. They returned 25/25 ratings and agreed with
reasoning off on 24. The four calls used 4,096, 1,893, 4,096 and 357
reasoning tokens respectively and took 108.6 seconds combined.
Two stopped thinking at precisely the requested budget. Because
repeated runs varied even at zero temperature, a single retry cannot
establish that the limit alone rescued all four cases. None contained
an agreed serious finding. Keep the limit local to the request.

## Pairing

Seven historical reports have the two reviewers' independent wording.
Scores count agreement with 30 recorded links, many of which lack an
independent correctness label. Each order ran once. Variation between
generations can therefore look like sensitivity to input order.

| Deployment and effort | Original | Shuffled | Identical sets across orders | Median seconds, original / shuffled |
|---|---:|---:|---:|---:|
| oQ6h off | 29 | 27 | 4/7 | 3.14 / 1.39 |
| 8-bit off | 27 | 25 | 3/7 | 1.29 / 0.95 |
| oQ6h low | 27 | 27 | 5/7 | 10.26 / 13.22 |
| 8-bit low | 27 | 28 | 5/7 | 6.04 / 5.68 |

Both low runs kept the recorded partner in both orders for 26/30 links.
All 19 without same-line competition survived, plus seven of 11 with
competition. Both consistently chose the narrower account on 053 A7.
The 8-bit off run proposed the independently separable 093 A5/B15
pair in original order and reused reviewer slots. The benchmark
rejected two conflicting links. [Executable controls](partner-swap.md)
explain why a plausible match can still lose an important distinction.

Tempest's native selector retained A1/B4 from that conflict, bringing
original-order agreement to 28/30. It also retained the problematic
A5/B15 pair. The archived identical-wording control was easier.
The strict scorer counted 86/87 recorded pairs with reasoning off and
85/87 with low. The native selector accepted two additional links in
the off control. These are separate from the seven real reviewer lists.

## Separating harness effects

Antigravity coordinated the local replay. Python sent user prompts
directly to the oMLX Chat Completions endpoint. No Antigravity system
prompt reached Qwen. Historical paid reviewers ran through their own
CLIs with access to repository tools. Their results mix the effects of
the model, instructions, available evidence and tool use.

The paired trial uses the local Responses endpoint for both arms.
One sends the stage text directly. The other uses the installed
oMLX launcher and Codex CLI in an empty temporary home with a read-only
sandbox and outbound connections restricted to loopback. It retains
Codex instructions, environment context and available tool definitions.
The relay verifies the user text and model, restores any trailing
whitespace and pins the generation controls. Each prompt allows a
single inference. A tool request counts as a failure. The order of
the two arms alternates at every prompt.

This measures Codex overhead and effects on one-shot stage answers.
It cannot attribute differences in end-to-end bug discovery to
OpenAI versus Anthropic models or compare Codex with an Antigravity
reviewer running Qwen.

During the initial synthetic launcher test, the provider overrides
before `exec` did not take effect. Unauthenticated requests to OpenAI
failed with HTTP 401. No case data was used for that test. The runner
now repeats the local provider and catalog settings after `exec` and
restricts the entire launcher process tree to loopback. A mock test
and a synthetic inference both confirmed local routing before replay.

### Results with the same 8-bit model and reasoning off

| Responses client | Usable harm batches | Ratings | Pairing reports in two orders | Usable duplicate reports | Tool requests | Total seconds |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 18/18 | 80 | 14/14 | 1/16 | 0/48 | 52.2 |
| Codex 0.159.2 | 4/18 | 13 | 7/14 | 0/16 | 35/48 | 139.2 |
| Codex, tools removed | 18/18 | 80 | 14/14 | 8/16 | 0/48 | 210.6 |

Codex exposed six tool definitions. Qwen requested a tool on 14 harm,
seven pairing and 14 duplicate calls. The test rejected these requests
before execution. This is a failure to meet a one-call contract. A
multi-turn agent might recover. The third arm was a subsequent replay
removing the tool definitions and tool-choice fields while retaining
Codex instructions. Removing tools restored harm coverage and found
five of five agreed serious findings, with two false alarms versus one
direct. Median harm batch times were 4.48 and 2.54 seconds respectively.
The strict pairing scorer counted 28 and 26 recorded links in original
and shuffled order without tools, versus 27 and 26 direct.

Across 48 prompts, the direct client submitted 137,729 input tokens.
Codex submitted 510,404 with tools and 349,778 without. The launcher
started afresh for every call. Client wall time includes its setup and
the local relay. The server portion was 51.8, 94.1 and 153.9 seconds
respectively. Direct prompts substantially reused the earlier replay's
cache. Timings include failed calls and vary with output length. Avoid
inferring a fixed cost per invocation from these totals.

## Reasoning Parser and structured output

The saved replies already separated final text and reasoning with
Reasoning Parser set to None. The first benchmark asked for JSON in
the prompt. Splash's native `response_format` enforces structure
separately from that reasoning setting. We tested an object requiring
an `overlaps` array of objects with two string fields. Validation of
the IDs, one-to-one mapping and repair labels stayed unchanged.

| Duplicate detection on 16 reports | Usable | Known conflicts found | Partial matches |
|---|---:|---:|---:|
| Original, off, two passes | 3 and 1 | 2 and 1 of 8 | 0 and 0 |
| Original, low, two passes | 12 and 12 | 6 and 5 of 8 | 5 and 5 |
| Explicit example, off | 16 | 6/8 | 4 |
| Native schema alone, off | 16 | 4/8 | 5 |
| Example and native schema, off | 16 | 6/8 | 4 |

Each of the last three runs proposed at least one partial match on a
same-line Fix/Ask pair. Keep automatic merging disabled. An explicit
example plus a schema is worth evaluating on fresh reports. The two
extra schema runs followed the original trials and benefited from a
warm cache. Repeats varied at temperature zero, so the two-link gap
is inconclusive. A schema can require an array while still allowing
the same finding ID to appear twice.

## Reproduction

Use the [local benchmark setup](local-models/design.md) with only the
8-bit model resident, Splash enabled and both private direct replays
available. Run in this directory with the installed macOS oMLX launcher
and Codex CLI. Set `OQ6H` and `SPLASH` to their private trace directories.
The local paired replay requires the seven original development captures.
No provider credentials are supplied to Codex. Keep `OUT` outside Git.

```sh
set -e
umask 077
OUT=$(mktemp -d /private/tmp/qwen-codex.XXXXXXXX)
python3 -B tools/qwen_codex.py "$OUT/check" probe
python3 -B tools/qwen_codex.py "$OUT/paired" paired
python3 -B tools/qwen_constraints.py schema "$OUT/schema"
python3 -B tools/qwen_constraints.py budget "$OUT/budget" --source "$SPLASH/harm-low-1"
python3 -B tools/qwen_codex.py "$OUT/instructions" instructions
python3 -B tools/qwen_constraints.py both "$OUT/both"
python3 -B tools/qwen_replay.py "$OQ6H" "$SPLASH" --followups "$OUT"
```

The final command alone reads saved files and verifies matching
prompts and cohort sizes without inference. The [native parser check](qwen4-pairing.md#reproduction)
at Tempest `b8c92be` was repeated for both local deployments and the
three Responses arms. The probe counts duplicate answers and differences
in the accepted pairs. It does not run the checker or simulate repairs.
