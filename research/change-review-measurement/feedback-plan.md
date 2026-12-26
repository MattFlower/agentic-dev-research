# Can one retry fix a review repair that breaks an existing test?

2026-12-25 · [Original edits](upgrade-repairs.md)

Freeze the 35 distinct edits that turned the first ranked file red on
two upgrade requests. The nine export edits and 26 restore edits come
from earlier Opus 5.5 calls. Include every one even if the initial edit
also failed a private check. Keep production behavior unchanged.

Give each edit three fresh, tool-free Opus 5.5 high retries, randomized
within blocks and across starting edits. All receive the same checked
assignment, current edited source, previous diff and read-only dependencies.
Remove the earlier experimental context. Vary only the following.

- Blind retry with no failure details.
- Failing test name, location and sanitized expected and actual result.
- The same failure details plus the enclosing existing test call.

The file must pass on the old code and fail on the edit. Require the
observed failure to point inside the named test. Keep all grading
fixtures, other logs and previous scores hidden. Submit exact literal
edits against the current file. No retries after invalid edits.

The primary endpoint is the original complete repair score per request.
Report whether the new version compiles, passes the selected file,
fixes the assigned issue, passes the private guards, and survives the
extra diagnostic checks. Count invalid responses and abstentions as
unsuccessful. Report paired wins and losses, repeated final edits,
CLI time and estimated usage. Reports and cases share code and failure
locations, so the 35 inputs are not independent evidence of generality.

Before recommending a product change require evidence on other requests,
including situations where the tests are silent or inconclusive. Measure
additional calls and runtime. A passing previously green suite is
insufficient evidence that a reported defect is gone.
