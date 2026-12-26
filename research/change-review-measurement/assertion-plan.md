# Do selected assertions help beyond test names?

2026-12-24 · [Original experiment](upgrade-plan.md) · [First results](upgrade-results.json)

All 39 unsuccessful edits in the first comparison failed an existing test
whose name the selector retrieved. In both tasks the first result was
the relevant test. We inspected those results before designing this
follow-up. It is exploratory and adds no independent requests.

Freeze the selector, checked scope, inputs and grading from the original
comparison. Make 24 fresh tool-free Opus 5.5 high calls in four randomized
blocks. For each request use the original eight selected names alone,
the names plus the first ranked test's source, and the names plus a
similarly sized test from a different file in the lowest quarter of the
ranking. Keep all other prompt text identical. Include only the test call
and its arguments, with no setup outside that call. Use the nearest length
within five percent in characters. Keep the private grading checks hidden.

Compare complete repairs per request across the three conditions,
including invalid replies in the denominator. Report missed obligations,
existing regressions and repeated edits separately. Seeing an existing
test is allowed. Passing that test in isolation is insufficient.
