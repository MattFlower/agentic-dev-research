# Passing paired scenarios to the fixer

2026-12-19 · Plan frozen before collecting fixer responses · [Previous trial](repair-stress.md)

## Question

Can the fixer use the other reviewer's original scenario as a test case
without treating it as authority to make a second change? Does retrieving
code from the reviewed tree improve that tradeoff? No extra checker call,
tier change or owner rating is part of this test.

## Design

Use the five prior cases and three fresh dev requests covering quota
state (045), diagnostic truncation (093) and database cleanup (119).
Collect separate real Tempest reviews for the new requests to audit where
Pairing actually makes this information available. A constructed input
can test downstream behavior even if the reviewers never paired it. Keep
those results separate from any claim about review coverage. Exclude all
held-out cases.

Run lead, lead with a related failure scenario and lead with a misleading
scenario, each with and without retrieved source. All receive the same
request for a given case. Use Terra medium and Sonnet high, twice per
cell. Restrict edits to the affected file. Use actual second reviewer
text when available on the original four Limitless pairs. The historical
Accelerate comparison and the new controlled fixtures exercise known
failure paths. Supply the same candidate scenarios to both retrieval
conditions. Use only production code and the supplied finding data to
retrieve additional snippets. Exclude tests, evals, control edits, later
commits, expected outcomes and per-case keywords. Freeze the retrieval
code and hidden tests before generating proposals.

## Decision criteria

* Disqualify an approach for automatic use on any new regression under
  either supported or misleading advice. Require no loss of successful
  lead repairs versus the corresponding lead-only arm, counting abstentions
  and invalid edits as unverified. Require more fully verified repairs
  overall and on at least two of the three new requests. Compare both
  models separately. Repeated generations do not increase the number
  of independent defects.
* Add retrieval complexity only if it improves verified repairs over
  the same paired instruction without retrieval on fresh requests and
  survives the safety checks. Otherwise prefer the simpler candidate.
* Keep experimental results separate for synthetic inputs, simulated
  owner choices and real Fix findings. Require evidence that real
  paired Fix scenarios can add coverage before recommending any change
  to what a fixing agent sees. Never allow a second claim to authorize
  a wider fix or a change to owner decisions. An offline-only evaluation
  tool can be justified by finding a concrete measurement gap even if
  no live behavior is ready.
* Record regressions, unapplied edits, ambiguous outcomes, runtime and
  price where available. Score by executing calibrated checks only.
  Investigate failures on the development sample. Treat any revisions
  made after observing results as exploratory until independently tested.
