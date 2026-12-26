# Which existing tests help a reviewer’s repair?

2026-12-24 · [First plan](upgrade-plan.md) · [Follow-up plan](assertion-plan.md) · [Earlier scheduling experiment](repair-context.md)

## Can selected names protect an existing behavior?

**One of 40 proposals passed all checks.** All compiled and 39 resolved
the assigned startup failure. All 39 unsuccessful proposals failed an
existing test whose title was in the selector's list, including proposals
that never saw the list. Selecting a relevant test and communicating its
requirements are separate problems.

We used two other development requests from the [15 saved reviews](expanded-pairs.md).
Each had a second account already judged covered in both presentation
orders. These requests test the cost and benefit of adding redundant
descriptions. Neither replicates the extra information the second
reviewer provided on scheduling. We selected both after looking at the
findings and available tests. They share a repository and related code.

Each condition had four tool-free Opus 5.5 high calls per request.
Each saw the request, all Fix and Ask first items, the editable file
and the same read-only dependencies for that request. We varied only
the extra context. The control added eight unrelated names matched
one for one in character count to the eight selected titles.

| Added context | Export startup | Export complete | Restore startup | Restore complete |
|---|---:|---:|---:|---:|
| None | 4/4 | 0/4 | 3/4 | 0/4 |
| Selected names | 4/4 | 0/4 | 4/4 | 1/4 |
| Second accounts | 4/4 | 0/4 | 4/4 | 0/4 |
| Second accounts and names | 4/4 | 0/4 | 4/4 | 0/4 |
| Second accounts and control names | 4/4 | 0/4 | 4/4 | 0/4 |

The [original scorecard](upgrade-results.json) contains six distinct
export edits and 20 distinct restore edits. Adding names to the second
accounts gave zero complete repairs on both requests, the same as
the length control and the second accounts alone. The one success
with names alone leaves considerable uncertainty.

### What counts as complete

- **Export (096)** requires all 11 existing policy tests and three
  private checks. Startup must survive exporting the stock catalog,
  keep the stock definition and preserve stored data and history.
  Explicitly injected configuration still has to trigger a collision,
  even if the injected definition resembles the stock entry. All 20
  edits failed the existing collision test. Nineteen also accepted
  genuine backend and price changes that should conflict. The distinction
  between a stock export and an explicit injection matters here.
- **Restore (098)** requires 30 existing tests and four private checks.
  We assume startup should keep usable alternatives when a saved provider
  disappears, including within a group, leave persisted state and history
  alone and keep validating new writes. The existing suite also expects
  specific retired models and a model used as a provider to be rejected.
  Nineteen edits failed that existing startup test. An alternative product
  policy could change which behaviors are required.

We compiled the project with each distinct edit and ran the relevant
test file and private checks on disposable snapshots under a macOS
profile that denies network access. We verified test counts, names
and multiplicities, exit codes and pass/fail totals. Unmodified source
reproduced the startup failures. Narrow fixture controls passed every
check and permissive edits triggered regressions. The editor never saw
the private checks. All model calls used the Claude Code CLI, with
tools disabled. These scores measure single-file repair after review.
They do not estimate defect discovery or the success of an interactive
agent with its own test runner.

## Does showing the actual test help?

We saw the first results before designing this [exploratory comparison](assertion-plan.md).
We froze the follow-up before making 24 fresh calls. All conditions
showed the same eight names. One also showed the first ranked test call
with its assertions, another a test from a different file in the lowest
quarter of the ranking. The two excerpts had 2,199 and 2,184 characters
on export and 592 and 593 on restore. We omitted setup outside the call.
No second accounts were supplied.

| Context | Export complete | Export rejected both real overrides | Restore complete | Median CLI seconds across both tasks |
|---|---:|---:|---:|---:|
| Names | 0/4 | 0/4 | 1/4 | 15.1 |
| Names and unrelated test | 0/4 | 0/4 | 0/4 | 15.3 |
| Names and first ranked test | 0/4 | 3/4 | 4/4 | 24.7 |

All [24 edits](assertion-results.json) compiled and passed the assigned
startup checks. Export again produced six distinct edits, restore 12.
Showing the test helped preserve two kinds of real override on export,
but every proposal still broke an existing test. On restore it was the
only condition to preserve existing behavior four times. The attempts
share inputs and the comparison includes just two requests. Treat this
as a reason to try targeted assertions on new requests.

Claude Code 2.1.358 estimated $3.38 for the first 40 calls and $1.93
for the follow-up. Median call times were 15.0 and 23.0 seconds
respectively. Up to three calls overlapped. These are CLI estimates
and elapsed call times, with no assumption about subscription charges
or the time added to a real review.

## Finding tests without using the answers

The earlier filename and changed-group [heuristic](repair-context.md#could-a-script-have-selected-these-tests)
returned a group for three of ten eligible pairs. The [new selector](tools/selected_tests.py)
parses tests as data. It ranks them using words from the lead title and
scenario, term rarity, group and test titles, body text, direct imports
and changed paths. It selected tests for all ten pairs across five
requests. Seven lists included a direct import of the target and nine
included unchanged files. Any positive score can qualify, so higher
coverage alone tells us little about relevance.

The [retrieval audit](upgrade-retrieval.json) compared test titles against
the failures of deliberately permissive controls for the two upgrades
and two distinct failures from earlier scheduling repairs. We also
tried recognizing parameterized test families after seeing the initial
results. That experiment left the model prompts unchanged.

| Known failing checks | Eight literal names | Eight names including templates | Inventory of first ranked file including templates |
|---|---:|---:|---:|
| Export | 1/1 | 1/1 | 1/1 |
| Restore | 0/18 | 10/18 | 18/18 |
| Scheduling | 0/2 | 0/2 | 2/2 |

This counts titles matched in the correct file. Multiple failures can
come from one parameterized test. A template hides the actual arguments.
The table does not represent 21 independent defects or executions of
every nominated file. We ran both full policy files for the upgrade
repairs. The earlier scheduling study ran the relevant group.

## What actually failed?

We reran every distinct proposal in each study with [additional checks](tools/upgrade_recheck.py).
The [failure locations](upgrade-recheck.json) narrow this down further.
All 32 export attempts failed at the application's explicit injection
assertion. All 26 restore failures stopped at the assertion that a
particular retired model must still block startup. A test name did
not spell out either constraint.

All six complete restore repairs passed three further examples. They
kept live choices on both sides of a missing provider, rejected a
retired model in the provider list and rejected an unsupported effort
on a known model. We also checked changed default effort and cache
pricing for export, where no complete proposal survived the original
suite. These examples were designed after the original trial. They
are diagnostic checks and left both planned scores unchanged.

### Would running just the selected file catch the regressions?

Yes, on both requests. In a [standalone replay](upgrade-standalone.json)
the original ranking chose one file per target without consulting
failure labels. We ran that file alone on the reviewed source first,
then on every distinct edit in each study. No grading fixtures were
installed for this replay.

| Request | Baseline passed | Unsuccessful attempts caught | Complete attempts rejected |
|---|---:|---:|---:|
| Export | 11/11 | 32/32 | No complete attempts |
| Restore | 30/30 | 26/26 | 0/6 |

Comparing the edited files byte for byte across studies gives nine
distinct export edits and 32 restore edits. The selected file caught
all 35 distinct edits with regressions. This comparison has an important
dependency. The original definition of complete already required these
two files to pass. The new evidence is that the automatic selector
reached those files and the failures reproduced without the private
checks. Both original startup defects also passed their selected files.
A green result alone cannot establish that the defect is fixed.

## Decision

Keep live Change Review unchanged. For the next development experiment,
run the first ranked file before and after a proposed repair. Where it
passes before and fails after, compare one retry with the failing
assertion and the relevant test source against a fresh retry without
that feedback. Score both with unseen behavior checks and the original
test inventory. Include new requests, existing failures, missing tests
and timeouts, and measure elapsed time. Keep the paired scenario
available when it supplies a missing trigger. Test names alone have
too little support as the default repair context.

## Reproduction

Use the private development archive described in [expanded reproduction](expanded-reproduction.md),
the [merged paired-evidence build](capture-audit.md) and the failure
log from [the scheduling comparison](repair-context.md#reproduction).
Use absolute private directories outside the checkout. This run used
macOS, Homebrew Git, Bun 1.4.5, Node 26.7.0 and the archived dependencies.
Keep logs, executable snapshots and raw responses private.

```sh
set -euo pipefail
umask 077
# REPO is the historical clone, RUN the 15-case archive, PAIRS the executable.
# OLD_LOG is the stderr log from repair_context.py grade.
DEPS=$(mktemp -d /private/tmp/upgrade-deps.XXXXXXXX)
H96=$(python3 -c 'import json,sys; print(next(c["head"] for c in json.load(open(sys.argv[1]))["cases"] if c["id"]=="review-096"))' "$RUN/cases.json")
git -C "$REPO" archive "$H96" package.json bun.lock | tar -xf - -C "$DEPS"
(cd "$DEPS" && bun install --frozen-lockfile --ignore-scripts --backend copyfile --offline)
set -- "$REPO" "$PAIRS" "$RUN" "$DEPS"
# Use saved private result directories for offline reproduction.
# For fresh collection only, create separate empty mode 0700 directories.
# RESULTS=$(mktemp -d /private/tmp/upgrade-results.XXXXXXXX)
# SNIPPETS=$(mktemp -d /private/tmp/upgrade-snippets.XXXXXXXX)
python3 -B tools/upgrade_trial.py plan "$@" "$RESULTS" | cmp - upgrade-plan.json
python3 -B tools/assertion_trial.py plan "$@" "$SNIPPETS" | cmp - assertion-plan.json
# Paid collection only, with prior authorization for the isolated dev inputs
# python3 -B tools/upgrade_trial.py run "$@" "$RESULTS"
# python3 -B tools/assertion_trial.py run "$@" "$SNIPPETS"

# Offline verification of the original replies
python3 -B tools/upgrade_trial.py grade "$@" "$RESULTS" | cmp - upgrade-results.json
python3 -B tools/assertion_trial.py grade "$@" "$SNIPPETS" | cmp - assertion-results.json
python3 -B tools/selection_audit.py "$REPO" "$RUN" "$DEPS" "$RESULTS" "$OLD_LOG" | cmp - upgrade-retrieval.json
python3 -B tools/upgrade_recheck.py "$@" "$RESULTS" "$SNIPPETS" | cmp - upgrade-recheck.json
python3 -B tools/upgrade_recheck.py --standalone "$@" "$RESULTS" "$SNIPPETS" | cmp - upgrade-standalone.json
python3 -B -m unittest discover -s tools
```

New calls can yield different edits. The diagnostic script verifies the
saved replies against the original scorecards. Use separate scorecards
in a disposable copy for a fresh trial.
