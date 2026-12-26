# Can the offline evaluator preserve a second regression test?

2026-12-20 · [Earlier repair experiment](reason-transfer.md)

The two positive full-file examples share a request. This experiment first
checks the handoff on other requests, including reviews with nothing to
hand off. It uses the native private pair capture from Tempest
`ba2eeb97`, leaving the published review and its scores alone.

## Selection before inspecting the new reviews

Use one full development review each of 050, 111 and 115. These are
three distinct requests with locally available base and head commits,
source changes and tests. None has the normalized request text of
the seven discovery captures. Use the earlier revision of 050/051
to avoid counting the same request twice. The first is a historical
defect case and the other two are labeled clean. A clean label is
a control for unexpected escalation. A new claim may still
be correct. Other studies have seen this development set.

Use the stock Claude and Codex reviewers and the focused pass. Keep all
three requests in the denominator even on failure or zero pairs. Do not
replace unproductive cases. Never include the held-out split.

## Comparisons

1. Match each capture to the case, original slots, final report and
   reviewed snapshot. Compare the exported visible accounts with the
   capture independently. Include Ask first and Follow-ups when checking
   coverage. Keep withheld findings out of the verifier. Preserve owner
   decisions, including decisions on files other than the lead's.
2. Replay the [joint verifier](tools/frontier_verify.py) with Sonnet 5.5
   high on the visible pairs in both orders, retaining the same complete
   source context. Skip empty batches. For one pair this measures repeatability
   only. Track missing or invalid answers separately.
3. Count a possible extra test only on a grounded, checked, same-file,
   non-security Fix with a supported additional verdict and an exact
   source quote in both runs. Record the proposed test and explanation
   separately. This criterion controls research selection only.
4. On any eligible request with a calibrated executable check, compare
   the original Fix, Fix plus test, and Fix plus the same test and reason.
   Require the primary behavior, additional assertion, existing tests and
   every pending decision to survive. Count missing checks as unmeasured.
   A verifier agreement alone earns no repair credit.

Verify that replay rejects stale answers and cannot alter the original
report, capture, snapshot or grade. Use synthetic checks to cover empty
and positive paths that may be absent in real reports. Keep texts and
model replies in private working directories and export counts only.
No production setting or model selection follows from this pilot.
