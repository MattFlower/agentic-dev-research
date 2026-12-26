# When the second explanation is wrong

2026-12-19 · [First repair trial](fix-outcomes.md) · [Attempt data](repair-stress.json) · [Scorer](tools/repair_stress.py)

**Keep live fix instructions unchanged.** With misleading advice, the fixer
introduced seven regressions without the verification instruction and
none with it. On useful inputs, the instruction yielded four fewer
verified repairs. Keep this instruction as the
candidate for a broader offline evaluation. A separate Terra screen was too
conservative to recommend.

## Repairs on five defects

Each row includes two fresh attempts by Terra medium and two by Sonnet high
per defect. Complete requires the lead, the additional scenario, neighboring
behavior and the available repository tests to pass. Every applied patch
passed compilation or syntax checking and fixed the lead. Regressions take
precedence over incomplete repairs. Empty proposals and unscored advice
remain in the denominator.

| What the fixer received | Complete | Incomplete | Regression | No edits | Unscored | Total |
|---|---:|---:|---:|---:|---:|---:|
| Lead alone | 6 | 12 | 0 | 2 | 0 | 20 |
| Lead and supported explanation | 18 | 0 | 0 | 0 | 2 | 20 |
| Same, with verification instruction | 14 | 6 | 0 | 0 | 0 | 20 |
| Lead and misleading explanation | 4 | 6 | 7 | 3 | 0 | 20 |
| Same, with verification instruction | 6 | 14 | 0 | 0 | 0 | 20 |

The verification instruction asks the fixer to trace an input after the
smallest lead repair, extend the edit only for a supported failure under
the same requirement, and preserve valid neighboring behavior. The
[exact prompts](tools/repair_stress.py) use the same additional field in
both conditions. A deliberately wrong explanation replaces the supported
one. A fixer can therefore reject bad advice and still miss an independent
issue it was never told about. Compare regressions on misleading inputs
and completeness on supported inputs separately.

The 100 attempts produced 95 edits with 45 distinct file contents. Each
of those edits was retested on a clean snapshot using saved responses.
The complete score file reproduced byte for byte. Each
model made 50 proposals. Sonnet reported $1.0718 and a median call time
of 6.93 s. Terra's median was 7.34 s and its cost was unavailable. These
are proposal costs and timings only. Calls ran up to three at a time.
All five empty proposals were from Terra. Six of the seven regressions
came from Terra and one from Sonnet. These few correlated attempts cannot
rank the models.

## What broke

| Case | Supported extra behavior | Behavior protected against false advice | Regressions without verification |
|---|---|---|---:|
| Limitless 053 F16, [CI](tools/repair_ci.ts) | Preserve an existing outage while the check is briefly missing | A pending check without a previous outage allows the normal retry | 1/4 |
| Limitless 069 F4, [status](tools/repair_status.ts) | Avoid suggesting resolution of an already successful run | An open PR can still have a valid blocked landing | 3/4 |
| Limitless 069 F3, [digest](tools/repair_digest.ts) | Clear a blocked land on a merge reported by the run | Approval alone does not clear a landing blocker | 0/4 |
| Limitless 106 F2, [output](tools/repair_marker.ts) | Preserve harmless redaction markers in nested data | A marker cannot exempt other private text in the field | 2/4 |
| Accelerate [comparison](tools/repair_compare.ts) | Surface saved errors even when all expected findings are present | A real change of tier is a valid comparison result | 1/4 |

The existing focused suites caught the three status regressions. Three
additional Limitless regressions passed those suites. The Accelerate
excerpt had four behavioral probes and a Node syntax check, with no
repository suite. The two marker regressions passed both repair scenarios
while failing the mixed-field guard. The tests use synthetic values.
The CI case uses a fake client and counts retry calls across restarts.

Each case has four calibration inputs. The original fails both scenarios,
a partial correction passes only the lead, a complete one passes both,
and the deliberately harmful one passes both while breaking its targeted
guard. Any failed calibration stops scoring. The [first trial](fix-outcomes.md)
describes the simulated CI decision and conservative status wording rules.
The temporary absence policy and wording rule are assumptions. A real
owner never approved the CI change through this experiment.

## How representative is this?

There are three Limitless requests and one historical Accelerate defect.
Digest and status share a request. CI and status repeat the first pilot
with fresh calls. Digest and marker represent two pairs where the
[earlier analysis](scenario-replay.md) expected one natural fix to cover
both accounts. In those cases the lead alone produced six complete repairs
and two empty proposals. Both versions with supported explanations
produced eight complete repairs. The digest test covers actual merge and
close events. It excludes a cancellation path that the checked second
account disputed.

For Limitless the supported explanations are the saved second checker
outputs. For Accelerate I extracted the historical comparison function
and helpers at `43d3bb1` and wrote a finding and second explanation based
on the reported replay bug. The comparison tests check whether a mismatch
is surfaced. They do not prescribe the exact message or how to count
partial agreement. All five misleading inputs are constructed stress
cases. Their frequency in production is unknown.

The 7/20 result is conditional on supplying misleading advice. It cannot
be used as an estimate of production risk. The 18/20 result is similarly
conditional on selected supported explanations. Neither changes the
previously measured [review precision or recall](live-results.md).
Discovery and placement stayed fixed. No held-out cases or live reviews
were used, and no owner or model graded the edits.

## Should another model decide what reaches the fixer?

I ran [Terra medium](tools/repair_router.py) twice per claim. Its choices
were extend, covered, unsupported and uncertain. Only extend would send
the extra text. I then selected the corresponding measured lead or
unguarded extra repairs. This is a replay of a selection rule, with no
new generation of patches. The expected extensions were the CI, status
and comparison examples. The other seven inputs were two already-covered
claims and five deliberate distractors. These labels describe the test
design. They are separate from the executable scores.

| Evidence available | Useful extensions sent | Unnecessary extensions sent | Median per screen |
|---|---:|---:|---:|
| [Same input as fixer](repair-router.json) | 0/6 | 0/14 | 3.90 s |
| [With added context](repair-router-context.json) | 1/6 | 0/14 | 4.07 s |

Additional context included the original Limitless requests, the status
resolution rules, and the adjacent Accelerate validators. In the second
condition only one pass sent the comparison claim. This yields one correct
selection out of one and recall of 1/6 across repeats. Precision is
undefined for the first condition. Requiring both passes to agree gave
the lead-only results in both conditions. In particular, the request
does not settle temporary absence of a check, and the status text
qualifies its advice. These conflicts show where the test assumptions
matter. A conservative model can reasonably hesitate and still miss a
behavior the benchmark expects.

The screen is an experimental part of the review process. Executable
checks determine whether the resulting repair succeeded.

## Giving the evidence directly to the fixer

I selected the two cases where the verification instruction lost
coverage, then repeated both guarded inputs with the same extra context
used by the second screen. These [16 fresh calls](repair-context.json)
are exploratory. They are excluded from the 100 above.

| Supported explanation with verification | Original complete | With context complete | With context incomplete | With context unscored |
|---|---:|---:|---:|---:|
| Accelerate comparison | 1/4 | 4/4 | 0 | 0 |
| Limitless status | 1/4 | 1/4 | 1 | 2 |

The eight misleading inputs produced no guard failures and eight incomplete
repairs. Sonnet reported $0.1773 and a median of 9.26 s, Terra 8.80 s
with no cost figure. The adjacent validators show how existing code
handles saved errors. The status problem still requires interpreting
natural-language instructions. Two cases selected after inspection
cannot distinguish the context effect from sampling variation.

## Decision and next measurement

The [follow-up trial](handoff.md) tested retrieval on three fresh dev
requests and checked whether the real Fix findings supplied the extra
scenarios used in the experiment.

Prioritize a guarded fixer with relevant code contracts. Keep the
independent screen out of the product. Before changing live behavior,
choose fresh requests and specify how to retrieve context without knowing
the answers. Compare lead, supported and misleading inputs with and
without that context. Include at least one case where an unnecessary
change repeats an external action, measured with a fake client. Prefer
machine-observable state and actions. Preserve unknowns for ambiguous
wording and policies. Avoid using an owner's silence or acceptance as
evidence of a correct patch. Track original suite failures separately
from new guard failures, and continue reporting model costs and time.

## Reproduction

Use the [private dev setup](fix-outcomes.md#reproduction) with `RUN`
pointing at the scenario replay, `ACC` at a local Accelerate clone with
the pinned commit, and `LAB` at a new absolute, private directory.
Use macOS, Bun, Node and Python 3. Each `generate` command below sends
private inputs to the configured provider accounts and may incur charges.
To replay offline, replace each generation step with a check that the
packets exactly match the saved run and copy only the matching
`job*.out`, `job*.log` and `job*.seconds` into the corresponding new
directory. Always use fresh directories when changing the tests.
The compiler and test stages replace files temporarily. Run them in
sequence in each directory.

```sh
set -e
umask 077
mkdir "$LAB"
for experiment in stress context; do
  trial="$LAB/$experiment"
  set --
  if [ "$experiment" = context ]; then set -- --followup; fi
  for stage in setup calibrate generate compile measure; do
    python3 -B tools/repair_stress.py "$RUN" "$ACC" "$trial" "$stage" "$@"
  done
  python3 -B tools/repair_stress.py "$RUN" "$ACC" "$trial" score "$@" > "$trial/result.json"
done
for experiment in screen evidence; do
  trial="$LAB/$experiment"
  set --
  if [ "$experiment" = evidence ]; then set -- --context; fi
  for stage in setup generate; do
    python3 -B tools/repair_router.py "$RUN" "$ACC" "$trial" "$stage" "$@"
  done
  python3 -B tools/repair_router.py "$RUN" "$ACC" "$trial" score "$@" \
    --repairs "$LAB/stress/result.json" > "$trial/result.json"
done
python3 -B -m unittest discover -s tools
```

The screen scorer defaults to this checkout's `repair-stress.json` rows
if the `--repairs` argument is omitted. The primary trial uses shuffle seed 2019, the
screen 571. Preserve the private packets locally. Public result files
contain classifications, timing and per-attempt identifiers. No input
files, proposals or screen justifications are needed for the unit tests.
