# Reproducing the expanded paired-evidence experiment

2026-12-21 · [Selection and scoring plan](expanded-pairs-plan.md) · [Results](expanded-pairs.md)

The primary comparison uses Tempest `4c0ff42b` on macOS. Build the
`review_eval` and `pair_evidence` examples and run the
`pair_evidence_validation` tests. Keep all input and working directories
private and use absolute paths. The repository stores aggregate results
and test code. Real cases, snapshots, credentials and model replies
stay outside it.

Use these inputs from [the earlier experiments](reason-transfer.md#reproduction).

- `DEV` holds the private development-only `dev.json` and the original
  pilot and new directories. `REPO` is the evaluation Git clone with
  both original commits for every selected change. The ordinary working
  checkout lacked several of these commits.
- `CONTEXT` holds the existing stripped snapshots, including `main/ci`
  with the matching lockfile and offline dependencies. `PREVIOUS` holds
  the earlier joint Sonnet responses. `PILOT` holds the three
  [first native reviews](pair-evidence.md#reproduction) and crossed control.
- `REVIEW` and `PAIRS` are absolute paths to the two Tempest binaries.
  Run the commands below from this study directory. The case file
  must contain the 49 development requests and revisions only.
  The screen uses Claude Code with tools disabled. The repair checks
  use the snapshot TypeScript compiler, Bun and the existing
  network-denying macOS test profile.

## Collection

The following commands make paid calls to Claude and Codex with
private development inputs and require provider authorization. For
offline reproduction skip this block, point `RUN` at the original
private output folder and use the grading commands below. Rerunning
review discovery can change the findings and the comparisons.

```sh
set -euo pipefail
umask 077
RUN=$(mktemp -d /private/tmp/frontier-expanded.XXXXXXXX)
set -- "$DEV/dev.json" "$REPO" "$PAIRS" "$RUN"
python3 -B tools/expanded_pairs.py select "$@"
"$REVIEW" --split dev --agent claude --agent codex --capture-pairs \
  --jobs 4 --cases "$RUN/cases.json" --repo "$REPO" --out "$RUN/fresh" > "$RUN/review.log"
python3 -B tools/expanded_pairs.py verify "$@"
python3 -B tools/expanded_pairs.py verify --supplement "$@"
python3 -B tools/assignment_screen.py screen "$@"
python3 -B tools/assignment_screen.py screen --supplement "$@"
python3 -B tools/assignment_screen.py screen --controls "$@" \
  --pilot "$PILOT" --context "$CONTEXT" --previous "$PREVIOUS"
```

The original collection verified completed batches with `--ready`
while other reviews ran. Already saved calls require an exact prompt
hash and command match. The complete grading pass requires every
selected request. The native importer checks the actual verifier job
and quoted source. The second comparison shows the proposing model
both tests, every Fix and Ask first, but no source code or hidden
checks. It reverses both the tests and finding order, reassigns keys
and maps references back to the original IDs.

The supplement separately replays only cases the native extractor
refused because source was missing. It uses Git's tree listing,
excludes the top-level evals directory as the scratch builder does,
then reconstructs the root tree ID in a temporary empty repository.
That ID must match the saved reviewed tree. Only then can a missing
regular text blob from the recorded head be added to a private copy
within Tempest's size limits. Live files, symlinks, unverified trees
and silent pair deletion are excluded.

## Behavioral experiments

The following proposals use the original historical inputs. The
scheduling study requires the matching supplementary capture. A
changed proposal, request or assignment can invalidate the saved
plan. Check inputs before generating a new plan for a fresh study.

```sh
set -euo pipefail
umask 077
mkdir -p "$RUN/poller"
set -- "$DEV" "$CONTEXT" "$PREVIOUS" "$RUN/poller"
python3 -B tools/assignment_poller.py plan "$@" | cmp - assignment-poller-plan.json
python3 -B tools/assignment_poller.py calibrate "$@"
# Paid, only for new collection
python3 -B tools/assignment_poller.py run "$@"
set -- "$DEV/dev.json" "$REPO" "$PAIRS" "$RUN" "$CONTEXT"
python3 -B tools/assignment_wait.py plan "$@" | cmp - assignment-wait-plan.json
python3 -B tools/assignment_wait.py calibrate "$@"
# Paid, only for new collection
python3 -B tools/assignment_wait.py run "$@"
```

## Offline scoring

```sh
set -euo pipefail
umask 077
set -- "$DEV/dev.json" "$REPO" "$PAIRS" "$RUN"
python3 -B tools/expanded_pairs.py grade "$@" | cmp - expanded-pairs.json
python3 -B tools/expanded_pairs.py grade --supplement "$@" | cmp - expanded-supplement.json
python3 -B tools/assignment_screen.py grade "$@" | cmp - expanded-screen.json
python3 -B tools/assignment_screen.py grade --supplement "$@" | cmp - expanded-supplement-screen.json
python3 -B tools/assignment_screen.py grade --controls "$@" --pilot "$PILOT" \
  --context "$CONTEXT" --previous "$PREVIOUS" | cmp - expanded-controls.json
python3 -B tools/assignment_poller.py grade "$DEV" "$CONTEXT" "$PREVIOUS" "$RUN/poller" | cmp - assignment-poller.json
python3 -B tools/assignment_wait.py grade "$@" "$CONTEXT" 2>"$RUN/wait-failures.log" | cmp - assignment-wait.json
python3 -B tools/assignment_wait.py grade --preference "$@" "$CONTEXT" 2>"$RUN/preference-failures.log" | cmp - assignment-preference.json
python3 -B -m unittest discover -s tools
```

The second scheduling grade adds a provider preference change after
the invocation is recorded. Both commands reuse the same edits.
Keep stderr private because it names failing tests from the snapshot.
Only the first grade reproduces the original 36 checks.
