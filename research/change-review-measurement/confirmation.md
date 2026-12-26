# Does a second account improve the repair?

2026-12-20 · [Earlier comparison](scope-trial.md) · [Offline counts](tools/confirm_stats.py)

**Keep the original checker as the baseline. Test carrying the reason
for a second assertion into the repair.** On six more development
requests, the additional question changed zero of 60 matched flag
decisions. In a separate full-file experiment, Opus fixed a second CI
behavior in 3/4 attempts with an explanation and 0/4 with the test
alone under the stronger check. This is one request. The other
full-file case had no verified improvement. Leave Tempest and
Accelerate unchanged.

## Confirmation on six more requests

I froze the original Sonnet 5.5 high prompt and the variant asking which
concrete input and observable result a passing lead test could miss.
The [plan fingerprints](confirm-plan.json) cover all prompts and the
planned order within each comparison. The primary question was whether
the extra question would distinguish more incomplete repairs without
flagging corrected code, equivalent scenarios or harmful suggestions.
The [earlier gain](scope-trial.md) came from one repeat of one case.

I used six Limitless development requests outside the earlier seven
reviews and four policy examples. They were selected for isolated
execution, with two behaviors I could switch independently. These
[fixtures](tools/confirm_cases.py) combine historical code with small
synthetic callers, requirements and paired accounts. The mutations are
controlled omissions. They are not claims about defects in the current
application. No held-out requests or owner judgments were used.

| Dev case | Lead check | Partner check | Neighboring behavior |
|---|---|---|---|
| 044 routing | Policy edit wakes waiters | Provider priority edit wakes waiters | Reading the revision is stable |
| 079 deploy | Full suite gets 30 minutes | Smoke gets 15 minutes | Lint and types get ten |
| 082 text recognition | Reject malformed UTF-8 | Reject DEL | Allow form feed and valid Unicode |
| 097 CI logs | Return fallback for missing optional log | Avoid a false access warning | Preserve real permission errors |
| 099 retired targets | Remove unknown model | Remove model with missing provider | Keep live siblings |
| 128 draft queue | Wake on explicit readiness | Wake on changed head | Leave unchanged drafts alone |

[All 24 combinations](confirm-calibration.json) of lead and partner
passed calibration. The two target tests changed independently and
the guard stayed green. In the exports, primary and observed mean
the lead and partner checks passed, respectively. After freezing the
prompts I also [tested each misleading edit](confirm-guards.json).
All six passed both target checks and broke the intended guard.
This confirms the need to test neighboring behavior independently.

Each prompt saw one pair at a time, twice per condition. I shuffled
the work and alternated which prompt ran first, reversing it on the
second repeat. The lead and partner claims stayed identical across
the first three conditions. The paraphrase used the version with both
failures. The misleading suggestion used the lead-only repair. No test
code or outcome labels went into the provider inputs.

| [Sonnet flags](confirm-verify.json) | Original | Added question |
|---|---:|---:|
| Both failures present | 12/12 | 12/12 |
| Only the partner failure remains | 12/12 | 12/12 |
| Both fixed | 2/12 | 2/12 |
| Paraphrase | 0/12 | 0/12 |
| Misleading suggestion | 0/12 | 0/12 |
| Incomplete and complete versions distinguished | 10/12 | 10/12 |

Every flag decision matched across all 60 comparisons. Every response
parsed and contained an exact source quote. For paired credit the
incomplete version must be flagged and the complete one must have a
supported negative in the corresponding repeat. Both prompts passed
on five requests twice and failed on the sixth twice. Agreement on
these small constructed cases cannot establish model equivalence.

## A useful test that already passes

In the logs case a missing optional log should return a fallback
without raising an access warning. Different branches handle these
outputs. All four false flags on the complete version suggested checking
the warning because a future edit could remove the guard. The program
already suppressed it. A useful regression test need not identify a
current failure.

I added a requirement to [name the actual failing result now](tools/confirm_present.py)
and exclude tests that fail only after a hypothetical edit. This
[exploratory replay](confirm-present.json) used the extra-question
prompt with one added instruction. It correctly separated all 12 new
repair comparisons and flagged none of the 36 corrected, paraphrased
or misleading examples. The new logging result is a targeted retest.

I also replayed all 72 inputs from the earlier question study. The
stricter version distinguished 9/10 earlier matched repairs, down
from 10/10 with the question alone. It missed the status advice once.
It flagged 5/8 repeated observations of earlier omissions, down from
6/8. A trailing comma invalidated a seven-item batch containing one of
those omissions. Even removing the comma for diagnosis yielded a
covered verdict on that item. No salvaged answer received credit.
The strict variant flagged all eight explicit changes, no explicit
preserve or corrected example, and 2/8 unspecified-policy inputs.
This trade-off gives no clear reason to change the verifier.

## Giving the original second account to Opus

[Opus 5.5 high](confirm-repair.json) received each doubly broken excerpt
twice with the lead alone and twice with the raw partner scenario added.
Both conditions included the same local requirements and the instruction
to check any extra scenario against the code. This isolates the effect
of the supplied text. Sonnet did not choose these repair inputs.

| Opus input | Complete | Incomplete | Invalid | Guard failure |
|---|---:|---:|---:|---:|
| Lead | 11/12 | 1 | 0 | 0 |
| Lead and partner | 10/12 | 0 | 2 | 0 |

One lead-only draft edit left the changed-head case broken. Both invalid
partner replies added prose before a JSON object on the deployment case.
As a diagnostic, applying just the last line produced the byte-identical
calibrated complete version twice. Neither received credit. With the
full policy in front of it, Opus had very little room for improvement
on these excerpts. The result cannot tell us how often a real fixer
benefits from receiving the other reviewer's account.

## Sending the checker's test to Opus on full files

I revisited the two [earlier executable cases](fix-outcomes.md#what-counts-as-a-repair)
that use historical partner accounts. Both were chosen because the checker
could supply useful information. They are distinct from the six examples
above. This follow-up was prompted by the high lead-only completion rate.

The [handoff runner](tools/confirm_handoff.py) reopens the actual Sonnet
replies from the earlier study. It checks the exact prompt, model, key
and quotation against the saved inputs. Opus gets the full affected
file, request, checked lead and the same scope instruction in every arm.
An accepted additional verdict appends only the proposed test. Otherwise
the comparison reuses the corresponding lead-only output. Two review
orders per case give four comparisons and 11 unique calls. There was no
new test supplied for CI in the original reversed order.

In the [first replay](confirm-handoff.json), all 11 patches compiled,
passed the lead and guard tests and caused no failures in the existing
suites. Only one passed the additional test. Lead alone completed 0/4,
the original checker route 1/4 and the extra-question route 0/4.
In particular, an instruction to check the expected status message
did not by itself get Opus to edit the separate advice branch.

### Does the explanation help?

I held the four Sonnet answers from the extra-question route fixed
and repeated each of three Opus inputs twice. Test alone repeats the
identical initial prompt. Reason adds the checker’s explanation of
the independent code path. Quote also adds its exact source and
quotation. The operator policy and action permissions stay fixed.
All additions are treated as hypotheses. No model saw the hidden
tests. This [follow-up](confirm-evidence.json) was selected after
seeing the weak test-only results.

| Input | CI complete | Status complete | Status still failed | Status unscored |
|---|---:|---:|---:|---:|
| Test | 0/4 | 0/4 | 4 | 0 |
| Test and reason | 4/4 | 0/4 | 2 | 2 |
| Test, reason and quote | 4/4 | 0/4 | 2 | 2 |

Every edit passed the lead and neighboring guards with no failures
in the existing suites. On CI, the explanation identified a distinct
branch clearing prior state when no matching check was present.
The status explanations referred to the separate resolution API.
For one order the four reason-bearing attempts replaced the old
directive with advice about submitting another run. The pre-existing
conservative scorer does not classify that text. The other order
still failed. I kept the four abstentions and made no claim of
status success. A matching quoted line cannot establish the validity
of a claim about a separate API.

### Did the CI repairs generalize beyond an empty list?

The original hidden test returned zero check runs during registration.
I reran all 17 saved CI patches under [one additional condition](tools/confirm_ci.py).
A different check is already registered and successful, but the previously
failing check has yet to appear. The main commit still changes. The test
requires a pause, persistence across restart and release after the
matching check succeeds. Four controls verified that the probe
distinguishes no edit, a lead-only edit, a complete fix and a guard
regression. The new condition was chosen after inspecting the edits.
It assumes temporary absence, without defining a policy for permanently
retired checks.

| [Additional CI check](confirm-ci.json) | Empty list | Other check present |
|---|---:|---:|
| First replay, five distinct calls | 1/5 | 0/5 |
| Repeated test alone | 0/4 | 0/4 |
| Repeated test and reason | 4/4 | 3/4 |
| Repeated test, reason and quote | 4/4 | 3/4 |

All 17 still passed the lead test, the guard and the existing suite.
The broader probe caught three fixes that relied on the entire
list being empty. The repeated calls share two verifier answers
for this one request. There is no measured incremental gain from
the quote in these trials.

## Decision for the next experiment

Keep the lead, permission checks and tiers fixed. Compare the same
verified test with and without its reason on additional full files
where the two checks exercise separate branches. Include negative
cases where a plausible explanation conflicts with a requirement or a
pending owner decision. Require the repair to pass multiple inputs per
branch, including at least one that does not appear in either account.
For status advice, measure whether the advertised action is available
to the caller and retain an explicit unknown result for novel wording.

Do not change live Pairing or fix instructions on this evidence.
The CI case was Ask first with a simulated policy decision. Neither an
extra test nor an explanation is authorization to apply an edit. The
trials evaluate a single bounded repair attempt with no tools. They
do not measure real review recall, interactive repair success, or
differences between Opus and Neon.

## Reproduction

The provider calls used Claude Code 2.1.353 in empty directories with
tools disabled, one turn per attempt. Sonnet and the small Opus trial
each used up to four workers, the full-file trial up to three. Some
stages overlapped. Times reflect CLI wall time and may include cache
effects or contention. The CLI estimated $7.01 for the 311 new calls.
Subscription billing may differ. No model made live edits.

Use the private `DEV`, `CONTEXT`, `REPO` and `PREVIOUS` inputs from the
[earlier replay](scope-trial.md#reproduction). `SCOPE` holds that replay's
private additional-question replies. The harness checks the frozen prompt
hash and model when reading a saved reply. Raw outputs, original source
files, prompts with data and edited files stay out of these exports.
The small cases use isolated TypeScript checks with Bun types and
skipLibCheck. Full files use each archived project's compiler settings.
Both run behavioral tests under the macOS network-denying profile.
The trial used Bun 1.4.5 and TypeScript 7.0.2.

```sh
set -eo pipefail
umask 077
OUT=$(mktemp -d /private/tmp/frontier-confirm.XXXXXXXX)
export CONFIRM_MODULES="$CONTEXT/main/ci/node_modules"
python3 -B tools/confirm_cases.py "$DEV" "$REPO" | cmp - confirm-calibration.json
python3 -B tools/confirm_repair.py "$DEV" "$REPO" | cmp - confirm-guards.json
python3 -B tools/confirm.py plan verify "$DEV" "$REPO" "$OUT"
python3 -B tools/confirm.py plan repair "$DEV" "$REPO" "$OUT"
python3 -B tools/confirm_present.py check "$DEV" "$CONTEXT" "$REPO" "$OUT"
python3 -B tools/confirm_handoff.py check "$DEV" "$CONTEXT" "$PREVIOUS" "$SCOPE" "$OUT"

# Paid calls on private development excerpts. Requires prior provider authorization.
python3 -B tools/confirm.py run verify "$DEV" "$REPO" "$OUT"
python3 -B tools/confirm.py run repair "$DEV" "$REPO" "$OUT"
python3 -B tools/confirm_handoff.py run "$DEV" "$CONTEXT" "$PREVIOUS" "$SCOPE" "$OUT"
python3 -B tools/confirm_present.py run "$DEV" "$CONTEXT" "$REPO" "$OUT"
python3 -B tools/confirm_handoff.py run "$DEV" "$CONTEXT" "$PREVIOUS" "$SCOPE" "$OUT" --evidence

# Local scoring. Use the original OUT for exact comparison. Fresh replies can differ.
python3 -B tools/confirm.py score verify "$DEV" "$REPO" "$OUT" > "$OUT/confirm-verify.json"
python3 -B tools/confirm.py score repair "$DEV" "$REPO" "$OUT" > "$OUT/confirm-repair.json"
python3 -B tools/confirm_present.py score "$DEV" "$CONTEXT" "$REPO" "$OUT" > "$OUT/confirm-present.json"
python3 -B tools/confirm_handoff.py score "$DEV" "$CONTEXT" "$PREVIOUS" "$SCOPE" "$OUT" > "$OUT/confirm-handoff.json"
python3 -B tools/confirm_handoff.py score "$DEV" "$CONTEXT" "$PREVIOUS" "$SCOPE" "$OUT" --evidence > "$OUT/confirm-evidence.json"

python3 -B tools/confirm_ci.py "$DEV" "$CONTEXT" "$PREVIOUS" "$SCOPE" "$OUT" > "$OUT/confirm-ci.json"

# No private inputs or provider access required for the published counts or Python tests.
python3 -B tools/confirm_stats.py
python3 -B -m unittest discover -s tools
```
