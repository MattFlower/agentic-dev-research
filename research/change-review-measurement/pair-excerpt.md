# What a duplicate warning needs to preserve

2026-12-19 · [Repair trial](handoff.md) · [Results](pair-excerpt.json) · [Replay](tools/pair_excerpt.py)

Two Fix findings on the same dev review described losing the name of
a failed test. F2 gave a specific long-line example. F1 also described
losing the error message and the expected and received values. A shared
location or cause does not establish that either description can stand
in for the other.

## Replay

I replayed all 64 previously compiled edits for review-093. The [new
checks](tools/pair_excerpt.ts) run capture followed by presentation,
using the reviewed runner's 6,000-character output tail. Further output
pushes the failure out of that tail. One test checks the displayed name
after a single 8,000-character line. Two check the name, error and both
values after 12 or 35 lines of 250 characters. Both fit the line
history. Only the longer input also exceeds the capture budget.

| Original repair input | Attempts | Both checks | Name only | Neither | Regression |
|---|---:|---:|---:|---:|---:|
| Constructed scenarios about the name | 24 | 1 | 13 | 9 | 1 |
| Actual F1, with variants of the surrounding instructions | 32 | 32 | 0 | 0 | 0 |
| Both actual Fix findings | 8 | 8 | 0 | 0 | 0 |
| All inputs, counting each distinct edited file once | 52 | 29 | 13 | 9 | 1 |

The last row deduplicates the three preceding rows. Regression takes
precedence over success on an example. All 13 name-only edits passed the
previous two clipping checks and the surrounding guards. All 13 lost
diagnostic detail at both lengths. They satisfied the narrower prompts.
The earlier results for those prompts still stand. The original
forced-color marker defect remained unresolved in every patch.

Seven controls checked the distinctions. Limiting each context line alone
rescued the long-line name. Reversing only presentation clipping rescued
the medium diagnostic. Correcting both clipping sites passed all three.
The original and capture-only versions failed all three. A broken control
lost the output tail while passing all three, and an independent marker
control restored only forced-color recognition.

## Decision

Keep the error and diff requirement in any proposed combined description.
Test both directions of a suggested replacement. A single patch that fixes
one scenario and misses the other disproves interchangeability for those
checks. An absence of counterexamples leaves a pair unresolved.

This is one selected case with reused patches and exploratory tests. F2
alone was never given to a fixer in the actual-finding trials. We cannot
infer how often agents would fail with F2 alone, or how much of the
difference came from wording. Before testing automatic consolidation,
compare each original finding alone with both together on independent
requests, including reversed order. Grade the results against the union
of required behaviors, existing guards and any Ask first limits.
Use Opus 5.5 and Neon for that downstream comparison.

## Reproduction

From this directory, use the private [handoff study](handoff-reproduction.md)
as `STUDY`. The runner verifies saved edit hashes and uses an isolated
temporary directory under the study with the same network-blocked Bun
test sandbox. It needs only the affected source, test inputs and saved
artifacts at runtime. No fresh model calls are made.

```sh
python3 -B tools/pair_excerpt.py "$STUDY" > "$STUDY/pair.json"
cmp "$STUDY/pair.json" pair-excerpt.json
python3 -B -m unittest discover -s tools
```
