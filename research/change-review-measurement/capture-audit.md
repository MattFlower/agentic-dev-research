# Do paired reviews retain both accounts' source files?

2026-12-23 · [Original observation](expanded-pairs.md#why-a-whole-review-went-missing)

One unchanged file referenced by a secondary reviewer was absent
from a development capture. That gap on the first pair blocked
the native evaluator from verifying a different pair. This study
uses the 15 saved reports, captures and original snapshots. It does
not rerun discovery or ask a model to reconsider a verdict.

The baseline was Tempest `4c0ff42b`. The tested change is `0cccd1cb`
on `change-review-pair-sources`. All 103 Change Review unit tests and
16 paired-evidence validation tests passed in the isolated build.
The fix applies to development captures requested with `--capture-pairs`.
It requires the recorded tree and refuses to use a branch tip in its
place. Ordinary reviews and Accelerate do not opt into this path.

| Measure | [Original](capture-before.json) | [With paired source capture](capture-after.json) |
|---|---:|---:|
| Replayable reviews | 14/15 | 15/15 |
| Reviews with visible pairs and complete sources | 7 | 8 |
| Reviews with no visible pairs | 7 | 7 |
| Visible pairs verified in both orders | 14/18 | 18/18 |
| Eligible pairs verified in both orders | 8/10 | 10/10 |
| Additional in both orders | 0 | 1 |
| Saved verifier replies accepted | 14 | 16 |

The gain is in evaluation coverage. The original review discovered the
pair. The extra source makes that pair available to the offline evaluator.
The recovered result is the same case as the prior supplement. The
incomplete assignment comparison remains incomplete. This test gives
no additional evidence about the rate of useful pairs in production.

## What the audit proves

The [offline audit](tools/capture_audit.py) constructs each reviewed
tree in a temporary Git repository. It borrows objects from the
historical clone, removes the top-level evaluation directory from the
tree listing and checks the resulting tree ID against the report.
There is no checkout. For the missing path it writes conflicting
working-copy text into the disposable repository.

A [small Rust adapter](tools/capture_driver.rs) calls the same snapshot
helper used for dev captures. It takes the original capture, report and
snapshot, then writes a new snapshot into the private scratch folder.
Every pre-existing entry must stay identical. The only permitted
addition must match the recorded tree's blob byte for byte and be
complete. The report and pairing data must stay identical too.

The audit runs native extraction and verifier export, checks the
original prompt hashes and feeds the saved answers to the native
importer against the newly exported jobs. These are fresh envelopes
around the old responses. The audit does not accept old job digests
against a changed snapshot. Every review must match its original
scorecard or, for the one incomplete review, the previously recorded
supplement. The audit checks 62 original files by digest before and
after each run. All remained unchanged.

This exercises the helper on historical inputs. Synthetic Tempest
tests cover the wiring that produces captures in a fresh review.
Existing archives remain unchanged and require explicit offline
reconstruction to recover missing source.

## Reproduction

Use the private inputs from [the original study](expanded-reproduction.md)
and absolute paths. Run in this directory with a disposable checkout
of the Tempest change in `TEMPEST`. The adapter is only for that
disposable checkout. It does not ship with Tempest.

```sh
set -euo pipefail
umask 077
SCRATCH=$(mktemp -d /private/tmp/paired-audit.XXXXXXXX)
export CARGO_TARGET_DIR="$SCRATCH/build"
cp tools/capture_driver.rs "$TEMPEST/crates/tempest-core/examples/"
(cd "$TEMPEST" && cargo build --locked --offline -p tempest-core --example pair_evidence --example capture_driver)
BIN="$CARGO_TARGET_DIR/debug/examples"
set -- "$REPO" "$BIN/pair_evidence" "$RUN" "$SCRATCH"
python3 -B tools/capture_audit.py "$@" | cmp - capture-before.json
python3 -B tools/capture_audit.py "$@" --driver "$BIN/capture_driver" | cmp - capture-after.json
```

## Verification after merge

On 2026-12-24 we confirmed that Tempest `d65ef239` (PR #186) was in
main. We rebuilt the examples and driver from a clean archive of
`d9ca187b`, which includes that merge. All 103 Change Review unit tests
and 16 paired-evidence validation tests passed. Running the driver on
the same saved inputs reproduced [the complete scorecard](capture-after.json)
byte for byte, including all 15 reviews and all 18 visible pairs.
