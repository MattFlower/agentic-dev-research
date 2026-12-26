# Does the second explanation change the repair?

2026-12-19 · [Checker study](scenario-replay.md) · [Results by attempt](fix-outcomes.json) · [Scorer](tools/fix_outcomes.py)

**Keep testing offline before changing live reviews.** In two selected dev
cases every proposed repair passed the original focused tests, TypeScript
and the lead scenario. All 16 repairs given only the lead finding still
failed a second scenario. Adding the other reviewer's checked explanation
produced 12 repairs that passed both. The scorer abstained on the remaining
four. Nobody had to read or grade the generated repairs.

| Case and input | Attempts | Lead passed | Both verified | Second failed | Unscored | Distinct edited files |
|---|---:|---:|---:|---:|---:|---:|
| CI, lead | 8 | 8 | 0 | 8 | 0 | 5 |
| CI, lead plus explanation | 8 | 8 | 8 | 0 | 0 | 6 |
| Status, lead | 8 | 8 | 0 | 8 | 0 | 4 |
| Status, lead plus explanation | 8 | 8 | 4 | 0 | 4 | 7 |

There were 22 distinct file contents across 32 attempts and **two
independent requests**. Repeats measure variation on those requests.
They cannot estimate how often a review needs more information, the
improvement in defect recall or the risk of unnecessary edits. All
32 passed the neighboring behavior checks. That bounds what we can say
about regressions to the behavior tested here.

## Comparison

The [earlier study](scenario-replay.md#does-the-explanation-preserve-the-extra-trigger)
used two model readers to identify four possible omissions. I picked two
with locally testable behavior and a one-file repair. The other two
involve retry policy after a crash or a rate limit. They need fixtures
that distinguish a definite refusal from an operation that may have taken
effect. Selection favored examples where the extra information could help.

Each fixer received the full affected TypeScript file, one policy instruction
and the original visible finding's location, title, failure scenario,
evidence and checker explanation. The only change in the second input
was adding `additionalCheck`, the text of `extra.why` from the same
`separate2` checker replay for both cases. The original check and tier
were held fixed. We used saved explanations, so this measures their value
to a fixer given the explanation. It does not test how reliably a fresh
checker would produce it or choose to show it.

Terra medium and Sonnet high each made four attempts per case and input.
The runner shuffled the 32 calls with seed 712 and ran up to three at
once. Each call started in an empty directory with tools disabled. The
fixer could propose disjoint literal replacements in the supplied file.
It saw neither the tests nor an earlier attempt. Real agents can inspect
other files, run tests and iterate. That could change this comparison.

Terra verified both scenarios in 8/8 augmented attempts. Sonnet verified
4/8 with four unscored status responses. This is too little evidence to
rank fixers. Median proposal times were 6.87 s and 10.54 s respectively.
Sonnet reported $0.4052 for its 16 calls. Terra cost was unavailable.
These times and costs exclude the earlier review, checking and local tests.

## What counts as a repair

The harness runs real snapshot code against hidden tests with controlled
inputs. Models supplied candidate edits. Neither model votes nor owner
decisions score them. Writing the tests still requires choosing the
expected behavior. Those assumptions are explicit here.

* **[CI outage](tools/repair_ci.ts), review-053 F16, Ask first.** Both
  inputs simulate an owner choosing to preserve a known outage while
  the next check is queued or running. The extra test temporarily omits
  the failing check name on the next commit. It treats absence during
  registration as unknown. The mocked poller must keep the PR waiting
  across restart, avoid a duplicate alert on another failure and allow
  a retry after success. A pending check without a prior outage must
  allow the usual retry. The test leaves permanently removed checks
  unresolved. This simulated choice grants no permission on a real PR.
  The run includes 58 existing tests and four hidden tests.
* **[Status guidance](tools/repair_status.ts), review-069 F4, Fix.**
  Stale blocked landing data must yield to closed, cancelled and resolved
  states without suggesting a landing retry. The extra test removes the
  blocked entry and checks advice for an already successful run with a
  closed PR. The original instruction to resolve it and empty text fail.
  A narrow set of inspection or no-action instructions passes. Other
  phrasing stays unknown, including plausible paraphrases. The guard
  checks live blocked, open and merged behavior. The run includes ten
  existing tests and five hidden tests.

For each case four controls must work. The original fails both scenarios.
A narrow repair passes only the lead. A fuller repair passes both. A
deliberate regression must trip the guards or existing tests. The broken
CI control keeps an outage red after recovery. The broken status control
disables live blocking. An early status reference edit also changed
cancellation guidance and failed existing tests. The corrected reference
preserved that guidance before the trial.

The scorer checks the test inventory against the original, validates
counts and exit status, and links each test and compiler result to the
same edited source. A regression or type error overrides a passing
scenario. Unapplied proposals and unknowns stay in the denominator.
Missing evidence or a failed calibration invalidates the run. A fresh
copy of both snapshots with the saved provider responses reproduced the
whole result file byte for byte. This checks deterministic grading.
Fresh provider calls can give different results.

## Next experiment

The [follow-up stress test](repair-stress.md) added three cases,
misleading explanations, a verification instruction and an independent
screen. It also measured the risk of losing valid repairs.

Freeze the checks before generating more repairs. Include unrelated
requests, pairs where the lead already covers both accounts and pairs
where the additional claim is false. For example, use a negative control
where following bad advice would repeat an external action. Count the
actual calls to a fake service. Require the test to reject a deliberately
duplicated action before giving a fixer credit. Compare the same lead
with and without the extra explanation and track regressions, unnecessary
behavior changes, unknowns and failed runs alongside complete repairs.
Report independent requests and testable coverage separately from repeats.

Keep cases with ambiguous policy or language visible as gaps in coverage.
No one should need to adjudicate those cases during routine reviews.
Any later shadow run can measure frequency, latency and failures without
changing instructions or asking owners to label reports. Dismissals,
silence and merges cannot tell us whether an omitted scenario was fixed.

## Reproduction

Run from this directory on macOS with Python 3, Bun (trial used 1.4.5)
and the matching offline dependency cache. Use the private dev-only
[scenario replay](scenario-replay.md#reproduction) directory as `RUN`.
The runner needs the saved original and paired accounts, the second
separate replay and the stripped head snapshots in `judge-direction-pilot`
and `judge-direction-new`. Set `TRIAL` to a new absolute path outside
the repo, with no symlink components. Keep prompts, responses, source,
logs and fixtures private. Held-out cases are excluded.

```sh
umask 077
python3 -B tools/repair_setup.py "$RUN" "$TRIAL"
for C in ci status; do
  python3 -B tools/fix_outcomes.py "$RUN" "$TRIAL" --calibrate "$C" || exit 1
done
```

For offline replay, compare the new job manifest and packets to the
originals and copy only the matching `job*.out`, `job*.log` and
`job*.seconds` files from that run. For a new paid trial,
`python3 -B tools/repair_setup.py "$RUN" "$TRIAL" --generate` sends
the packets to the configured Codex and Claude accounts. The setup script
packages the trial's CLI invocations. The clean replay reused the saved
responses without more provider calls.

```sh
for C in ci status; do
  python3 -B tools/fix_outcomes.py "$RUN" "$TRIAL" --measure "$C" || exit 1
done
python3 -B tools/fix_outcomes.py "$RUN" "$TRIAL" --typecheck &&
  python3 -B tools/fix_outcomes.py "$RUN" "$TRIAL" > "$TRIAL/measured.json"
```

Run the stages sequentially as they temporarily replace the affected
file in a disposable tree. Bun runs with a minimal environment and
[a macOS sandbox profile](tools/repair.sb) denying network access and
restricting writes to temporary storage and the null device. Compilation
runs separately. Use isolated machines for untrusted workloads. Only
the aggregate and per-attempt measurements belong here. Run
`python3 -B -m unittest discover -s tools` to check the saved results
and scorer without private data or provider access.
