# Code understanding: Tempest PR Review field notes (2026-12-06)

*2026-12-06. Repo path: `agentic-dev-research/research/code-understanding/notes/tempest-pr-review-field-notes-2026-12-06.md`.
Implementation notes and practitioner observations from shipping the code-understanding backlog in Tempest 3
(`MattFlower/tempest-rs`, PRs #34 and #37, released in v0.31.0 and refined through v0.34.0). The ranked backlog is
[`../BACKLOG.md`](../BACKLOG.md).*

**Scope & evidence.** Everything here is `practitioner` evidence from building and dogfooding a native Rust + GPUI
PR Review workbench against real pull requests, plus `our own idea` where shipping revealed gaps not in the literature
sweeps. None of the claims below are `measured-RCT`; the measurement hook (`#2`, local redacted debrief) is now live
so future updates can replace impressions with collected PR data.

---

## 1. Backlog Implementation Map (`#1`–`#21` in Tempest PR Review)

Rather than generating a static HTML file like `accelerate/skills/human-review`, Tempest evolved its native
`CodeReviewView` (`crates/tempest-app/src/code_review_view.rs`) backed by headless domain crates (`tempest-core`,
`tempest-lsp`, `tempest-history`).

| Backlog item | Status in Tempest (v0.34.0) | Where in `tempest-rs` | Notes / partial gaps |
|---|---|---|---|
| **#1 Comprehension quiz** | **Shipped** | `tempest-core/src/pr/understanding.rs`, `tempest-app/src/code_review_guide.rs` | Held back in Post-Pass drawer alongside Critique; options shuffled deterministically in Rust (fixes prompt-level slot-A bias); supports interdiff-only filtering. No free-text "explain it back" gate yet. |
| **#2 Measure it (telemetry + export)** | **Shipped** | `tempest-core/src/pr/review_state.rs`, `code_review_view.rs` | Local JSONL telemetry (`review-telemetry.jsonl`): dwell time per file, viewed toggles, interdiff catch-ups, guide grounding stats, inline Ask count, block helpful/unhelpful ratings, post-pass reveals, quiz scores. 1-click **Copy Redacted Debrief** strips repo/owner names for safe feedback from work machines. |
| **#3 `teach-code` (whole-repo tours)** | Not built | — | PR-scoped only today; same UI primitives could power whole-subsystem onboarding later. |
| **#4 Worked example with real values** | **Partial** | `understanding.rs`, `code_review_guide.rs` | Renders chapter `TracedExample` steps, but `captured` is always reset to `false` in Rust because nothing runs code yet — not yet backed by executed test/trace values. |
| **#5 Decision log from agent session** | **Partial** | `ai_context_view.rs`, `code_review_view.rs` | Collapsed **Agent History** (`AiContext`) re-attaches local Claude/Codex/Pi/Antigravity transcripts per file when checked out locally, but does not yet synthesize a structured "rejected alternatives" decision log. |
| **#6 "Ask about this" in place** | **Shipped** | `understanding.rs`, `code_review_panels.rs`, `code_review_view/workbench.rs` | `?` gutter button beside `+` on every diff line and chapter header. Read-only agent answer with clickable `file:line` citations, **Pin to hunk** (persisted by hunk hash), and **Draft comment** handoff. |
| **#7 Structural blast radius** | **Shipped** | `tempest-core/src/pr/blast_radius.rs`, `tempest-lsp/src/{server,features,registry}.rs`, `code_review_panels.rs` | 1-hop callers & unchanged affected files strip above each file. Starts instantly with whole-word `git grep` (`TEXT MATCH`) and upgrades asynchronously via `tempest-lsp` `prepareCallHierarchy` / `incomingCalls` + `textDocument/references` (`EXACT (LSP)`). |
| **#8 Semantic "lines to read" & test reach** | **Shipped (extended)** | `tempest-core/src/pr/signals.rs`, `blast_radius.rs` | Computes reaching tests (including inline Rust `#[cfg(test)]` modules), mechanical/move line folding, **and** a 5-way file-role breakdown (`Implementation / Tests / Documentation / Generated / Total`) defaulting headline counts to Implementation. |
| **#9 Two-depth background** | **Shipped (3 depths)** | `code_review_guide.rs` | `Brief` / `Standard` / `Deep` toggle on the Orientation Brief (see practitioner lesson #4 below). |
| **#10 Per-repo explanation rules file** | Not built | — | Strong next candidate for reducing generic prose on high-frequency repos. |
| **#11 Grounded claims footer & diagram links** | **Shipped** | `understanding.rs`, `mermaid_render.rs`, `code_review_guide.rs` | Deterministic Rust verifier checks every `file:line` anchor, verbatim quote, and 100% hunk coverage; displays `"N grounded · M ungrounded"` badge. Mermaid diagrams render **inline** via offscreen WebKit rasterization with clickable `file:line` node chips underneath (individual SVG boxes are not yet direct click targets). |
| **#12 Split and size advisor** | **Shipped** | `understanding.rs`, `code_review_guide.rs` | Shown on Orientation Brief when the guide detects multiple independent concerns. |
| **#13 "Who to ask" / familiarity** | **Shipped** | `tempest-core/src/pr/signals.rs` | Local `git log` familiarity (`New to you` vs. `Familiar`) and top recent committers (`Who to ask`) on Summary and Changes file headers. |
| **#14 Multi-angle explanations** | Not built | — | Good candidate for `Scrutinize` chapters. |
| **#15 Interactive / animated explainer** | Not built | — | Out of scope for v1. |
| **#16 Attach page to limitless PR** | N/A | — | Limitless-specific; out of scope for Tempest. |
| **#17 "Since you last looked" interdiff** | **Shipped** | `review_state.rs`, `understanding.rs`, `workbench.rs` | Content-hashed hunk digests survive pure rebases quietly and flag genuinely edited hunks (`Changed since last look`). Stale guides offer **Update for new commits** (`generate_interdiff_guide`), updating only changed files while preserving untouched chapters and adding a `SINCE LAST GUIDE` summary card. |
| **#18 Intent map & unexplained files** | **Shipped** | `understanding.rs`, `code_review_guide.rs` | Verbatim quotes verified in Rust against PR title, description, and commit messages; unverified quotes rejected; `unexplained_files` computed deterministically in Rust. |
| **#19 Two-axis Attention/Risk, 5m path, Unproven** | **Shipped** | `understanding.rs`, `code_review_guide.rs` | Independent `Attention` (`Scrutinize`/`Review`/`Skim`) and `Risk` (`High`/`Medium`/`Low`) badges, `5m` critical-path sidebar filter, and `Unproven` list hard-capped at 2 bullets per chapter. |
| **#20 Fold unedited moves** | **Shipped** | `signals.rs`, `code_review_view.rs` | Deterministic verbatim block-move folding (≥3 non-blank lines) within and across files into a 1-line clickable link to the peer location; edited lines stay expanded. |
| **#21 Behavior before/after per entry point** | Not built | — | Added in the 2026-12-04 sweep; strong next candidate alongside `#4` and `#10` once `#2` debriefs accumulate. |

---

## 2. Practitioner Lessons from Dogfooding

These are concrete failure modes and design pivots observed during early beta use on real PRs:

### 1. Pre-comprehension triage gates come *before* comprehension
Before a reviewer wants an orientation brief or guided chapters, they decide in <2 seconds whether to look at a PR at all based on four deterministic facts:
1. **Are CI checks passing?** (If red, reviewers often defer reading.)
2. **Is it mergeable with base?** (If conflicting, require a rebase first.)
3. **Who are the reviewers, and has someone trusted already approved it?** (If already approved, often skip.)
4. **How long has it been waiting for review?** Measured from the latest `REVIEW_REQUESTED_EVENT` or `READY_FOR_REVIEW_EVENT` (not PR creation, which penalizes drafts), surfaced with aging tiers (`<24h` muted, `1–3d` yellow, `≥3d` red) so neglected PRs stand out.

In Tempest, pulling all four into one batched GraphQL query (`fetch_triage_batch`) enabled badges on every sidebar PR row, a persistent header triage strip across both Summary and Changes, and a 1-click **Ready only** queue filter (hiding drafts, failing CI, conflicts, and already-approved PRs). Triage filtering also made background AI pre-building viable: never burn tokens building a guide for a PR that fails the triage bar.

### 2. "Logic vs. mechanical" misses the biggest diff-size win: file role breakdown
On a real 1,562-line beta PR, Tempest's beta debrief reported `1561 logic / 1562 total (0% mechanical or pure-move folded)` — because the PR had no lockfiles or verbatim moves, even though a large share of lines were tests and documentation.

Splitting diff counts into **Implementation / Tests / Documentation / Generated / Total** — defaulting the headline number to **Implementation** with one-click alternating (`Implementation ⇄ Total`), and letting those buckets filter the Changes file list — immediately cut perceived review size on PRs where mechanical folding was 0%. *(Inspired by Linear's code reviewer; `practitioner` + `our own idea`.)*

### 3. Never knock the reviewer out of the review surface
Two separate UX moments broke flow immediately during dogfooding:
- **Mermaid diagrams:** Clicking "Open Mermaid Diagram" opened a browser tab and hid PR Review. Rasterizing Mermaid inline via an offscreen `WKWebView` into a Retina PNG (`mermaid_render.rs`) with an in-place **Expand / Compact** toggle kept visual orientation inside the Summary stream without native-view scroll/clipping conflicts.
- **Submitting a review:** Keeping Approve / Request Changes / Comment only at the bottom of Summary forced reviewers finishing the diff on Changes to switch tabs and scroll past the brief, checks, and description. Adding a persistent header **Submit Review** bar plus **Add to review** batched pending inline comments (persisted per PR and submitted atomically via `POST /repos/.../pulls/.../reviews`) closed the loop without leaving the diff.

### 4. Adaptive depth fails silently when familiarity is unavailable
Originally `BriefDepth::Standard` auto-expanded `deep_background` whenever local git familiarity was false (`!mostly_familiar`). On PRs without a local checkout (or unfamiliar repos), `Standard` and `Deep` rendered the exact same output, making the depth selector look broken.

Fix: make the three levels structurally distinct regardless of checkout state:
- **Brief:** Fast scan (one-liner, feedback wanted, non-goals, split advisor, intent map, inline diagram).
- **Standard:** Adds PR-specific **Background** (`narrow_background`) and **If This Breaks** rollback card.
- **Deep:** Adds a distinct **Subsystem Context** card (`deep_background`) plus an inline **Chapter Roadmap** (all chapters in reading order with attention/risk badges, summaries, unproven items, and clickable file chips).

### 5. Lenient JSON parsing + strict Rust verification works well in practice
On the first real 1,562-line PR beta run, the verified guide achieved **52 grounded / 0 ungrounded claims (100% grounded)** without parse failures. The combination that made it reliable:
- **Lenient deserialization** (case-insensitive enums, stringified numbers, single-string-or-vec coercion, null stripping) so minor model formatting drift never drops a whole guide.
- **Strict deterministic verification** in Rust *after* parsing (checking line anchors against diff hunks, verbatim quote matching against title/description/commits, enforcing 100% hunk coverage via an automatic `Unplaced changes` chapter, capping `unproven` bullets at 2, and shuffling quiz options in Rust).

### 6. Latency barrier → triage-gated background pre-building + incremental interdiff updates
Waiting 30–60s after clicking **Build Guide** creates friction against using guides on routine PRs. Two mechanisms directly address this:
- **Opt-in background pre-building (`Pre-build`):** Sequentially pre-builds guides for up to 3 PRs in `Needs my review` that pass the triage gate (not draft, CI not failing, no conflicts, not already approved), tagging cached rows with `✦ Guide` for 0ms open.
- **Incremental interdiff updates (`Update for new commits`):** When `head_oid` moves on a previously guided PR, sending only the changed files + prior chapter summaries and merging untouched chapters cuts prompt size and preserves prior reading context.

### 7. Native desktop app vs. static HTML (`human-review`) boundary
Building inside Tempest clarified what genuinely benefits from a live app vs. what transfers back cleanly to `human-review`:
- **Transfers well to `human-review`:** Role-based diff breakdown (`Implementation / Tests / Docs / Generated`, defaulting to Implementation), structurally distinct `Brief / Standard / Deep` depths, deterministic post-parse verifier (anchors, verbatim quotes, 100% hunk coverage, code-side quiz shuffling), and pre-comprehension triage header strip (CI, mergeability, approvals, waiting age).
- **Uniquely strong in a native app:** Live `tempest-lsp` call hierarchy & references, multi-push hunk-hashed state (`Viewed`, pinned Q&A, pending review drafts across restarts), atomic GitHub pending reviews, triage-gated background pre-building, and cross-PR local telemetry.

---

## 3. Next Empirical Step (`#2` Measurement)

Now that Tempest writes local redacted telemetry (`Copy Redacted Debrief`), the next step before building heavier items (`#3`, `#4` executed traces, `#14`, `#15`) is collecting **10–15 real PR reviews** (mix of familiar/unfamiliar, small/large) and checking:
1. Which orientation blocks get rated helpful vs. unhelpful (and which get skipped).
2. Whether **Post-pass** critique & quiz get opened, what quiz scores look like on first pass, and whether any defects are caught *after* the reviewer's own pass.
3. Whether `Pre-build` meaningfully increases guide usage compared to manual **Build Guide**.
4. Whether **Implementation-first** diff counts and **Ready only** triage filters change how quickly PRs get triaged.
