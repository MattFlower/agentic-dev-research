# Replaying the feedback and counterexample studies

2026-12-25 · [Retry results](feedback-results.md) · [Counterexamples](discovery-results.md)

Use the private inputs and macOS toolchain from [the two upgrades](upgrade-repairs.md#reproduction).
Use the historical Git clone, the compiled paired-evidence example, the
15-case development archive, and the two prior directories of Opus replies.
The scheduling study additionally requires the [original 16 replies](repair-context.md#reproduction).
Keep the provider logs, input plans and snapshots out of the repository.
Only the manifest filtered to the development split belongs in this run.
The early and late snapshots use different dependency versions.

The commands below use absolute paths. Set `REPO`, `PAIRS`, `RUN`,
`DEPS`, `RESULTS`, `SNIPPETS` and `SAVED_WAIT` to those existing
private artifacts. Set `DEV` to the 49-case development manifest with
the original request text and revision identifiers. No defect labels
are needed. The scheduling fixture expects its dependency tree under
`CONTEXT/main/ci`.

```sh
set -euo pipefail
umask 077
CONTEXT=$(mktemp -d /private/tmp/retry-study.XXXXXXXX)
EARLY="$CONTEXT/main/ci"
mkdir -p "$EARLY"
HEAD44=$(jq -r '.cases[]|select(.split=="dev" and .id=="review-044")|.head' "$DEV")
git -C "$REPO" archive "$HEAD44" package.json bun.lock | tar -xf - -C "$EARLY"
(cd "$EARLY" && bun install --frozen-lockfile --ignore-scripts --backend copyfile --offline)
```

### Rebuild the inputs without provider calls

Use fresh directories for planning. The `private.json` files contain
the actual prompts and must stay private. Use the original directories
instead for offline grading. A plan fingerprint covers every prompt
in order. Both discovery plans also include the complete Boolean
observations from forward and reverse execution, stored once after
agreement. A disagreement stops the run.

```sh
UP="$CONTEXT/upgrade"
WAIT="$CONTEXT/scheduling"
WIT="$CONTEXT/discovery"
EXT="$CONTEXT/request"
ASTRA="$CONTEXT/astra"
mkdir "$UP" "$WAIT" "$WIT" "$EXT" "$ASTRA"
upgrades() { python3 -B tools/feedback.py "$1" "$REPO" "$PAIRS" "$RUN" "$DEPS" "$RESULTS" "$SNIPPETS" "$UP"; }
scheduling() { python3 -B tools/feedback_wait.py "$1" "$REPO" "$PAIRS" "$RUN" "$CONTEXT" "$SAVED_WAIT" "$WAIT"; }
witnesses() { python3 -B tools/discovery_witness.py "$1" "$REPO" "$DEV" "$EARLY" "$DEPS" "$WIT"; }
requests() { python3 -B tools/witness_transfer.py "$1" "$REPO" "$DEV" "$EARLY" "$DEPS" "$EXT"; }
astra_comparison() { python3 -B tools/astra_feedback.py "$1" "$REPO" "$PAIRS" "$RUN" "$DEPS" "$CONTEXT" "$UP" "$WAIT" "$WIT" "$ASTRA"; }
upgrades plan | cmp - feedback-plan.json
scheduling plan | cmp - feedback-wait-plan.json
witnesses plan | cmp - witness-plan.json
requests plan | cmp - witness-transfer-plan.json
astra_comparison plan | cmp - astra-feedback-plan.json
python3 -B tools/selector_transfer.py "$REPO" "$DEV" "$EARLY" "$DEPS" "$CONTEXT" | cmp - selector-transfer.json
```

### Grade the original private responses offline

The grader checks response identity and reads existing replies. It does
not collect replacements. The counterexample graders execute only local
test code and look up model-supplied data. The repair graders modify
only a disposable snapshot and run tests with a network-denying profile.
Keep stderr private as it can contain source test names.

```sh
upgrades grade | cmp - feedback-results.json
scheduling grade 2>"$CONTEXT/scheduling.log" | cmp - feedback-wait-results.json
witnesses grade | cmp - witness-results.json
requests grade | cmp - witness-transfer-results.json
python3 -B tools/feedback_audit.py "$UP" "$WAIT" "$WIT" | cmp - feedback-audit.json
astra_comparison grade 2>"$CONTEXT/astra.log" | cmp - astra-feedback-results.json
python3 -B -m unittest discover -s tools
```

For fresh paid collection only, after provider authorization, use the
same shell functions with `run` after planning and before grading.
The Opus calls use Claude Code 2.1.358 with high effort and no tools.
The separate comparison used Codex 0.159.2 with the explicit model
and flags recorded in [the script](tools/astra_feedback.py).
A new run can produce different proposals, timings and scores.
Preserve the original scorecards. The post-hoc audit checks those
original records and should be run against their matching replies.
