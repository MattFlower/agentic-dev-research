# Independent requests for paired evidence

2026-12-21 · [Earlier pilot](pair-evidence.md)

The earlier positive repair examples share one request. A deliberate
cross-pairing also showed that a scenario new to one finding may
already belong to a second Fix. We need to know how often the
candidate survives both tests in different reviews.

## Freeze the selection before scoring

Use the 49 development cases in the existing private split. Remove
every request from the seven discovery captures and three native
pilot cases, including other revisions with equal case-folded,
whitespace-normalized request text. In case ID order take the first
remaining revision per request changing both implementation (under
src, scripts or ui) and tests (under test). The evaluation clone has
both original commits for all 15 selections.

| Type | Dev cases |
|---|---|
| Recorded defects | 044, 046, 056, 058, 076, 080, 087, 096, 098, 127 |
| Labeled clean | 079, 097, 113, 121, 128 |

These are independent requests relative to the paired repair study.
Previous experiments used this development split. Cases may share
files, features and authors. Keep the held-out split excluded.

## Scoring

Run one stock full review each with Claude and Codex on Tempest
`4c0ff42b`. Keep empty captures, incomplete runs and invalid replies
visible. Check the saved accounts and source against the original
commit and the native example's export. Send the native verifier
prompt for all visible pairs to Sonnet 5.5 high in settled ID order
and its reverse. A one-pair case measures repeatability only.
Strip a single enclosing Markdown fence and reject duplicate keys.
Use the native importer to enforce the complete answer set and exact
quotations. Report failed batches separately. Do not retry to obtain
a favorable decision.

Select a paired Fix only if it is checked, grounded, same-file,
outside the security category and marked additional in both accepted
runs. Track single votes separately. Compare the proposed tests to
each other, every assigned Fix and pending decisions in the report.
Use the crossed pilot as a known overlap control. Treat a model
comparison as a screen. Never use it to award repair credit.

Only count a repair gain on a calibrated executable check comparing
the whole assignment with and without the proposed evidence. Require
the lead, other obligations, guards and pending decisions to survive.
Report missing checks or ambiguous scope separately. No promotion,
live prompt changes or automated edits to reviewed repositories.
