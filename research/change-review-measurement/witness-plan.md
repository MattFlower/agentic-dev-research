# Bounded discovery using executable counterexamples

2026-12-25 · [Prior one-file controls](handoff.md)

Use five previously calibrated tasks across four development requests.
Compare the historical version with a corrected control for each.
Provide the file, a behavior contract and a small input domain. No
findings, test names, failing examples, grader code, prior edits or
scores appear in the prompts. Randomize the 20 calls. Give Opus 5.5
high one attempt per task, version and condition, without tools.

- Plain review asks for one counterexample, a clear response, or abstention.
- The trace prompt also asks the reviewer to compare normal and edge
  inputs, changing one dimension at a time and following the result.

Before collection, run every allowed input in an isolated Bun test.
Require the corrected implementation to satisfy the entire specification
and the historical implementation to fail at least one input per task.
The [frozen observations](witness-plan.json) cover 43 inputs per version.
They contain Boolean outputs only. A model returns data, never code to
execute. Count a discovery only when input and predicted actual and
expected behavior reproduce a violation. Count incorrect accusations on
clean controls, abstentions and malformed replies separately. Require
both a confirmed historical defect and a clear corrected control for
success on a pair.

This is a test of tracing behavior once the contract and search space
are given. It does not measure recall on full changes, establish the
right policy or prove the control is free of other bugs. The clean
versions differ on purpose. Always guessing a plausible bug from the
contract should fail the paired score.

## Calibration correction

The first harness reused one store across the quota inputs. A prior
usage reading carried into the next input. We discovered this during
the expanded calibration and corrected the two affected historical
observations after collecting the first replies. The original grid incorrectly
marked the two unobserved free and metered cases as unavailable.
The corrected harness creates a test for each
input and checks forward and reverse order. Both prompt fingerprints
and the strict Opus scores were unchanged. The extended comparison
was calibrated with isolated inputs before its first call.
