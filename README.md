# accelerate-docs

Design notes and research shared by [accelerate](https://github.com/MattFlower/accelerate)
and [limitless](https://github.com/MattFlower/limitless). Both build software
with agents, so the same research serves either project.

The notes live apart from the shipped repos because the whole of accelerate
ships as a Claude Code plugin, and this research is kept out of both.

## Layout

- `research/<topic>/report.md`: the synthesized write-up, with citations.
- `research/<topic>/notes/`: the raw per-angle notes the report was built from.
- A topic may also hold a `design-*.md` and a `BACKLOG.md`, and an experimental
  topic may keep its `data/` and `tools/` beside the report.

## Research

- [Making PRs easier to review](research/making-prs-easier-to-review/report.md)
  (2026-10-08). What the code review literature says about making changes
  faster and easier for a human to review. It shaped `human-review`'s reading
  order, concern grouping, held-back findings, and security prompts.
- [Automated code review](research/automated-code-review/report.md)
  (2026-10-31). Findings and sources on automated defect-finding review, plus
  a v1 design and backlog for a `quality-review` skill.
- [Measuring Tempest's Change Review](research/change-review-measurement/report.md)
  (2026-12-04 to 2026-12-25). How the automated-code-review design was built
  as Tempest's Change Review (and accelerate's `change-review` skill), which
  source each decision came from, and what measuring it on Limitless's cases
  showed, with every shown finding judged by two readers and the data in
  `data/`. Matching by place doubles apparent recall; reviewers rarely invent
  but a third of what they show is a judgement call; a focused "defeat the
  filter" pass finds privacy defects general review misses; an owner who
  hands the list to an agent needs to know whether each finding is real,
  caused by the change and against a written intent, not its severity; each
  stage's model and effort was pinned from measurement (Opus at high, Haiku
  for ordering, Codex on GPT-6.2 Astra). The [second-opinion study](research/change-review-measurement/second-opinion-models.md)
  selected Terra medium for a shadow trial on focused Follow-ups. Both
  recovered defects came from one PR. The [research guide and next experiments](research/change-review-measurement/research-guide.md)
  cover pairing, automated repair tests and executable counterexamples.
  The [unaided discovery study](research/change-review-measurement/unaided-results.md)
  found that a first review raised 11 of 13 known defects and showed 9.
  A [pass that starts from the request](research/change-review-measurement/coverage-results.md)
  added nothing on ten new requests. Two identical runs
  [shared 55% of the bugs they showed](research/change-review-measurement/repeat-results.md).
  [Running the code](research/change-review-measurement/settle-results.md)
  showed that reviewers get the facts right and that the open question is
  what counts as wrong.
  **Check it before a code-review
  sweep: it lists what is already built and what was tried and dropped.**
- [Local models for Change Review](research/change-review-measurement/local-inference/report.md)
  (2026-12-20). How reasoning settings, tool availability and JSON Schema
  affected local ranking, pairing and duplicate detection. Includes an
  offline check of the anonymous results.
- [Code understanding](research/code-understanding/BACKLOG.md)
  (2026-11-01). First sweep on helping a person understand a repo, uncommitted
  changes, and PRs, building on `human-review`.
- [Improving Limitless's review stage](research/limitless-review-stage/report.md)
  (2026-09-28 to 2026-11-01). Two months of measured experiments on the
  factory's LLM reviewer: what was tried, why most variants failed on held-out,
  the eval instrument fixes, and the union of two adversarial samples that
  shipped (+11.7 held-out recall points). Includes the lab notebook, eval data
  and tools. The automated-code-review report cites several of its documents.
