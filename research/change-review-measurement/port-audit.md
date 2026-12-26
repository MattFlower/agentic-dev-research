# What survives a stricter quotation and replay check?

2026-12-18 · [Port findings](port-checks.md) · [Counts](port-audit.json) · [Offline audit](tools/port_audit.mjs)

**Keep the check and reading comparisons. Limit the historical harm comparison
to its original inputs.** Only 35 of the 80 entries in the current reconstruction
were ranked in the historical harm experiment. The other 45 need fresh answers
before we can compare models over that set. The quotation change can proceed
with regression tests. It preserved every verification result in this sample.

## When can a short qualifier affect an owner?

[The synthetic case](port-checks.md#review-decisions) lost a prohibition because
the matcher ignored the first word. I compared Accelerate `43d3bb1` with a
candidate that still needs one fragment of 12 or more characters. It requires
all nonempty fragments in order without overlap, checks word boundaries on
short fragments, and searches the reviewed file and each diff hunk separately.
It keeps contiguous diff evidence. This is a research implementation of the
proposed rule.

I read the dev request, the head Git blobs and the base-to-head diff for each
cited case. For the 291 archived whole reviews in `data/arms` and `data/models`,
the port reproduced every stored verification flag on nonempty citations.
I also parsed the answers to the historical check and reading replays. Those
stage answers have no independent saved verification flag.

| Source | Nonempty | Current matches | Candidate matches | Changed |
|---|---:|---:|---:|---:|
| Whole review intent | 782 | 754 | 754 | 0 |
| Whole review reading | 356 | 349 | 349 | 0 |
| Check replay | 519 | 503 | 503 | 0 |
| Reading replay | 367 | 356 | 356 | 0 |

Only 35 of 2,024 entries had multiple fragments and just one mixed long and
short fragments. The 62 whole-review and 38 replay matches for confirmed,
pre-existing issues with stated intent were unchanged. These are repeated
observations, often about the same code. The result gives little information
about the frequency of missing qualifiers. It measures verification flags,
not the accuracy of the provenance labels or the model's interpretation.

### Testing the Rust matcher on real snapshots

Tempest `3f06518` agreed with Accelerate on all 2,024 flags. It classified
1,099 citations as request, 500 as base, 363 as reviewed only, 61 as unverified
and one as unavailable. The first Rust patch enforced word boundaries on long
quotations too. Two base citations became unverified. Both came from the Haiku
reading runs, review-070 F7 and review-073 F8. They quoted the same 82-character
passage after a literal backslash and `n` in source code. A synthetic equivalent
is `CONFIG_URL = example` within `intro\nCONFIG_URL = example`. Neither citation
used an ellipsis. The reading stayed open in both cases, so the regression
concerned what the owner could verify. Restricting the extra boundary test to
short fragments preserves substantial literal matches.

I compiled both worktree changes together over `3f06518` in a disposable source
copy. The revised Rust matcher restored the two citations. All 2,024 verification
flags agreed with both the port and the candidate. The totals in each provenance
category matched main. The simple and provenance-aware Rust verifiers agreed on
every entry. This is an offline test of the implementation before merge.

## Can we detect corrupt inputs without rejecting valid runs?

I took the six saved configurations for each stage in `data/stages`, with
17 dev PRs each. I derived expected IDs from the original `focused-built`
reports. Check takes findings with a check. Reading resets the reading to
One before asking whether the finding would be fixed. Harm uses the merged
port's reconstruction because these reports predate captured harm inputs.

| Stage | Saved runs | Batches | Asked IDs | Ordered matches by run | Empty runs |
|---|---:|---:|---:|---:|---:|
| Check | 102 | 234 | 1,482 | 102 | 0 |
| Reading | 102 | 150 | 966 | 102 | 18 |
| Harm | 102 | 102 | 420 | 12 | 0 |

No saved batch failed. There were no unanswered items, duplicate asked IDs
or differences between asked and placed ID sets. The 18 empty reading runs
correctly had nothing to ask. Preserve this case when checking for empty input.

For each of the 186 nonempty check and reading runs I replaced one asked key
with an impossible ID, leaving placements intact. The merged port's validator
caught **0 of 186**. In separate copies I removed a placement, supplied the
correct expected IDs, and compared each incomplete copy with itself. Direct
comparison caught **0 of 186**. These are deliberately damaged inputs.
Neither result counts failures in production. Both tests should catch 186
after the fix. Tempest's CLI also needs a test with only the comparison run
damaged, because it already validates the primary run separately.

### Tempest CLI test

I built `stage_eval` from Tempest `3f06518` and from the replay worktree, then
used [the offline grader](tools/grade_replay.py) on each binary. For each nonempty
check or reading run I compared two clean copies. Separately, I replaced the
first primary asked key and, in a fresh comparison, added a saved mismatch
only on the comparison side. Each column counts rejected inputs.

| Input | Trials | Main | Replay patch |
|---|---:|---:|---:|
| Clean pairs | 186 | 0 | 0 |
| Wrong primary key | 186 | 0 | 186 |
| Only the comparison run flagged an error | 186 | 0 | 186 |

Both builds accepted all 12 full check and reading configurations. Both rejected
all six historic harm configurations against the current reconstruction, as
expected from the different finding sets below. These tests check CLI exit
status and mismatch diagnostics. The damaged examples reuse real inputs and
are not independent estimates of the rate of corruption.

## What does the old harm comparison still tell us?

All six arms used identical keys and batch boundaries for each report. Each
asked about the same 70 items. Of those, 35 are shared with the reconstructed
set and 35 are older issues marked withheld in the source reports. All 45
items missing from the historical runs are Ask first entries where a reading
was open. This explains why agreement on the old inputs cannot measure ranking
on the full reconstructed set. The old reports do not reveal the exact original
ranking inputs or order. The difference from reconstruction is not evidence of
file corruption.

| Model and effort | Serious among shared 35 | Agreed with first Opus xhigh on shared 35 | Agreed on historical-only 35 |
|---|---:|---:|---:|
| Opus xhigh, first | 11 | 35 | 35 |
| Opus xhigh, repeat | 9 | 31 | 33 |
| Opus high | 13 | 33 | 34 |
| Opus medium | 14 | 32 | 33 |
| Sonnet high | 13 | 33 | 33 |
| Haiku high | 14 | 32 | 30 |

On the shared 35, Haiku differed from the first Opus run three times and the
Opus repeat differed four times. Agreement with a model is not an accuracy
label. Keep the current model choice while testing open readings on captured
inputs. This historical experiment concerns harm ranking. The Terra trial
answers a different question about pre-existing findings.

## Reproduce

Use Node with Accelerate's `skills/change-review/scripts/change-review.mjs`
from `43d3bb1`, the private dev-only definitions and the corresponding evaluation
clone. Run from this directory. The audit uses no live provider calls and emits
only aggregate counts.

```sh
node --test tools/port_audit.test.mjs
node tools/port_audit.mjs "$PORT" "$RUN/dev.json" "$REPO" | cmp - port-audit.json
python3 -B tools/grade_replay.py "$STAGE_EVAL" "$RUN/dev.json" "$REPO"
```

For direct Rust verification, copy [citation_probe.rs](tools/citation_probe.rs)
into `crates/tempest-core/examples/` in a disposable Tempest source tree.
Build both examples with `cargo build --locked --offline -p tempest-core --example citation_probe --example stage_eval`.
Set `STAGE_EVAL` to the resulting grader. Append the absolute path to the
citation probe as the last argument to `port_audit.mjs` to emit the Rust
verification counts instead. That mode checks out each dev head separately
in a temporary local clone and compares against the corresponding merge base.
It checks that the simple verifier agrees with the provenance-aware verifier.

The pre-merge build combined the following source snapshots under
`crates/tempest-core/`. The identifiers are Git blob prefixes so the test
inputs can be checked even if the final commits combine other changes.
The combined build passed 86 Change Review library tests, 12 core explanation
tests, seven replay CLI tests and three control-layer explanation tests.

| Worktree | File | Blob |
|---|---|---|
| change-review-replay-validation | `src/change_review/replay.rs` | `b49d324f27b1` |
| change-review-replay-validation | `examples/stage_eval.rs` | `592aefcb7fe7` |
| change-review-citation-verification | `src/change_review/decide.rs` | `f42b3ddd0282` |
| change-review-citation-verification | `src/change_review/mod.rs` | `565522a0938a` |
| change-review-citation-verification | `src/change_review/scope.rs` | `1772f1712e1c` |
