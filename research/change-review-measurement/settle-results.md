# Reviewers get the facts right, and people disagree about the rules

2026-12-27 · [Plan](settle-plan.md) · [Data](settle-results.json) ·
[Research guide](research-guide.md)

We ran the code for each of the 154 bugs that two reviews of nine changes
had raised, to settle which are real. **An agent settled what happens for
150 of them. Two judges then agreed that the behavior is real in 146 of
the 150.** They still could not agree on whether 40 are bugs, because
they differ on what the program should do. A rule that shows every
reproduced finding narrowly missed the bar we set, so we did not file a
ticket for it.

## Known answers

A writer reads both versions and writes one test per claim. We run the
test ourselves, three times on each version, with no network.

| | Opus 5.5 high | Codex, GPT-6.2 Astra medium | Needed |
|---|---:|---:|---:|
| Known bugs reproduced | 12 of 13 | 9 of 13 | 10 |
| False reproductions on fixed code | 1 of 11 | 1 of 11 | at most 1 |

- **The false reproduction is a real failure.** Both writers found the
  same one. The recorded fix covers two of three kinds of expiry.
- **Codex declined four claims** about getting around a check. It said it
  would not reproduce a bypass.
- **Opus's miss is about the right result.** Its test shows the recorded
  behavior and calls it correct.

Opus went on to all 154.

## What running the claims showed

| Result | All | Two judges had said: in scope (82) | Not a bug (10) | Unsettled (62) |
|---|---:|---:|---:|---:|
| Reproduced: wrong only after the change | 99 | 71 | 1 | 27 |
| Older: wrong before it too | 29 | 9 | 0 | 20 |
| Not happening | 22 | 1 | 8 | 13 |
| No result | 4 | 1 | 1 | 2 |

"Not happening" mostly means that the writer saw the claimed behavior and
called it correct. Both judges say the behavior is there in 18 of those
22. Only two claims are ones where both say it does not happen.

**Repeatability.** Opus took a random 40 a second time and agreed with
itself on whether the claim is reproduced for 36. Three of its five
different results are tests that printed an extra field, which our parser
rejects. Codex agreed with Opus on 29. Two runs of the same review
[share 55%](repeat-results.md) of the bugs they show.

## Did it settle the argument?

Both arms ask whether it happens, whether the program can get there,
whether it is wrong, and where it comes from. They say that likelihood
and seriousness play no part. The table covers the 150 claims with a
result.

| Two judges | Earlier wording | New wording | New wording and test results |
|---|---:|---:|---:|
| In scope | 81 | 87 | 90 |
| Out of scope | 0 | 0 | 2 |
| Not a bug | 9 | 14 | 18 |
| Unsettled | 60 | 49 | 40 |

Wording removed 11 and the test results another 9. Of the 40 left, 31 are
a disagreement about whether the result is wrong. We read all 40 and
sorted them by the question behind them:

| Question | Claims |
|---|---:|
| Is an older gap in scope when the change works in the same area and the request does not mention it? | 16 |
| Is it a bug to display a secret that the operator put in a field not meant for one? | 4 |
| Must a new version cope with an older one, after a rollback or beside an old daemon? | 3 |
| Is repeated work a bug when the result is right? | 2 |
| Can the program get into the state at all? | 5 |
| Other | 10 |

The first four cover 25 of the 40. **They are rules for the owner to set,
and no test or judge can supply them.** Our prompt itself took a side on
the first: it said a neighboring case counts if the purpose of the
request covers it.

## The rule and the bar

The rule: show a hidden finding when it is reproduced.

| | Needed | Result |
|---|---:|---:|
| In scope | at least 75% | 23 of 32 (72%) |
| Out of scope or not a bug | at most 8% | 4 of 32 (12.5%) |
| Shows the 25 hidden bugs confirmed earlier | at least half | 21 (84%) |

**Two of three parts failed, so the rule does not go to Tempest.** All
four that are not bugs behave as the test shows. The judges say the
behavior is acceptable. This is the limit that the plan expected: a test
shows what happens, and not that it is wrong.

## Completeness and scope

The judges confirmed 90 bugs with the test results. Run 1 showed 53,
hid 26 and never raised 11. Run 2 showed 42, hid 31 and never raised 17.
Hiding is still the largest cause of missed bugs. Scope creep stays
small: the judges agreed on 2 of 150 as real but out of scope. The 16
older gaps above would move that number, one way or the other.

## A cheaper rule, not yet tested

Showing a hidden finding when both judges confirm it with the new wording,
and running nothing, would show 31. With the test results 27 are in scope
(87%) and 2 are not (6%), and 28 of them did happen when run. **This does
not count as a pass.** We looked at it after seeing the data, and the same
two judges graded it. It needs reviews that played no part here.

## Limits

- Nine changes from one repository. The judges and the reviewers are the
  same model families.
- The writer decides what "correct" is, and it can be wrong.
- We sorted the 40 claims ourselves, after seeing the answers.

## What to try next

1. Ask the owner the four questions, and put the answers where reviewers
   and judges read them.
2. Test the cheaper rule on the 34 reviews of the
   [coverage study](coverage-results.md), which come from ten other
   requests. Nobody has judged their hidden findings. Fix the rule and
   the bar first, and use test runs to grade it.

## Reproduction

`tools/settle_trial.py` writes and runs the tests, `settle_judge.py` asks
the judges and `settle_report.py` scores. Only `run` contacts a provider.
At list price Opus cost $75.46 for writing tests ($0.34 for each of the
154 claims in the main pass) and $33.83 for judging. Codex is not
included.
