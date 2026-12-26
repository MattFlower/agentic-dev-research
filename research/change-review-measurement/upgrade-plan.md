# Automatic test selection for independent upgrade repairs

2026-12-24 · [Earlier scheduling result](repair-context.md)

## Question

Do automatically selected test names improve repair success beyond
an extra description of the defect or an equal number of characters
from unrelated tests? Both descriptions of each paired finding were
judged covered in the [prior replay](expanded-pairs.md). These are
controls for redundant evidence. We have no second confirmed natural
example of a distinct scenario in this cohort.

## Selection and intervention

Use the two development requests 096 and 098 from the saved 15 that
provide tractable, independent startup failures on the same lockfile.
We chose them after inspecting the findings and tests. Neither is a
new split. They share a repository and touch related components.
For 096 address the single startup Fix in the application file. For
098 address both startup Fix findings in the routing policy file.
Show all Fix and Ask first findings and the same read-only dependencies
in every condition. Other files are assigned separately. Use the same
tool-free Opus 5.5 high editor as in the scheduling comparison.

Rank literal test titles from the reviewed revision, including unchanged
tests. Use term overlap with the lead title and scenario weighted by
rarity, direct imports of the target and changed files. Give titles
extra weight. Limit to eight distinct names and at most three per file.
The [selector](tools/selected_tests.py) and [prompt hashes](upgrade-plan.json)
are fixed before collecting proposals. We saw the selected names before
this experiment. No test bodies or hidden checks go into the prompts.

Run four randomized blocks. Each has both requests and all five conditions.

- Baseline assignment
- Baseline plus selected names
- Baseline plus the paired second accounts
- Baseline plus second accounts and selected names
- Baseline plus second accounts and eight low-ranked test names from
  other files, matched to each selected title in character length

The last condition controls for character count. Token counts may differ.

## Scoring

Keep all four attempts per request and condition, including invalid
or unbuildable edits. Report distinct edits. Require the TypeScript
project to compile, the entire relevant policy test file to pass,
and calibrated extra behavior checks to pass. For 096 require the
export round trip to start with the correct model and retained state
while genuine overrides still conflict. For 098 require startup with
stale stored cells and preferences, retention of usable choices and
persisted state, and continued validation of new writes. Include a
mixed group and stale preference with live alternatives. Test baseline,
positive controls and deliberately permissive controls before crediting
any repair. Keep uncertainty about broader policy explicit.

Compare the combined condition to second accounts alone and to the
length control within each request. Compare names alone to baseline.
Do not pool attempts as independent reviews. Treat ceiling effects and
mixed results as inconclusive. No prompt changes in live products.
