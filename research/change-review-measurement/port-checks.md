# Which Change Review port findings affect decisions?

2026-12-18 · [Measurement report](report.md) · [Evidence audit](evidence-audit.md) · [Offline probes](tools/port_probes.mjs)

Keep the Accelerate port aligned with Tempest. Before the next replay comparison,
validate both runs independently. The most consequential review example concerns
a missing negation, although I found no instance of that pattern in the dev sample.

The observations came from the first review and re-review of the Accelerate port. Numbers below refer to the seven observations in the
handoff. I inspected Tempest at `3f06518` and ran the probes on the Accelerate
worktree's `change-review.mjs` (Git blob `89531667904b`). The relevant Rust sources
were unchanged since `7414b61`. I did not run the Rust pipeline or call models.
The [expanded audit](port-audit.md) uses the same script from merged Accelerate
`43d3bb1` and checks the proposed changes against historical dev data.

## Review decisions

**3. A short word can reverse intent.** With “publish private reports” at base
and “Never publish private reports” in the change, “Never ... publish private reports”
verified as already present at base. The shared matcher discards every fragment
shorter than 12 characters. It also verified the quotation when *neither* version
contained “Never”. In that case, for a confirmed pre-existing problem with stated
intent, `placed` returned withheld. With verification false it returned Follow-up.
For a change-caused problem with stated intent both outcomes go to Ask first.
The decision depends on the verification flag. Provenance itself remains informational.

I scanned all tiers in the 119 dev reports loaded by `tier_conflicts.reports()`
(seven configurations on 17 PRs). Of 600 verified intent quotes and 274 verified
reading passages, nine and eight respectively had multiple nonempty fragments.
None mixed a fragment under 12 characters with one at or above 12 after the
[audit normalization](tools/evidence_audit.py) and splitting on either ellipsis.
These are repeated entries. The synthetic failure establishes a risk without
showing a historical loss of recall.

Test a matcher that requires one substantial fragment and every nonempty fragment
in order, including short qualifiers. Cover reversed order, repeated fragments,
both ellipsis spellings and comments. Measure changes to verified flags and
withheld findings separately before applying this to other uses of the matcher.

**4. The source label is ambiguous.** With an unrelated review request and a
repository file named `request`, `request:12` searched the request and missed.
`./request:12` found the file quotation. The same pre-existing issue changed
from Follow-up to withheld. No nonempty citation in this sample used
`request:` followed by a digit. Document the explicit file spelling and reserve
bare `request` for the owner's request. Avoid silently searching both.

## Replay integrity

**6. Check and reading batches.** A saved check run expecting and placing F1
passed validation with a single batch asking only about F2. The validator checks
the placement keys and mapping lengths. Check and reading use final IDs directly,
so compare their flattened asked IDs and effective IDs against the expected
sequence, catching missing, extra, duplicate and reordered IDs. Preserve failed
batches and distinguish an unanswered item from one never asked. Harm replay has
its own mapping from prompt keys to final IDs.

**7. Agreement on incomplete runs.** Two runs expecting F1 and F2 but containing
only F1 returned 1/1 with no mismatch. Validating either against both IDs caught
the omission. A complete run compared to one with an explicit saved mismatch also
returned 1/1 without warning. Tempest's `stage_eval::grade` validates its primary
run against the reports. Its `compare` loads the other side without that step.
Validate both against the same report inputs and surface either side's errors.
Label overlap counts as incomplete if validation fails. When neither legacy run
records expectations, matching keys alone cannot establish completeness.

Tempest's saved JSON spells the field `expected_ids` while Accelerate's helper
accepts `expectedIds`. Test a real serialized fixture before exchanging files.
The naming difference alone does not establish a failure inside either tool.

## Reporting and negative controls

**1. Partial evidence.** A real file above the read limit contained the quoted
line outside both hunks. The result was unverified. Report the source as unavailable
on a miss when only partial rows could be inspected. Keep positive evidence from
visible rows and preserve the distinction between unreadable and deleted files.

**2. Hunk boundaries.** The reviewed-text helper matched a fabricated phrase
joining the last line of one hunk to the first of another. The full citation
check rejected it because the initial search retained the hunk header. Split the
fallback into contiguous blocks when changing partial-source handling. This probe
did not produce a false reviewed-only label.

**5. Markdown.** The literal token filter accepted `F&#50;`, but report Markdown
contained `F&\#50;`. Bun's Markdown renderer produced `F&amp;#50;` in HTML,
which displays the entity spelling literally. Both implementations escape the
number sign.

I also tested Tempest's own renderer in the combined worktree build. I took
one checked finding from the focused-built review-070 report, made it a serious
Follow-up in memory, and set the reason to `Same data loss as F&#50;.`.
`page::report_markdown` escaped the number sign and
`markdown::build_markdown_html` emitted `F&amp;#50;`. Passing the same sentence
directly to the renderer without the report's escaping produced `F2`, confirming
the control exercises entity decoding. Close this example unless another
supported viewer reproduces it.

## Reproduction

Run from this directory with a checkout containing the port. The probe creates
a temporary Git repository and prints observed results for comparison.

```sh
node tools/port_probes.mjs "$ACCELERATE/skills/change-review/scripts/change-review.mjs"
```
