# Reproducing the repair and grading study

[Results](handoff.md) · [Controlled design](handoff-plan.md)

Run from this directory on macOS with Python 3, Node, Bun 1.4.5, the
offline dependency cache and a Rust toolchain for Tempest. Use absolute
paths without symlink components. Keep original cases, captures, logs,
snapshots, prompts, responses and checks in a private directory outside
this checkout. Only development cases are in scope.

* `RUN` is the [private scenario replay](scenario-replay.md#reproduction)
  with dev-only `dev.json`, both earlier cohorts, stripped snapshots and
  the separate checker runs used by the [repair trial](fix-outcomes.md#reproduction).
  Use its [instrumented review_eval](pairing-after-check.md#reproduction)
  from Tempest `5203e33` for fresh reviewer lists.
* `REPO` is the Limitless evaluation clone. `ACC` is an Accelerate clone
  with commit `43d3bb19bfa9da97eea477d9d27c8eb52ccffff8`.
* `STUDY` is a fresh private directory. `TEMPEST` is a local clone.
  Use a separate empty `COPY` and an external `CARGO_TARGET_DIR` for
  the Rust probes.

## Private captures and proposals

**Paid steps** include the fresh review command and each `generate`
stage. They send private inputs to the configured Codex and Claude CLIs.
Use only with authorization. The following is the new-run procedure.
For offline replay, restore the saved `fresh` and `lists` directories
instead of running discovery. Replace each `generate` step with a
byte comparison of all `job*.txt` packets against the original run.
Only after an exact match, copy the corresponding `job*.out`, `job*.log`
and `job*.seconds` files into the same experiment directory. Recompute
checks from scratch. Never mix responses between experiments.

```sh
set -e
umask 077
mkdir -p "$STUDY/lists"
PAIRING_CAPTURE="$STUDY/lists" "$RUN/review_eval" --split dev \
  --ids review-045,review-093,review-119 --agent claude --agent codex \
  --jobs 2 --cases "$RUN/dev.json" --repo "$REPO" \
  --labels data/labels.json --out "$STUDY/fresh"
```

New reviews can change findings, scope and IDs. The actual-finding
experiments depend on the original decisions and include checks for
drift. Reassess the selected findings before using a new capture.
Keep the same snapshot for all treatments. Run stages sequentially
within a directory because checks temporarily replace the target file.

```sh
for stage in setup calibrate generate grade score; do
  python3 -B tools/handoff_trial.py "$RUN" "$REPO" "$ACC" "$STUDY/main" \
    "$stage" > "$STUDY/main-$stage.log"
done
for mode in actual boundary unpaired; do
  set --
  if [ "$mode" = boundary ]; then set -- --boundary; fi
  if [ "$mode" = unpaired ]; then set -- --unpaired; fi
  for stage in setup calibrate generate compile measure score; do
    python3 -B tools/handoff_actual.py "$RUN" "$STUDY" "$stage" "$@" \
      > "$STUDY/$mode-$stage.log"
  done
done
for stage in setup calibrate generate grade score; do
  python3 -B tools/handoff_coverage.py "$RUN" "$STUDY" "$stage" \
    > "$STUDY/coverage-$stage.log"
done
```

Compare the five `*-score.log` files in order with [main](handoff.json),
[actual](handoff-actual.json), [boundary](handoff-boundary.json),
[unpaired](handoff-indexes.json) and [coverage](handoff-coverage.json).
Timings and proposal contents vary on new calls. Calibration checks the
original behavior and known edits. The forced-color input comes from a
deliberately failing Bun test. Focused Bun tests run under macOS
`sandbox-exec` without network access. The separate compilation checks
use `tsc --noEmit`, Node syntax checking for the Accelerate excerpt and
an in-memory SQLite database with restricted operations for migrations.
These checks cover specific behaviors and leave the wider suites untested.

The controlled run used shuffle seed 1719 and the actual-finding
comparisons used 117. Each generator ran up to three jobs concurrently.
Terra medium and Sonnet high each produced 164 proposals. Their median
times in the controlled run were 5.094 and 7.125 seconds respectively.
Pooled medians in the four follow-ups were 6.600, 6.576, 3.603 and
12.446 seconds. Sonnet reported about $4.35 across the five experiments.
Terra pricing was unavailable. Discovery costs are excluded.

## Offline Tempest probes

Use the stock evaluator for the credit comparison. The example reads
repeat 1 only and fails if a selected report is missing or its totals
disagree with native grading. The pair tracking test edits the disposable
copy only. Neither command runs a model.

```sh
export CARGO_TARGET_DIR RUSTC_WRAPPER=
mkdir "$COPY"
git -C "$TEMPEST" archive 5203e3348144375295cc0c49bbc4618934689815 | tar -xf - -C "$COPY"
cp tools/credit_probe.rs "$COPY/crates/tempest-core/examples/"
(cd "$COPY" && cargo build --offline --locked -p tempest-core --example credit_probe)
probe="$CARGO_TARGET_DIR/debug/examples/credit_probe"
"$probe" "$RUN/dev.json" data/labels.json "$STUDY/fresh/reports" \
  review-045,review-093,review-119 > "$STUDY/credit-fresh.json"
"$probe" "$RUN/dev.json" data/labels.json data/arms/focused-built/reports \
  "$(cat data/subset.txt)" > "$STUDY/credit-archive.json"
cmp "$STUDY/credit-fresh.json" credit-fresh.json
cmp "$STUDY/credit-archive.json" credit-archive.json

file=crates/tempest-core/src/change_review/decide.rs
python3 -B tools/pair_tracking_probe.py "$COPY/$file" > "$STUDY/decision.rs"
cp "$STUDY/decision.rs" "$COPY/$file"
(cd "$COPY" && cargo test --offline --locked -p tempest-core --lib change_review::decide::tests)
```

The repository checks need no private run or provider calls.

```sh
python3 -B -m unittest discover -s tools
node --test tools/port_audit.test.mjs
```
