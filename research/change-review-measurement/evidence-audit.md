# Which evidence can an owner rely on?

2026-12-17 · [Measurement report](report.md) · [Conflicting instructions](tier-conflicts.md) · [Citation results](decision-study.md#does-the-quotation-justify-the-exact-behaviour) · [Ranking replay](ranking-replay.md)

Two rounds of a Tempest implementation review raised three questions. The first is a
reporting defect. The other two concern what a quotation establishes. Keep all three
separate from the Terra trial. The checks below used local reports and Git objects only.

## Finding numbers in explanations

In round one, F25's saved harm explanation pointed to F10 for the same behaviour.
The matching finding in the final report was F22. Final F10 described a different race.
The text survived as F13 in round two, where F10 meant something else again. The harm
rating was limited, so the ordinary “Serious if left” line did not show this text.
The exact earlier number of F22 cannot be recovered from the final report alone.

At Tempest `d65b477`, `change_review/prompt.rs::harm_prompt` sends current finding IDs.
`mod.rs` stores the model's free text before `decide::settle` calls `in_order` and
renumbers entries. Re-review can renumber them again. Nothing updates the prose.

Across 119 saved dev reports, 36 of 699 Ask first harm explanations mention a finding
number. In 21 the number points to a final Fix, including 17 rated serious. The ranking
step takes Ask first and Follow-ups, so these are useful warning signs. A text match
cannot prove what the model intended. Do not treat these numbers as duplicate labels.

**First regression test.** Force two findings to swap order and carry one into a later
round. Require a self-contained explanation in both reports. Prefer preventing peer
references in prose and validating the result. If links are useful, store them separately
and resolve by stable identity when rendering. Guessing replacements in free text could
rewrite real code identifiers.

## A quotation can come from the proposed change

I compared the base and saved round-one tree. F18 and F21 cited text on lines 636 and
637 of the branch's own change-review documentation. Neither quotation existed in the
base file. Both were verified, led to Ask first, and carried as F7 and F10. The base-only
rule for loading repository instructions is separate. `decide.rs::Sources` checks the
named worktree file and diff rows, including removed lines. It does not establish who
authorized the behaviour or restrict the search to the cited line.

Across the seven saved configurations on 17 dev PRs, 239 Ask entries cited stated intent
as the reason. Of those, 80 verified against the request, 150 against files and nine did
not verify. Comparing the 150 file quotations at the cited path in both revisions gave
31 matches in both and **119 in head alone**, across 12 PRs. Of those 119, 67 were under
`src`, 42 under `test`, eight in docs or README and two under `integrations`.

These are repeated entries. A rename, move or rewording can also produce a head-only
match. A new test can legitimately specify the intended behaviour. The
[subsequent comparison](decision-study.md#does-the-quotation-justify-the-exact-behaviour)
asked whether the quoted decision covers the actual trigger, recipient and
effect. Compare the current report with one showing the source revision and independent
support from the request. Measure unnecessary deferrals and unwanted automatic edits
before considering any change to placement.

## A failed lookup can still be a real quotation

F16, F20 and F25 cited the external research checkout, twice by absolute path and once
by a relative path absent from Tempest. All three passages matched the referenced research
in the snapshot used for the review after whitespace normalization. The request pointed to that research. All
three had `passageFound=false` and remained under Ask first as F5, F9 and F13 on re-review.
Carried entries are not independent observations.

For ordinary findings attributed to the change, `decide.rs::placed` uses stated intent
or an open reading to ask the owner even when lookup fails. The verification flag informs
the owner. Architecture findings and suppression of older issues have separate rules.
Across the saved reports, six of 280 Ask entries due to an open reading had an unverified
passage. Their causes were not individually established.

**Keep the worktree boundary.** Distinguish unavailable external evidence from a mismatch
inside an inspected source. Test passing an explicitly supplied excerpt as request context.
Never follow an arbitrary model-supplied path or automatically authorize a fix because the
checker could not verify a citation.

## Reproduction

Run `python3 -B tools/evidence_audit.py` for the report counts. For source provenance, add
`--dev "$RUN/dev.json" --repo "$REPO"` with the private dev definitions and eval clone.
The harness creates fresh commits from each case's archives, so the audit uses the case
revisions. It compares the same path separately on both sides using normalized whitespace,
comment marks and the checker's minimum 12-character ellipsis fragments. This is a text
comparison, not an authorship test. The two Tempest rounds are outside the 119 reports.
