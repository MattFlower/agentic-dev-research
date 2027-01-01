# Code understanding: backlog

*Draft 6, 2026-11-06 (draft 5 plus the 2026-11-06 sweep; see "Changes in draft 6" below). Repo path: `agentic-dev-research/research/code-understanding/BACKLOG.md`.*
*It follows the layout in that repo's README (`research/<topic>/report.md` + `notes/` + optional `BACKLOG.md`)
and the style of `research/automated-code-review/BACKLOG.md`. Findings and sources are in
[`research/code-understanding/notes/first-sweep-2026-11-01.md`](notes/first-sweep-2026-11-01.md),
[`research/code-understanding/notes/sweep-2026-11-02.md`](notes/sweep-2026-11-02.md),
[`research/code-understanding/notes/sweep-2026-11-03.md`](notes/sweep-2026-11-03.md),
[`research/code-understanding/notes/2026-11-04-daily-sweep.md`](notes/2026-11-04-daily-sweep.md),
[`research/code-understanding/notes/sweep-2026-11-05.md`](notes/sweep-2026-11-05.md),
and [`research/code-understanding/notes/sweep-2026-11-06.md`](notes/sweep-2026-11-06.md)
until a `report.md` is written.*

*2026-11-12 sweep: [`notes/sweep-2026-11-12.md`](notes/sweep-2026-11-12.md).*

*2026-11-25 sweep: [`notes/sweep-2026-11-25.md`](notes/sweep-2026-11-25.md).*

**Baseline.** `accelerate/skills/human-review` (v0.6.2, 2026-10-30) is ground truth. Everything here is ranked by
what it adds *on top of* that skill. Ideas the skill already does are listed under **Shipped**, with the file path.
Abbreviations: `HR/` = `https://github.com/MattFlower/accelerate/blob/main/skills/human-review/`.

**How this is ranked.** By expected gain per unit of effort. Gain means a person reaches a correct, critique-ready
understanding of a repo, a working-tree change, or a PR in less time, without lowering defect detection (the earlier
report warns that saving time by reading less core logic lets defects through). Effort is build plus eval cost
(S ≈ ≤1 day, M ≈ 2–5 days, L ≈ 1–3 weeks). Measured evidence beats practitioner reports, and practitioner reports beat
engagement alone. Measurement items come first because nothing below can be ranked honestly without them. That is the
same rule as the code-review backlog's "fix the eval first".

*2026-11-26 sweep: [`notes/sweep-2026-11-26.md`](notes/sweep-2026-11-26.md).*

*2026-12-06 Tempest implementation & field notes: [`notes/tempest-pr-review-field-notes-2026-12-06.md`](notes/tempest-pr-review-field-notes-2026-12-06.md).*

**Evidence labels.** `measured-RCT` (randomized or controlled study) · `measured-obs` (observational or field data) ·
`practitioner` (someone describes their own use) · `vendor` (launch post or docs) · `engagement` (X numbers only, as
returned by the X API on the date written next to the number: 2026-11-01 in draft 2, 2026-11-02 in draft 3,
2026-11-03 in draft 4, 2026-11-04 in the 2026-11-04 sweep note, 2026-11-05 in draft 5,
2026-11-06 in draft 6) · `our own idea`.

**Statuses.** `proposed` · `testing` · `shipped` (in human-review, path cited) · `rejected` (with the reason).

**Targets.** `HR` = extend human-review · `tempest` = Tempest PR Review (native Rust + GPUI workbench) · `new skill` = a new human-facing skill in accelerate · `limitless` = the
factory's deliver/review stages.

---

*2026-11-13 sweep: [`notes/sweep-2026-11-13.md`](notes/sweep-2026-11-13.md).*

*2026-11-18 sweep: [`notes/sweep-2026-11-18.md`](notes/sweep-2026-11-18.md).*

## A. Ranked

### 1. Comprehension quiz at the end of the page — `proposed`, cost S, target HR
- **Idea:** a `quiz` block of 3–5 medium-difficulty multiple-choice questions about the change ("which path still
  runs when X is null?"), each with a per-option explanation. It is shown only after the reviewer's own pass, like
  other held-back content. The score and wrong answers go into the **Copy feedback** export. Questions must cite the
  `path:line` that answers them, so the build can check them like annotations.
- **Sources:** Geoffrey Litt's `/explain-diff` skill ends every explainer with a 5-question interactive quiz
  ([gist](https://gist.github.com/geoffreylitt/a29df1b5f9865506e8952488eac3d524)). His rule is "I won't send code to
  others until I can pass the quiz" ([X](https://x.com/geoffreylitt/status/2072522307688333378): 83 likes, 28 bookmarks,
  10,370 impressions; the skill post [X](https://x.com/geoffreylitt/status/2072522312856039461): 197 likes, 301 bookmarks).
  Also zarazhangrui's *codebase-to-course* quizzes "test application not memorization"
  ([repo](https://github.com/zarazhangrui/codebase-to-course); [X](https://x.com/zarazhangrui/status/2035962536474837019):
  1,808 likes, 2,088 bookmarks, 209,513 impressions). Evidence: `practitioner` + `engagement`, with support from
  `measured-RCT`: Anthropic's RCT found AI users scored 17% lower on a comprehension quiz (50% vs 67%, d=0.738), and
  people who asked conceptual or explanation questions kept their understanding
  ([Anthropic](https://www.anthropic.com/research/AI-assistance-coding-skills),
  [arXiv 2601.20245](https://arxiv.org/html/2601.20245v1)).
  **(Im)Paired Programming** is the same pattern on a build-a-website task: 54 students used either an editing agent
  or a chatbot. Agents helped the initial completion and harmed comprehension, so users were less able to extend
  their code without the agent. Copy+paste prompts and auto-accepted edits were linked with lower comprehension.
  Users still preferred agents
  ([arXiv 2607.26375](https://arxiv.org/abs/2607.26375),
  [code](https://github.com/nbalepur/impaired-programming)). Evidence for that result: `measured-RCT` (student sample).
  Retrieval testing beats re-reading for retention
  ([Roediger & Karpicke 2006](https://pubmed.ncbi.nlm.nih.gov/16507066/)).
  **Output prediction on the quiz (2026-11-13).** A C++ pilot found code-explanation accuracy stayed
  about 100% across nearly all atoms of confusion, while output prediction fell on some atoms and
  not on others. The one explanation miss, ChangeOfLiteralEncoding at 90%, was an octal literal read
  as decimal
  ([arXiv 2611.15575](https://arxiv.org/abs/2611.15575), published 2026-11-11T14:59:11Z).
  Evidence: `measured-obs` (pilot, small). **Our own idea:** at least one question should ask for an
  output, checked against the code or a run. A fluent explanation is weak evidence the model traced
  the code. See #4 and #11.
  **PRIMM predict-run (2026-11-25).** Kerslake, Koli Calling '26, published 2026-11-04
  ([doi](https://doi.org/10.1145/3856208.3856264)). Undergraduates explain Python in plain English
  with GenAI, then predict outputs and check them by running the code (PRIMM: predict, run,
  investigate, modify, make). Evidence: `measured-obs` (novice/education; abstract only, no effect
  sizes quoted). Supports the output-prediction question above, checked against a run. See
  "Changes (2026-11-25 sweep)".
  **RepoProbe** is a model benchmark, not a study of people: 500 GitHub Discussions pairs from 50 repositories,
  scored by a checklist of atomic weighted facts and discrete rubrics, rationale written before the score. That
  protocol was more stable than a scalar LLM-as-a-Judge. In the results table, every model's clarity score is
  higher than its knowledge score (GPT-5.2: knowledge 60.3, clarity 84.7). Edit Bias, writing config or code
  instead of accounting for the architecture, is 10.4% to 24.0% of answers that scored below 60%
  ([arXiv 2608.04783](https://arxiv.org/abs/2608.04783)). Evidence: `measured-obs`.
  **Cabra** is about agents, not reviewers. On SWE-bench Verified traces, Read+Analyze calls correlate with agent
  accuracy more strongly than lines edited, and every correlation the paper reports is low. A task that pulls
  shared logic out of two classes drops agent accuracy as the code to understand grows, while the edit stays small
  ([arXiv 2610.10610](https://arxiv.org/abs/2610.10610)). Evidence: `measured-obs`. It is here because an edit-size
  metric missed the failure. See #2.
  **Ask before the note, at a stop.** diff-tour's launch coverage describes a CLI tour that poses a senior-style
  question (run twice, roll back, an edge) before it reveals the explanation, and reads the code from git
  ([coverage](https://aitoolly.com/ai-news/article/2026-11-03-diff-tour-launches-on-product-hunt-helping-developers-read-ai-code-like-senior-engineers)).
  Evidence: `vendor`. For 1–2 reading-order stops, withhold that stop's annotation until the reader answers one or
  two such questions, then reveal it. The multiple-choice block at the end stays. That slice is cost S–M. The
  end-of-page quiz stays cost S.
  **Explanation Gate (2026-12-02).** A teach-back step, measured. Sankaranarayanan, *Mitigating "Epistemic
  Debt" in Generative AI-Scaffolded Novice Programming using Metacognitive Scripts* (L@S '26)
  ([arXiv 2602.20206](https://arxiv.org/abs/2602.20206); replication package
  [vibecheck](https://github.com/sreecharansankaranarayanan/vibecheck), GitHub API 2026-12-02: 3 stars). N=78
  undergraduates and AI-native learners from Prolific and UserInterviews.com, stratified random assignment,
  n=26 per group: manual, unrestricted AI, and AI behind an Explanation Gate. The gate is a Cursor plugin.
  Before AI code can be applied, the learner explains its causal logic in their own words. A GPT-4o judge
  (temperature 0.1) scores the explanation on a SOLO-taxonomy rubric and passes it at level 3 or above. Below
  that, it replies with 2–3 Socratic guiding questions and does not give the answer. Both AI groups beat
  manual on the build task and did not differ from each other (p=.64). On a 30-minute maintenance task with
  the AI switched off, 77% of the unrestricted group failed and 39% of the gated group failed (pass rates
  23.1% and 61.5%; manual 69.2%). The gate cost a median 14.2 minutes. Evidence: `measured-RCT` (novice
  sample, single author, a build task, not review). **Our own idea:** after the reviewer's pass and before the
  multiple-choice block, one optional "explain it back" box. The reviewer writes how the core change works.
  The judge scores it against the checklist of atomic facts already named under Test (each tied to a
  `path:line`). A miss returns 2–3 guiding questions, not the answer. HR cannot block a merge, so the score
  and the attempt count go into the **Copy feedback** export (#2) instead of gating. Test: on half of the same
  6–10 PRs, add the box; compare canary-defect finding (#2), the multiple-choice score, and time added. The
  quiz row stays cost S; the box is cost S–M. Found through IronBee's X article "Nobody reads the code
  anymore. So who understands it?" ([X](https://x.com/Dev_ErcanEr/status/2127755185128686013), X API
  2026-12-02: 4 likes, 1 bookmark, 1 repost, 4 replies, 443 impressions; the article discloses that IronBee
  sells Code wiki). See "Changes (2026-12-02 sweep)".
  **Predict before the ask.** Addy Osmani's article "Critical thinking when agents do the work"
  ([X](https://x.com/addyosmani/status/2117512471930167377), posted 2026-11-03; the text was read at
  [nitter](https://nitter.gq/addyosmani/article/2117512471930167377)) says to form an expected answer
  before asking an agent on a non-trivial task, on paper or only in your head, and describes a quiz
  at the bottom of a change report with the rule of merging only after a perfect score. The article
  names a spectrum: offloading, where you still own the result; deferral, where the model's output
  becomes the next input; and surrender, where that output becomes your own view. This session's
  X API `get_posts_by_ids` returned `client-not-enrolled`. api.fxtwitter.com at 2026-11-09T13:25:34Z:
  likes 20751, bookmarks 50612, reposts 3233, replies 598, quotes 988, views 5492821. Quote posts from
  the same day's mirror read: [mylifcc](https://x.com/mylifcc/status/2117534221283606608) likes 816,
  bookmarks 1021, views 114090;
  [DataChaz](https://x.com/DataChaz/status/2117568522469666982) likes 4926, bookmarks 7030, views 774453.
  Those are the largest X-post like count and view count in this backlog. The rank stays with the
  measured quiz results above. Open PR #13 adds the May 2026 cognitive-surrender essay on this item.
  This paragraph is the November article. Evidence: `practitioner` + `engagement` (mirror fields,
  dated above).
  **Learn with Claude**, a peer of this quiz. A Claude Code plugin, MIT. npm `learn-with-claude` 0.1.0,
  published 2026-11-08. GitHub API on 2026-11-09: `stargazers_count` 0
  ([repo](https://github.com/babakhalid/learn-with-claude)). The README says the dashboard asks
  predict-first questions and questions on the diff while the agent builds, and "The session is never
  blocked waiting for a quiz answer." Posts, same mirror read:
  [BabaKhaliid](https://x.com/BabaKhaliid/status/2119430173972107301) likes 0, views 9;
  [Khaled865412521](https://x.com/Khaled865412521/status/2119711655726576089) likes 0, views 26.
  Evidence: `vendor`, plus `engagement` that is tiny. No study.
  **Blind quiz-taker (2026-12-01).** explain-diff-html, still in progress. A second model receives
  the page with the quiz answers removed. If it cannot answer, the explanation has a gap. If the
  page gives the answer away, the question is weak. That is a cheap automatic check on quiz
  quality, beside the shuffle and the equal-length warning. The write-up and the star count are
  on #11. Evidence: `practitioner`. See "Changes (2026-12-01 sweep)".
  **perspica's Learn tab** is a smaller quiz on the concepts behind one change. It is one to three questions, or the
  words "nothing to learn" when the change needs no background. The lessons are model-written and checked against
  the code. Noted here, not a second quiz. See #3 and #15.
  [README](https://github.com/sshah03/perspica),
  [examples](https://sshah03.github.io/perspica/). Evidence: `vendor`. The rest of the tool is #8.
  **Explain the solution, separate from the process (2026-12-03).** Qiao, Haque, and Hundhausen,
  *Beyond the Prompt: Linking What Developers Ask, Do, and Understand with Coding Agents*
  ([arXiv 2609.33712](https://arxiv.org/abs/2609.33712)). Observational, n=10 experienced developers,
  Copilot's agent, an unfamiliar codebase. Separate rubrics for explaining the process and explaining
  the solution. Test pass rate and understanding agreed for 8 of 10 and split for 2: one passed most
  tests but could not explain the solution, and another passed few tests but explained it well. The
  authors say the patterns are descriptive and do not generalize. Keep "explain the solution"
  questions separate from "what did the agent do" questions. Passing tests is not evidence of
  understanding. Evidence: low (n=10, descriptive). See "Changes (2026-12-03 sweep)".
  **Learning Opportunities** (Cat Hicks) offers an optional 10 to 15 minute exercise after architectural work,
  using prediction, generation, and retrieval on the reader's own project
  ([repo](https://github.com/DrCatHicks/learning-opportunities), 2,540 stars per the GitHub API on 2026-11-05).
  The same repo's `orient` skill is noted on #3. Evidence: `practitioner` + `engagement` (stars).
  **Cognitive surrender.** Addy Osmani's essay of 5 May 2026 says that approving an agent-written diff
  without first forming your own view is surrender, and it points back at the quiz gap already cited above
  ([essay](https://addyosmani.com/blog/cognitive-surrender/)). Evidence: `practitioner`. Replies on an X
  thread were named in the 2026-11-06 brief and were not opened. See
  [`notes/sweep-2026-11-06.md`](notes/sweep-2026-11-06.md).
  **Pre-merge comprehension gates (2026-11-27).**
  [pr-quiz](https://github.com/dkamm/pr-quiz) is a GitHub Action that uses AI to generate a quiz
  from a pull request. The GitHub API on 2026-11-27 reports 211 stars, created 2025-06-19, last
  push 2025-11-24. Promo post
  [JohnDoritosKane](https://x.com/JohnDoritosKane/status/2112490958059348400), 0 likes.
  Evidence: `practitioner`. Stars are the signal.
  [Mironyx](https://mironyx.dev/product) has a Feature Comprehension Score (FCS) and a PR
  Comprehension Check (PRCC). The product page says an AI generates 3 to 8 comprehension
  questions from the PR diff, description, linked issues, and design docs, with reference
  answers and weights, and that "the rubric is fixed before anyone sees the questions".
  Questions target Naur's three layers ("Programming as Theory Building"): domain mapping,
  design justification, and modification capacity. The example is "What would break if we
  changed the retry policy from exponential to fixed-interval, and which tests would catch
  it?" Participants answer independently. Individual scores are never tracked or reported.
  The unit is the team. PRCC fires when a PR is opened or updated, in a soft or a hard
  merge-gate mode. A web-search summary of their site says hard mode defaults to a 70%
  threshold. That 70% is from their site via search, and it was not verified on the page.
  FCS is admin-initiated after a feature. The write-up is
  [Feature Comprehension Score](https://mironyx.dev/blog/feature-comprehension-score)
  (March 2026, Leonid Sokolovskiy).
  [@leonidmironyx](https://x.com/leonidmironyx/status/2087643997997064363) posts with about 0
  likes. Evidence: `vendor`, no engagement.
  Sphinx is a Git hook that quizzes you on your AI agent's code before push and blocks the
  push if you cannot explain it. The only source is a teardown post
  ([DaDw26](https://x.com/DaDw26/status/2117323355032617161), 2026-11-02, 7 likes, 11 replies,
  277 impressions). Evidence: `practitioner`, low engagement. No repo link found.
  [Bridgekeeper](https://bridgekeeper.io/) returned HTTP 500 on 2026-11-27. The description
  comes from a search index only, so it is unverified. It filters the diff to material
  changes, asks the reviewer to predict the implementation and the rationale before
  revealing the diff, then asks category-specific Socratic questions (index or access
  pattern, latency, concurrency, security boundary, migrations, API breaks). An LLM judge
  decides whether understanding is enough to merge. See the PRIMM note in sweep 2026-11-25.
  **Our own idea:** borrow Mironyx's three question types for this quiz. One domain-mapping
  question, one design-justification question, and one modification-capacity question. Check
  the last against the code or the tests. Have the build write the answer key, with
  `path:line`, before the quiz renders, so the key cannot drift to fit the reader. Keep HR's
  quiz a self-check. A merge gate is out of scope for human-review.
- **Why it helps:** today the page shows what changed but never checks that it landed in your head. A quiz turns
  passive reading into retrieval, and it shows you which part you didn't get. It also gives us a **comprehension
  metric**, which the earlier report said human-review lacks.
- **Test:** on 6–10 real PRs (limitless PRs, accelerate's own commits, the `ky` change used for dogfooding), score the
  quiz and log time. Check the questions: are they answerable from the page, are any gotchas, and how many does the
  precision check reject? Then compare against canary defects (item 2): do people who fail a question miss the canary
  in that area? Beside the multiple-choice block, score 1–2 open-ended architecture questions with a checklist
  (atomic facts, each tied to a `path:line`, a discrete rubric, the rationale written before the score). Do not use
  one scalar judge score for those items. On the ask-before-reveal stops, log whether the reader answered before
  the note was shown.
- **Quiz rules taken from `teach`** ([SKILL.md](https://github.com/mattpocock/skills/blob/main/skills/productivity/teach/SKILL.md)): every option has the same number of words,
  the correct option's position varies, and nothing in formatting or order gives the answer away. **Don't rely on the
  prompt for position.** `teach`'s docs report the correct answer landed in slot A "33 times out of 33 across nine
  lessons" even after an instruction-level fix, and conclude "the real fix is a quiz component… that shuffles the
  answers" ([docs](https://github.com/mattpocock/skills/blob/main/docs/productivity/teach.md); the docs cite issue #335, which returned 404 on 2026-11-01;
  related open issue [#985](https://github.com/mattpocock/skills/issues/985), and [#611](https://github.com/mattpocock/skills/issues/611)). So HR's renderer should shuffle answers with a seed, and
  `build --check` should warn on unequal option lengths. Matt Pocock's own claim: "The /teach tests knowledge retrieval as well as just teaching"
  ([X](https://x.com/mattpocockuk/status/2076545046204071987), 3 likes).
  **One check question per chapter (2026-11-11).** Co-Review's `/co-review:audit` ends each of four
  guide chapters with one Check. The reader comments a prediction, and the agent says how that answer
  matches the code
  ([workflows](https://sdsvn.github.io/co-review/docs/guides/workflows/)). The multiple-choice block at
  the end of the page stays. Evidence: `vendor`. The guide is #3. Coverage is #2. See "Changes
  (2026-11-11 sweep)".
- **Risk:** questions can leak held-back findings. Keep them after the pass, and phrase them about behavior, not bugs.
- **Comprehension gap, reliance (2026-11-19).** Oertel, Klünder, and Hebig. Crossover, 35
  participants, a local Qwen3-32B chat. High reliance on generated lines, and prompts that copy
  the task, went with slower mutation finding.
  [arXiv 2611.24216](https://arxiv.org/abs/2611.24216). Participants were not in separate groups,
  so this is not tagged `measured-RCT`. Supports active questioning over a passive summary. The
  planted-mutation numbers are on #2. See "Changes (2026-11-19 sweep)".
- **Comprehension gate (2026-11-19).** Tavantzis et al., a grey-literature review of 76 sources.
  A comprehension gate makes a developer show they understand AI-generated code before accepting
  or merging it. GR10 quizzes them and blocks the commit until they can explain it.
  [arXiv 2610.37888](https://arxiv.org/abs/2610.37888). Evidence: `practitioner`. Outside the
  window. Decision documents are #5. Review-sized changes are #12. See "Changes (2026-11-19
  sweep)".
- **Quiz shape from the 2026-11-10 paper and from `socratic-tutor`.** White et al. asked four multiple-choice
  questions after the reader's pass, with the AI closed: maintenance, summarization, mental execution, and
  structure (Wyrich et al.). Means were 3.22 and 3.23 of 4, and a perfect four was about half of tasks, so
  the mental-execution questions need to be harder than that ceiling. The study is on #2.
  `socratic-tutor` (on #3) adds two rules for this block: a wrong answer gets a narrower question that
  exposes the contradiction, and credit for a higher level waits for two or more independent checks, at
  least one of them unprompted recall. The skill is a generic tutor. The rules still fit the quiz.
  See "Changes (2026-11-10 sweep)".
- **rederive, generative (2026-11-18).** [rederive](https://github.com/EricJujianZou/rederive) asks how
  you would build a part, adds constraints one at a time, and names the pattern only once you reach
  the design the code uses. The FAQ's example is a middleware chain. That is the open-ended,
  generative counterpart to this item's multiple-choice block. Stars, the struggle log, and the
  derive mode are on #3. Evidence: `practitioner`. No outcome data. See "Changes (2026-11-18 sweep)".
- **Code Bearings (2026-11-18).** Michael Pellegrin, 4 November 2026. A local browser viewer opens a
  prepared quiz file about a repository or a committed change. Questions are about relationships and
  behavior: where a responsibility belongs, and how data moves. Source excerpts, with filenames and
  original line numbers, stay hidden until the reveal. There is an "I'm not sure" option. One person
  can share the browser during a team call
  ([post](https://mdpellegrin.com/blog/2026-11-04-code-bearings/)). Evidence: `practitioner` (his own
  report). Support for reveal-gated source evidence and the "I'm not sure" option.

- **Diff Broker (2026-11-30).** Opening a pull request card "opens a lesson, not a wall of diff: what the
  author says, the background, the intuition, a walkthrough of the real changes with the mechanical
  edits set aside, the full diff, the discussion, and a short quiz." The quiz is "First-try scoring,
  pass at 80%. The card shows whether you understood the current version, and when the pull request
  moves on, it asks again only about what changed."
  [site](https://diff.broker/). The companion gem is
  [diffbroker](https://rubygems.org/gems/diffbroker) 0.17.2, published November 16, 2026. The
  RubyGems page, read 2026-11-30, lists 4,207 total downloads and 216 for this version, author Yuri
  Sidorov, MIT. Those figures are the RubyGems download counts. Evidence: `vendor`. **Our own idea:** when the page
  is rebuilt after feedback, re-quiz only on the interdiff, and show whether the reader's
  understanding is of the current version. The "since you looked" sticker is #17. The verifier is
  #11. Ask-on-a-selection is #6. The rank stays with the measured quiz results above. See "Changes
  (2026-11-30 sweep)".
- **Code Unpacked, quiz (2026-12-10).** sandoche,
  [agentic-code-unpacked](https://github.com/sandoche/agentic-code-unpacked). GitHub API at
  2026-12-10T13:35:53Z: 2 stars, 0 forks, MIT, created 2026-11-10T15:26:58Z, homepage
  [codeunpacked.san.cx](https://codeunpacked.san.cx/). KBlip dates a Reddit launch post by
  sandoche at 2026-11-21T17:18:23Z and records score 1 and 0 comments. Reddit itself was not
  re-read
  ([page](https://kblip.com/products/code-unpacked-turns-a-pull-request-into-a-guided-tEft9Wj)).
  `/review-quiz` is a comprehension quiz with answers and source references. The README also
  lists a source-linked tour, a code map, and a stick-figure comic. The reading order is #8.
  Evidence: `vendor`. See "Changes (2026-12-10 sweep)".
- **code-slowmo predict-next, and legibify flashcards (2026-12-07).** code-slowmo, on #9, puts a
  couple of "guess what happens next" steps in the line-by-line run. That is the same
  predict-then-run move as the PRIMM note above. legibify, on #19, has a quiz that turns into
  flashcards. Evidence: `vendor`, unverified. See "Changes (2026-12-07 sweep)".
- **Productive Friction, predict then run (2026-12-09).** Michael Hilton, Jonathan Bell, and
  Austin Henley, 2026-12-03
  ([essay](https://thelastsoftwareengineer.substack.com/p/productive-friction-keep-learning)).
  Six patterns: Weigh the Alternatives; Predict, Then Run; Explain the Solution; Trust, But
  Verify; Examine Supporting Evidence; Prototype and Compare. AI narrows Norman's gulf of
  execution and widens the gulf of evaluation. "Predict, Then Run": before the agent runs,
  write what done looks like and which parts of the system the change should touch, then
  compare that with what was built. On this page, that is an optional predict step next to
  the quiz and the explain-back box, before the diff is revealed. "Explain the Solution"
  supports the explain-back box. Evidence: `practitioner` (educator essay, classroom
  anecdotes, no controlled numbers). Alternatives are #5. Links in the answer are #11. See
  "Changes (2026-12-09 sweep)".
- **PR artifacts, which commit the quiz describes (2026-12-17).** The same launch as #22.
  The page can be published as an artifact associated with one commit. The quiz on that
  page is this item. The Diff Broker note above already asks again only about what
  changed, and shows whether the score is of the current version. An artifact whose
  commit is no longer the head is not that current quiz. See "Changes (2026-12-17 sweep)".

### 2. Measure it: time per file and stop, reveal events, quiz score in the export — `proposed`, cost S, target HR
- **Idea:** add timestamps per `focus` stop and per file, the reveal time, and quiz answers to the **Copy feedback**
  Markdown. Pair this with the canary-defect protocol from the earlier report.
- **Sources:** carried over from `agentic-dev-research/research/making-prs-easier-to-review/report.md`, the sections
  "Claims to validate" and "Self-instrumentation". It has not shipped: `HR/assets/app.js` stores viewed state and
  comments in `localStorage`, but no timing. Evidence: `our own idea` (from the earlier report).
  **Co-Review coverage (2026-11-11).** `get_review` returns how many files the reviewer marked viewed
  in each area, and that area's next unviewed file. A file changed since it was marked viewed counts
  as unread
  ([agent contract](https://sdsvn.github.io/co-review/docs/reference/agent-contract/)). That is a
  reading signal, next to the quiz. It is not itself a comprehension score. Evidence: `vendor`. The
  guide is #3. See "Changes (2026-11-11 sweep)".
  **Run-to-run variance (2026-12-01).** explain-diff-html ran the same pull request six times and
  got pages of 2,245 to 2,552 words. One page before a prompt change and one page after it cannot
  separate the edit from that spread. The write-up judges a change on several checks at once:
  whether the page got shorter, whether it still covers the important behavior, whether the
  background runs longer than the walkthrough, and whether the quiz tests understanding or only a
  sentence the page already showed. Regenerating nine samples made six shorter and three longer,
  and the longer ones covered more of the core change. The same evals include requests that should
  not trigger the explainer, such as fixing a failing test or reviewing a pull request. The word
  counts are the author's. Evidence: `practitioner`. See "Changes (2026-12-01 sweep)".
  Supporting evidence for the second measure below: (Im)Paired Programming found that a completion metric missed the
  harm, and an "extend the code without the agent" task showed it
  ([arXiv 2607.26375](https://arxiv.org/abs/2607.26375)). Evidence for that result: `measured-RCT` (student sample).
  **Cabra**, the agent result, is the same warning on a different subject. Read+Analyze calls on SWE-bench Verified
  traces track agent accuracy more closely than lines edited, and an understanding-heavy task drops accuracy while
  edits stay small ([arXiv 2610.10610](https://arxiv.org/abs/2610.10610)). Evidence: `measured-obs`. It is not a
  human study, and it is not a reason to add an agent-eval skill. It is a reason to keep a comprehension measure
  next to time-to-approve. See #1.
  **Mironyx, team aggregate only (2026-11-27).** Mironyx reports a team-level aggregate only and
  never individual scores ([product](https://mironyx.dev/product)), so if this item ships quiz
  scores in the export, keep them in the reader's own Copy feedback export and do not aggregate
  per person.
  **White et al.** ([arXiv 2611.12019](https://arxiv.org/abs/2611.12019), published 2026-11-09T07:56:58Z)
  is the same warning on self-report. 3×2 within-subjects, N=20 after two exclusions from 22. Java snippets
  of about 30, 45, and 70 lines. Gemini's web chat on a second monitor, then a four-question quiz with the
  AI closed. tDRT reaction times were 11.2% higher with AI (chi-square 17.37, p<.001) and, in the results
  section, still 6.9% higher in the quiz phase (p=0.007). The introduction and the discussion print 6.93%
  for that quiz-phase comparison. NASA-TLX and SEQ did not differ (p=0.180, p=0.161). Quiz means were 3.22
  and 3.23 of 4 (p=.982), with a ceiling. Self-reported ease is not the comprehension signal, and
  time-to-approve is not one either. The quiz and the extend task stay the guard. A quiz used as that
  guard has to be able to move, which this one could not. Evidence: a within-subjects measurement on a
  small student sample. People were not assigned to separate groups, so this result is not tagged
  `measured-RCT`. The arXiv comment says "Accepted to ICSE 2027." Themes and the hold-back cite are in
  the 2026-11-10 changes section. Notes:
  [`notes/sweep-2026-11-10.md`](notes/sweep-2026-11-10.md).
- **Planted mutations, comprehension gap (2026-11-19).** The same paper as the reliance note on
  #1. [arXiv 2611.24216](https://arxiv.org/abs/2611.24216). Mutations found on average 88.5% self,
  80% llm, 66.9% unseen, in 37.1, 60.4, and 108.5 raw seconds per mutation. Four semantic
  mutations for self and llm, five for unseen. Java, a chat, a mixed sample. A crossover:
  participants were not in separate groups, so this is not tagged `measured-RCT`. The authors say
  the task may measure recall. Outside evidence that planted-defect finding separates self-written,
  chat-generated, and unseen code. **Our own idea** for the test: on one accelerate PR, plant 3-4
  semantic mutations in the agent-written hunks after the HR page is read, and log
  seconds-per-mutation and share found, with vs. without the HR page. See "Changes (2026-11-19
  sweep)".
- **Why it helps:** every other item here is a guess without it. It tells us whether a block saves minutes or only
  moves them. The extend task tells us whether the reader can still work once the page is closed.
- **Test:** 10 reviews with the export on. Check the timings add up to wall-clock time, and that viewed-but-skipped
  files show near-zero time. Beside the quiz, a second comprehension measure: a small follow-up change made by hand
  after reading the page, with the agent closed (extend it without the agent). Log whether the person can do it.
- **Code Tour "0/13 snippets" (2026-11-16).** Secondhand, from the demo on #9: the Diff tab shows
  "0/13 snippets" as the reader moves through the tour. That is a peer of the viewed state this item
  already notes. It is not a time-per-file measure. Evidence: `vendor`. The count string is secondhand.
  Notes: [`notes/sweep-2026-11-16.md`](notes/sweep-2026-11-16.md).
- **Dan Vega, comprehension debt (2026-11-18).** Notes only, as signal.
  [post](https://x.com/therealdanvega/status/2122774329951768813). Counts as read from the X API on
  2026-11-18 ~13:35 UTC, not re-counted: 93 likes, 9 bookmarks. "Comprehension debt" is the new tech
  debt. "if I can't explain the diff, or don't have verifications and gates I trust. I don't merge
  it." The page description ends at "Small PRs. Read every…". Evidence: `engagement`.
- **Capy, chapters marked reviewed (2026-12-14).** The same page as #21. A chapter, and the
  Tests, Database, and Generated groups, show Reviewed. That is a peer of the viewed state
  this item already notes. It is not a time-per-file measure. Evidence: `vendor`. Signal
  weak. The post is on #21. See "Changes (2026-12-14 sweep)".

### 3. `teach-code`: stateful, mission-led lessons about a repo or one area of it — `proposed`, cost M (v1) / L (v2), target new skill in accelerate (reuses the HR renderer)
*Merges the old #3 (slice explainer), #10 (repo onboarding course), and #14 (learner profile), 2026-11-01, after
reading Matt Pocock's `teach`.*
- **Idea:** a user-invoked skill, `/teach-code <area | question | "this repo">`. It keeps a small learning workspace
  per repo **outside the repo's tree** (like HR's `.human-review/`, excluded from git), so state carries across sessions.
  - **v1 (M): one lesson.** Interview first, with 2–3 questions: what change are you about to make (the *mission*), and
    what do you already know here? Open from a screen or an endpoint the reader already knows, then the stops go
    behind it (the parts, the requests, the files). Then a short lesson about one slice at head, built from HR
    blocks: background, terms, a 3–6 stop reading order into real `code` blocks pulled from git, one diagram, a
    worked example (#4), and the quiz (#1). Name one "read this yourself next" file or doc, and say who to ask (#13).
    Apply HR's `build --check` and its "look at it" render step. That opening is Floorplan's "start from a screen"
    entry, kept inside this skill: it is how the lesson starts.
  - **v2 (L): a course.** Numbered lessons in execution order (entry point → one traced flow → edges); durable
    reference cards (glossary, module map, flow) kept apart from the lessons; `learning-records/` written only when
    the quiz or your answers *show* understanding, a disclosed prior skill, or a fixed misconception; earlier quiz
    items brought back for spaced review; and a stop rule ("you can make the change; go do it").
- **Sources:**
  - Matt Pocock's `teach` ([SKILL.md](https://github.com/mattpocock/skills/blob/main/skills/productivity/teach/SKILL.md), [docs page](https://github.com/mattpocock/skills/blob/main/docs/productivity/teach.md),
    MIT, in [mattpocock/skills](https://github.com/mattpocock/skills)). Its docs say that within code, "users report the
    most value from getting oriented in an unfamiliar codebase or a new team's stack". Launch posts on X:
    [X](https://x.com/mattpocockuk/status/2064023481398824993) (5,054 likes, 7,777 bookmarks, 909,811 impressions) and
    [X](https://x.com/mattpocockuk/status/2063988995692900439) (2,821 likes). His reply "/teach me about this codebase"
    ([X](https://x.com/mattpocockuk/status/2062973868344524834): 282 likes, 137 bookmarks).
  - **Wattenberger, several perspectives (2026-11-16).** The prompt on #14 asks for a high-level
    walkthrough from different perspectives, with diagrams. A lesson can open on that prompt. Counts
    and the evidence label are on #14.
  - A community "teach pr" skill (teach the checked-out PR "like a senior engineer onboarding them", with a chosen
    teaching level 1–4) was proposed for that repo and declined: "Cool idea, but not for this repo IMO"
    ([issue #727](https://github.com/mattpocock/skills/issues/727)). The space for a code-specific teacher is open.
  - The slice explainer evidence from the old #3: the Claude Code team's article
    ([X](https://x.com/addyosmani/status/2114604912520921136): 13,390 likes) and Simon Willison's
    [linear walkthroughs](https://simonwillison.net/guides/agentic-engineering-patterns/linear-walkthroughs/).
  - **Slice on demand, same article as #1.** The 2026-11-03 article says the Claude Code team rebuilds
    understanding of one slice by asking the model to explain that slice, and states "You just need to
    know what you don't have." Counts are on #1. This is the slice-explainer job already in this item.
    The like count leaves the item under the measurement items (#1 and #2). Evidence: `practitioner` +
    `engagement`.
  - The course evidence from the old #10: codebase-to-course ([repo](https://github.com/zarazhangrui/codebase-to-course),
    5,750 stars per the GitHub API on 2026-11-01), Understand-Anything (`tour[]`,
    [repo](https://github.com/Egonex-AI/Understand-Anything/), 89,517 stars per the API), DeepWiki, Google Code Wiki,
    CodeTour, and [Busjahn et al.](https://researchonline.gcu.ac.uk/ws/portalfiles/portal/24953094/ICPC2015_authors_version.pdf)
    (execution-order reading).
  - **Code lessons, Understand-Anything v2.9.8 (2026-11-23).** Per-file explanations aligned with
    the guided tour. Tour-covered files get detailed sections; other files an overview. Clicking a
    section highlights its source lines. Lessons are generated when the tour is built, pruned when
    files leave the graph, kept across a partial update, and a tour rebuild refreshes their line
    ranges. The dashboard and the skills that read the graph report when saved analysis is stale.
    The same release adds a stdio MCP server whose tools include onboarding, explanation, and
    change-impact.
    [release](https://github.com/Egonex-AI/Understand-Anything/releases/tag/v2.9.8), published
    2026-11-15T12:10:30Z. Evidence: `vendor`. A concrete design for v2: lessons that survive code
    changes (prune, re-anchor the line ranges, and a staleness flag). The highlight is #11.
    See "Changes (2026-11-23 sweep)".
  - **LACY, CodeMap, and Cognitive Tours.** LACY
    ([arXiv 2603.25391](https://arxiv.org/abs/2603.25391), FSE 2026 companion) is expert-curated code
    tours plus comprehension questions. Within-subjects, five learners on one legacy codebase:
    guided-tour quiz 83%, AI-only tour quiz 57%. Evidence: `measured-RCT` (small, one system). CodeMap
    ([arXiv 2504.04553](https://arxiv.org/abs/2504.04553), ICPC 2026) draws hierarchical maps of an
    unfamiliar codebase. A user study of nine experienced developers and six novices. The paper states
    79% less time reading model replies (1.15 vs 5.48 minutes) than a chatbot, and 90% more time on the
    map (8.55 vs 4.50 minutes, t=3.67, p=.011) than a static visualization tool. No comprehension quiz
    was in the sections read. Cognitive Tours
    ([arXiv 2611.08456](https://arxiv.org/abs/2611.08456); the arXiv comment says a shorter version is
    submitted to the ICSE 2027 demo track and is under review;
    [demo](https://cognitive-tours-demo.vercel.app/), HTTP 200 on 2026-11-09) is a human-written tour
    of waypoints: user needs, design decisions, code, tests, and open questions, with notes between
    stops. The author reports her own use over six months. The paper calls that a design proposition,
    and the evaluation is proposed future work. The ask-the-author capture is on #5. Evidence for
    Cognitive Tours: `practitioner`.
  - IronBee Code Wiki ([product](https://ironbee.ai/code-wiki)). Launch post by @serkan_ozal
    ([X](https://x.com/serkan_ozal/status/2117633673461674225): like_count 5, bookmark_count 0, reply_count 2,
    retweet_count 1, impression_count 9185, X API on 2026-11-04). Same niche as DeepWiki and Google Code Wiki
    above, but merge-triggered and citation-checked. Evidence: `vendor` + `engagement` (weak).
  - The onboarding-skill pattern "build and test first, then trace **one** real flow end to end with file:line, then
    stop": ECC's `codebase-onboarding`
    ([SKILL.md](https://github.com/affaan-m/ECC/blob/main/skills/codebase-onboarding/SKILL.md); ECC repo 294,392 stars
    per the API) and [claudeskills.page codebase-onboarding](https://claudeskills.page/skills/workflow/codebase-onboarding/).
  - **Floorplan**, the strongest new map-style baseline
    ([repo](https://github.com/haydenschmitty/floorplan); 2,387 stars per the GitHub API at 2026-11-03T13:22:10Z,
    and 2,384 at ~13:20 UTC the same day, up from 2,069 on 2026-11-02; created 2026-10-27; current release v0.6.1,
    with v0.6.0 the previous tag). Posts that morning claim 2,326 and 2,327 stars
    ([X](https://x.com/ReadmeRadar/status/2117529061190770954), 0 likes, 11 impressions;
    [X](https://x.com/Yashpatil/status/2117528654255436127), 0 likes, 34 impressions). A Claude Code / Codex plugin.
    Dependency-free Node scripts scan files, imports, routes, and web requests, and match frontend requests to
    backend endpoints, including across repos. The model names the parts in plain English. The map is a local
    `floorplan/index.html`; the folder ignores itself in git. The map zooms from the app to a part, a file, and an
    endpoint. "Start from a screen" is the entry folded into v1 above. The Ask bar answers with a mini-map and a
    step-by-step walkthrough.
    "Update the floorplan" re-reads changed files and highlights Recent work. Edits in `floorplan/architecture.json`
    survive updates. X mention
    ([X](https://x.com/ai_algoit/status/2116825143930732789): 0 likes). Evidence: `vendor` + `engagement` (stars).
  - (Im)Paired Programming, for the extend-by-hand measure in the test
    ([arXiv 2607.26375](https://arxiv.org/abs/2607.26375)). Evidence: `measured-RCT` (student sample). See #1.
  - **RepoProbe**, for how a lesson is scored. Prefer a checklist of atomic facts over a scalar judge, and treat a
    high clarity score as not the same thing as a correct one
    ([arXiv 2608.04783](https://arxiv.org/abs/2608.04783)). Evidence: `measured-obs` (models, not people). See #1.
  - **Code Stories**, PR Explainer's always-on daemon: the repo narrates its own history (what changed last week,
    onboarding) without a pull request to open ([site](https://prexplainer.com/)). Noted here, not a separate item.
    The sample entries on the page are product copy. Evidence: `vendor`.
  - **Co-Review `/co-review:audit` (2026-11-11).** An Eclipse Theia app, MIT, and a Claude Code plugin.
    The audit writes a whole-repo guide in four chapters: lay of the land; how it works; patterns,
    naming, and why; where it hurts. Every claim links to code. A claim that could not be verified is
    tagged inferred or unknown. Each chapter ends with one check question. The workflows page states
    the goal: afterwards, without the agent, you can say where things live, use the vocabulary, trace
    the main flows, and place a change and predict what it affects
    ([workflows](https://sdsvn.github.io/co-review/docs/guides/workflows/)). GitHub API at
    2026-11-11T13:20:30Z: 9 stars, 1 fork, created 2026-09-25. fxtwitter at that read: 7 likes,
    0 bookmarks, 15 replies, 139 views. X API `get_posts_by_ids` returned client-forbidden. The check
    question is #1. Coverage per area is #2. The tags are #11. `/co-review:review` is a shipped peer.
    Evidence: `vendor`, plus `engagement` that is tiny. If Graphify is installed, the repository
    overview can be built from that graph. Graphify itself is not re-added here.
  - **perspica Learn** writes at most three concept lessons for one change, or says there is nothing to learn.
    A lesson can include a figure. The quiz on the lesson is #1. The figure, when one is drawn, is #15. Not a
    second course. [README](https://github.com/sshah03/perspica). Evidence: `vendor`. The rest of the tool is #8.
  - **Learning Opportunities** is the exercise after the work, not the lesson before it. Its `orient` skill
    writes an `orientation.md` for a new repo
    ([repo](https://github.com/DrCatHicks/learning-opportunities), 2,540 stars per the GitHub API on 2026-11-05).
    Evidence: `practitioner`. See #1.
  - **Graphify codebase wiki** ([post, 2026-10-14](https://graphify.com/blog/auto-generated-codebase-wiki)).
    The hosted product writes a wiki for each indexed repository, links each article to the source files, and
    rebuilds the wiki with each index. A "How we know" panel shows where a claim came from. That panel is also
    #11. The local graph is #7. Same class of orientation baseline as DeepWiki and IronBee Code Wiki above.
    This pass did not look up engagement for the blog post. GitHub API at 2026-11-06T13:57:28Z, and the same
    fields at 2026-11-06T13:55:10Z: `stargazers_count` 143301 (the sweep brief said 143299), `forks_count` 13705,
    Apache-2.0, `default_branch` `v8`, created 2026-04-03.
    [repo](https://github.com/Graphify-Labs/graphify). [product](https://graphify.com/).
    X `public_metrics` in the brief for 2026-11-06, not re-read this session because `get_posts_by_ids` returned
    `client-not-enrolled`: [stewy0x](https://x.com/stewy0x/status/2118329037852479886) 10 likes, 7 bookmarks,
    383 impressions, 0 replies (created 2026-11-05T13:06:13Z);
    [Kuzoxbt](https://x.com/Kuzoxbt/status/2118439070703730858) 22 likes, 15 bookmarks, 934 impressions,
    3 replies, 2 reposts (created 2026-11-05T20:23:27Z);
    [BangDropID](https://x.com/BangDropID/status/2118380320114552923) 6 likes, 3 bookmarks, 216 impressions;
    [mchulet](https://x.com/mchulet/status/2118347490596712702) 3 likes, 4 bookmarks, 352 impressions;
    [dextune](https://x.com/dextune/status/2118694891685331436) 1 like, 0 bookmarks, 84 impressions
    (created 2026-11-06T13:20:00Z). Evidence: `vendor` + `engagement`.
  - **Words versus names.** A Voxyz prompt has the agent build a clickable `docs/codemap/` and flag places
    where the words people use do not match names in the code. Parent
    [Voxyz_ai](https://x.com/Voxyz_ai/status/2118418074508710296). Follow-up prompt
    [Voxyz_ai](https://x.com/Voxyz_ai/status/2118418076022755684). Brief X API `public_metrics` for 2026-11-06,
    same unread condition as Graphify: parent 131 likes, 215 bookmarks, 9620 impressions, 9 replies, 9 reposts;
    follow-up 12 likes, 32 bookmarks, 1248 impressions. Evidence: `engagement` + `practitioner`. A prompt
    recipe, with no product page opened for these two posts. The mismatch sits on the lesson's `terms` block.
    The map itself is the #7 family.
  - Evidence: `practitioner` + `engagement`, plus `measured-RCT` for retrieval and spacing (see #1) and for the
    extend-by-hand task.
- **Why a standalone skill, not part of HR:** different input (no diff), state across sessions, and invoked by the
  user before work starts, not after. It shares HR's renderer, block schema, quiz component, and git-truth rules, so
  it's cheap. HR, in turn, reads the learner records for #9.
- **What `teach` does that we should *not* copy:** a free-form HTML lesson for each run (its issues show lessons that
  missed their own script tags ([#1058](https://github.com/mattpocock/skills/issues/1058)), weren't rendered before
  hand-off ([#1109](https://github.com/mattpocock/skills/issues/1109)), and carried few citations
  ([#960](https://github.com/mattpocock/skills/issues/960))). HR's fixed renderer, build validation, and code pulled
  from git already prevent all three. Also don't copy "knowledge from web resources": for a repo, the primary source is
  the code at head, plus ADRs and docs in the repo.
- **Sóþspell** (2026-11-12) is a narrated walkthrough of a whole repo. Diagrams build with the story. The
  reader can pause and ask without losing the place, and progress is saved so the tour can resume.
  GitHub API at 2026-11-12T13:32:13Z: 4 stars, 1 fork, created 2026-10-17, MIT. Release v0.3.1,
  2026-10-26. Show HN
  [item](https://news.ycombinator.com/item?id=50245022), 2026-10-26T15:05:31Z, 1 point, no comments.
  The README says the Claude, Codex, and OpenCode plugins are not published yet. Each loads from a
  local directory. [repo](https://github.com/anthonyclarka2/sothspell). Evidence: `vendor`. The same
  counts at 2026-11-12T13:24:51Z. The narrated half is #15. Not a second course.
- **Test:** v1 on three limitless areas Matt hasn't touched recently (for example the routing policy and the review
  stage). Run Pocock's `/teach` as-is on the same areas as the **baseline**. Measure quiz score, time to first correct
  edit, factual errors per lesson, and citation count per lesson. After the lesson, a small follow-up change made by
  hand with the agent closed (extend it without the agent), scored beside the quiz. Score 1–2 open-ended
  architecture questions with a checklist (atomic facts, `path:line`, discrete rubric), not a scalar judge score.
  Also check that the lesson's first stops are the code behind a screen or endpoint the reader named. v2 only if v1 beats both the baseline and
  reading cold. For v2: onboard to an unfamiliar public repo (for example `ky`) with the course vs. DeepWiki vs.
  Floorplan vs. cold, then make the same small change. Floorplan is the second baseline arm, beside DeepWiki.
- **Jane Street `socratic-tutor`** ([SKILL.md](https://github.com/janestreet/agent_skills/blob/master/socratic-tutor/SKILL.md),
  MIT, in [janestreet/agent_skills](https://github.com/janestreet/agent_skills)). GitHub API at
  2026-11-10T13:24:25Z: `stargazers_count` 3140 (3136 at 2026-11-10T13:20:56Z the same session; the backlog
  uses 3140). It will not start a tutoring session on a one-off "explain X". It asks 3–5 diagnostic
  questions before teaching, then keeps 4–10 subskills on a 0–5 map rendered after each level change.
  A level rises only after two or more independent checks, one of them unprompted recall, and a spaced
  re-test can drop a level. `teach`, cited above, interviews for the mission and stores what a quiz
  shows. This skill adds the placement diagnostic and the map the learner sees. It is a generic tutor
  (teach, tutor, quiz, drill, master, on any topic). One exercise line is "predict what this code prints."
  It is not a lesson about a repo or a diff. The X post is a promo by @0xRicker, not Jane Street's account
  ([X](https://x.com/0xRicker/status/2119838664767254976)). fxtwitter at 2026-11-10T13:24:25Z: likes 84,
  bookmarks 42, replies 31, reposts 7, quotes 2, views 3737. The brief's impression figure was 3732.
  X API `get_posts_by_id` returned `client-not-enrolled`. Evidence: `practitioner` + `engagement`.
  The narrower-question rule is on #1. The map is on #9. No new row.
- **rederive, a derive mode (2026-11-18).** MIT skill for Claude Code and Codex.
  `npx skills add EricJujianZou/rederive`. GitHub API on 2026-11-18: `stargazers_count` 1046, created
  2026-10-19T03:05:36Z. The site badge showed 1,025★. The map holds 5 to 10 problems in build order,
  in `.rederive/map.md`. Hints add constraints one at a time. When you are stuck it narrows to a few
  approaches, and after two wrong answers in a row the README offers a sketch. The struggle log is
  `.rederive/log.md`. `.rederive/` is in the local git exclude. A background agent maps the repo from
  the code, the imports between files, and the commits where the design changed. The FAQ says it
  reads diffs and does not trust commit messages, so a few large AI commits still work.
  [repo](https://github.com/EricJujianZou/rederive),
  [site](https://ericzou.dev/rederive/). X counts as read from the X API on 2026-11-18 ~13:35 UTC,
  not re-counted:
  [vintcessun](https://x.com/vintcessun/status/2121869821575078201) 21 likes, 13 bookmarks, 21 replies;
  [fngly343149](https://x.com/fngly343149/status/2122540806925844634) 4 likes. Evidence: `practitioner`
  + `engagement` (stars). No outcome data. A possible derive mode: problems in build order,
  constraint-by-constraint hints, and the struggle log as the learner profile. **Our own idea** for
  the test: run `/rederive` and teach-code v1 on the same area of accelerate, then compare how well
  the reader can explain the design a day later. The generative half is #1.
- **codebase-explainer, map under the lesson (2026-12-15).** milad-ahmd/agent-skills, page dated
  2026-12-11
  ([page](https://milad-ahmd.github.io/agent-skills/skills/codebase-explainer/)).
  `scripts/code_map.py` was opened on GitHub. It computes modules, entry points, hubs, cycles,
  and orphans from the import graph and writes Mermaid, HTML, or JSON. `--focus` draws one
  folder on the Mermaid diagram. `--max-edges` caps the edges. The page says the diagrams come
  from the imports in the code, not from guessing at folder names. That computed map is a
  skeleton a lesson can be built on. The model writes the prose. Evidence: weak. No usage data.
  The graph half is #7. See "Changes (2026-12-15 sweep)".
- **AI Council, re-check when the code moves (2026-12-15).** The
  [wpnews page](https://wpnews.pro/news/show-hn-ai-council-code-graph-and-file-anchored-knowledge-for-coding-agents)
  (published 2026-12-13) restates the
  [README](https://github.com/ai-council-io/ai-council). Decisions, notes, and conventions sit
  on code-graph nodes. Knowledge review checks an entry again when the code under it changes.
  That is the same drift check as Intraview on this item. A search on 2026-12-15 did not open
  a Hacker News thread, so the Show HN label is the page's title. Evidence: weak. No measured
  outcome. See "Changes (2026-12-15 sweep)".

- **Hierarchical context, notes only (2026-11-18).** The same paper as the pointer on #9. In silico.
  It varies how much of the function, class, and module hierarchy the model sees when it writes
  documentation. [arXiv 2611.18964](https://arxiv.org/abs/2611.18964). The arXiv comment says SBQS
  2026. Submitted 13 Nov 2026, before this window. Weak relevance to this item's background. No
  design change.
- **Infrascene, a lesson from the problem (2026-12-14).** [infrascene.com](https://infrascene.com/)
  turns a pull request into a short illustrated lesson that starts from the problem, not the
  diff. The steps on the page are Story, How to test, Edge cases, Decisions, and Evidence. A
  workflow can comment a lesson link on each ready pull request. Evidence: `vendor`,
  unverified claims. No launch date on the pages read. "Every claim tied to its code" is #11.
  The Decisions step is #5. See "Changes (2026-12-14 sweep)".

- **Intraview (2026-11-30).** A VS Code extension. Tours are agent-generated and stored as JSON in
  the repo. "Tours live as JSON files in your repo." "Intraview detects drift when the underlying
  code changes and prompts you to update." "Select code, hit CMD+H. Intraview captures the file
  path, line numbers, and code snippet. Export for your agent."
  [site](https://www.intraview.ai/). Evidence: `vendor`. Corroboration of this item. Not a new row.
- **CodeTours (2026-11-30).** Paste a Git URL or a pull request and follow a tour in the browser.
  The page says it "produces 8–15 steps covering architecture, entry points, build, run, and
  extension points" and that "A guided walkthrough runs in the browser." "Three panels: step list,
  the code the step is pointing at, and a narration panel." The example steps on the page are
  Overview, Entry point, Request handler, Data model, Background worker, Build & run, and Where to
  extend. [site](https://codetours.ai/). Evidence: `vendor`. Corroboration. Not a second course.
  See "Changes (2026-11-30 sweep)".
- **GitDiagram, a focus brief (2026-12-10).** The same open pull request as #15
  ([#242](https://github.com/ahmedkhaleel2004/gitdiagram/pull/242)). A film can follow one
  part of a repository from a plain-text brief of at most 280 characters. That brief is a
  mission for one area of a repo. Not merged. The director's Truth rules and the star count
  are on #15. Evidence: `vendor`. See "Changes (2026-12-10 sweep)".
- **code-slowmo, one question about a repo (2026-12-07).** The same skill as #9. It explains how an
  existing repo works from one question, not only a diff. The README says a fresh agent made
  `examples/puck-undo.html` from one question. Evidence: `vendor`, unverified. See "Changes
  (2026-12-07 sweep)".
- **drawio-skill, diagrams from code (2026-12-09).** [@Ldataengineer](https://x.com/Ldataengineer/status/2130630650814165096)
  (6 likes when checked) on regenerating repo architecture diagrams from the code on every
  commit. Low evidence. Notes only. The same note is on #7. See "Changes (2026-12-09 sweep)".

### 4. Worked example with real values ("intuition with toy data") — `proposed`, cost M, target HR + item 3
- **Idea:** an `example` block that traces one concrete input through the changed path: input → each stop (file:line)
  → output, before and after. Values come from **running** a test or script, captured with a command (the Showboat
  pattern), not typed in by the model. If nothing can be run, the block is labeled *inferred*.
- **grsp, the branch taken (2026-12-16).** The same docs as #18. Each walkthrough block has
  "a note, its code, and the branch that's taken." When a changed decision depends on an
  input, a What if offers two or three values, and "Choosing another value re-routes the
  rest of the chain." The docs say this "is reasoning over the code, not execution, and
  it's labelled 'Based on reading the code.'" Not a value captured by a command. That is
  this item's *inferred* label. Evidence: `vendor`. No user numbers on the pages read. The
  step order is #19. See "Changes (2026-12-16 sweep)".
- **Sources:** Litt's explain-diff has an "Intuition" section: "Use concrete examples with toy data… include example
  data" ([gist](https://gist.github.com/geoffreylitt/a29df1b5f9865506e8952488eac3d524)). Simon Willison's animated
  explanation made an algorithm "click" when a walkthrough didn't
  ([guide](https://simonwillison.net/guides/agentic-engineering-patterns/interactive-explanations/)). Showboat pulls
  snippets with `exec` so they can't be hallucinated
  ([guide](https://simonwillison.net/guides/agentic-engineering-patterns/linear-walkthroughs/)). Live runtime values
  next to code help comprehension: Projection Boxes ([CHI 2020](https://cseweb.ucsd.edu/~lerner/papers/projection-boxes-chi2020.pdf));
  low-granularity boxes did better than full-state boxes on comprehension tasks
  ([SIGCSE TS 2027](https://2027.sigcse-ts.acm.org/details/sigcse-ts-2027-Papers-1/166/How-Much-Runtime-State-Should-We-Show-Learners-An-EEG-Study-of-Feedback-Granularity-)).
  Evidence: `practitioner` + `measured-RCT` (education setting).
  **Same pilot, on the traced example (2026-11-13).** Explanation accuracy stayed near 100% while
  output prediction fell on some atoms
  ([arXiv 2611.15575](https://arxiv.org/abs/2611.15575)). Evidence: `measured-obs` (pilot, small).
  **Our own idea:** the example should include at least one predicted output, checked against the
  code or a run. The captured command on this item is that check. Counts are on #1.
  **Corgi sample values, and code-slowmo's run (2026-12-07).** The Corgi post on #18 says the diff
  shows sample values next to changed lines, "the way a debugger would." It does not say those values
  were captured by a command. code-slowmo, on #9, shows a line-by-line run of real code with changing
  values highlighted. Example pages on the Puck editor:
  [examples/puck-drop.html](https://github.com/precious112/code-slowmo/blob/main/examples/puck-drop.html)
  and
  [examples/puck-undo.html](https://github.com/precious112/code-slowmo/blob/main/examples/puck-undo.html).
  The state diagram is #15. Evidence: `vendor`, unverified. See "Changes (2026-12-07 sweep)".
- **Plain English, data at each step (2026-12-14).** [@vboykis](https://x.com/vboykis/status/2131401030168687092)
  (30 likes, supplied with this sweep). The prompt: "explain this PR in plain English with
  clear data examples at each step", for AI reviews of complicated service interactions. A
  worked example with real values, stated as a prompt. Evidence: `practitioner`,
  weak-moderate. See "Changes (2026-12-14 sweep)".
- **Why it helps:** diffs and prose are abstract. One traced example makes the behavior change visible, and it fits
  HR's "code on the page comes from git" honesty rule if the values are captured too.
- **Test:** on 5 behavior-changing PRs, compare quiz score and time with and without the block (alternate PRs). Check
  that every value shown reproduces with the recorded command.

### 5. Decision log sourced from the agent session — `proposed`, cost S–M, target HR (+ limitless)
- **Idea:** a visible `decisions` block: what was asked, what was assumed, alternatives tried and dropped, and why.
  Each entry is tagged by source (*user prompt*, *agent transcript*, *commit message*, *inferred*, *not stated*).
  HR could read the session transcript when it runs in the same conversation. In limitless, the source is the spec plus the
  implement log. The why in an entry is the author's own words. After the session, rank the decisions
  the diff made, flag any that contradict an ADR or the rules file (#10), and ask the author to explain
  each one. The model may list the facts. The author writes the explanation. That entry can be a stop
  in a #3 lesson. When an agent wrote the line, the source unit is the planning prompts that changed no
  files, up to five, plus the build prompt and the replies.
- **Sources:** Addy Osmani's *Agentic Code Review*: agent reasoning "is usually discarded the moment the diff is
  produced… review shifts from checking reasoning… to reconstructing intent"
  ([X](https://x.com/addyosmani/status/2066595308629594363): 1,714 likes, 3,249 bookmarks). Entire records sessions,
  prompts, and reasoning as git-linked checkpoints ([docs](https://docs.entire.com/guides/checkpoints/capture-checkpoints)).
  Haystack uses the coding-agent transcript to explain "why each hunk changed"
  ([X reply](https://x.com/AkshaySubr42403/status/2067331955494912104), 0 likes). Practitioners asking for the same:
  [@UditKhandelwal8](https://x.com/UditKhandelwal8/status/2082542780237352977),
  [@GandhiRohith](https://x.com/GandhiRohith/status/2067630870996103481) (low engagement).
  **Theseus** (read 2026-11-13) reads a pull request and writes a guide beside the diff. Hooks in
  Claude Code, Codex, and OpenCode capture the agent transcript. Linear and Jira context go into a
  Motivation that includes alternatives considered. The homepage example says PBKDF2 was considered
  and was not memory-hard enough. The guides page says only the code establishes a change. The
  change list is behavior claims, most important first. The homepage demo is "6 changes · 1 unknown".
  That list is a peer of the shipped grouping and reading-order rows
  ([home](https://theseus.dev/), [guides](https://theseus.dev/product/guides),
  [pricing](https://theseus.dev/pricing)). Starter is $99 a month for 100 guides. GitHub only.
  No launch date on those pages. Evidence: `vendor`. Unknown entries are #11. The daily digest is #17.
  **inline.dev Walkthroughs (2026-11-24).** Groups a pull request into 2–6 ordered layers, with
  file ranges and Mermaid diagrams, a visual recap (before/after wireframes, and data-model and
  endpoint cards for UI and API changes), and an "Ask inline" chat scoped to the diff. Off by
  default. Two passes by a fast model. The diff is frozen into a shareable link.
  [docs](https://inline.dev/docs/walkthrough.html). Evidence: `vendor`. A peer of the shipped
  grouping and reading-order rows, same as the Theseus change list above. Those table cells are
  unchanged. Not a new row. See "Changes (2026-11-24 sweep)".
  **DiffNotes** is the same premise, built: the agent that wrote the PR annotates it with a summary, a deploy card
  (migrations, flags, rollback), a risk list, and one why-not-what note per changed block. A browser extension
  overlays the notes on GitHub's Files changed tab. Nothing is posted to the PR. Notes expire. Per-repo rules live
  in `.diffnotes.yml` (the rules file is #10)
  ([DEV, 2026-11-01](https://dev.to/igorkasyanchuk/i-made-my-coding-agent-explain-its-own-pull-requests-j67),
  [repo](https://github.com/igorkasyanchuk/diffnotes), 3 stars per the GitHub API on 2026-11-02). Evidence:
  `practitioner` (low engagement).
  **gavel (2026-11-16).** PhotoStructure, a fork of difit. `/gavel` in Claude Code or `$gavel` in Codex
  opens a local browser review. The write-up's narrative, which the author says the agent should write,
  asks why the change was needed, what alternatives were considered, why this approach, and where to
  start. Those alternatives and the reason are this item. The Change summary panel, as the page
  describes it, is why the change was made, where the tour starts, and the proposed commit message.
  [repo](https://github.com/photostructure/gavel) (MIT, created 2026-11-07, 4 stars, 0 forks, GitHub
  API 2026-11-16). [write-up](https://photostructure.com/coding/gavel/). Evidence: `vendor`.
  Purpose-ordered parts are #12. Per-part Approve and Reject are handed off.
  **Flatbread** is a handoff that keeps the dead ends from a Claude Code, Codex, or Cursor session, so the next
  agent can pull an execution brief
  ([X](https://x.com/bulentongun/status/2116366373920391218): 7 likes). Evidence: `engagement` (low).
  **Decisions as the human contribution (2026-12-02).** Agarwal, Hata, Macvean, Meyer, Mockus, Murphy, Nourry,
  Sergeyuk, and Vasilescu, *Tracing Decisions to Value: Measuring What People Contribute When Agents Build
  Software* ([arXiv 2612.01940](https://arxiv.org/abs/2612.01940)). As agents take the implementation, the
  engineer's contribution becomes the decisions that steer them: what to build, which design constraints to
  impose, how to set up the harness. Agents leave written traces of those decisions. One of the paper's three
  open questions is how to identify decisions automatically in those traces, which is the extraction step this
  item needs. Evidence: position paper, no measurement.
  **perspica**, for the author's own change, can read the local Claude Code or Codex session and show those
  prompts. With the optional model pass, a group is marked *asked* (a short quote checked word for word against
  the prompts) or *agent's call*. It does not read sessions for someone else's pull request
  ([README](https://github.com/sshah03/perspica)). Evidence: `vendor`. The noise tags, reading order, and test
  reach are #8.
  **Author explains it.** Cognitive Tours' `suggest-waypoint` skill ranks unrecorded work since a date,
  ranks decisions first, flags any that contradict an existing ADR, and asks the author what was
  decided, in their words. The skills do not write the map. A draft comes only after that question, and only if
  the author asks for one. In the paper's example, one evening produced more than 20 commits, and the
  skill's first item contradicted ADR 007, which was still Accepted. The author reports using the tool
  across six months. The evaluation is future work.
  [arXiv 2611.08456](https://arxiv.org/abs/2611.08456). Evidence: `practitioner`. The capture rule in
  the idea (rank the diff's decisions, flag an ADR or the #10 rules file, ask the human) is
  `our own idea`, adapted from that skill. The article on #1 also says to have the agent list the
  decisions it made, then quiz yourself. That list is the agent's. The entry stored here is the author's.
  **Credit questions stay off the page (2026-12-01).** explain-diff-html's publish rule, stated on
  #11: when a page cannot verify something it names the public artifact, and it does not publish an
  unresolved question about a person's credit. A decision entry here is the author's why, with a
  source. Evidence: `practitioner`.
  **Tracybot** maps each agent-written line to a Tasklet: up to five preceding prompts that changed no
  files, the build prompt, and the replies. OpenCode is read through its SDK. Claude Code and Codex
  are recorded through hooks. Snapshots
  sit on hidden git refs, and a commit is linked with a git note. The editor view is AI Blame. A
  Tasklet can be exported as a MADR record; the developer writes the reasons and the consequences. The
  paper's Table I sets that unit beside a whole session (Git AI, Cursor Blame) and a single prompt
  (PromptTrace). Evaluation: a focus group of 7, and a survey of 24 people judging screenshots. The
  paper says those people did not use the tool, and the measures are usability.
  [arXiv 2611.09395](https://arxiv.org/abs/2611.09395),
  [repo](https://github.com/TracyTeam/tracybot). GitHub API on 2026-11-09, in the call that started at
  the clock read 2026-11-09T13:23:42Z: `stargazers_count` 10, `forks_count` 0, GPL-3.0. Evidence:
  `vendor` for the tool. The study measured usability. It did not measure comprehension.
  **Catalan et al. (2026-11-24).** "Useful but Unwieldy: How Software Engineers Perceive the
  Design of Chain-of-Thought Explanations in Coding Agents"
  ([arXiv 2611.30894](https://arxiv.org/abs/2611.30894); Samsung R&D Philippines / Hanyang /
  UC Berkeley). Survey of 36 software engineers and semi-structured interviews, on chain-of-thought
  messages in Cline. The messages are valued for transparency, scrutability, and trust. They are
  too verbose, mismatched to the user's expertise, and feel "detached" ("the agent monologue-ing,
  like it's talking to itself"). Engineers mostly skip them and "re-attach" only when they suspect
  an error in the output, then scan the reasoning to find the cause. Participants asked for
  "visual links of answers back to the chain of thought" and "grouping of relevant contexts and
  reasoning". The authors propose visible links between the chain-of-thought content and the
  agent's output, building on Callisto. Takeaway: keep decisions short and collapsed by default,
  link each decision to the exact hunk it explains, and make this log the place to jump when a
  reader distrusts a hunk. Evidence: paper (qualitative, n=36, no controlled task measure). The
  method's interview count is 4. The expertise step is #9. The diagram caution is #11. See
  "Changes (2026-11-24 sweep)".
  The earlier report recommended "label each why by source; write *why: not stated*" (`report.md`, row "Brief and
  summary drawn from…"). It hasn't shipped: HR tags signals and `risk.why`, not the brief or rationale. Evidence
  for the item: `practitioner` + `vendor`.
- **Why it helps:** "what instigated the change" is reviewers' biggest information need (Bacchelli & Bird, cited in
  the earlier report). The agent already has that information, and HR throws it away.
- **Plan versus build (2026-11-19).** Qodo Agent Session Review (Research Preview), 18 November
  2026. The work package lists where the build departed from the plan or added work nobody asked
  for.
  [blog](https://www.qodo.ai/blog/introducing-auto-approval-workflows-and-agent-session-review/).
  Evidence: `vendor`. No outcome data. **Our own idea** for the test: on one limitless run that
  produced 2+ PRs, have HR emit a plan-vs-build deviation list from the session transcript and
  count how many entries Matt confirms as real deviations. The reading plan is #8. The session
  page is #16. Auto-approval is in the hand-off list. See "Changes (2026-11-19 sweep)".
- **Decision documents (2026-11-19).** The grey-literature review on #1 recommends decision
  documents for non-trivial AI changes, beside the comprehension gates. Evidence: `practitioner`.
  See "Changes (2026-11-19 sweep)".
- **Infrascene, a Decisions step (2026-12-14).** The same pages as #3. The lesson lists
  Decisions beside Story, How to test, Edge cases, and Evidence. The pages do not say those
  decisions are taken from an agent session. Evidence: `vendor`, unverified claims. See
  "Changes (2026-12-14 sweep)".
- **Test:** on 5 agent-built changes, have Matt rate each entry as accurate, useful, or neither, and count the
  `not stated` gaps. Make sure no decision entry leaks a held-back finding. On one real limitless or
  accelerate session diff, check whether the author's explanation names a mismatch with an ADR or a
  rules file, and score a second reader on the quiz with that entry and without it.
- **GitHub artifacts when there is no session (2026-11-18).** Nevo, Raz, and Yorav ground an LLM
  explanation in pull request descriptions, issue descriptions and discussions, and commit messages.
  The pipeline extracts that context, explains the code's purpose, and validates the explanation. A
  standalone tool and an MCP server. A small-scale user study.
  [arXiv 2511.03549](https://arxiv.org/abs/2511.03549), v1 on 5 Nov 2025. A search of these notes
  found no earlier cite. Evidence: the paper's user study. Research support for drawing the "why"
  from those artifacts when there is no agent session.
- **TraceMetis (2026-12-04).** [arXiv 2612.05953](https://arxiv.org/abs/2612.05953) rebuilds a goal
  tree from unmodified agent logs (Claude Code, Codex, Cursor, and others). Each action is attached to
  the goal it served. Each goal says what it set out to do and what it produced. The viewer marks only
  exceptions, such as failures, and links every statement to the raw actions. Revisions are checked
  with code. Blind pairwise study: 14 agent users, 142 of their own sessions, 78.7% of trees judged
  helpful, 86.8% for sessions longer than 450 actions. Lesson for this item: group the decision log by
  goal, show only exceptions (failed attempts, a changed approach, caveats), and link each line to the
  session step. See "Changes (2026-12-04 sweep)".
- **Tracetoon (2026-12-11).** Skill and CLI. It writes the pull-request description from the
  agent session logs already on disk. Before any model writes, it builds a deterministic
  evidence graph in Relate, an embedded graph database written in Rust
  ([site](https://tracetoon.com/), [repo](https://github.com/Tracetoon/tracetoon),
  [earlier report](https://tracetoon.ai/evidence-graph.html)). The homepage lists one chain:
  the request, the agent edit, the hunk, the commit sentence, and the test run. The README
  diagram links the request to the edit, the edit to the hunk, the hunk to the commit
  sentence, and the edit to the test or build run, with an edge for whether the hunk was
  edited after that run. The brief names the function that owns each behavior and marks what
  is new and what only changed. That join is the shape for this log. The self-reported eval
  and the receipt rule are on #11. GitHub API at 2026-12-11T13:35:59Z: 5 stars, 1 fork,
  Apache-2.0, created 2026-10-23. Evidence: `vendor`, self-reported. **Test, not run.** On
  one real limitless or accelerate branch with a Claude Code session log, run Tracetoon and
  compare its hunk-to-prompt links with this item's decisions block for the same diff. Count
  hunks with a traced origin. See "Changes (2026-12-11 sweep)".
- **wy (2026-12-11).** Fauzan Baig, Rust terminal UI
  ([DEV](https://dev.to/grandimam/wy-a-rust-terminal-tool-for-understanding-why-ai-generated-code-changed-385n),
  [repo](https://github.com/grandimam/wy)). It links a diff to saved Codex and Claude Code
  conversations. The post says to separate recorded justifications, inferred explanations,
  and choices whose motivation is still unknown: "A convincing explanation generated
  afterward doesn't establish why the original change happened." The README names the same
  split. An inferred explanation is "a new model assessment, separate from historical
  intent." Unknown means "evidence was not captured or cannot establish the claim." The
  four tags already on this item cover a recorded source and *not stated*. They did not
  name a later explanation, so this sweep adds *inferred*. The explain-diff note on #9
  already pointed stated-versus-inferred intent at these source tags. GitHub API at
  2026-12-11T13:35:59Z: 8 stars, 0 forks, MIT, created 2026-10-08, archived, last push
  2026-10-15. The DEV page dates the post Oct 9. Evidence: weak (one-person tool, low
  stars). See "Changes (2026-12-11 sweep)".
- **Estes et al. (2026-12-04).** [arXiv 2611.40622](https://arxiv.org/abs/2611.40622) (NC State,
  position paper, no user study). Short trajectory summaries for pull-request readers. Every item is
  traceable to trajectory steps. Separate what the agent claims from what its recorded tool outputs
  show, and whether a check was the project's own test or a script the agent wrote.
- **Productive Friction, weigh the alternatives (2026-12-09).** The same essay as #1. "Weigh
  the Alternatives": before code is written, the agent lists goals, non-goals, and 2–3
  alternatives, including no change. The essay ties those choices to Margaret-Anne Storey's
  intent debt. On this item, the decision log should show the alternatives that were
  rejected. Evidence: `practitioner` (educator essay, classroom anecdotes, no controlled
  numbers). See "Changes (2026-12-09 sweep)".

### 6. "Ask about this" from any line or block, answered in the agent session — `proposed`, cost S, target HR
- **Idea:** next to **Comment**, add **Ask** (a question tagged `?`). The feedback export puts questions first. The
  agent answers in chat and, when the answer belongs on the page, adds it as a `note` and rebuilds. This keeps the
  one-file, no-network design.
- **code-walkthrough (2026-11-13).** Select text and Ask the agent in place. The answer can add or
  replace a block. Undo removes it. The edit is local. "Hand to my session" passes a task into the
  reader's Claude Code session. "Copy gh command" prints the calls that post review comments.
  Nothing is posted unless the reader does that from the page. The page is a shipped peer of the
  HTML page: a two-sentence overview with no file names, then files in three to five themes
  ([README](https://github.com/crisperity/code-walkthrough)). GitHub API at 2026-11-13T13:21:22Z:
  5 stars, 0 forks, created 2026-09-15T14:33:00Z, last push 2026-11-09T21:28:25Z, MIT.
  Evidence: `practitioner`, low popularity. The call graph and the reading order are #7 and #8.
- **Sources:** PR chat is a common feature in review tools: Tembo Review "Ask about selected code… why they changed"
  ([Tembo](https://www.tembo.io/review)) and Graphite Chat "get instant context on code changes"
  ([Graphite](https://graphite.com/)). GILT, an in-IDE LLM helper, raised task completion (+0.47 sub-tasks, p<.01)
  but **not** quiz scores ([Nam et al., ICSE 2024](https://arxiv.org/html/2307.08177v3)). Evidence: `vendor` +
  `measured-RCT` (mixed).
  **Greptile, ask from selected code (2026-11-11).** The same post as the Tour tab says the reader can
  select code or a finding and ask, including a walkthrough of what changed
  ([blog, 2026-11-09](https://www.greptile.com/blog/code-review-is-evolving), Daksh Gupta). The Tour tab
  is a shipped reading-order peer. Evidence: `vendor`. Merge status and bulk approve are handed off.
  **DiffGuardian** answers a spoken or typed question while the lines it is talking about scroll
  ([site](https://diffguardian.ai/)). The voice tour and Trace It are #15. The dependency graph is #7.
  Evidence: `vendor`.
  **Tracybot** answers a click on an agent-written line with the Tasklet behind it: up to five planning
  prompts that changed no files, the build prompt, and the replies, plus earlier Tasklets for that line.
  The paper's table sets that unit beside a whole session and beside one prompt. The stars, the sample,
  and the paper are on #5. Evidence: `vendor`. Ask stays one button. The unit is this design point.
  **Trail, Explain (2026-12-01).** Select code and press Explain. Claude Code reads the repository
  at the head of the change and answers in read-only Ask mode, with links back to the lines. The
  write-up is [Trail v0.1.0](https://dev.to/johndiego/ai-writes-code-faster-than-i-can-review-it-so-i-built-trail-4jha).
  Stars are on #20. Find problems, posting the notes as a GitHub review, and Edit mode are handed
  off. Evidence: `vendor`.
- **Why it helps:** a static page can't answer the reader's own question, and that is usually the one that blocks
  understanding. The cost is small because the feedback loop already exists (`HR/SKILL.md` "When feedback comes back").
- **Test:** count the questions per review and how many answers turned into page edits. Also check whether question
  areas match wrong quiz answers.
- **Note from `teach`:** a request to let learners annotate a lesson in place was declined in favor of "just make notes
  in the chat window" ([issue #519](https://github.com/mattpocock/skills/issues/519)). HR's export makes in-place notes
  cheap without a server, so the cost argument against it doesn't apply here. The lesson to take is to keep it one
  button, with no new UI mode.
- **Atlas Review, ask from a hunk (2026-11-10).** The marketing page says hover a finding or a diff hunk
  and ask what changed, what the impact is, and how to test it. The walkthrough UI opens Ask Atlas on a
  selected line range. GitHub API at 2026-11-10T13:24:25Z: 0 stars.
  [site](https://loomtide.ai/atlasreview), [repo](https://github.com/Loomtide/atlas-review).
  Evidence: `vendor`. The walkthrough is a shipped peer. The policy file is #10. Step-read marks are #17.
  Findings and the verdict are handed off.
- **diffle, comment on selected words (2026-11-23).** diffle 0.5.2, 2026-11-13. Pressing c comments
  on the selected words, and the comment reaches the agent like any other review comment.
  `diffle comments reply` (0.5.2) lets the agent answer in the thread. `diffle comments list`
  (0.5.0) prints the threads as JSON mid-review.
  [changelog](https://diffle.app/changelog/),
  [repo](https://github.com/moritzwilksch/diffle). Evidence: `vendor`. No X engagement found
  (X search 2026-11-10..23 returned nothing). The tour itself confirms the shipped reading order
  and "What I need from you". See "Changes (2026-11-23 sweep)".

- **Diff Broker, ask about a selection (2026-11-30).** "Select a line of code, a comment or a
  paragraph and ask your own agent about exactly that. It gets the quote and where it came from,
  the file and lines or the comment, and answers in the Chat tab." "A small companion runs the
  Claude Code or Codex you already have, in a separate git worktree."
  [site](https://diff.broker/). The gem says asking from a PR card "creates a worktree and runs
  your own agent there" ([diffbroker](https://rubygems.org/gems/diffbroker)). Evidence: `vendor`.
  The quiz and the sticker are #1 and #17. See "Changes (2026-11-30 sweep)".
- **Corgi, ask the map (2026-12-07).** The same post as #18. Ask the map a question about a card, a
  layer, or selected lines. The answer highlights the cards and edges and links evidence by
  `file:line`. Evidence: `practitioner`, unverified. See "Changes (2026-12-07 sweep)".
- **Code Visualizer, ask on a box (2026-12-10).** The same post as #21. Ask on a chart box, a
  line of code, or any text in the window goes to the coding agent over MCP. The answer is a
  callout where you pointed. When the answer has steps, Next and Back move to each box or
  line and pulse it. The agent can also run a guided tour that dims the window and lights
  one control or line at a time. Evidence: `vendor`. See "Changes (2026-12-10 sweep)".

### 18. Intent map and unexplained files — `proposed`, cost S, target HR
- **Idea:** Quote, verbatim, each thing the author says the pull request does. Take the words from a spec,
  the description, linked issues, commit messages, and the title, strongest source first. Tag that source
  `spec`, `described`, `title only`, or `UNKNOWN`. Map each quote to the files that implement it. A check
  rejects a quote that is not in the author's text, then lists the changed non-noise files that no quote
  explains, so the reviewer can ask why those files are in the diff. Run the pass in a fresh session, not
  the session that wrote the diff.
- **What human-review already does:** It reads the description and the commit messages, and it writes its
  own `brief` and `summary` (`HR/SKILL.md` "Read the change", "The fields that carry the most weight").
  `concerns` groups files by what the change does, in the model's words. `focus` is three to six stops,
  phrased as what to check. Mechanical and generated files are tiered. `questions` ask the reviewer for a
  decision. The precision check tests the page's own claims against the diff. Signals are computed from
  git and paths, never from the title, the description, or the commit messages. That is not a verbatim
  map from the author's sentences to files, and it does not list the changed files those sentences leave
  out. A reading order, a noise tier, and a cap of about eight "what to check" pointers are already
  shipped. They are not part of this item.
- **Sources:** dmoka/skills `pr-tour`
  ([SKILL.md](https://github.com/dmoka/skills/blob/main/skills/pr-tour/SKILL.md),
  [notes](https://github.com/dmoka/skills/blob/main/skills/pr-tour/references/notes.md)).
  GitHub API at 2026-11-12T13:32:13Z: the repo has 21 stars and 2 forks, MIT, created 2026-09-01.
  The same counts at 2026-11-12T13:24:51Z. The last commit on `skills/pr-tour/SKILL.md` is
  2026-10-05T12:41:44Z. The skill says the unexplained list is the most useful thing the tour shows.
  `scripts/annotate.mjs` rejects a quote that is not verbatim (whitespace normalised, case kept, at least
  four characters) and then sets `unexplained`. The item text is "Nothing the author wrote explains this
  change — ask why it is here." Noise never appears on that list. The cap of eight LOOK HERE pointers
  does not include those files (`references/notes.md`). `scripts/lib.mjs` ranks a spec above the
  description and linked issues (those two tie), then commit messages, then an informative title.
  Evidence: `practitioner` + `vendor`. One repo. No X count was fetched. See the sweep note.
  **MergeAtlas** groups changed files into a frame per outcome. It does not quote the author verbatim,
  and it does not list files the author's words leave unexplained. That grouping is support here. The
  unchanged files that behave differently are #7.
  [repo](https://github.com/ismayilkarimli/MergeAtlas). GitHub API at 2026-11-12T13:32:13Z: 7 stars,
  0 forks, created 2026-11-01, MIT. Show HN
  [item](https://news.ycombinator.com/item?id=50429817), 2026-11-09T18:51:12Z, 4 points, no comments.
  Evidence: `vendor`.
- **Corgi, missing from the task (2026-12-07).** Saef Taher, posted 2026-12-05
  ([DEV](https://dev.to/saefty/corgi-reviewing-agent-written-pull-requests-by-their-architecture-locally-in-herdr-3li5),
  [repo](https://github.com/saefty/herdr-corgi)). GitHub API at 2026-12-07T13:34:23Z: 10 stars, 2 forks,
  MIT, created 2026-11-10. Demo pull request
  [saefty/corgi-demo#2](https://github.com/saefty/corgi-demo/pull/2). Practitioner tool, self-reported,
  no user study in the post. No X engagement was supplied with this sweep. Before the lines, the post
  says a review should answer what the change is for, which components it touches, what the task asks
  for that the code does not have yet, and which edits the task does not mention. The architecture map
  marks parts the task asks for that are missing. Today's item lists changed files that no author quote
  explains. That missing-from-the-task mark is the new side. The post's own context, not evidence here:
  it cites Chen and Stratton, a Harvard working paper on 655 companies, and says that 12 months after
  adopting coding agents, pull requests opened were up 35.7% and the time from review request to merge
  was up 56.1%. This sweep did not open that paper. Self-reported cost on the demo pull request with
  Sonnet: about $0.80, $0.32 of it the analysis. Layers, sample values, the state diagram, ask-the-map,
  and the architecture map are #19, #4, #15, #6, and #7. Security and resilience are in the hand-off
  list. Evidence: `practitioner`, unverified. See "Changes (2026-12-07 sweep)".
- **grsp, where they disagree (2026-12-16).** Native macOS app, open source, Apple silicon
  and Intel ([site](https://grsp.app/), [docs](https://grsp.app/docs),
  [changelog](https://grsp.app/changelog)). It checks a pull request out into a read-only
  worktree and runs the Claude Code or Codex already signed in. No API keys. Changelog:
  0.1.0 on 3 Oct 2026, 0.1.1 and 0.1.2 on 8 Oct 2026, 0.2.0 on 9 Oct 2026. The Gist puts
  "Author says" next to "Code does", "with a callout when they disagree." The callout is a
  description claim the code does not implement. This item lists changed files no author
  quote explains. Evidence: `vendor`. No user numbers on the pages read. What's affected
  is #21. The walkthrough is #19 and #4. Checked references are #11. Since you last looked
  is #17. The Review tab is handed off. See "Changes (2026-12-16 sweep)".
- **Why it helps:** A reviewer can see where the pull request's story and the diff disagree. That is the
  drive-by, and the file the description forgot. #5 records why a choice was made. This item records
  which changed files no stated intent covers.
- **Why it sits here:** Rank 7 by gain per effort. #1 and #2 stay first: nothing else can be ranked
  without a measure. #3 is a lesson about a repo, at cost M or L. #4 has a measured result for a traced
  example. #5 has more sources, and it answers a different question. #6 has a measured study, and
  measured evidence stays above a practitioner report. This item is cost S and needs no parser, so it
  sits above blast radius (#7, cost M) and the semantic diff (#8, cost M). The evidence is one skill in
  a 21-star repo, so it does not jump #1 through #6. The heading is 18, and the section is placed here,
  so headings #7 through #17 keep the draft 5 numbers. Open PRs #13, #17, #19, and #21 cite those numbers.
- **Test:** On [excalidraw/excalidraw#8613](https://github.com/excalidraw/excalidraw/pull/8613) and on four
  more real pull requests (limitless, or accelerate). The #8613 title and body are image cropping. The
  diff of `packages/math/vector.ts` adds `vectorProjection`, and one commit subject is "normalize before
  projection to improve rotated crop region drag", so that file should map to a quote. `setupTests.ts`
  only changes `includes` to `includes?.` on the act() warning, in commit `b0375fe5` ("refactor to
  simplify tests", 2024-10-09). Check that this file is listed as unexplained, and that a crop file is
  not. A file flagged unexplained when a quote does explain it fails the test. A quote the author did
  not write must be rejected.
- **PR Atlas, ideas first (2026-12-09).** Mykola Sedletskyi, DEV, 2026-12-08
  ([post](https://dev.to/icevita/ai-writes-300-file-prs-now-heres-how-to-still-read-them-38ce),
  [repo](https://github.com/icevita/pr-atlas),
  [demo](https://icevita.github.io/pr-atlas/demo/)).
  Chrome extension and a local helper. Apache-2.0. GitHub API at 2026-12-09T13:35:58Z:
  1 star, 0 forks, created 2026-12-03. It asks the user's own AI CLI (Claude Code; Codex and
  Copilot CLI are beta) to split a pull request into 1 to 7 ideas. Ideas-first grouping is
  the same shape as this item. The cap is 1 to 7. Clicking a spot scrolls GitHub's own diff.
  It does not review or comment. The CLI runs read-only in a private clone cache, and hooks
  committed in the pull request are not loaded. Code-flow order is #8. Lines to check are
  #19. Mechanical noise is #20. The CI comment is #16. Evidence: single-author launch, weak
  (`vendor`). **Test, not run.** On one large real pull request, run PR Atlas and
  human-review and compare the idea split and the reading order. See "Changes (2026-12-09
  sweep)".

### 7. Structural blast radius and "what it's wired into" map — `proposed`, cost M, target HR
- **Idea:** replace or extend HR's `git grep -w` blast radius with a tree-sitter import/call graph that is 1 hop from
  the changed symbols. Show it as a small diagram of changed and affected nodes, and say "calls" only when the parser
  resolved the call. Fall back to today's text search.
- **Sources:** Understand-Anything `/understand-diff` and its deterministic `computeDiffOverlay` (changed nodes plus
  1-hop affected nodes, no LLM) ([PR #574](https://github.com/Egonex-AI/Understand-Anything/pull/574),
  [repo](https://github.com/Egonex-AI/Understand-Anything/)). X: [@techNmak](https://x.com/techNmak/status/2056477994328396263)
  (101 likes, 109 bookmarks) and [@prasenx](https://x.com/prasenx/status/2058119202712723632) (227 likes, 484 bookmarks;
  the tool isn't named in the text). Practitioner need: "the diff reads fine and you still have no idea what it wired
  itself into" ([X](https://x.com/aiupdatelog/status/2111502507633701033), 0 likes).
  **Floorplan** is the other pattern to copy: dependency-free Node scripts scan files, imports, routes, and
  request-to-endpoint matches, including across repos, and the model only names the parts
  ([repo](https://github.com/haydenschmitty/floorplan)). That request-to-endpoint match is a cross-boundary edge
  HR's grep does not see. See #3 for the rest of the tool.
  **Dyff** offers full-repo symbol search during review (call chains and every use of a symbol, per its README)
  ([site](https://www.dyff.sh/), [repo](https://github.com/dyffs/dyff), 0 stars per the GitHub API on 2026-11-02).
  The site did not load on 2026-11-02, and the README does not describe grouping a 34-file PR into 4-5
  dependency-order stages, so that claim stays unchecked. The walkthrough half (what to read first) is noted on
  the split advisor. Evidence: `vendor` + `engagement`.
  **code-walkthrough** resolves a call graph at package and symbol level. The README's call-graph
  step says the compiler or a language server does it, and that the graph shows which new function
  is called from everywhere and which is a leaf. The cost section says the graphs come from parsers.
  A missing parser skips those sections. Stars are on #6
  ([README](https://github.com/crisperity/code-walkthrough)). Evidence: `practitioner`, low
  popularity. Callers before callees are #8.
  **Two families of diagrams.** A vendor guide (the author builds repowise; updated 2026-11-01) splits model-drawn
  pictures, which tell a story, from parsed import graphs, which answer blast radius. On Flask, the post says a
  GitDiagram drawing showed 15 of 24 modules and left out `globals.py` and `helpers.py`, the two most-imported
  files. A box with no arrows is not evidence the file is unused
  ([guide](https://repowise.dev/blog/guides/generate-architecture-diagram-from-github-repo)). That is the same
  trust split as Floorplan: scripts for structure, the model for names. Evidence: `vendor` (author is a party;
  one repo).
  **Glimpse view spec (2026-12-03).** A Claude Code plugin and a local MCP server. The agent writes a
  short view spec naming components and data sources. Local analyzers compute the data, and a browser
  viewer renders it, including a working-tree diff with its blast radius
  ([repo](https://github.com/svailla4/glimpse)). The model never hand-draws the diagram or relays the
  data. Source-available (FSL-1.1-ALv2). The project describes itself as early, and as run on macOS
  with Chromium only. First-party claims only. Evidence: `vendor`, unverified, low. The diagram half
  is #11. See "Changes (2026-12-03 sweep)".
  **codebase-memory-mcp** is a local knowledge graph for agents, with an optional architecture UI (CBM Lens, open
  beta v0.0.1). GitHub API at 2026-11-03T13:22:10Z: 48,045 stars, created 2026-02-24
  ([repo](https://github.com/DeusData/codebase-memory-mcp)). The star count is large. The job is the map this item
  already describes, and the primary surface is an agent, so it stays a note. Evidence: `vendor` + `engagement`.
  **OPVS v1.14.0** (2026-11-01) answers who calls a function, and labels each hit exact or heuristic. Python is
  indexed. Unknown is not reported as zero
  ([changelog](https://www.opvs.ai/changelog/opvs-v1140-ask-the-code-index-who-calls-a-function)). Evidence: `vendor`.
  **MergeAtlas (2026-11-12).** An agent skill plus a Python script. Arrows run from a cause to its
  effect, including into unchanged files that behave differently, stacked beside the card that reaches
  them. The site says, of [excalidraw/excalidraw#8613](https://github.com/excalidraw/excalidraw/pull/8613),
  "Exported images now come out cropped, yet no export code is in that diff." The image caption marks
  `export.ts` not changed but affected. The pull request's file list, read 2026-11-12, has export
  snapshots and no `export.ts` source file. GitHub API at 2026-11-12T13:32:13Z: 7 stars, 0 forks,
  created 2026-11-01, MIT.
  [repo](https://github.com/ismayilkarimli/MergeAtlas), [site](https://mergeatlas.dev/). Show HN
  [item](https://news.ycombinator.com/item?id=50429817), 2026-11-09T18:51:12Z, 4 points, no comments.
  Evidence: `vendor`. Intent frames are #18. Tests beside the card they verify, and noise stacked apart
  with a reason, are the shipped `concerns` row and the mechanical tier.
  **DiffGuardian** draws a dependency graph from the diff alone and calls the graph heuristic, not a model
  ([site](https://diffguardian.ai/)). Voice and Trace It are #15. Ask is #6. Evidence: `vendor`.
  **CodeLens (2026-11-11).** A pull request or a local branch opens one change at a time. Each step
  shows that change's diff, who calls it, with callers outside the change marked, and which databases
  and APIs it touches. The model writes the explanations. The checks come from the call graph.
  Tree-sitter covers 15 languages. TypeScript and JavaScript also use the TypeScript compiler. Other
  languages resolve calls by name, and a missed call is drawn as inferred or left out
  ([README](https://github.com/blong8334/codeLens)). GitHub API at 2026-11-11T13:20:30Z: 1 star,
  created 2026-11-03, Apache-2.0. npm `@blong8334/codelens` 0.1.2. Routes, CLIs, and jobs are #8. The
  content-keyed cache is #17. Evidence: `vendor`, plus `engagement` that is about zero.
  **PR Lens** draws which parts of the app the change touches, including parts the diff does not, as an animated
  architecture diagram ([site](https://prlens.dev/), [repo](https://github.com/coldteadotai/pr-lens), 2,352 stars
  per the GitHub API on 2026-11-05). The data-flow animation is also #11 and #15. Findings and autofix are handed
  off. X: [dopamine_crypto](https://x.com/dopamine_crypto/status/2117047788911624698) (26 likes, 27 bookmarks,
  1,716 impressions; the post's text says 2,237 stars, older than today's API count) and the tooling list
  [vibeleaderboard](https://x.com/vibeleaderboard/status/2117626768110596353) (1 like, 26 impressions). Both
  counts are the X API on 2026-11-05. Evidence: `vendor` + `engagement`.
  IronBee Code Wiki's area map (imports solid, HTTP dashed) is another vendor graph overlay for understanding
  impact ([product](https://ironbee.ai/code-wiki), same launch post as #3). Still `vendor`, low engagement.
  **Graphify** parses code locally with tree-sitter into a queryable knowledge graph. The code parse does not call a model.
  Docs, PDFs, images, and video can take a semantic pass that does. There is no vector store. Each edge is
  tagged `EXTRACTED` when the source states it, or `INFERRED` when Graphify resolved it. That is the same
  trust split as OPVS, which labels a hit exact or heuristic, and as the repowise rule above, which keeps a
  parsed graph apart from a drawn picture. A run writes `graph.html`, `GRAPH_REPORT.md`, and `graph.json`.
  `graph.html` is the interactive view. The README on `v8` registers a `/graphify` skill for Claude Code,
  Cursor, Codex, Gemini CLI, and others. Codex invokes it as `$graphify`. The product page and the README
  install the CLI with `uv tool install graphifyy`. The PyPI name has two y's. The product tagline is
  "shared codebase understanding for agents and developers." GitHub API at 2026-11-06T13:57:28Z, and the same
  fields at 2026-11-06T13:55:10Z: `stargazers_count` 143301, `forks_count` 13705, license Apache-2.0,
  `default_branch` `v8`, created 2026-04-03. The sweep brief said 143299 stars. This line uses 143301.
  [repo](https://github.com/Graphify-Labs/graphify). [product](https://graphify.com/). The hosted wiki
  and its "How we know" panel, rebuilt with each index, are #3 and #11
  ([post, 2026-10-14](https://graphify.com/blog/auto-generated-codebase-wiki)). The 2026-11-01 sweep named
  Graphify from one post and did not open the repo. X `public_metrics`
  below are the 2026-11-06 brief's figures. This session's `get_posts_by_ids` returned `client-not-enrolled`
  and did not re-read them. [stewy0x](https://x.com/stewy0x/status/2118329037852479886) (created
  2026-11-05T13:06:13Z; the brief says the note tweet names the repo and `EXTRACTED` and `INFERRED`): 10 likes,
  7 bookmarks, 383 impressions, 0 replies.
  [Kuzoxbt](https://x.com/Kuzoxbt/status/2118439070703730858) (created 2026-11-05T20:23:27Z): 22 likes,
  15 bookmarks, 934 impressions, 3 replies, 2 reposts.
  [BangDropID](https://x.com/BangDropID/status/2118380320114552923): 6 likes, 3 bookmarks, 216 impressions.
  [mchulet](https://x.com/mchulet/status/2118347490596712702): 3 likes, 4 bookmarks, 352 impressions.
  [dextune](https://x.com/dextune/status/2118694891685331436) (created 2026-11-06T13:20:00Z): 1 like,
  0 bookmarks, 84 impressions. The star count is large. It is engagement. It does not measure whether a person
  understood the code, so this item stays below the quiz and the measurement items. Evidence: `vendor` +
  `engagement`.
  **Words versus names.** The Voxyz prompt on #3 also asks for a clickable `docs/codemap/` and a flag where
  the words people use do not match names in the code. Brief `public_metrics` for 2026-11-06, same unread
  condition as the Graphify posts: parent 131 likes, 215 bookmarks, 9620 impressions, 9 replies, 9 reposts;
  follow-up 12 likes, 32 bookmarks, 1248 impressions. The post links are on #3. Evidence: `engagement` +
  `practitioner`.
- **Warp, what it is wired into (2026-12-01).** Ben Holmes, 2026-11-29. The goal in the post is to
  feel confident in a pull request without opening the files-changed tab. The description carries a
  compact visual: component boundaries and state for a UI change, the path from the request to its
  side effects for a backend change, and the file tree for a refactor. Impact names the blast
  radius and the sensitive paths. The blog's examples are auth, permissions, and database schemas.
  The skill's list is auth, permissions, payments, PII, secrets, data migrations, dependency bumps,
  and infra or config. Rollback is a step-by-step recovery plan: a two-way door (revert a commit or
  flip a feature flag) or a one-way door (the blog's example is a destructive schema change; the
  skill says destructive actions and hard-to-reverse decisions). Error detection says whether a
  break shows up in monitoring and logs, or stays swallowed until a user reports it. A short "if
  this breaks" block on the page is this note. #10 still fails the build when a migration is
  missing its rollback note. The low/medium/high score is in the hand-off list. The text diagrams
  the post recommends are show-me, on #11.
  [blog](https://www.warp.dev/blog/agent-risk-assessment-code-review),
  [merge-risk](https://github.com/warpdotdev/common-skills/blob/main/.agents/skills/merge-risk/SKILL.md).
  [X](https://x.com/BHolmesDev/status/2127067108588618169): 250 likes, 419 bookmarks, 38 replies,
  17 reposts, 18,187 impressions. Those counts were supplied for this sweep, read 2026-12-01, and
  were not re-counted here. Evidence: `vendor` + `engagement`.
- **Why it helps:** HR's blast radius is honest but text-only, covers 5 languages, and says "mentioned", never
  "called" (`HR/SKILL.md` "Blast radius"). A resolved graph answers "what else does this touch" faster.
- **Test:** on 5 PRs, compare the grep and graph outputs by hand: false mentions removed, real callers missed. Time to
  answer "who calls this?" A diagram used as blast radius fails the check when a missing box is described as unused.
- **Rasoi (2026-11-16).** Sahni et al., Columbia, including Lydia B. Chilton.
  [arXiv 2611.16293](https://arxiv.org/abs/2611.16293). The abs page, read 2026-11-16, says submitted
  12 Nov 2026 (v1, 2026-11-12T04:47:39Z). A design probe maps how a codebase's architecture changes
  after each agent edit: elements and relationships added, modified, or removed, at several
  abstraction levels. A week-long study, 12 developers, their own codebases. Visual diffs helped them
  see whether changes stayed in scope, notice unexpected restructuring, and relate changed parts to
  the whole. The authors say the value is the developer's confidence in their own evaluation. The
  abstract reports no comprehension quiz. Evidence: `measured-obs` (qualitative field study). The
  per-edit map is #17, in Changes (2026-11-16 sweep).
- **Nodeway (2026-11-30).** A local app for Mac, Windows, and Linux. "Nothing leaves your computer
  to build the map." [site](https://nodeway.app/). It "maps every function, route and
  table in your repo, 87 seconds for Twenty's 29,645 files" and "every pull request opens with what
  to read first and everything it reaches." "The TypeScript compiler, and tree-sitter for thirteen
  more languages, pick out every function, import, call, HTTP route and database table." The
  benchmark table on the same page lists Twenty as 29,645 files in 1m 27s, and says "Measured 16
  Nov 2026 on a MacBook Pro (M1 Pro, 16 GB): the average of at least two cold runs per repo at its
  latest commit on 15 Nov, with test files left out." The 87 s figure is vendor-reported.
  Evidence: `vendor`. Not a new row. See "Changes (2026-11-30 sweep)".

- **codebase-explainer, the script draws the graph (2026-12-15).** The same skill as #3.
  `scripts/code_map.py` builds the import graph. The page says the model narrates that graph
  and must not add an edge the parse did not find. Same split as the Glimpse note above: code
  computes the structure, the model does not hand-draw it. Evidence: weak. No usage data. See
  "Changes (2026-12-15 sweep)".
- **AdversaryPR, architecture map (2026-12-15).** The same post as #11. Animated architecture,
  data-flow, and data-model maps of the change. The sample's architecture map names the callers
  of the changed function (cart screen, orders API, reorder job). Evidence: `vendor`,
  self-built, weak. The animation and the GIF claim are #15. See "Changes (2026-12-15 sweep)".

- **Archify, one hop (2026-11-26).** `archify-pr` skill for Claude Code, Codex, and Cursor
  ([repo](https://github.com/tt-a1i/archify),
  [pr-review](https://github.com/tt-a1i/archify/blob/main/archify/references/pr-review.md)).
  Views follow the change: storage shape (`erd`), then boundaries and state (`lifecycle`,
  `architecture`, `workflow`), then interaction and payloads (`sequence`, `dataflow`, before
  and after payloads). Unchanged context stops at one hop: the direct caller, the store
  written, the state left. GitHub API on 2026-11-26: `stargazers_count` 100316. v3.3.0
  released 2026-11-22
  ([write-up](https://codebumble.net/insights/archify-v3-3-agent-skill-interactive-diagrams)).
  X: [@EthanLinAI](https://x.com/EthanLinAI/status/2125925092970664446), 5 likes when read.
  Evidence: `vendor` + `engagement` (stars). No measured outcome. Diagram rules are #11. The
  materiality gate is #12. See "Changes (2026-11-26 sweep)".
- Behavior before and after, per entry point rather than per file, is #21.
- **Code Visualizer, untouched callers (2026-12-10).** The same post as #21. The side panel
  shows the commit that made the change, the comment it added, and the untouched callers
  that now run the new code. The graph shows the classes the branch changed and the classes
  they call, green for new and amber for changed. Selecting an arrow lists every call the
  branch added along it, grouped by commit, each with its diff. Evidence: `vendor`. See
  "Changes (2026-12-10 sweep)".
- **Corgi architecture map (2026-12-07).** The same post as #18. A map of the components the change
  touches and how the calls between them changed. A click names the file, and the reader can drill
  down. Parts the task asks for that the code does not have yet are #18. Evidence: `practitioner`,
  unverified. See "Changes (2026-12-07 sweep)".
- **drawio-skill, diagrams from code (2026-12-09).** The same post as #3
  ([X](https://x.com/Ldataengineer/status/2130630650814165096), 6 likes when checked).
  Regenerating repo architecture diagrams from the code on every commit. Low evidence.
  Notes only.
- **A drawn map is a claim (2026-12-09).** [@Phantomstone2](https://x.com/Phantomstone2/status/2130533751801496059)
  (5 likes when checked): "A codebase map the agent draws is a claim about the dependency
  graph, not a copy of it... generate the map from" real imports. Compute the edges from
  the code. The model only labels them. Low evidence. The same note is on #11. See "Changes
  (2026-12-09 sweep)".

### 21. Behavior before/after per entry point — `proposed`, cost M (S–M for a v1), target HR
- **Idea:** List every entry point the change touches, beside the file hunks. A surface is an HTTP
  route, an RPC, a job, a CLI command, or a UI screen. For each surface, show the behavior before and
  after as short plain-language steps. Each step cites `file:line` at the base commit and at the head.
  Every changed handler maps to a listed surface. Entry points that were added or removed are listed. A
  surface the agent could not trace is a gap, not a guess. Mark each step verified or inferred. Verified
  means a separate pass checked that the cited lines support the step. Inferred carries the reason. A
  citation that is only a test does not count as verified.
- **grsp, what's affected (2026-12-16).** The same docs as #18. "Every entry point whose
  behaviour changes, and the ones the PR should have touched and didn't." Change status
  (new, changed, unchanged, not covered) "comes from the diff", "never from the model."
  The entry points the pull request should have touched and didn't are #7. Evidence:
  `vendor`. No user numbers on the pages read. See "Changes (2026-12-16 sweep)".
- **tldraw, old beside new (2026-12-16).** The same post as #11. Steve Ruiz, 30 Mar 2026,
  [Text is not enough](https://tldraw.dev/blog/text-is-not-enough): a Cursor agent showed a
  change "with the old approach on the left, the new approach on the right, and
  annotations to highlight the key optimization." Evidence: `vendor`, weak.
- **Sources:** Flowmaps pull-request previews, `vendor`, unverified
  ([previews](https://docs.flowmaps.ai/pull-requests/previews.md)). A preview compares each flow the
  pull request touches at the base and at the head. It reports steps added, removed, changed, or moved,
  endings that change, and calls to vendors and services that start or stop. Three checks: every touched
  flow was previewed (or which were not, and why), every changed handler has a flow, and endpoints added
  or removed. Verified means the cited lines were checked and support the step. Inferred means they do
  not, and the step says why. Where the code could not be followed, the preview leaves a gap instead of
  guessing. A step that cites only tests is not marked Verified
  ([accuracy](https://docs.flowmaps.ai/trust/accuracy.md)). The 2 December 2026 changelog describes the
  flow page as an editor, with an Overview of its verification, every ending, and its gaps
  ([changelog](https://docs.flowmaps.ai/changelog)). Launch post
  ([X](https://x.com/flowmapsai/status/2128520699224432916)): 0 likes on fxtwitter, 2026-12-04.
  **Practitioner.** [@enekes_abel](https://x.com/enekes_abel/status/2128508707067560246) (1 like, same
  read): "I also have the agent list every surface the change touches (UI, API, CLI...) and show before
  and after on each. Decisions it made on your behalf show up there as behavior changes, even when
  they're easy to miss in the diff". Evidence: weak (`vendor` + one `practitioner`). The surface list
  for human-review, and the before/after steps, are our synthesis. See "Changes (2026-12-04 sweep)".
- **Why it helps:** Readers think in behavior, not files. A decision the agent made on the reader's
  behalf shows up as a behavior change, and that change is easy to miss in a diff.
- **AdversaryPR, paths through the change (2026-12-15).** The same post as #11. The sample
  lists each path through the changed function and marks it covered or missing. The spoken
  summary states the behavior before the change: one failed charge ended the checkout. It is
  not a base-and-head step list with `file:line` on each step. The coverage figure is an
  estimate from reading. Nothing is run. That estimate is #8. Evidence: `vendor`, self-built,
  weak. See "Changes (2026-12-15 sweep)".
- **Why it sits here:** Cost M, the same band as #7. A v1 that lists the surfaces and writes the
  before/after steps is S–M. The evidence is weak, so this stays under #1 through #6 and #18, which
  already sit above the structural map. #7 says what the change is wired into. This row says what each
  entry point does before and after, so it sits directly under #7. #8 stays next and still orders the
  lines inside the diff. No other row moves. The heading is 21, so #1 through #20 keep their numbers.
- **Test:** On a real merged pull request in MattFlower/accelerate or limitless that changes at least
  one handler or command, have the agent produce the surface list and the before/after steps. Check by
  hand that every changed handler is covered and that every cited line supports its step. Time a reader
  answering "what behavior changed?" with the section and without it.
- **gh attach, shots in the description (2026-12-14).** The same Zennfes talk as #12. For a
  UI change, the agent captures a screenshot or a video for each pattern and puts it in the
  description's Verification section, not a comment, with `gh pr create --attach`. Demo
  [kano-portfolio#489](https://github.com/tonkotsuboy/kano-portfolio/pull/489). Claude Code
  and Codex. An alternative to Codex Capture below: base and head screenshots attached with
  the gh CLI. Evidence: `practitioner`. The deck and the docs are on #15. See "Changes
  (2026-12-14 sweep)".
- **Capy PR Guides, before and after (2026-12-14).** [capy.ai/review](https://capy.ai/review).
  A PR Guide starts with an overview and a before-and-after code-path view, then chapters
  with diffs. The code-path view is this item's before/after, on a vendor page. Chapters and
  the hidden test, migration, and generated files are #8. Moved code is #20. A Reviewed mark
  is #2. Evidence: `vendor`. Signal weak: one practitioner mention, 0 likes
  ([@borkd0](https://x.com/borkd0/status/2131632695729950977)). See "Changes (2026-12-14
  sweep)".
- **Codex Capture, on screen (2026-12-08).** The same plugin as #15. A before-and-after
  screenshot pair, and the same clicks on the base and on the head, is the UI-screen version
  of these before/after steps. Tie the capture to the head SHA. The help article and the
  plugin page do not document that binding. A capture that is not pinned to the head SHA is
  stale or unverified, the same as an inferred step. Evidence: `vendor`. Counts and the test
  are on #15. See "Changes (2026-12-08 sweep)".
- **PR artifacts, before and after on the tab (2026-12-17).** The same changelog as #22
  lists before-and-after screenshots as one use of the Artifacts tab. The behavior steps
  stay on this item. The capture's missing commit binding is the note above. The artifact's
  commit association is #22. See "Changes (2026-12-17 sweep)".
- **Code Visualizer, flow before and after (2026-12-10).** Shai Almog, Codename One,
  2026-12-08
  ([post](https://www.codenameone.com/blog/review-ai-generated-code-visually/)).
  Built into Codename One. It reads Java with the compiler in that framework, on a branch
  of a Codename One project. A method whose control flow changed shows its flowchart before
  and after, next to the diff. Removed steps are red, added ones green, and selecting a box
  scrolls the code to its line. The summary opens with a sentence naming where most of the
  change is, then counts of files, lines, methods, and commits, a treemap by module and
  file, and lines added and removed per commit. Evidence: `vendor`. The highlights rank is
  #8. Ask is #6. The fingerprint is #17. Callers and the call graph are #7. The compiler,
  not a model, draws the pictures: #11. See "Changes (2026-12-10 sweep)".

### 8. Semantic "lines to read", call-graph order, and test reach — `proposed`, cost M, target HR
- **Idea:** before the model's prose, and beside it, run a local tree-sitter semantic diff. Collapse moves,
  formatting, rename-only lines, and generated or vendored files. Report how many lines are left ("N of M lines
  to read"). Walk changed symbols from entry points down the call graph. Show which changed tests reach which
  changed functions, with the call path.
- **Inside-out reading order (2026-12-16).**
  [@vboykis](https://x.com/vboykis/status/2132853968422498530), 2026-12-15. fxtwitter on
  2026-12-16: 79 likes, 19 bookmarks, 6 reposts, 8 replies. "Humans understand code from the
  inside out (start with one method, increase complexity) but LLMs work top-down." Supports
  offering that inside-out order as a choice, beside a top-down order. Garden's `layout` of
  `top-down`, `bottom-up`, or `sandwich` is already in "Changes (2026-11-20 sweep)".
  Bottom-up is the closest prior art. A different @vboykis post, the plain-English prompt,
  is the 2026-12-14 sweep on #4. Evidence: `practitioner` with real `engagement`.
  **Test, not run. Our own idea.** On one real multi-file pull request, produce the same
  walkthrough top-down and inside-out, and time a reader answering the same three
  `path:line` questions. The five-minute path is #19. See "Changes (2026-12-16 sweep)".
- **Sources:** [perspica](https://github.com/sshah03/perspica) (MIT, Rust, beta). GitHub API on 2026-11-05:
  `stargazers_count` 41. The crates.io keyword `semantic-diff` lists the crate. Worked examples on the
  [homepage](https://sshah03.github.io/perspica/). pmndrs/react-three-fiber#4008 is "152 of 545".
  apache/spark#59118 is "87 of 633", and that card also says tests reach 30 of the 31 changed functions.
  jhy/jsoup#2618 says tests reach all 20 changed functions. pallets/flask#5818 is one of the twelve examples.
  **Trail chapters (2026-12-01).** John Diego, Trail v0.1.0, 2026-11-28. Chapters follow the logic:
  data shapes, the core change, its callers, the tests, and the mechanical edits last. On one
  pull request of 29 files and 105 hunks, the walkthrough was 8 chapters. Every hunk sits in
  exactly one chapter. That coverage rule is #11. The pure-move fold on that same pull request,
  273 lines, is #20 at cost S. This row stays the call-graph order and the test reach, at cost M.
  [write-up](https://dev.to/johndiego/ai-writes-code-faster-than-i-can-review-it-so-i-built-trail-4jha).
  Stars are on #20. Evidence: `vendor`.
  **CodeLens, what reaches the change (2026-11-11).** The README on #7 also lists which routes, CLIs,
  and jobs reach a change, and the queue starts from a suggested place to read. Callers and external
  systems are on #7. The cache is on #17. Evidence: `vendor`. 1 star at 2026-11-11T13:20:30Z.
  The README says the noise tags, the reading order, and test reach do not need a model. The homepage says those three come from perspica itself.
  Summaries, notes, and Learn lessons are the model's, and each lesson is checked against the code. The only X
  post in this sweep that names it is
  [vibeleaderboard](https://x.com/vibeleaderboard/status/2117626768110596353): 1 like, 26 impressions (X API,
  2026-11-05). Evidence: `vendor`, plus `engagement` that is tiny. "What you asked for" is cited on #5. Learn is
  cited on #1, #3, and #15.
  **Familiarity in the file order (2026-12-03).** SmartLens ranks pending changes by review priority
  `p = 100*(0.5*origin + 0.3*size + 0.2*(1 - familiarity))`
  ([arXiv 2611.34377](https://arxiv.org/abs/2611.34377)). The authors call the formula their own
  heuristic, and cite that reviewers find more defects in the files they see first. A familiarity
  term, the reader's prior authorship of the file, is one input to file order. It is an unvalidated
  heuristic. Evidence: preliminary tool paper, no user study. Medium-low. Learn is on #9. The same
  familiarity data is on #13. See "Changes (2026-12-03 sweep)".
  **Structured code reveal** ([arXiv 2609.24616](https://arxiv.org/abs/2609.24616), submitted
  2026-09-21, revised 2026-10-29). A within-subjects eye-tracking study of three Java snippets. 53
  participants were recruited. Gaze analysis used 44. Structured reveal, syntax before the details,
  produced longer fixations than a character-by-character reveal. Mean comprehension scores were 4.886
  static, 5.000 structured, and 4.932 character (Table 4, N=44). The scores sit together. The study is
  about how a short snippet appears on screen. Evidence: `measured-RCT` (lab snippets). The item stays
  at this rank.
  **AdversaryPR, read tests first (2026-12-15).** The same post as #11. Habits in the post,
  before any tool: sketch the flow before reading line by line ("if you can't draw it, you
  haven't understood it yet"), read the tests first, and check the pull request against the
  current target branch. The sample's coverage table is one row per path, estimated by reading
  the code and the tests in the diff. The page says no tests were run. Evidence: `vendor`,
  self-built, weak. See "Changes (2026-12-15 sweep)".
  **LeadDev, where to look (2026-11-26).** Key takeaways on
  [The AI Code Review Report 2026](https://leaddev.com/the-ai-code-review-report-2026):
  26% "fully understand the AI code they review", and 68% "don't always know which changes
  need deeper scrutiny" (377 engineers and engineering leaders; the full report is behind
  login). Evidence: `survey`, vendor-partnered. A pointer only. See "Changes (2026-11-26 sweep)".
  **ndrstnd, build-path order (2026-12-11).** Local skill and CLI
  ([site](https://truizlop.github.io/ndrstnd/),
  [repo](https://github.com/truizlop/ndrstnd)). Apache-2.0. GitHub API at
  2026-12-11T13:35:59Z: 88 stars, 3 forks, created 2026-07-08, last push 2026-12-11. It turns
  a branch diff into one self-contained HTML file. The Timeline view rebuilds the change as
  a dependency-ordered build path. Each step states its goal, what you now have once it
  lands, and what it defers. The page says "The history stays honest. The reading order
  becomes rational." That order is an alternative to this item's call-graph walk. Chapter
  tags are on #19. Evidence: open-source tool, no user study. **Test, not run.** On one real
  agent branch, run ndrstnd and human-review. Compare the chapter count with human-review's
  groups, and check whether every hunk lands in a chapter. See "Changes (2026-12-11 sweep)".
- **Why it helps:** agent pull requests are often majority mechanical. HR's mechanical tier is path-based, so a
  move or a rename inside a file still looks like logic. The `focus` order is not taken from the call graph.
  "Tests cover / don't cover" does not say which changed test reaches which changed function.
- **Why it sits here:** same cost as blast radius (#7), and the same kind of local parser. The evidence for
  the parser is one beta tool, 41 stars, and one post with 1 like, so it stays below #1–#6. The
  eye-tracking study above is lab snippets, and its quiz scores sat together, so it does not lift the
  item. It is its own row, next to #7.
  #7 answers what else the change touches. This one answers which lines are the logic, which order to read
  them, and which tests reach which changed functions. It stays above the rules file and the claims footer,
  which apply more narrowly.
- **Test:** on 5–8 real PRs (limitless, plus public PRs like the perspica examples), compare HR's mechanical tags
  with perspica's noise tags by hand. Time the questions "what is the real logic delta?" and "do the tests hit
  the risky functions?" Check false move collapses.
- **Code Visualizer, rank by control-flow delta (2026-12-10).** The same post as #21. The
  highlights view walks the methods most worth studying, most important first, with a line
  saying why, for example "4 steps added, decisions 6 -> 2". The summary also lists the
  methods with the most new or changed lines. That list is size, not the decision delta.
  Evidence: `vendor`. **Test, not run.** On a real pull request in accelerate or limitless,
  compute per-function decision-count deltas (branches and early returns) and check whether
  ordering by that delta puts the riskiest functions first, against the current human-review
  order. See "Changes (2026-12-10 sweep)".
- **Code Unpacked, reading order (2026-12-10).** The same repo as #1. The homepage content
  in the repo says the walkthrough follows the change in a useful reading order, with
  focused code excerpts along the way
  ([homepage-content.md](https://github.com/sandoche/agentic-code-unpacked/blob/main/docs/homepage-content.md)).
  The walkthrough skill calls the same artifact a source-linked HTML code tour. The shared
  webhook example on that page is labeled illustrative, not a real pull request. Evidence:
  `vendor`. See "Changes (2026-12-10 sweep)".
- **Genesis Map, test reach (2026-11-25).** Local CLI and skill, open source (Apache 2.0 per X
  posts), 0 stars when fetched
  ([repo](https://github.com/GenesisAgentInfra/genesis)). It flags agent changes that are untested
  or risky. Author-reported, unverified, no methodology seen: Claude Code flagged 38% of untested
  changes with it vs 8% without
  ([poweredbymuse](https://x.com/poweredbymuse/status/2125370422225256857),
  [jayjayq8](https://x.com/jayjayq8/status/2125530667564097627)). Evidence: `vendor`. The flow map
  is #7. See "Changes (2026-11-25 sweep)".
- **code-walkthrough** orders callers before callees inside a theme. The shipped concerns row says
  callees first. This item walks entry points, then what they call. The compiler-or-parser caveat
  and the stars are on #6 and #7
  ([README](https://github.com/crisperity/code-walkthrough)). Evidence: `practitioner`.
- **Capy PR Guides, chapters (2026-12-14).** The same page as #21. Logical chapters, each
  with its diffs. Tests, the database migration, and generated files are grouped, and hidden
  until opened. Evidence: `vendor`. Signal weak. The post is on #21. See "Changes (2026-12-14
  sweep)".
- **Reading plan, Qodo (2026-11-19).** The same work package as #5. A reading plan says what
  needs close attention, what can be skimmed, and why. Evidence: `vendor`. No outcome data. See
  "Changes (2026-11-19 sweep)".
- **PR Atlas, code-flow order (2026-12-09).** The same tool as #18. Within each idea, files
  follow code flow: entry point, then handler, then storage, then test, not alphabetical.
  Evidence: single-author launch, weak (`vendor`). The 1 to 7 cap and the comparison test
  are on #18. See "Changes (2026-12-09 sweep)".

### 9. Two-depth background (newcomer vs. owner) — `proposed`, cost S, target HR
- **Idea:** split `background` into a *deep background* (collapsed when the git signals say the reader has history in
  these files) and a *narrow background* that is always open.
- **Sources:** Litt's prompt: "include a deep background for beginners (note that it can be skipped if the reader is
  already familiar), and then a more narrow background directly relevant to the change"
  ([gist](https://gist.github.com/geoffreylitt/a29df1b5f9865506e8952488eac3d524)). This is the earlier report's #10
  "familiarity-adaptive density", which hasn't shipped. HR always writes for a newcomer (`HR/SKILL.md` "Write for
  someone new to this code"). Evidence: `practitioner` + `measured-obs` (Bacchelli & Bird, via the earlier report).
  **Three modes, one skill (2026-12-02).** Chris Graffagnino's explain-diff, credited to Litt's skill, has
  three modes: `summary` (one screen for triage), `teach-me` (background, a running toy example, a guided code
  tour, and a 5-question quiz), and `expert` (no background; delta semantics, cross-file impact, and a ranked
  review-focus map) ([README](https://github.com/Chris-Graffagnino/explain-diff); GitHub API 2026-12-02: 28
  stars, 2 forks, MIT, created 2026-07-03). The reader picks the depth. This item would pick it from git
  signals. The README also separates stated intent (commit messages, PR description) from inferred intent,
  which is #5's source tag. One user post on 2026-12-02 ran `/explain-diff teach-me --html <commit>` and said
  skills like this are hard to evaluate quantitatively, which is #2's problem
  ([X](https://x.com/haruki_ai_k/status/2128108393550541300), X API 2026-12-02: 0 likes, 22 impressions).
  Evidence: `vendor`. The row does not move.
  **Code Tour tone pad (2026-11-16).** GitHub Copilot's Code Tour is in testing, "coming soon alongside
  our new GitHub 2.0 UI." Lichin Lin (Design Engineer at GitHub), 2026-11-13,
  [post](https://x.com/lichinlin/status/2121233913406214200). X `public_metrics` read 2026-11-16
  ~13:35 UTC: likes 351, bookmarks 103, reposts 19, quotes 13, replies 28, impressions 18,223. The
  post says review is the story behind the changes, turned into readable chapters and visual diagrams,
  with a way to tune how the story is told. A 56s demo was described by a video model. That
  description is secondhand: a gear opens "Adjust tone," a 2D pad, Technical to Plain by Brief to
  Detailed. "Brief · Plain" and Apply regenerated the tour, and the diagram. The chapters, the
  diagram, and "0/13 snippets" are on #11 and #2. One-post echo, no official GitHub announcement:
  [vqv.me](https://vqv.me/s/qp7zi/). Evidence: `vendor` + `engagement`. This is the strongest vendor
  evidence on this item so far. **Our own idea:** widen the two fixed depths to that two-axis
  re-render, still cost S. The pad sits beside the git-signal collapse. Quiz score stays the guard.
  **Beginner and familiar levels (2026-12-01).** explain-diff-html is working on separate beginner
  and familiar pages, still in progress. A reader new to the code needs the concepts. A reader who
  maintains it does not need a long introduction to an API they already know. The write-up and the
  stars are on #11. Evidence: `practitioner`. Quiz score stays the guard. This row stays here.
- **Add a level check, the gap `teach` users report most:** "There is no assessment step… It never did grilling to
  establish my starting point" (`teach` docs, [common questions](https://github.com/mattpocock/skills/blob/main/docs/productivity/teach.md); request
  [#725](https://github.com/mattpocock/skills/issues/725)). Collapse or open the deep background from (a) the git
  signals, (b) the learner records from #3, or (c) when neither exists, one optional question at the top ("new to this
  area?"). The community "teach pr" skill asks for a teaching level 1–4 up front
  ([#727](https://github.com/mattpocock/skills/issues/727)).
- **Getting-to-know (2026-11-24).** Catalan et al. on #5: expertise mismatch was a main reason engineers abandoned the explanations; their DC1 is an up-front "getting-to-know" step that asks the user's expertise and goals. [arXiv 2611.30894](https://arxiv.org/abs/2611.30894).
- **Tiered on demand, SAFE (2026-11-11).** Johnson et al.
  ([arXiv 2611.13041](https://arxiv.org/abs/2611.13041), published 2026-11-09T11:40:08Z) open a
  security finding with a one-sentence summary, then what, why, where, and how to fix, and put the
  deep dive behind a disclosure the reader opens. The predecessor rewrote the whole explanation at a
  chosen beginner, intermediate, or advanced depth. Within-subjects crossover, 24 participants, both
  builds. System Usability Scale 77.3 to 85.0 (p=.011). Trust moved +0.04. The interface and the agent
  changed together, so the gain is the bundle. The domain is security findings. Quiz score stays the
  guard. The grounding result is #11. Evidence: a within-subjects measurement. Not tagged
  `measured-RCT`. See "Changes (2026-11-11 sweep)".
- **New-to-you APIs (2026-12-03).** SmartLens, an IntelliJ plugin by Etemadi and Robles, attributes
  pending changes to the agent, the developer, or both, then uses git history
  ([arXiv 2611.34377](https://arxiv.org/abs/2611.34377)). Learn lists APIs, language features, and
  annotations the agent used that never appear in the developer's own commits. On 8 OSS repos with
  agent co-authored commits, agents introduced up to 253 such skills. Concrete signal for what is new
  to this reader: compute the APIs and idioms in the diff that are absent from the reader's own git
  history, and open the deep background only for those. Test: on a real agent-written PR in
  accelerate or limitless, list APIs in the diff absent from `git log --author=<reader> -p`, and
  check whether those are the spots the reader actually asks about. Evidence: preliminary tool paper,
  no user study. Medium-low. The familiarity term in the reading order is #8. See "Changes
  (2026-12-03 sweep)".
- **Caution from TARS** ([arXiv 2607.15948](https://arxiv.org/html/2607.15948v1)): an in-IDE agent profiles
  expertise and role and adapts explanation depth. Within-subjects, n=18, on Java snippets: 26% faster (mean 224.0s
  vs 304.08s; Mann-Whitney p=0.085, not significant) and no correctness difference (cosine similarity to a
  ground-truth docstring, 0.888 vs 0.886, p=0.18). Self-reported load was lower; the NASA-TLX tests in the results
  are against the scale midpoint in the TARS condition. Adapting depth may save time. It has not been shown to
  improve understanding. Keep this item at cost S, and keep quiz score as the guard. Evidence: `measured-RCT`
  (small, null on correctness).
- **Semantic outlines, XR (2026-11-19).** Zakharov et al., JetBrains Research. Eight of twelve
  developers tried an XR prototype that replaced viewed code with a short purpose description and
  reopened the source on demand. Descriptions helped as an overview and as a reminder. Comparing
  them with the source was hard.
  [arXiv 2611.24334](https://arxiv.org/abs/2611.24334). Exploratory qualitative, small, a headset.
  A minor note on two depths. The return to the code is #11. Not a reason to move this item. See
  "Changes (2026-11-19 sweep)".
- **Earned levels from `socratic-tutor` (2026-11-10).** The skill on #3 places each of 4–10 subskills at
  0–5 and raises a level only after demonstrated checks, including one unprompted recall. That is a level
  check with earned levels. The one optional "new to this area?" question stays the fallback when no map
  exists. White et al. (on #2) do not vary explanation depth, so they are not a source here.
- **Test:** time on top-of-page for owned vs. unfamiliar areas, with quiz score held constant. Quiz score is the
  guard: a faster top of the page with a lower quiz score fails.
- **Hierarchical documentation context (2026-11-18).** Notes only. Petrachini, de França, and Araújo
  vary the function, class, and module hierarchy visible to a model that is writing documentation.
  In silico. [arXiv 2611.18964](https://arxiv.org/abs/2611.18964). Submitted 13 Nov 2026. The arXiv
  comment says accepted and presented at SBQS 2026. Weak relevance to the newcomer-versus-owner
  split. The same pointer is on #3. No design change.
- **code-slowmo, plain-language check (2026-12-07).** precious112,
  [repo](https://github.com/precious112/code-slowmo). Show HN around 2026-12-01, as supplied. This
  session did not open a Hacker News item. The sweep brief said 0 stars. GitHub API at
  2026-12-07T13:34:23Z: `stargazers_count` 33, `forks_count` 2, MIT, created 2026-10-20.
  Vendor-style self-report, no user study. An agent skill builds one offline HTML explainer: a
  system map, a step-by-step timeline of one action, a line-by-line run of real code with changing
  values highlighted, and a couple of "guess what happens next" steps. The build's checker refuses a
  page with jargon, overlong steps, or unexplained code names. Every code name gets a hover
  explanation. That checker is a cheap lint for this item's newcomer depth. The predict-next steps
  are #1. The line-by-line run is #4 and #15. Explaining a repo from one question, not only a diff,
  is #3. Evidence: `vendor`, unverified. See "Changes (2026-12-07 sweep)".

### 10. Per-repo explanation rules file — `proposed`, cost S, target HR
- **Idea:** a repo-owned rules file the page must satisfy. Example: a migration must get a deploy note and a
  rollback note. `build --check` fails when a required note is missing.
- **Sources:** DiffNotes reads a `.diffnotes.yml` on the base branch before the agent writes notes. The post's
  example is "every migration needs a deploy note"
  ([DEV, 2026-11-01](https://dev.to/igorkasyanchuk/i-made-my-coding-agent-explain-its-own-pull-requests-j67),
  [repo](https://github.com/igorkasyanchuk/diffnotes), 3 stars per the GitHub API on 2026-11-02). The fail-closed
  `build --check` is ours; DiffNotes describes the agent reading the rules. See #5 for the rest of the tool.
  Evidence: `practitioner` (low engagement).
  **Atlas Review** reads a repo-owned `.atlas/review-policy.json` (the code also accepts `atlas-review.yml`).
  The file sets review depth per path (deep, structural, shallow, collapsed, skip). That is a cousin of
  this item's explanation rules, aimed at how hard a path is reviewed. 0 stars on 2026-11-10. The rest of
  the tool is on #6. Evidence: `vendor`.
- **Enji Guard (2026-12-04).** Cognitive Debt audit
  ([X](https://x.com/pu3an0v/status/2128823335354069320), 2 likes; `vendor`, unverified). The thread audits docs,
  code, tests, and pull-request history for whether product rules and the reasons behind them are
  written down and match the code, then the agent saves the rule and the reason next to the docs and
  adds a test. The opener was read on 2026-12-04. The audit steps are the account of the thread
  supplied with this sweep. Low signal. Notes only. See "Changes (2026-12-04 sweep)".
- **Why it helps:** HR already checks that claims match the diff. A rule makes a missing deploy or rollback note a
  build failure on the changes that need one.
- **Why it sits here:** effort is S because `build --check` already exists. The gain shows up on the PRs a rule
  names (migrations, config) and is absent otherwise, and the only evidence is one low-engagement tool. That puts
  it under #6–#9 and above the split advisor (#12).
- **Test:** on limitless PRs that touch migrations or config, a missing required note fails `build --check`, and a
  present note passes.

### 20. Fold an unedited move into one line — `proposed`, cost S, target HR
- **Idea:** Detect a block that moved and was not edited, and fold it into one line that links to
  the destination. A moved function whose body was edited shows the edited lines as real changes.
  An edited line stays unfolded. Use git's move detection (`git diff --color-moved=zebra` and
  `--color-moved-ws`), not a tree-sitter pass. #8 keeps the call-graph order and the test reach.
  This row is only the fold.
- **Sources:** John Diego, Trail v0.1.0, 2026-11-28.
  [write-up](https://dev.to/johndiego/ai-writes-code-faster-than-i-can-review-it-so-i-built-trail-4jha),
  [repo](https://github.com/John-Diego/trail). GitHub API on 2026-12-01: `stargazers_count` 0,
  `forks_count` 0, created 2026-11-25. The API license field was `NOASSERTION`. The write-up says
  Apache 2.0 with the Commons Clause. No X post was found for this sweep. On one pull request of
  29 files and 105 hunks, 273 lines were pure moves, and the walkthrough was 8 chapters. Those
  figures are the author's. The chapters are #8 and #11. Evidence: `vendor` (solo practitioner).
- **Capy, moved code (2026-12-14).** The same page as #21. Cut-and-pasted code shows where it
  moved, instead of a deletion beside an addition. A demo hunk is labeled "Moved from
  src/retry.ts". Evidence: `vendor`. Signal weak. The post is on #21. See "Changes (2026-12-14
  sweep)".
- **Why it helps:** A move is a large deletion beside a large addition, and the reader compares
  them by eye. HR's mechanical tier is path-based, so a relocated block still looks like logic.
  Folding the unedited move leaves the lines that actually changed.
- **Why it sits here:** Cost S, because the detector is already in git. The evidence is one author,
  one pull request, and 0 stars, so the row does not pass #1, #2, #5, #6, #18, or #9. #1 and #2
  stay first because the other rows are guesses without a measure. #5 and #6 have more sources,
  and #6 has a measured study. #18 is cost S with a stronger practitioner source. #9 is cost S
  with a measured result already on the row and with stronger vendor engagement. #10 is the
  nearest cost-S peer: one low-engagement tool, and a gain that shows up only on some pull
  requests. DiffNotes had 3 stars when it was cited. This repo has 0, so #20 sits under #10.
  It sits above #11. #11 checks that a claim has a line. This row takes unedited moved lines out
  of the reading, which is a smaller build (a git diff flag) and a direct saving on a refactor.
  #11 still applies on every page. This row applies when a block moved and was not edited. That
  narrower case is why it stays under #10, and why it is its own row rather than a reason to
  rebuild #8 first. #8 stays cost M, above this row, for the call graph and the test reach.
  Existing headings keep their numbers. #19 is the heading on open PR #35 and is not on `main`.
  The section is placed at this boundary, which is also the rank.
- **Test:** On a real refactor pull request in accelerate or limitless, run
  `git diff --color-moved=zebra` and `git diff --color-moved-ws`. Count the lines the page folds.
  An edited line that gets folded fails the test. The 273-line figure above is Trail's, from one
  pull request, and was not re-measured here.
- **Status:** `proposed`.
- **PR Atlas, mechanical noise (2026-12-09).** The same tool as #18. Lockfiles, renames,
  generated code, and the same one-line edit across many files are grouped so they can be
  skimmed together. That group sits beside this item's pure-move fold. Evidence:
  single-author launch, weak (`vendor`). See "Changes (2026-12-09 sweep)".

### 11. Grounded claims footer, and diagram steps that open the code — `proposed`, cost S–M, target HR
- **Idea:** on the explanation, show a footer that counts claims tied to a specific place in the code and claims
  that are not ("N grounded · M ungrounded"). Each diagram step opens the real `path:line`: the code at the
  explained commit, and what this pull request changed there. A step that does not resolve fails `build --check`.
  **explain-diff-html (2026-12-01).** Malav Shah, 2026-12-01. The repo is already a shipped peer,
  at 19 stars in the table below. GitHub API on 2026-12-01: `stargazers_count` 20, `forks_count` 9,
  MIT. The table row is unchanged. Open PRs edit it.
  [write-up](https://dev.to/malav2110/i-built-an-ai-tool-that-explains-pull-requests-the-hard-part-was-making-it-checkable-2fc1),
  [repo](https://github.com/malav2110/explain-diff-html). The first validator used grep, sed, and
  awk. It passed every sample. Pages built to break it then produced false passes and false fails.
  The replacement parses the HTML into a tree and queries the elements. The regression suite has
  one deliberately broken page per check: a short commit hash, a Markdown link without `?plain=1`,
  and a quiz that names an option by position. Each broken page fails only its own check, and one
  clean page passes all. Every `file:line` reference links to GitHub at the full commit hash,
  because a branch link drifts. A Markdown file needs `?plain=1` so the line anchor hits the source
  view. The link builder strips credentials (`x-access-token`) from the git remote and links only
  to github.com. Before that fix, 34 references across eight sample pages linked nowhere. When a
  page says it could not verify something, it names the public artifact (a pull request number, a
  branch, or a commit). It does not publish an unresolved question about a person's credit. The
  bundled validator also failed to load when a project's `package.json` said `"type": "commonjs"`.
  The fix gave the bundle its own module setting and a test that runs it inside a CommonJS project.
  The blind quiz-taker is #1. The six-run word counts are #2. Beginner and familiar levels are #9.
  Evidence: `practitioner`.
  **show-me (2026-12-01).** Read from the skill file. The smallest view that answers the question:
  pseudocode, a call tree, a component tree with state and the owning file, a shallow file tree,
  Mermaid, or a diff sketch. The sketch marks `+` and `-` on a component, a file, a call, or a
  branch of state, and the surrounding structure stays visible. The skill also says to write one
  HTML file when the point is a visual layout or is too dense for Mermaid, and to use one or a few
  of these views rather than all of them. The text forms are the cheap alternative to a rendered
  diagram on this row and on #7. Warp's post, which recommends the skill, is #7.
  [SKILL.md](https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md),
  [blog](https://www.humanlayer.com/blog/show-me-skill). Evidence: `vendor`.
  **Trail, hunk coverage (2026-12-01).** Every hunk is in exactly one chapter. A hunk the model did
  not place gets a chapter of its own, so the walkthrough can reorder the change and still show
  every hunk. The chapter order and the 8-chapter pull request are #8. The fold is #20. Open PR #47
  records Diff Broker's rule that every hunk must be covered. That sentence is not on `main`. Trail
  is a second source for the same coverage job, with the extra constraint that the hunk has one
  chapter. Evidence: `vendor`. See "Changes (2026-12-01 sweep)".
  **Theseus** writes an explicit Unknown into the change list. The homepage demo is "6 changes · 1
  unknown", and one entry is "Unknown: does the production Worker have the new secret bound?" The
  guides page says anything the check cannot confirm is flagged as an unknown
  ([home](https://theseus.dev/), [guides](https://theseus.dev/product/guides)). Evidence: `vendor`.
  **Our own idea,** from the pilot on #1: a confident explanation is weak evidence that a claim is
  grounded.
  Record, in one line, why this diagram type was chosen from signs in the code (something moves through states,
  work overlaps in time, parties exchange messages, there is a decision, or the schema changes). Mark steps that
  are new or changed in this pull request. Trace and Walk, numbering the steps to an ending and stepping through
  them, are optional controls on that diagram. Teaching the change before the findings is already shipped. This
  item does not redo it.
  **diagram-design (2026-11-25).** MIT skill for Claude Code, Codex, Cursor, and others
  ([repo](https://github.com/cathrynlavery/diagram-design),
  [site](https://diagramdesign.dev/)). One self-contained HTML+SVG file, 52 diagram types, and it
  can redraw Mermaid, draw.io, Excalidraw, and PlantUML. GitHub showed 72,340 stars on 2026-11-25.
  Evidence: `vendor` + `engagement` (stars). A possible renderer instead of Mermaid. Test whether
  sequence and architecture output stays linkable to `path:line`. See "Changes (2026-11-25 sweep)".
  **Co-Review inferred and unknown (2026-11-11).** The audit guide on #3 links each claim to code and
  tags a claim the agent could not verify as inferred or unknown
  ([workflows](https://sdsvn.github.io/co-review/docs/guides/workflows/)). Evidence: `vendor`. 9 stars.
  **SAFE must read the repo and the fired rule (2026-11-11).** The explanation is tied to the data
  flow the analyser reported. The same study as #9 left trust flat (+0.04). The abstract says
  grounding made the findings easier to understand rather than easier to believe. Triage accuracy was
  0.46 against 0.53 (p=.59). Time per finding, 5.1 against 4.7 minutes, was also indistinguishable
  (p=.21). The results section prints a 2.6 odds ratio for a better-quality remediation (95 percent CI
  0.93 to 7.09, p=.069). Correct proposals were 19 percent and 41 percent. The abstract prints the
  2.6 figure as the odds of a correct remediation. Evidence: within-subjects, security findings. Not
  tagged `measured-RCT`. The domain and that p-value keep the item where it is.
  **Archify change diagrams (2026-11-26).** The same skill as #7. Each view is one merged
  superset of before and after. Elements are marked added, modified, or removed. Removed
  elements are drawn as ghosts in place, and the layout does not move. The reference says
  "The code is the authority; the diagrams show what changed, where, and with what
  neighbours. They never grade the change." Diagrams can be attached to a GitHub pull
  request or a GitLab merge request. The CLI runs deterministic layout-verification gates.
  Stars and the X post are on #7. Evidence: `vendor`. See "Changes (2026-11-26 sweep)".
- **grsp, drop what fails (2026-12-16).** The same docs as #18. "Every reference the agent
  returns is checked against the worktree. What fails is dropped." "The agent never
  supplies code text." Evidence: `vendor`. No user numbers on the pages read. See
  "Changes (2026-12-16 sweep)".
- **tldraw MCP, a drawn flow (2026-12-16).**
  [@tldraw](https://x.com/tldraw/status/2132869306639859825), 2026-12-15. fxtwitter on
  2026-12-16: 22 likes, 10 bookmarks. "We asked an agent in Cursor to diagram the video
  processing flow in a codebase. First, it read the codebase. Then it drew 54 shapes on a
  tldraw canvas without leaving the chat, all using the tldraw MCP." Steve Ruiz, "Text is
  not enough", 30 Mar 2026
  ([blog](https://tldraw.dev/blog/text-is-not-enough)): "You can edit the canvas too—and
  the agent can see your changes." Evidence: `vendor`, weak. Old beside new is #21. See
  "Changes (2026-12-16 sweep)".
- **PR artifacts, where the page lives (2026-12-17).** The same launch as #22. The
  commit-pinned `file:line` links on this item stay here. explain-diff-html already links
  each reference at the full commit hash, because a branch link drifts. The Artifacts tab
  is where that page is published, and which commit the publication names. See "Changes
  (2026-12-17 sweep)".
- **Sources:** aictrl's explanation card, which keeps reviewer notes last and counts grounded against ungrounded
  claims ([blog, 2026-10-22](https://aictrl.dev/blog/understand-a-pull-request-before-you-review-it),
  [docs](https://aictrl.dev/docs/pr-explanations)). Evidence: `vendor`.
  **PR Lens** opens the diff from a step in an animated architecture or data-flow diagram
  ([site](https://prlens.dev/)). The star count and the posts are on #7. Evidence: `vendor`.
  **Glimpse, the model picks the view (2026-12-03).** The same tool as #7. The agent writes a short
  view spec naming components and data sources. Local analyzers compute the data, and a browser
  viewer renders dependency maps, churn-versus-complexity hotspots, working-tree diffs with blast
  radius, and guided file views ([repo](https://github.com/svailla4/glimpse)). The model picks the
  view. Deterministic code computes the data. The model never hand-draws the diagram or relays the
  data, so diagram facts cannot be hallucinated.
  Source-available (FSL-1.1-ALv2). Self-described as early, macOS and Chromium only. First-party
  claims only. Evidence: `vendor`, unverified, low. See "Changes (2026-12-03 sweep)".
  **AdversaryPR, findings on the flowchart (2026-12-15).** Curt P, DEV, 2026-12-13
  ([post](https://dev.to/adversary/your-team-now-opens-prs-faster-than-it-can-read-them-59ci),
  [repo](https://github.com/bugsworthai/adversary),
  [sample](https://adversarypr.com/sample)). The author says he works on it, and that he has
  no measured data on speed or learning. The post is marked AI-assisted. A flowchart of how
  the changed code works, with each finding pinned to the step where it happens. On the
  sample, a badge on a step jumps to the finding, and the finding cites a file and a line.
  The sample is a made-up pull request. Evidence: `vendor`, self-built, weak. Animated maps
  are #15 and #7. Paths are #21. The coverage estimate and the reading habits are #8.
  Comments that ship a fix as a GitHub suggested change, and approve-before-post, are handed
  to Code Review Research Bot. See "Changes (2026-12-15 sweep)".
  **DeeplyClear, the tour ends in a question (2026-12-15).**
  [page](https://www.deeplyclear.com/use-cases/understand-ai-generated-code). Vendor page.
  Claims were not checked against a run. The Clarity Tour walks an animated mind map and ends
  on the part to inspect. In the checkout-retry example, that part is the provider's
  idempotency contract. The page says the map "gives you a focused question to take back to
  the code." The prompt asks for file paths, and for assumptions marked apart from verified
  facts. The page does not show a step opening a line in a repository. Evidence: `vendor`,
  weak. The animation is #15. See "Changes (2026-12-15 sweep)".
  **Graphify** tags each edge `EXTRACTED` or `INFERRED`, and the hosted wiki has a "How we know" panel that
  links a claim to the source files it was written from. The wiki is rebuilt with each index
  ([post, 2026-10-14](https://graphify.com/blog/auto-generated-codebase-wiki)). GitHub API at
  2026-11-06T13:57:28Z: `stargazers_count` 143301 (brief said 143299), `forks_count` 13705
  ([repo](https://github.com/Graphify-Labs/graphify)). X `public_metrics`
  from the 2026-11-06 brief, not re-read this session:
  [stewy0x](https://x.com/stewy0x/status/2118329037852479886) 10 likes, 7 bookmarks, 383 impressions, 0 replies;
  [Kuzoxbt](https://x.com/Kuzoxbt/status/2118439070703730858) 22 likes, 15 bookmarks, 934 impressions, 3 replies,
  2 reposts; [BangDropID](https://x.com/BangDropID/status/2118380320114552923) 6 likes, 3 bookmarks,
  216 impressions; [mchulet](https://x.com/mchulet/status/2118347490596712702) 3 likes, 4 bookmarks,
  352 impressions; [dextune](https://x.com/dextune/status/2118694891685331436) 1 like, 0 bookmarks,
  84 impressions. Evidence: `vendor` + `engagement`.
- **Understand-Anything v2.9.8 (2026-11-23).** Clicking a code-lesson section highlights its
  source lines. The lessons are on #3. Evidence: `vendor`.
- **Tracetoon, a receipt on every sentence (2026-12-11).** The same tool as #5.
  "Every sentence has a receipt." Every fact traces back to a hunk and a session line. The
  model never gets to type "all tests pass". The README says it never says that unless a run
  showed it, and a run that passed before the last edits is described that way. A fact the
  logs did not capture is reported as "not captured". Building the graph and the brief is
  0 tokens, a deterministic step. Vendor self-report, 61 real PRs from 12 repositories:
  blind picks 72-9 (Claude Code, Opus 5.5) and 111-19 (Codex, Sol 6.1) over the same agent
  writing alone. A pick counts only when two judges each read both orders and agree.
  Judge-flagged factual errors per PR: 0.16 vs 0.32 on Opus, and 0.15 vs 0.18 on Sol. The
  page says those same 61 PRs were used to tune the tool and to evaluate it, with no
  separate held-out set. On the graph-versus-no-graph table, Codex confirmed errors were
  0.33 vs 0.16 per PR, and the page says that fails its own error margin. The earlier 5-PR
  report: the graph beat Tracetoon's own no-graph
  workflow 18-1 (6 ties) on Claude and 12-1 (12 ties) on Codex, at 59% and 65% of the token
  cost ([report](https://tracetoon.ai/evidence-graph.html)). Evidence: `vendor`,
  self-reported. fxtwitter at 2026-12-11T13:35:59Z: 6 likes, 671 views. Low engagement.
  The #5 test also counts any claim with no receipt. See "Changes (2026-12-11 sweep)".
- **Why it helps:** the precision check already rejects a claim that does not match the diff. It does not show the
  reader how many claims were left untied. A diagram the reader cannot open at a line cannot be checked.
- **Why it sits here:** the footer and the step links apply to every page, and both sit on checks HR already runs.
  The evidence is still vendor material (aictrl's docs, PR Lens, and Graphify's edge labels and "How we know"
  panel), so it stays under #6 through #10 and above the split advisor (#12).
- **Caution, diagrams beside the code (2026-11-24).** Catalan et al., section 4.3, the paper on
  #5. Fewer participants wanted visualizations for the source code (8.3%) than for the prose
  parts (19.4%). "Adding it (visualizations) to code would just be bloat". Diagrams should sit
  beside the code, not replace it. Evidence: paper (qualitative, n=36, no controlled task
  measure).
- **Test:** on 5 PRs, the footer counts match a hand count of claims, and every diagram step opens a line
  `build --check` can resolve. A step with no line fails the check.
- **poteto-mode, evidence outside the body (2026-12-14).** The same talk as #12. Evidence logs
  and long tables stay out of the 40-line body and are linked from it. The heading order is
  #19. The cite is
  [worker.md](https://github.com/cursor/plugins/blob/c6a1d76/pstack/skills/poteto-mode/worker.md#L10)
  (the order is that line; the evidence-log rule is the next line). Evidence: `practitioner`.
  See "Changes (2026-12-14 sweep)".
- **Infrascene, claims tied to code (2026-12-14).** The same pages as #3. "Every claim tied to
  its code", and a step opens the lines behind it. Evidence: `vendor`, unverified claims. See
  "Changes (2026-12-14 sweep)".
- **Back to the code, XR outlines (2026-11-19).** The same study as #9. A stated requirement is
  straightforward inspection of the original code, and manual input reopened it. One click from a
  summary back to the code. Exploratory qualitative. See "Changes (2026-11-19 sweep)".
- **Code Tour diagram (2026-11-16).** Secondhand, from the same demo as #9. A diagram, "How the
  changes fit together," uses the chapters as nodes. Edges are typed, including "verified by",
  "state consumed by", and "busy/exit logic coordinates with", and they expand. A chapter chip such
  as `src/components/WorkspaceDiffSingleView.tsx` lines 28–29 has the tooltip "Open in Diff" and
  jumps to that line. That is a diagram step that opens the code. The numbered chapters are a peer
  of the shipped reading order and of grouping. Those table rows are unchanged. Wattenberger's prompt
  on #14 asks for diagrams from several perspectives. Evidence: `vendor` for the post. The UI lines
  are secondhand.
- **Pinned snippets, ship-signal (2026-11-18).** [Pull request #3](https://github.com/SuchintK/ship-signal/pull/3),
  merged 2026-11-18T10:49:42Z, adds `scripts/walkthrough.py` with `snippet`, `refresh`, and `check`
  for offline pull-request walkthrough HTML. Snippets are read from committed git blobs and pinned
  to their source SHA. `refresh` shows a diff before it writes. It refuses ambiguous or changed
  snippet boundaries unless unique anchors resolve them. `check` validates exact excerpts, captions,
  source and base ancestry, links, and anchors, and the pull request says that check runs in CI. It
  validates 31 source excerpts and 84 links across pull requests #1 and #2.
  [post](https://x.com/smirf_05/status/2123003554109833495) credits @mattpocockuk's `/retro` skill
  (2 likes; not re-counted). Evidence: `practitioner`, plus weak `engagement`. **Our own idea:**
  HR's `build --check` could verify that every code block matches the blob at its recorded SHA.

- **Diff Broker verifier (2026-11-30).** "A separate verifier pass must support every claim in the
  walkthrough and the quiz, and every hunk must be covered." "A model that retypes code can invent
  it. Walkthroughs should pull snippets from the source with tools, so the code you read is the
  code in the pull request." [site](https://diff.broker/). Rationale, pointers only: Geoffrey
  Litt, "Understanding is the new bottleneck"; Margaret-Anne Storey, "Cognitive debt" (the page
  also names Simon Willison on cognitive debt); Andy Matuschak, "Why books don't work" (the page
  also names Quantum Country). This sweep does not summarize those pieces. #19 is not a heading on
  `main`. Evidence: `vendor`. The quiz is #1. See "Changes (2026-11-30 sweep)".
- Before and after per entry point, with each step citing the base and the head, is #21.
- **Code Visualizer, compiler not a model (2026-12-10).** The same post as #21. The post says
  the pictures do not come from a model. The visualizer reads the Java with the compiler
  built into Codename One, so the flowcharts, call graphs, and rankings are computed, and
  they are the same every time the window opens. The agent explains what the tool measured.
  It cannot invent a call, because it is not the one drawing the graph. Selecting a box
  scrolls to the line. Evidence: `vendor`. See "Changes (2026-12-10 sweep)".
- **legibify, claims then a checked render (2026-12-07).** The same skill as #19. Every claim traces
  to `file:line`. Observations stay apart from hypotheses. The explainer ends with what still needs
  verification. The agent writes a JSON model, and `build.mjs` does not build it unless validation
  reports 0 errors and 0 warnings. That is the same pattern as the Glimpse note above: the model
  writes a spec, and a deterministic check renders it. Evidence: `vendor`, unverified. See "Changes
  (2026-12-07 sweep)".
- **Productive Friction, follow the links (2026-12-09).** The same essay as #1. "Examine
  Supporting Evidence": an answer must link to its source, and the reader follows the links.
  The essay's example anchors each claim to a file and a line. Supports the grounded-claims
  footer. Evidence: `practitioner` (educator essay, classroom anecdotes, no controlled
  numbers). See "Changes (2026-12-09 sweep)".
- **A drawn map is a claim (2026-12-09).** The same post as #7
  ([X](https://x.com/Phantomstone2/status/2130533751801496059), 5 likes when checked).
  Compute the edges from real imports. The model only labels them. Low evidence. See
  "Changes (2026-12-09 sweep)".

### 12. Split and size advisor — `proposed`, cost S–M, target HR
- **Idea:** when the concerns show more than one independent cluster, or the estimated reading time is more than one
  sitting, say so at the top and propose the split. Flag it when the concerns cover more than the brief claims.
- **Sources:** the earlier report's #8 (Barnett, Baum 2019, Paul). It hasn't shipped: no split or size advice in
  `HR/scripts/human-review.mjs`. Evidence: `measured-RCT` / `measured-obs` via the earlier report.
  Dyff's README says its walkthrough tells the reviewer what to read first and what to skip on a large diff
  ([repo](https://github.com/dyffs/dyff), 0 stars per the GitHub API on 2026-11-02;
  [site](https://www.dyff.sh/), which did not load on 2026-11-02). The README does not describe a 34-file PR grouped
  into 4-5 dependency-order stages, so that claim stays unchecked. Not enough to move this item. The symbol-search
  half is noted on #7. Evidence for Dyff: `vendor`.
  **Archify materiality (2026-11-26).** The same skill as #7. Preflight computes materiality
  from changed files, changed lines, and path classes, and only offers diagrams for a
  material diff. A small schema or migration change still qualifies. Stars are on #7. Evidence:
  `vendor`. A size gate for those diagrams. See "Changes (2026-11-26 sweep)".
  **gavel (2026-11-16).** The same tool as #5 groups a large change by purpose. Each part has its own
  tab and its own brief. A refactor can come before the behavior that depends on it. That is this
  advisor's split, ordered by purpose. Stars and the write-up are on #5. Evidence: `vendor`. The
  "Start here" tour with Next links is the shipped reading order. Per-part Approve and Reject are
  handed off.
- **Test:** on 10 past limitless PRs, does the advisor's split match what Matt would split?
- **Review-sized changes (2026-11-19).** The grey-literature review on #1 lists review-sized
  changes, and PR-size thresholds so a change stays reviewable, as a comprehension gate.
  Evidence: `practitioner`. See "Changes (2026-11-19 sweep)".
- **gh stack, how the split ships (2026-12-14).** Takeshi Kano (@tonkotsuboy_com), Ubie, Staff
  Product Engineer. Zennfes Autumn 2026, 2026-12-12.
  "Claude Codeが作る大量のPRを人間が理解しレビューするための試行錯誤".
  [Deck](https://speakerdeck.com/tonkotsuboy_com/index-024f6081-d8bb-42a4-9b5c-49b2815a5868).
  [Post](https://x.com/tonkotsuboy_com/status/2132270067585065029), 45 likes, 40 bookmarks,
  supplied with this sweep. Split by concern and stack the parts with `gh stack`. The
  github/gh-stack skill teaches the agent. Demo
  [kano-portfolio#480](https://github.com/tonkotsuboy/kano-portfolio/pull/480). Write-up
  [Zenn](https://zenn.dev/ubie_dev/articles/gh-stack-introduction). How the split this item
  proposes gets shipped. Evidence: `practitioner`, a talk with demo pull requests. The body
  order is #19 and #11. UI shots are #15 and #21. See "Changes (2026-12-14 sweep)".

### 13. "Who to ask" for the area — `proposed`, cost S, target HR + #3
- **Idea:** one visible line naming the two or three people with the most recent commits to the slice or changed files,
  computed by `collect` from git (HR already computes ownership for its signals). It sits beside "What I need from
  you" or at the end of a lesson. It's a fact, never a judgment.
- **Sources:** `teach`'s "Acquiring Wisdom" section: answer, then "delegate to a **community**" where the learner can
  test their skills ([SKILL.md](https://github.com/mattpocock/skills/blob/main/skills/productivity/teach/SKILL.md)). For a repo, the community is the code's owners. Onboarding
  skills check the same thing (`git shortlog -sn --since="1 year ago"` "who knows the code",
  [claudeskills.page](https://claudeskills.page/skills/workflow/codebase-onboarding/)). Evidence: `practitioner`.
  **Git-history familiarity (2026-12-03).** SmartLens estimates how much of a file the developer
  wrote, from that developer's own commits
  ([arXiv 2611.34377](https://arxiv.org/abs/2611.34377)). The same git-history familiarity data.
  Evidence: preliminary tool paper, no user study. Medium-low. Learn is on #9. The reading-order
  term is on #8. See "Changes (2026-12-03 sweep)".
- **Note:** HR's privacy rules already say signals name contributors, so check before sharing (`HR/SKILL.md`
  "Security and privacy").
- **Test:** for 10 pages, ask Matt whether the named people are the ones he would ask.

## Changes (2026-11-19 sweep)

This section sits before the 2026-11-17 changelog, after item #13. Open PR #31 inserts its
changelog after that 2026-11-17 section and before the second `## A. Ranked`, appends to the ends
of #1, #2, #3, #5, #9, and #11, and adds a pointer after the 2026-11-13 sweep line. Those lines
are left alone. Dated sub-notes on #1, #5, and #9 sit above the paragraphs that diff appends
after. The #11 sub-note sits above the 2026-11-16 Code Tour bullet, whose last lines that diff
appends after. #2's sub-note sits above "Why it helps". #8, #12, and #16 are not in that diff.
The hand-off bullets are at the end of the hand-off list. Other open pull requests do not edit
this file. Rank unchanged. No new numbered item. Status stays `proposed`. This branch is cut from
`main` and does not copy PR #31. Notes:
[`notes/sweep-2026-11-19.md`](notes/sweep-2026-11-19.md).

- #2 and #1. Oertel, Klünder, and Hebig, "The Comprehension Gap in LLM-Assisted Software
  Development: An Experiment."
  [arXiv 2611.24216](https://arxiv.org/abs/2611.24216), published 2026-11-18T10:55:37Z. Oertel and
  Hebig, University of Rostock. Klünder, University of Applied Sciences | FHDW Hannover. Crossover
  plus interviews. 35 participants (students, academic personnel, software developers), each meeting
  three Java tasks: self, llm chat (locally hosted Q8_0 Qwen3-32B, thinking disabled), and unseen.
  Comprehension is finding mutations the experimenter injected. Four for self and llm, five for
  unseen. Semantic errors and runtime exceptions only. Raw share found: 88.5% self, 80% llm, 66.9%
  unseen. Raw seconds per mutation: 37.1, 60.4, 108.5. The model's marginal means are 32.5 s, 41.6 s,
  and 87.2 s. Time until submit was 2 min 3 s self and 2 min 33 s llm, which is the abstract's
  20%. The model separately reports a 21.7% reduction in seconds per mutation for self versus llm
  (p=0.043). Solution-comprehension rating predicted seconds per mutation (p=0.041;
  one step reduced it by 19.6%). Programming time averaged 14 min 31 s with the LLM and 24 min 41 s
  without (91.3% higher without it, p<0.001). High reliance on generated lines, and prompts
  copied from the task, went with slower finding. Participants were not in separate groups, so this is not tagged `measured-RCT`.
  The authors say the task may measure recall. The tool is a chat, not an agent. On #2, outside
  evidence that planted-defect finding separates self-written, chat-generated, and unseen code.
  **Our own idea** for the test: on one accelerate PR, plant 3-4 semantic mutations in the
  agent-written hunks after the HR page is read, and log seconds-per-mutation and share found, with
  vs. without the HR page. On #1, the reliance result supports active questioning over a passive
  summary.
- #11 and #9. Zakharov et al., JetBrains Research, "Exploring multimodal AI–XR interactions for
  software development."
  [arXiv 2611.24334](https://arxiv.org/abs/2611.24334), published 2026-11-18T12:36:29Z. Submitted to
  HIMAS 2027, co-located with ACM IUI 2027. 13 expert interviews, then two XR prototypes with 12
  professional developers. Four tried code that faded to become invisible after it was looked at.
  Eight tried viewed sections replaced by a short purpose description. Head direction helped
  determine when to offer the change. Manual input applied it and reopened the source. A demo with
  seven researchers. Descriptions gave an overview and a reminder.
  Comparing them with the source was hard. Requirements: summaries easy to recognize and reach,
  straightforward inspection of the original code, familiar navigation and editing. Exploratory
  qualitative, small, a headset. Minor notes only. #11: one click from a summary back to the code.
  #9: two depths. Does not move either item.
- #5, #8, and #16. Qodo Agent Session Review (Research Preview), Nastasha Casale, 18 November 2026,
  with Auto Approval Workflows (Beta).
  [blog](https://www.qodo.ai/blog/introducing-auto-approval-workflows-and-agent-session-review/).
  The `/qodo-agent-session-review` skill gathers every PR the agent created in a session, across
  repositories, plus the decisions behind them, and opens one work package on the builder's machine.
  The package lists deviations from the plan, including work nobody asked for; a reading plan (what
  to read closely, what to skim, and why) with merge order and where the PRs interact; and risks
  tied to evidence, with gaps left explicit. The blog's example: the plan said re-run review when
  the code changes, and the build also re-runs review when a settings value changes. Every check
  passes, and no single diff points to it. Evidence: `vendor`. No outcome data. X, supplied for this
  sweep and not re-counted:
  [@QodoAI](https://x.com/QodoAI/status/2123054786971152475), 13 likes, 2 bookmarks, 2 reposts,
  4 replies, 632 impressions. On #5, a plan-versus-build deviation list.
  **Our own idea** for the test: on one limitless run that produced 2+ PRs, have HR emit that list
  from the session transcript and count how many entries Matt confirms as real deviations. On #8,
  the reading plan. On #16, one page for the whole multi-PR session. Auto-approval is in the
  hand-off list, not here.
- #1, #12, and #5. Tavantzis et al., "Cognitive Debt in the GenAI Era."
  [arXiv 2610.37888](https://arxiv.org/abs/2610.37888), published 2026-10-27T19:27:21Z. Comment:
  12 pages, 3 figures, manuscript under review at ICSE-SEIP. Outside the window. Not cited here
  before this pass. Grey literature, 76 sources. Practices include design rationale, review-sized
  changes, comprehension gates, and knowledge-sharing rituals. "Comprehension Gate practices require
  developers to demonstrate understanding of AI-generated code before accepting or merging it."
  Practitioners suggest explaining unfamiliar code, video walkthroughs (GR3), or a quiz (GR10). The
  team-lead recommendation: PR-size thresholds and decision documents for non-trivial AI changes.
  Evidence: `practitioner`. On #1, the quiz as a gate. On #12, review-sized changes. On #5, decision
  documents.
- Hand-off: Qodo Auto Approval Workflows (same blog), and Gao, "When Passing Checks Do Not
  Establish Completion"
  ([arXiv 2611.22835](https://arxiv.org/abs/2611.22835), published 2026-11-17T14:17:43Z). The
  partnered X article is in the hand-off bullet. Neither is a ranked item.
- Rank: unchanged. The comprehension-gap result belongs on #2, which is already the measurement
  row. It does not clearly move #2 above the quiz: small Java tasks, a chat, and the authors say
  the metric may be recall. No new numbered item. Status stays `proposed`.

## Changes (2026-11-17 sweep)

This section sits between #13 and #14. Open PRs #13, #17, #19, #21, #23, #25, and #27 each add a
changelog at another `##` boundary: before Hand off, before the draft changelogs, before Rejected,
and after Rejected. Those hunks include the lines around those headings. The lines around ### 14
are in none of them. The second `## A. Ranked` below keeps #14–#17 in the ranked list. The draft
header, the notes list, and the ranked item bodies are unchanged. Notes:
[`notes/sweep-2026-11-17.md`](notes/sweep-2026-11-17.md).

- #5 Decision log. DeltaDB, from Zed / Delta, is the strongest built version of line-to-conversation
  provenance so far. A peer of Entire and DiffNotes, already cited.
  [delta.dev/deltadb](https://delta.dev/deltadb). The page says "The version control system that
  records every edit with the conversation behind it." Each edit, a person's or an agent's, is a
  delta with an author and a base version. Messages and comments are deltas in the same history, so
  "From the code, you can get back to the conversation behind it." Rewind to any message. Teammates
  can read the conversation and comment before commit. Git stays for commits and pull requests.
  Built on CRDTs. Evidence: `vendor` + `engagement`.
  [2026-11-13](https://x.com/zeddotdev/status/2121317002803589376): likes 207, bookmarks 34,
  reposts 3, impressions 8,636.
  [2026-11-16](https://x.com/zeddotdev/status/2122445554865070376): likes 338, bookmarks 444,
  reposts 5, replies 10, impressions 69,940. Bookmarks are above likes. The post links DeltaDB and
  quotes the comprehension-debt post on #2.
  [2026-11-14](https://x.com/zeddotdev/status/2121650009158435324): likes 70, bookmarks 26.
  "Agent archaeology": piecing together why a teammate and their agent wrote code a certain way.
  Talk by Richard Feldman: [YouTube](https://www.youtube.com/watch?v=Enn9dVrRXAo).
  Pushback in replies, low engagement:
  [kalminium](https://x.com/kalminium/status/2122598441977339944) ("It's not about keeping track of
  what changed", 2 likes) and
  [atticus_indica](https://x.com/atticus_indica/status/2122659443913699436) (0 likes). Provenance is
  not comprehension. That is the open question.
  **Our own idea** for the test: on one accelerate PR authored in a Claude Code session, have HR
  map each hunk to the transcript turn that produced it and count how many decision entries get a
  real source instead of "not stated". Cost unchanged. The item body is unchanged.
- #6 "Ask about this". Per-span thread attribution is the lookup this item needs: a line to the
  conversation that wrote it. The 2026-11-13 Zed post: "Attribution doesn't stop at the line. Turn
  on highlights to see which threads and commits wrote each part of it." The item body is unchanged.
- #2 Measure it. The comprehension-debt post is engagement-only demand for a team-level "how much
  can we still explain" number.
  [post](https://x.com/Prayag12B/status/2122350982705119490) (2026-11-16): likes 1,283, bookmarks
  360, reposts 114, quotes 37, replies 222, impressions 171,444. The claim is that after the agent
  builds a feature and the PR merges, the developer "only understands 30% of what was actually
  changed", and that teams should "measure not just how quickly they ship, but how much of their
  codebase they can still explain". The 30% is the author's illustration, not a measurement.
  Evidence: `engagement` only. **Our own idea:** roll #1 quiz scores up per area or directory over
  time. No cost change. The item body is unchanged.
- Hand-off: Newman, Bird, Butler, Murphy-Hill, "Level Up! AI-Driven Challenges and Adaptations to
  Code Review Practices" ([arXiv 2611.18939](https://arxiv.org/abs/2611.18939)). 24 interviews,
  survey n=2,590 at a large company. The bullet is in the hand-off list.
- Rank: unchanged. Vendor and engagement evidence does not move rows above measured ones.

## Changes (2026-11-18 sweep)

This section sits after the 2026-11-17 changelog and before the second `## A. Ranked`.
Code-understanding sweep pull requests #13, #17, #19, #21, #23, #25, #27, and #29 are merged.
Open pull requests are code-review sweeps and do not edit this file. Rank unchanged. No new
numbered item. Notes:
[`notes/sweep-2026-11-18.md`](notes/sweep-2026-11-18.md).

- #3 teach-code, and #1 quiz. [rederive](https://github.com/EricJujianZou/rederive),
  [site](https://ericzou.dev/rederive/). MIT. `npx skills add EricJujianZou/rederive`. Created
  2026-10-19. GitHub API on 2026-11-18: 1,046 stars. The site badge showed 1,025★. It states the
  problem a part of the code solves, adds constraints one at a time, and names the pattern only
  once you reach the design (a middleware chain, in the FAQ). The map is 5 to 10 problems in build
  order (`.rederive/map.md`). Stuck hints narrow the approaches. The struggle log is
  `.rederive/log.md`, and `.rederive/` is in the local git exclude. The background agent reads the
  code, the imports, and the commits where the design changed. The FAQ says it reads diffs and
  does not trust commit messages. X counts as read from the X API on 2026-11-18 ~13:35 UTC, not
  re-counted:
  [vintcessun](https://x.com/vintcessun/status/2121869821575078201) 21 likes, 13 bookmarks,
  21 replies;
  [fngly343149](https://x.com/fngly343149/status/2122540806925844634) 4 likes.
  Evidence: `practitioner` + `engagement` (stars). No outcome data. On #3, a possible derive mode:
  problems in build order, constraint-by-constraint hints, and the struggle log as the learner
  profile. **Our own idea** for the test: run `/rederive` and teach-code v1 on the same area of
  accelerate, then compare how well the reader can explain the design a day later. On #1, the
  open-ended generative counterpart to the multiple-choice questions.
- #1 quiz. Code Bearings, Michael Pellegrin, 4 November 2026.
  [post](https://mdpellegrin.com/blog/2026-11-04-code-bearings/). A local browser viewer for a
  prepared quiz about a repository or a committed change. Questions are about relationships and
  behavior. Source excerpts, with filenames and original line numbers, stay hidden until the
  reveal. An "I'm not sure" option. One person can share the browser during a team call.
  Evidence: `practitioner`. Support for reveal-gated source evidence and the "I'm not sure" option.
- #11 grounded claims. [ship-signal pull request #3](https://github.com/SuchintK/ship-signal/pull/3),
  merged 2026-11-18T10:49:42Z. `scripts/walkthrough.py` has `snippet`, `refresh`, and `check` for
  offline walkthrough HTML. Snippets come from committed git blobs and are pinned to their source
  SHA. `refresh` shows a diff before it writes, and refuses ambiguous or changed boundaries unless
  unique anchors resolve them. `check` validates exact excerpts, captions, source and base
  ancestry, links, and anchors, in CI. The pull request says 31 source excerpts and 84 links
  across pull requests #1 and #2.
  [post](https://x.com/smirf_05/status/2123003554109833495) credits Matt Pocock's `/retro` skill
  (2 likes, weak; not re-counted). Evidence: `practitioner`. **Our own idea:** HR's `build --check`
  could verify that every code block matches the blob at its recorded SHA.
- #5 decision log. Nevo, Raz, and Yorav,
  [arXiv 2511.03549](https://arxiv.org/abs/2511.03549), v1 on 5 Nov 2025. Ground LLM explanations
  in pull request descriptions, issues and discussions, and commit messages. Extract, explain,
  validate. A tool and an MCP server. A small user study. Research support for drawing the "why"
  from those artifacts when there is no agent session. Not cited in these notes before this pass.
- #9 and #3, notes only. Petrachini, de França, and Araújo,
  [arXiv 2611.18964](https://arxiv.org/abs/2611.18964), v1 on 13 Nov 2026. In silico. Varies the
  function, class, and module hierarchy the model sees when it writes documentation. The arXiv
  comment says SBQS 2026. Weak relevance to #9 and to #3's background. No design change.
- #2, notes only. [Dan Vega](https://x.com/therealdanvega/status/2122774329951768813): 93 likes,
  9 bookmarks, not re-counted. "if I can't explain the diff, or don't have verifications and gates
  I trust. I don't merge it," on "comprehension debt." Evidence: `engagement`.
- Rank: unchanged. No new numbered item.

## A. Ranked

### 14. Explain the core change from two or three angles — `proposed`, cost S, target HR + #3
- **Idea:** for the core of a change, give two or three short explanations, each from one angle: what it does,
  which concept it relies on, and why it exists.
- **Sources:** Bernstein et al. randomized 971 first-year students to three diverse LLM explanations (each
  emphasizing a different aspect; the paper's examples are function, concept, and goal) or three generic
  explanations. Open-ended accuracy was about 7.7% higher with the diverse set. Multiple-choice accuracy was
  already high (>87%) and did not differ. The open-ended difference was not significant after Bonferroni
  (z=2.15, p=0.095). The abstract reports no difference in perceived cognitive load
  ([arXiv 2606.28882](https://arxiv.org/abs/2606.28882)). Evidence: `measured-RCT` (education, weak).
  A practitioner guide adds a fourth beat the three angles do not name: what the change deliberately does not
  address. The guide says that beat is the one that gets cut, and that a change described only by what it fixes
  cannot be built on safely. Worked on Vite pull request #23387
  ([Scrimba, 2026-09-10](https://scrimba.com/articles/how-to-explain-a-pull-request-to-your-team-2026/)).
  Evidence: `practitioner`. One short non-goals line on the background. Not a fourth full explanation, and not a
  new item. The same guide's warning that video cannot be grepped or linked at a sentence is noted on the
  narrated modality below.
  **Wattenberger (2026-11-16).** Amelia Wattenberger (design, AI, tools for thought; previously R&D at
  GitHub Next), 2026-11-14.
  [post](https://x.com/Wattenberger/status/2121640552458281016). X `public_metrics` read 2026-11-16
  ~13:35 UTC: likes 122, bookmarks 170, reposts 6, replies 9, impressions 9,107. Bookmarks are above
  likes. The prompt: "walk me through how this works from different perspectives. keep it high level
  and be liberal with diagrams." Evidence: `practitioner` + `engagement`. The diagrams are #11. A #3
  lesson can run the same prompt.
- **Why it helps:** one true paragraph can still miss the angle the reader needed. Two or three angles are a small
  addition to the background block and to a #3 lesson. The non-goals line says what a later reader must not treat
  as an oversight.
- **Why it sits here:** the effect did not clear a multiple-comparison correction, and the setting is an intro
  programming course. Cheap to try, and below "Who to ask" (#13), which has a clearer mechanism.
- **Test:** alternate PRs with and without the extra angles and compare quiz score.
- **Wattenberger prompt, our own idea for the test (2026-11-16).** Run the prompt above verbatim
  against the current human-review page, on one real accelerate or limitless pull request, and score
  both with the #1 quiz.

### 19. Attention and risk as two axes, with a five-minute path and a per-section unproven list — `proposed`, cost S, target HR
- **Idea:** On each section (a concern, or a focus stop), store two fields that stay separate.
  Attention is how hard to look: `skim`, `review`, or `scrutinize`. Risk is how bad if that
  section is wrong: `low`, `medium`, or `high`. A section can be important to follow and still
  low risk, or short and high risk. Do not fold them into one importance score, and do not
  build the five-minute path by risk alone. Name a critical path of two or three sections for
  a reader who has five minutes. That path can include a high-attention, low-risk section when
  the rest of the page does not make sense without it. `focus` stays the longer list, three to
  six stops. The critical path is the first cut of it, chosen with both axes. Add one visible
  line for the author's own certainty (`low`, `medium`, or `high`), separate from the held-back
  `risk.why`. On each section, an unproven list of what the author did not verify: two bullets
  at most, visible with the section. A blank list is allowed. This item does not add a proof
  tree. That stays on #11. It does not add a session dump. That stays on #5.
- **What human-review already does:** `files[].review` is `careful` or `skim`, per file.
  `careful` means "logic, security, data, or contracts" (`HR/SKILL.md` "The fields that carry
  the most weight"). That mixes "read this carefully" with "this is the dangerous kind of
  change". There is no `scrutinize`, and there is no per-section risk beside the file tier.
  `risk` is one level for the whole page. `focus` is three to six stops, "riskiest or most
  consequential" first, and `concerns` is the full order. A reader who stops after two stops
  is already using the top of `focus`. It is not a named five-minute list, and it is ordered
  by one mixed score. `notExamined` is one list for the page, shown only after every file has
  been viewed. `tests.doesNotCover` is the test gaps, always visible, and it is not a
  per-section list of what the author left unchecked. #11 counts claims that are not tied to
  a line. It does not ask, per section, what the author did not verify. Open PR #33 adds
  Qodo's read-closely versus skim on #8. That is one axis. It is not this split.
- **Sources:** Garden, "Proof-carrying review"
  ([concepts](https://docs.gardenscm.ai/concepts/walkthroughs/),
  [reference](https://docs.gardenscm.ai/reference/walkthrough/)). No date on either page.
  The concepts page: "important to understand" and "dangerous if wrong" are not the same
  property. `attention` is `skim`, `review`, or `scrutinize`. `risk` is `low`, `medium`, or
  `high`. "A subtle-but-reversible block and an obvious-but-irreversible one need different
  handling from a reviewer, and collapsing them into one "importance" score loses exactly the
  distinction that routes attention well." `confidence` and `critical_path` are "the author's
  own certainty, and the two or three blocks to read if you only have five minutes." The
  schema comment on `critical_path` is "5 minutes? read these". The concepts heading is
  "`unproven` is the most valuable field". "An honest gap list beats any amount of prose".
  The reference says "`unproven` is the highest-value field", "bullets only, 2 maximum", and
  "A blank `unproven` is honest; a padded one trains reviewers to skip the field." Evidence:
  `vendor`. No outcome data. The brief's X search for gardenscm.ai / "garden pr explain"
  returned 0 posts. This session's `search_posts_all` and `get_posts_counts_recent` returned
  `client-forbidden` (the token lacks `developer.billing.write`). The 0 was not re-counted.
  The proof tree, the unaccounted-for hunks, and "not a session dump" are on #11, #18, and
  #5, in "Changes (2026-11-20 sweep)". They are not this item.
- **grsp, step-through (2026-12-16).** The same docs as #18. "Route, service, policy, write,
  event. Each block has a note, its code, and the branch that's taken." The docs call it a
  debugger for behaviour. The branch and the what-if values are #4. Evidence: `vendor`.
  No user numbers on the pages read. See "Changes (2026-12-16 sweep)".
- **Inside-out order (2026-12-16).** The same post as #8. Start at one changed method and
  widen outward, as a choice beside a top-down order. Garden's `bottom-up` layout, in
  "Changes (2026-11-20 sweep)", is the closest prior art. Evidence: `practitioner`. The
  test is on #8.
- **Walkthrough skill (2026-12-04).** [@o_kwasniewski](https://x.com/o_kwasniewski/status/2128492364553494715)
  is building a pull-request walkthrough that "highlights me the most important parts I need to check",
  rendering Pierre diffs as HTML in T3 Code (34 likes, 11 bookmarks, fxtwitter 2026-12-04).
  [@shikheronline](https://x.com/shikheronline/status/2128550637118058891): "the agent writes 40 files
  and i need to know which 3 to read" (0 likes).
  [@przytrzask](https://x.com/przytrzask/status/2128512436764332226): "I use guided review from
  @plannotator" (1 like). Signal: moderate practitioner interest. See "Changes (2026-12-04 sweep)".
- **Corgi layers (2026-12-07).** The same post as #18. The diff is grouped into layers by intent
  (data model, API, consumer), ordered by risk or by reading order. Each layer says how closely to
  read it. Files are ticked as viewed. Evidence: `practitioner`, unverified.
- **legibify, verdict first (2026-12-07).** [G10hdz/legibify](https://github.com/G10hdz/legibify).
  The sweep brief said 0 stars. GitHub API at 2026-12-07T13:34:23Z: `stargazers_count` 7,
  `forks_count` 0, Apache-2.0, created 2026-10-10. Self-report, no user study. The answer is layered,
  and the reader stops at the first layer that is enough. The first layer is a 3-line verdict: what,
  why, and the biggest risk. Then a `file:line` walkthrough in execution order in controlled English,
  blast radius (new, modified, deleted, context), one offline interactive HTML file with a quiz that
  turns into flashcards, and an optional narrated video. The verdict-first stop is this item's
  five-minute path. The agent writes a JSON model. `build.mjs` does not build it unless validation
  reports 0 errors and 0 warnings. `check.mjs` opens the page in a real browser on desktop and on a
  phone and fails if an arrow crosses a card or the console shows an error. The README credits
  [Karpathy's post](https://x.com/karpathy/status/2105819303471976479) (2026-10-02) as the origin of
  the layering: clear prose, then diagrams, then interactive HTML, then video. A search of this
  backlog and `notes/` found no earlier cite. No engagement numbers are added. ASD-STE100 is credited
  separately, for the controlled language. Grounding and the checked render are #11. The quiz that
  becomes flashcards is #1. Evidence: `vendor`, unverified. See "Changes (2026-12-07 sweep)".
- **ndrstnd, focus tags (2026-12-11).** The same tool as #8. Story chapters carry focus tags.
  The page's tags are behavior, security, performance, and refactor. One line says to know
  in ten seconds where to spend the next ten minutes. The same page paints each chapter in
  five attention colors, from low to critical, and says those colors show where the risk
  lives. That is one scale. This item keeps attention and risk as two fields. The comparison
  test is on #8. Evidence: open-source tool, no user study. See "Changes (2026-12-11 sweep)".
- **Why it helps:** A reviewer with five minutes currently gets one risk label and a focus
  list sorted by "riskiest or most consequential". That sends them to danger and can skip the
  section the rest of the page depends on. A gap list at the end of the page arrives after
  they have already read the section as if it were checked.
- **Why it sits here:** Cost S. The fields sit on `focus`, `files.review`, `risk`, and
  `notExamined`, which already exist. The only evidence is one vendor's docs, and the X
  search supplied for this sweep was not re-counted, so this does not pass #1 through #14.
  #14 has a measured result, even one that did not clear a multiple-comparison correction.
  This page has no outcome data, so it sits below #14. It sits above #15 because #15 is
  cost M and gated to an algorithmic core, and this is a small addition on every page. No
  other row moves. The heading is 19, so #1 through #18 keep their numbers. Open PRs #31
  and #33 cite those numbers.
- **poteto-mode body (2026-12-14).** The same talk as #12. The description runs Why, What
  changed, Scope, Tradeoffs, Blast Radius, Verification, at most 40 lines, empty headings
  dropped. That short body is a verdict-first path. Demo
  [kano-portfolio#488](https://github.com/tonkotsuboy/kano-portfolio/pull/488). Evidence:
  `practitioner`. The evidence-log rule is #11. See "Changes (2026-12-14 sweep)".
- **Test:** On [MattFlower/agentic-dev-research#29](https://github.com/MattFlower/agentic-dev-research/pull/29)
  (merged; the 2026-11-17 sweep), run human-review as it ships, then fill attention, risk, a
  two-or-three section critical path, the author's certainty, and a per-section unproven list
  by hand from the same diff. A search for `repo:MattFlower/accelerate is:pr` on 2026-11-20
  returned `total_count` 0, so there is no merged accelerate pull request to use. #29 changes
  research notes, so it is a weak case for "dangerous if wrong". Ask whether any section is
  important to follow and not dangerous, or dangerous and not the section to read first. The
  test fails if that section cannot be said with the two fields, or if a line that would have
  gone in `notExamined` cannot be placed on the section it belongs to. **Our own idea.** If
  #29 has no such section, run the same comparison on the next merged pull request that
  changes code.
- **PR Atlas, lines to check (2026-12-09).** The same tool as #18. Before a file is read, it
  lists the exact lines to check. Evidence: single-author launch, weak (`vendor`). See
  "Changes (2026-12-09 sweep)".
- **PR artifacts, where to focus (2026-12-17).** The getting-started Assessment, on #22, is
  a short brief of what changed and where to focus the review. That line is not these two
  axes, and it is not the five-minute path. Both stay here. See "Changes (2026-12-17
  sweep)".

### 22. Publish the human-review walkthrough as a commit-pinned PR artifact, and mark it stale when the head moves — `proposed`, cost S, target HR
- **Idea:** When the reader asks, publish the page human-review already builds as one HTML
  pull request artifact, associated with the head commit. The page names that commit. When
  the head moves, a version for the old commit is not the current walkthrough. The quiz,
  the diagram steps, the before/after, and the five-minute path stay on #1, #11, #21, and
  #19. This item is where the page lives on the pull request, and which commit it describes.
- **Sources:** GitHub changelog, 15 December 2026, "Pull request artifacts are now in public
  preview"
  ([changelog](https://github.blog/changelog/2026-12-15-pull-request-artifacts-public-preview/)).
  Pull requests have an Artifacts tab. An artifact is Markdown or HTML. Markdown can include
  images and videos. HTML can be interactive. The changelog says "rich, self-contained HTML
  reports." "Each artifact can be tied to a specific commit, so you know which version it
  describes." Listed uses include architecture diagrams, visual before-and-after
  screenshots, and code tours: "a high-level summary of a pull request including what a
  change does, key issues for reviewers, and visuals showing how new fields flow in the
  system." Copilot code review publishes its overview there. That overview is review
  findings, and it is not part of this item. "Agents can also read artifacts." Evidence
  that would otherwise sit in the conversation is "mixed in with comments and follow-ups."
  Artifacts are a place for it "without losing important information in a long timeline."
  Each account turns it on under Feature preview, "Pull Request Artifacts." Publish with
  `PUT /repos/{owner}/{repo}/pulls/{pr_number}/artifacts/{name}`, the `gh-pr-artifact`
  extension (`gh pr-artifact`;
  [repo](https://github.com/github/gh-pr-artifact)), or GitHub MCP Server. The changelog
  and the reference both say GitHub MCP Server v2.3.0 or later, and the
  `pull_request_artifacts` feature is off by default
  ([reference](https://docs.github.com/en/pull-requests/reference/pull-request-artifacts),
  [how-to](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/adding-artifacts-to-a-pull-request)).
  The v2.3.0 release was published 2026-11-24, and that tag's feature-flags page documents
  the flag. REST names two types. `generic` is Markdown and is the default when `type` is
  omitted. `embedded_html` is HTML, and it has to be sent on every create or update. The
  type cannot be changed
  ([REST](https://docs.github.com/en/rest/pulls/artifacts)). The CLI saves `.html` and
  `.htm` as `embedded_html`. It associates the artifact with the pull request's current
  head unless `--commit` passes a full OID. An empty `--commit` publishes a version with
  no commit, and that version stays in the default list after new commits. `list` by
  default "selects versions for the current PR head, plus unassociated fallbacks." The
  REST list default returns the newest retained version matching the current head. If
  there is no match, it returns the newest retained version with no commit association.
  "Artifacts with neither are omitted." The how-to says to check which commit an artifact
  describes before using it on the current changes. The pages read do not say the tab
  prints a stale label.
  **Our own idea:** pin the page to the head. A version whose commit is not the head is
  stale. If the tab still shows it, the page says which commit it describes. The
  getting-started recipes publish against the head they inspected and refuse to publish
  if the pull request has closed or its base or head changed during generation
  ([repo](https://github.com/github/pr-artifacts-getting-started)).
  Camilla Moraes, X bio "Product Manager @github", posted that repo and later added a
  Code Tour example and a PR Collision Detector example. The README credits the GitHub
  pull requests team and does not name her. Code Tour, from the README: "A guided
  walkthrough of the PR's key changes, with a data-flow diagram, linked code for each
  stop, what to try, and a reviewed checklist," generated by an agent and published with
  `gh pr-artifact`. fxtwitter on 2026-12-17, this sweep. X API `get_posts_by_ids` returned
  `client-forbidden` (`developer.billing.write`).
  [@github](https://x.com/github/status/2133372891727077869): 1,041 likes, 320 bookmarks.
  The brief's X API figure the same morning was 1,040 likes. This sweep files the
  fxtwitter count.
  [@moraes_c_](https://x.com/moraes_c_/status/2133279420261556436): 117 likes, 151
  bookmarks.
  [@moraes_c_](https://x.com/moraes_c_/status/2132921524520956060): 118 likes, 91
  bookmarks. Evidence: `vendor` + strong `engagement`. No outcome data.
- **Why it helps:** The walkthrough is already one HTML page (shipped). A reviewer still
  has to find it, and a page for the wrong commit describes the wrong change.
  explain-diff-html's commit-pinned links are #11. Codex Capture's missing SHA binding is
  #15 and #21. The Artifacts tab is a first-party place for that page, and the default
  list is filtered to the current head.
- **Why it sits here:** Cost S. It reuses the page. It does not change what the reader
  learns, so it does not pass #1 through #14, #18 through #21, or #19. #14 has a measured
  result. #19 changes which sections a five-minute reader opens. This row publishes the
  page and names the commit. No outcome data, so the engagement does not move it up. It
  sits above #15 because #15 is cost M and gated to an algorithmic core, and this is a
  small publish step on a page that already exists. It sits above #16 because #16 is cost
  M and is the limitless deliver stage attaching `review.html` to the evidence report.
  No other row moves. The heading is 22, so #1 through #21 keep their numbers.
- **Test:** Not run. Enable the Feature Preview. On one real open pull request in
  MattFlower/accelerate or MattFlower/limitless, run human-review and publish the page as
  an HTML artifact pinned to the head SHA with `gh pr-artifact`. Push one more commit.
  Check whether the Artifacts tab still shows the artifact, and whether it shows which
  commit the artifact describes. Time a reader finding the walkthrough on the tab against
  finding it from a pull request comment.
- **Preview and sandbox.** Public preview, and subject to change. Each viewer enables it.
  The pull request artifact pages read on 2026-12-17 do not state the HTML sandbox limits.
  The changelog asks for self-contained HTML. The getting-started Visual Diff embeds its
  images and controls so a reviewer does not need a preview server. HR's privacy rule on
  #16 still applies: do not publish the page unless asked.
- **PR Atlas, one comment, stays #16.** A comment is a different attach. The limitless
  evidence report stays #16.
- **Since you last looked stays #17.** The default list dropping an old pin is this item.
  The interdiff of hunks and notes stays #17.

### 15. Interactive or animated explainer for the algorithmic core — `proposed`, cost M, target HR (gated)
- **Idea:** for a change whose core is an algorithm or state machine, allow one `interactive` block (a sandboxed
  inline script, still no network) that steps through it. A second modality, not limited to algorithms: a narrated
  listen-along, a voice over the change while the lines light up, exportable as an MP4, a PDF, or a `.prtour`
  file. It does not replace the page. A video cannot be grepped, and a link to it cannot point at a sentence
  (see the Scrimba note on the item above).
- **Sources:** [Simon Willison, interactive explanations](https://simonwillison.net/guides/agentic-engineering-patterns/interactive-explanations/).
  Litt: "Why are we still reading raw code diffs as the primary UI?"
  ([X](https://x.com/geoffreylitt/status/2019792700023672859): 446 likes, 122 bookmarks). The Claude Code account's tip
  on HTML artifacts to learn from a codebase ([X](https://x.com/claude_code/status/2035966532438863965): 53 likes,
  69 bookmarks). Caution: the earlier report found diagram payoff unproven outside complex tasks (Arisholm). Evidence:
  `practitioner` + `engagement`.
  **Narrated tours.** [PR Explainer](https://prexplainer.com/) plays a voice while lines highlight, and exports
  MP4, PDF, or `.prtour`. [Bisque](https://bisque.cloud/pr-explainers) posts a short video from a Claude Code run
  and skips changes it judges too small. The X post about that workflow
  ([X](https://x.com/siderakis2/status/2115624999478309109)): 2 likes, 101 impressions, 4 replies. Evidence:
  `vendor` + weak `engagement`. Severity-graded findings from PR Explainer are handed off. The listen-along stays
  on this item because it is another explainer surface, not a separate job.
  **Sóþspell** (2026-11-12) narrates a whole repo while diagrams build with the story. The reader can
  pause. Stars, the plugin caveat, and the Show HN point are on #3. Evidence: `vendor`. A peer of this
  listen-along.
  **DiffGuardian** speaks a walkthrough while the lines highlight. Trace It is the same tour as text you read at
  your own pace ([site](https://diffguardian.ai/)). Ask is #6. The graph is #7. Evidence: `vendor`.
  **PR Lens** animates architecture and data flow inside the pull request, and a step opens the diff
  ([site](https://prlens.dev/)). Stars and posts are on #7. Findings are handed off. Evidence: `vendor`.
  perspica's Learn figure, when the model draws one, is the concept-lesson case of this block. See #1 and #3.
  **1904, screen on the PR (2026-11-26).** "Pull requests from your agents now show what
  changed on screen" (2026-11-14)
  ([news](https://1904.ai/news/pr-shows-the-screen)). For a UI change, the pull request gets
  a "Visual changes" comment with up to four screenshots the agent took while checking its
  work. Only screenshots of the exact submitted files qualify. Stale ones are dropped, and
  the comment says so when none match. Each caption names the page, the view, and the
  commit. Submitting again updates the same comment. For a bigger change, captioned scenes
  tied to steps of a UI check become a silent video of at most 45 seconds, recorded only
  when checks pass on the submitted commit. Evidence: `vendor`. The commit pin is #17. See
  "Changes (2026-11-26 sweep)".
  **RunThru (2026-11-26).** Comment `/runthru` on a pull request. An agent uses the feature
  on the preview and films a narrated walkthrough with captions and chapters. Narration is
  written only from what is on screen
  ([hunted.space](https://hunted.space/product/runthru), featured 2026-11-10, 63 upvotes,
  Product of the Day #39 when read). A peer of Flyovers (2026-11-25 sweep, open PR #41).
  Evidence: `vendor`. See "Changes (2026-11-26 sweep)".
  **Anatomy (2026-11-11).** A skill that explains an idea by inventing a physical machine whose working
  is the concept. The README's example is a cache key as a pin-tumbler lock. The quick-start prompt is
  a token-bucket rate limiter. The figure is an interactive isometric SVG, with WebGL for effects lines
  cannot draw. Every number comes from the same small model that moves the parts. The skill checks the
  figure by zooming in on every joint. It runs in Claude Code and in Codex
  ([README](https://github.com/wheresryan22/anatomy)). GitHub API at 2026-11-11T13:20:30Z: 26648 stars
  (26647 at 2026-11-11T13:17:42Z the same session), 2245 forks, created 2026-10-08, MIT. The article
  post ([X](https://x.com/Richix01/status/2119798155608752166)) had 12 likes, 4 bookmarks, and 78429
  views on api.fxtwitter.com at that 13:20:30Z read. X API `get_posts_by_ids` returned client-forbidden.
  Evidence: `vendor` + `engagement`. The README says Anatomy invents the object, so the metaphor is
  not taken from the repository's code and can mislead. A use in HR stays gated, the figure stays tied
  to the real code, and the quiz (#1) is the guard. Not a new row.
  **video-explainer (2026-12-02).** Peter Yang's open-source skill turns "any topic, doc, codebase, or URL"
  into a one-minute 1080p explainer in Motion, Illustrated, or 3D style, with voiceover and captions
  ([repo](https://github.com/petergyang/video-explainer); GitHub API 2026-12-02: 737 stars, 82 forks, MIT,
  created 2026-11-15). Launch post, 2026-11-25 ([X](https://x.com/petergyang/status/2125609241264456150)), X
  API 2026-12-02: 1,388 likes, 2,014 bookmarks, 140 reposts, 91 replies, 12 quotes, 79,365 impressions. Three
  parts carry over to the narrated modality here. A browser review page lets you pause on a frame and pin a
  comment to it on a scene timeline before the next draft. A written checklist
  ([eval.md](https://github.com/petergyang/video-explainer/blob/main/skills/video-explainer/eval.md)) asks
  whether every claim, number, quote, and step was verified against the user's files or primary sources, and
  whether one concrete example is traced end to end. A `qa.py` pass runs 10 automated checks, and a second
  agent sends back frames that look like a slide deck or clip art. One part does not carry over: the default
  audience is "general," with "zero file paths, variable names, error codes, or unexplained acronyms." A video
  about a change needs the opposite: every scene tied to a `path:line` (#11). Evidence: `vendor` +
  `engagement`. Not a new row. The gate on this item stays.
- **Test:** only on PRs tagged algorithmic. Compare quiz and time with and without the block. The narrated
  modality is a separate pass: on 3 PRs, does the reader still open the page for a line the voice mentioned?
- **Flyovers (2026-11-25).** [Flyovers](https://flyovers.dev/) turns a pull request into an
  interactive video walkthrough in chapters you can jump to: Components, Deployment, Sequence,
  State machine, Implementation care, Code walkthrough, Impact (example PR "Add rate limiting to
  checkout", 7 chapters). Evidence: `vendor`. Narrated video conflicts with the preference for
  skimmable, code-linked text. Worth testing only as this gated view. Re-render on new commits
  is #17. See "Changes (2026-11-25 sweep)".
- **AdversaryPR, one step at a time (2026-12-15).** The same post as #11. Animated
  architecture, data-flow, and data-model maps play the change one step at a time. The post
  says a map can be saved as a GIF. The sample page, read 2026-12-15, shows those three maps,
  a Play control on the summary, and Save PNG. A GIF file was not downloaded. Evidence:
  `vendor`, self-built, weak. See "Changes (2026-12-15 sweep)".
- **DeeplyClear, Clarity Tour (2026-12-15).** The same page as #11. An animated mind map of
  the project, and a tour that walks the explanation one part at a time and ends on the
  question to take back to the code. Evidence: `vendor`, unverified, weak. See
  "Changes (2026-12-15 sweep)".
- **Codex Capture (2026-12-08).** OpenAI plugin, launched 2026-12-07 20:27 UTC
  ([X](https://x.com/OpenAIDevs/status/2130036423755780118)). fxtwitter at 2026-12-08T13:34:38Z:
  5,144 likes, 303 reposts, 345 quotes, 284 replies, 2,502 bookmarks, 396,139 views. X API
  `get_posts_by_id` returned `client-forbidden`. Evidence: `vendor` (first-party) + strong
  `engagement`. The largest engagement recorded for the video-walkthrough lane on this item.
  The next largest X count here is video-explainer: 1,388 likes and 79,365 impressions (X API,
  2026-12-02). The post says a pull request can come with a video walkthrough. Codex records
  the app or project in action and edits the footage.
  [Help](https://help.openai.com/en/articles/20001731-capturing-screenshots-and-videos-in-codex):
  one screenshot, a before-and-after pair for a layout change, or a short video of an
  interaction. The help example of a video includes captions. Codex has to open the running
  app. After a pull request with a visible change, Codex may offer a capture. A Capture banner
  in Code Review starts a local conversation and can put the video on the pull request. Review
  the local file first, crop or mask sensitive details, then ask Codex to attach it to the
  GitHub pull request or the GitLab merge request. Preferences, when shown: ask before
  recording, opt in to automatic recording for eligible changes, or stop offers. An Enterprise
  admin must enable plugin access before install.
  [Plugin page](https://chatgpt.com/plugins/plugin_connector_1p_278dbe8efe8881918f033811c3d6c37f):
  developer OpenAI, version 0.2.2. **Our own idea:** a Codex run of human-review can hand the
  video and screenshot part of this item to Capture, instead of a recorder we build. That
  lowers the cost of a v1 for UI-visible changes in Codex. Claude Code still needs its own
  path. The heading cost stays M. If Capture holds up, the cost for the Codex target drops.
  The before-and-after pair, and the same clicks on the base and the head, are #21. A capture
  not pinned to the head SHA is stale or unverified, like an inferred step. The help article
  and the plugin page do not document a binding between a recording and a commit.
  [@LLMERDOTCOM](https://x.com/LLMERDOTCOM/status/2130048854360031696) (1 like, same read):
  the same clicks, once on main and once on the branch.
  [@Sagarvd01](https://x.com/Sagarvd01/status/2130036898261614597) (0 likes): "does the
  recording get pinned to the commit sha?"
  [@lukas_undefined](https://x.com/lukas_undefined/status/2130041949260267964) (1 like):
  approval requests that timed out, two restarts, and about five minutes for a five-second
  video of clicking the login button. The same post says the crop, zoom, timing, and
  annotation were flawless. One report, not a rate.
  [@hugomag](https://x.com/hugomag/status/2130248260283462096) (0 likes): "one short clip per
  flow, not one long tour. ~20 seconds per change is about the attention budget". Weak. A
  reply to @pggalaviz. Secondary write-up, unverified past those posts:
  [developerscodex.com](https://developerscodex.com/codex-capture/) (Dec 8). **Test:** on a
  real UI pull request in a repo Matt owns, run human-review in Codex and ask @Capture for a
  base-versus-head pair per touched screen. Time it. See whether a reader answers "what
  changed for the user" faster than from the walkthrough text alone. See "Changes (2026-12-08
  sweep)".
- **gh attach, UI in Verification (2026-12-14).** The same Zennfes talk as #12. For a UI
  change, the agent captures a screenshot or a video for each pattern and puts it in the
  pull request description's Verification section, not a comment, with
  `gh pr create --attach`. Tools named in the talk: Claude in Chrome, Chrome DevTools MCP,
  and Argent. Demo
  [kano-portfolio#489](https://github.com/tonkotsuboy/kano-portfolio/pull/489).
  [gh docs](https://docs.github.com/en/github-cli/github-cli/attaching-files-with-github-cli).
  [Changelog](https://blog.github.com/changelog/2026-09-01-github-cli-media-in-issues-pull-requests-and-comments/),
  2026-09-01. Claude Code and Codex. An alternative to Codex Capture above: base and head
  screenshots attached with the gh CLI. Evidence: `practitioner`. The before/after pair is
  #21. See "Changes (2026-12-14 sweep)".
- **Narrated explainer videos (2026-11-25).** @tonkotsuboy_com built a Claude Code skill that
  makes narrated explainer videos to digest large pull requests and unfamiliar projects
  ([post](https://x.com/tonkotsuboy_com/status/2125579370777747775), 3 likes, 4 bookmarks;
  [repo](https://github.com/tonkotsuboy/explainer-video-skill)).
  Evidence: `practitioner`. See "Changes (2026-11-25 sweep)".
- **Corgi state diagram (2026-12-07).** The same post as #18. When a pull request changes how a
  status moves, the analysis draws the state diagram. code-slowmo's line-by-line run with values,
  and the Puck example pages, are #4. Evidence: `vendor`, unverified. See "Changes (2026-12-07
  sweep)".
- **GitDiagram explainer video (2026-12-10).**
  [ahmedkhaleel2004/gitdiagram](https://github.com/ahmedkhaleel2004/gitdiagram), MIT. GitHub
  API at 2026-12-10T13:34:12Z: `stargazers_count` 19675, `forks_count` 1491. The README says
  a narrated video of about a minute: what the project is for and what people do with it,
  how the main parts fit, and one decision under the hood. Add `/video` to a diagram URL.
  Making new videos is in early access. Anyone can watch videos that already exist. Remote
  MCP at `https://gitdiagram.com/mcp`. A Claude Code plugin is in the repo
  (`.claude-plugin/marketplace.json`). The README's install lines are
  `claude plugin marketplace add ahmedkhaleel2004/gitdiagram` and
  `claude plugin install gitdiagram@gitdiagram`. The director prompt on `main` says paths
  must exist in the tree and code lines must be copied verbatim from the excerpts, and it
  says to leave lesser features out
  ([shot-prompt.ts](https://github.com/ahmedkhaleel2004/gitdiagram/blob/main/src/server/explainer/shot-prompt.ts)).
  Open [pull request #242](https://github.com/ahmedkhaleel2004/gitdiagram/pull/242), not
  merged, proposes a film that follows one part of a repo from a focus string. The
  description says a brief longer than 280 characters is refused, not cut, and that those
  director rules still apply. The focus brief is #3. The Flask omission on #7 (a GitDiagram
  drawing showed 15 of 24 modules and left out `globals.py` and `helpers.py`) is the same
  risk for a narrated film.
  [@fngly343149](https://x.com/fngly343149/status/2130932938233852047), 2026-12-10 07:49 UTC.
  fxtwitter at 2026-12-10T13:34:12Z: 2 likes, 0 reposts, 3 replies, 1 bookmark, 211 views.
  That post cites 19,597 stars and 1,485 forks. The API read above is the one filed. X API
  `get_posts_by_id` returned `client-forbidden`. The HTML of `github.com/trending` that day
  did not contain the repo name. Evidence: `vendor` + weak `engagement`. No re-rank. See
  "Changes (2026-12-10 sweep)".
- **PR TV, Scrimba Explain (2026-12-17).** [pullrequest.tv](https://www.pullrequest.tv/).
  Narrated explainer videos of a pull request, from an agent, through one MCP server
  (`https://scrimba.com/explain/mcp`). The page says a draft is private until it is
  claimed, and an unlisted link can then go on the pull request. A launch date is not on
  the page. The 2026-11-03 sweep already left the vendor pitch for Scrimba Explain off the
  ranked sources. The article's warning that a video cannot be grepped, or linked at a
  sentence, is on #14 and in this item's idea. Evidence: `vendor`, weak. No new row. The
  commit-pinned home for the HTML page is #22. See "Changes (2026-12-17 sweep)".

### 16. Attach the page to every limitless PR — `proposed`, cost M, target limitless
- **Idea:** limitless's deliver stage runs human-review's `collect`/`build` and attaches `review.html` (or a link) to
  the PR's evidence report.
- **Sources:** Latitude added "a CI step to every PR… that generates an interactive HTML review artifact"
  ([X](https://x.com/geclos/status/2073028203329810437): 5 likes). lucidiff does PR → one HTML explainer, with
  citations checked ([repo](https://github.com/Rishabjs03/pr-karpathy)). Evidence: `practitioner` (low engagement).
  DiffGuardian's Plans view (a summary, a diagram, and a data model of an agent plan) and its live Worktrees view
  (the graph updates while the agent writes) are a possible later limitless spike. They are not part of this item,
  and they are not ranked now. [site](https://diffguardian.ai/). Evidence: `vendor`.
- **Note:** HR's privacy rules say not to publish the page unless asked (`HR/SKILL.md` "Security and privacy"), so
  keep it as a local or private artifact.
- **Test:** 10 limitless runs. Does Matt open the page before the diff, and does review latency change?
- **One page for the session (2026-11-19).** Qodo Agent Session Review, the same launch as #5,
  gathers every PR the agent created in a session, across repositories, and opens one work package
  on the builder's machine: merge order, and where the PRs interact. Evidence: `vendor`. No
  outcome data. See "Changes (2026-11-19 sweep)".
- **PR Atlas, one comment (2026-12-09).** The same tool as #18. An optional GitHub Action or
  GitLab CI job posts the guide as one pull-request comment, so teammates only need the
  extension. A pattern for attaching the page to every limitless pull request. Evidence:
  single-author launch, weak (`vendor`). See "Changes (2026-12-09 sweep)".
- **PR artifacts (2026-12-17).** The same launch as #22. GitHub's Artifacts tab is a
  different attach from this item's evidence report. This item stays the limitless
  deliver stage putting `review.html` on that report. The privacy rule above still
  applies to a published artifact. The tab, the commit pin, and the stale mark are #22.
  See "Changes (2026-12-17 sweep)".

### 17. "Since you last looked" interdiff — `proposed`, cost M, target HR
- **Theseus daily digest (2026-11-13).** The homepage says a daily digest highlights the important
  themes in the codebase. That digest is not the delta of this page, so the item stays put. The
  guides page keeps every push's guide and marks what is new or updated since the previous one
  ([home](https://theseus.dev/), [guides](https://theseus.dev/product/guides)). Evidence: `vendor`.
- **Idea:** when a page is rebuilt after feedback, show the delta from the last version the reviewer saw (changed
  hunks, and which notes changed) and keep the old comments attached to unchanged lines. Today the new page "starts
  clean" (`HR/SKILL.md` "When feedback comes back").
  **SWE-Time** ([arXiv 2611.12083](https://arxiv.org/abs/2611.12083), published and updated
  2026-11-09T09:01:27Z, v1) is a benchmark of agents, not of people. The abstract: 1,661 cases, 65
  repositories, 15 coding agents, best SWE-Time average 61.9 (Claude Opus 4.8, inside Claude Code).
  Task Backward traces a reported regression to the first bad commit. Task Forward predicts how a
  requested change would affect behavior, given the developer's intent and the repository before the
  change. This item is the delta of the review page since the reader last looked. The paper does not
  move it. Evidence: `measured-obs` (agents).
- **1904, commit pin (2026-11-26).** The same product as #15. A screenshot stays only when
  it shows the exact files submitted. Stale pictures are dropped, and the comment says so
  when none match. The caption names the commit. The silent video is recorded only when
  checks pass on the submitted commit. Evidence: `vendor`. This item stays the interdiff of
  hunks and notes since the last page. See "Changes (2026-11-26 sweep)".
- **Sources:** `our own idea`. A related review-quality idea is the code-review backlog's C3 "re-review only the fix
  diff".
  **Atlas Review** stores which walkthrough steps the reader marked read, in localStorage, per review.
  The 2026-11-10 launch post calls that reading progress. The peer is those saved step-read marks on a
  large review. This item remains the interdiff of hunks and notes since the last page. See #6 for the
  repo. Evidence: `vendor`.
- **Test:** count re-read minutes on the second round across 5 feedback loops.
- **grsp, since you last looked (2026-12-16).** The same app as #18. Changelog 0.2.0, 9 Oct
  2026: point it at a commit, or at "everything since you last looked." "The commit message
  stands in for the PR description." This item stays the interdiff of hunks and notes
  since the last page. Evidence: `vendor`. See "Changes (2026-12-16 sweep)".
- **Flyovers, re-render (2026-11-25).** The same product as #15 re-renders the walkthrough on new
  commits, so it does not drift from the branch. Evidence: `vendor`. See "Changes (2026-11-25 sweep)".
- **CodeLens cache (2026-11-11).** Parses and descriptions are stored by content hash, so a later
  review pays for content that changed. The explore page also lists what is new or changed since the
  last look, from the snapshot's commit id. The per-change risk pass is not cached yet, and a cached
  "why" can go stale when only callers change. The README is on #7. Evidence: `vendor`. This item
  stays the interdiff of hunks and notes since the last page.
- **Diff Broker, since you looked (2026-11-30).** The same page as #1.
  [site](https://diff.broker/). "Only what changed since you looked." "A NEW! sticker marks a card
  whose code changed after you last looked. Open it and see only the files and lines that moved. A
  rebase that changes nothing stays quiet, and your agent can explain the change in plain words."
  The re-quiz, only about what changed, and whether the score is of the current version, are #1.
  Evidence: `vendor`. See "Changes (2026-11-30 sweep)".
- **Code Visualizer, changed since approval (2026-12-10).** The same post as #21. Approve on
  a highlight, a method, or a file records it as reviewed. The approval keeps a fingerprint
  of the code. A later commit that changes an approved method marks it "Changed Since
  Approval". Unapproved Only leaves out what was already signed off. Any view can be
  narrowed to a single commit. Evidence: `vendor`. This item stays the interdiff of hunks
  and notes since the last page. See "Changes (2026-12-10 sweep)".
- **PR artifacts, an old pin (2026-12-17).** The same launch as #22. The default artifact
  list returns the version for the current head, plus an unassociated fallback, and omits
  an artifact that has neither. That is the platform leaving an old pin out of the
  default list. This item stays the interdiff of hunks and notes since the last page.
  See "Changes (2026-12-17 sweep)".

## Changes (2026-11-20 sweep)

This section sits after #17 and before the shipped table. The new item, #19, sits between #14
and #15. Open PR #31 inserts its changelog after the 2026-11-17 section and before the second
`## A. Ranked`, and appends to #1, #2, #3, #5, #9, and #11. Open PR #33 inserts its changelog
before the 2026-11-17 heading, appends to #1, #2, #5, #8, #9, #11, #12, and #16, and appends
at the end of the hand-off list. Those hunks do not include the lines around ### 15, the end
of #17, or the Level Up hand-off bullet. Item bodies #1 through #18 are unchanged. The
findings are here. Notes:
[`notes/sweep-2026-11-20.md`](notes/sweep-2026-11-20.md).

- #19, new. Attention (`skim` / `review` / `scrutinize`) and risk (`low` / `medium` / `high`)
  on each section, a critical path of two or three sections "if you only have five minutes",
  the author's certainty, and a per-section `unproven` list. Garden,
  [concepts](https://docs.gardenscm.ai/concepts/walkthroughs/) and
  [reference](https://docs.gardenscm.ai/reference/walkthrough/). No date on either page.
  Evidence: `vendor`. No outcome data. The brief's X search for gardenscm.ai / "garden pr
  explain" returned 0 posts. This session's X calls returned `client-forbidden`. The 0 was
  not re-counted. Human-review has one page-level risk, a file tier of careful or skim, a
  focus list of three to six, and one held-back `notExamined`. Open PR #33's Qodo reading
  plan is one axis (close attention versus skim) on #8. It is not this split. Cost S. Placed
  below #14 and above #15. No other row moves. The test is on merged pull request #29.
  Accelerate has no pull requests (`total_count` 0 on 2026-11-20).
- #11 Grounded claims. Garden: a block's claim is established by its own proof plus the
  claims of its children, and each proof entry is exactly one kind (`test`, `command`,
  `attachment`, `pointer`, `external`, or `note`). "Garden does not verify proofs". A
  `pointer` can be any code, in the diff or not. Proofline's walkthrough puts cited code
  beside each step, and "illustrations are labeled as illustrations and are not checked
  against the code"
  ([post](https://proofline.sh/blog/faster-reviews-and-walkthroughs/), 10 Nov 2026). newpr's
  stated density is "3–6 line anchors per paragraph"
  ([page](https://jiwonme.github.io/newpr/)). Author check's "claims unsupported by the
  implementation" is the other half of that Proofline line. The omitted-behavior half is
  #18. Evidence: `vendor`. The item body is unchanged.
- #18 Intent map. Garden shows the hunks no block covers as an "unaccounted for" list. "An
  uncovered hunk is a signal that the author judged it didn't need explaining". Proofline's
  Author check "highlights behavior omitted from the description or claims unsupported by
  the implementation." The omitted behavior is this item. Evidence: `vendor`. The item body
  is unchanged.
- #8 Lines to read. Garden's sibling order "is the reading order — it is never re-sorted."
  `layout` is `top-down`, `bottom-up`, or `sandwich`. That is an author-chosen order. The
  shipped `focus` and `concerns` already are. The page does not describe a semantic diff or
  a call-graph walk, so this item does not gain a design change. AR Labs' Comprehend guide
  is a fixed order (overview, runtime flow, architecture placement, five to nine reading
  chunks with margin notes, a file map, invariants), "Flow order, not file order"
  ([page](https://arlabs.tech/engineering/understanding-agent-written-code), Rev 2026-11-13).
  A pointer only. Evidence: `vendor` for Garden, `practitioner` for AR Labs. The item body
  is unchanged.
- #5 Decision log. Garden: "This is deliberately not a session dump." The walkthrough is
  frozen at merge as "a permanent record of why this was done and what was verified".
  AR Labs writes the walkthrough during the build, "one entry per step, recording what
  changed and why, in the order it happened", "because a walkthrough reconstructed
  afterwards from the diff loses the why." Evidence: `vendor` and `practitioner`. The item
  body is unchanged.
- #6 "Ask about this". Proofline: "choose Ask about this, or select specific lines and
  choose Ask about lines." An answer that "cites code and leaves nothing unsettled" is
  saved under "Answered questions for other organization members." Evidence: `vendor`. The
  item body is unchanged.
- #17 "Since you last looked". Proofline: after a later push, "the answer stays under steps
  whose code did not change, while Changed markers identify rewritten steps. The earlier
  walkthrough remains available for comparison." Garden keys "I have seen these hunks" by a
  content hash of the covered lines, so a re-blocked walkthrough does not force a re-read
  of lines already seen. Evidence: `vendor`. The item body is unchanged.
- #12 Split and size advisor. newpr "analyzes file dependencies, groups changes by concern,
  and creates a chain of small, focused PRs — each building on the last." "Topological sort
  ensures each PR builds cleanly on its parent." It "Publishes as connected draft PRs on
  GitHub." `$ bunx newpr --web`. It "Auto-detects Claude, OpenCode, or Codex". The page
  also prints "10k+ Lines handled per PR" and "<2min Full analysis". Those are the page's
  figures. No study. Not an outcome. Evidence: `vendor`. #12 still proposes the split. It
  does not open the pull requests. The item body is unchanged. The brief's X search found
  no posts. This session did not re-count.
- #1 Quiz. AR Labs' Comprehend "can finish with a short self-check quiz. It is run on demand
  by a person who wants to understand, never as a gate." The page's rule is "Explain, then
  ask." The ask-before-reveal slice already on this item is the other order. That slice
  stays. Evidence: `practitioner`. The worked example is labeled illustrative. The item
  body is unchanged.
- #3 `teach-code`. The same page's Code Tutor writes a guide before the person writes code
  ("purpose, current structure, dependents, likely pitfalls and a suggested order of
  work"), edits nothing in that phase, then tutors while "the person writes every line."
  The page attributes the first phase to Geoffrey Litt's essay "Code like a surgeon" and
  links it. This pass did not read the essay. The Walkthrough skill is a linear codebase
  tour whose excerpts "are pulled from the real files by a command, using Simon Willison's
  Showboat tool." Showboat is already on #4 and on the shipped table. Evidence:
  `practitioner`. The item body is unchanged. Open PR #31's rederive note is a different
  tutor and is not copied.
- #7 Blast radius. Comprehend "adds a C4 diagram showing only what moved" when the change
  altered the structure. Proofline: "walkthrough steps can show consumers in related
  repositories". Same organization and GitHub installation, and only when every reader of
  the pull request can read that repository. A pointer. No design change. The item body is
  unchanged.
- Hand-off: Proofline's Maintainability and quality review, same post as the walkthrough.
  Off by default. The bullet is in the hand-off list. The 9× figure on that post is review
  runtime ("From November 4 to November 9, daily median review time fell from 31 minutes
  to 3.6 minutes"). It is not a comprehension result, and it is not on a ranked item.
- Rank: one new row, #19, between #14 and #15. Nothing else moves. Status of #1–#18 stays
  `proposed`.

---

## Shipped (in human-review today)

| Idea | Where | Notes |
|---|---|---|
| Diff → one self-contained HTML page; branch, PR, range, **uncommitted** work | `HR/SKILL.md` "Decide the scope"; `HR/scripts/human-review.mjs` | Covers PRs and uncommitted changes. Not whole-repo onboarding (item 3). Peer products that already do this job: Saga (ordered chapters, one HTML file, comments pushed to GitHub; [post](https://jakeberesford.com/blog/saga), 20 stars, created 2026-07-11) and Guided Review (units from the parsed diff; the model does not invent the lines; [docs](https://guidedreview.dev/docs)). Also peers of this page, GitHub API on 2026-11-05: Trail of Bits Review Walkthrough (the HTML steps; findings are handed off; [page](https://trailofbits.com/skills/review-walkthrough/)), [qiushiyan/explain-diff](https://github.com/qiushiyan/explain-diff) (0 stars), [malav2110/explain-diff-html](https://github.com/malav2110/explain-diff-html) (19 stars), f-labs `html-code-review` (the explainer half; [skill](https://github.com/f-labs-io/agent-html-skills/blob/main/plugins/html-skills/skills/html-code-review/SKILL.md); the repo has 68 stars), and [th0rz05/claude-pr-review-html](https://github.com/th0rz05/claude-pr-review-html) (2 stars; the reading-order half). Co-Review's `/co-review:review` opens a change as a pull-request page in the app or a browser tab, not as one HTML file (9 stars, GitHub API 2026-11-11T13:20:30Z; findings and the GitHub post are handed off). |
| Code on the page comes from git; annotations checked against real lines | `HR/SKILL.md` "Honesty", build `--check` | Same idea as Showboat's exec-pulled snippets. A box with no arrows in a drawn diagram is not evidence that a file is unused. Check a parsed graph (item 7). |
| Reading order (`focus`, 3–6 stops, riskiest first) | `HR/SKILL.md` "fields that carry the most weight" | Matches the "literate diff" and tour-mode ideas (Litt, Tembo Tour Mode, constellagent code tour). Replicas Review's guided tour (2026-10-21) puts a plain-English explanation above each file's diff, starts with the most important file, and collapses tests, lockfiles, and generated files at the end ([post](https://replicas.dev/blog/replicas-review)). That matches this row and the mechanical tier below. Saga's chapters and Guided Review's units (schema, then logic, call sites, and tests) are the same job. Item 8 walks changed symbols from entry points down the call graph. Trail of Bits and th0rz05 also pick a reading order. See the HTML-page row. Origin Code Tours walk a pull request in review order, group related changes, and explain each group next to the code, on the Changes tab ([docs](https://cursor.com/docs/origin/code-tours), read 2026-11-06). diffle 0.5.2 (2026-11-13) is a peer: an agent-written tour beside the diff, in order, showing the lines each section talks about, ending on the questions the reviewer needs to decide, and exporting as one offline HTML file ([changelog](https://diffle.app/changelog/), [repo](https://github.com/moritzwilksch/diffle)). Evidence: `vendor`. No X engagement found (X search 2026-11-10..23 returned nothing). The comment loop is #6. |
| Group by concern, tests next to their code, callees first | `HR/SKILL.md` `concerns` | Earlier report #1. |
| Written for a newcomer: `background` ("Before this change"), `terms` with hover underlines, readability warnings | `HR/SKILL.md` "Write for someone new to this code"; `HR/references/format.md` | Like Litt's "Background" and codebase-to-course's glossary tooltips. |
| Annotated diffs (note / decision / risk / question), 2–5 per file | `HR/SKILL.md` "Annotations" | |
| Visuals: wireframes, data model, API, states matrix, Mermaid, diagrams, `code` of any file at head | `HR/references/{format,wireframes,diagrams}.md` | Like CodeRabbit sequence diagrams and lucidiff's flow diagram. |
| Findings held back until the reviewer's own pass | `HR/SKILL.md` "The reviewer reads before they see your conclusions" | Earlier report #3. The same order as aictrl's teach-the-change, then reviewer notes. Item 11 adds the claims footer and diagram steps. It does not redo this row. White et al. (2026-11-10, on #2) name Displacement: roughly a quarter let the explanation stand in for reading the code ("I then almost exclusively read the LLM output instead of the code"). That is the failure this row holds findings back to prevent. |
| Proven mechanical / generated tier | `HR/SKILL.md` `files` | Earlier report #2. Item 8 collapses same-file moves, renames, and generated or vendored noise, which path tags miss. |
| Git signals with provenance tags (verified / author text / inference) | `HR/SKILL.md` "Signals" | Earlier report #4. |
| Text blast radius (JS/TS/Py/Go/Ruby) | `HR/SKILL.md` "Blast radius" | Item 7 upgrades it. |
| "What I need from you" + tests cover / don't cover | `HR/SKILL.md` `ask`, `tests` | Earlier report #6. Item 8 names which changed tests reach which changed functions, with the call path. |
| Precision check on every claim | `HR/SKILL.md` "Precision check" | Earlier report #7. Item 11 adds a visible count of claims that could not be tied to code. |
| Comment, verdict, and **Copy feedback for the agent** loop | `HR/README.md`; `HR/assets/app.js` | Like hunk-review-changes / constellagent "submit to agent". |

## Shipped in Tempest PR Review (2026-12-06)

Tempest 3 (`MattFlower/tempest-rs`, PRs #34 and #37, v0.31.0–v0.34.0) implemented a native desktop PR Comprehension Workbench carrying ~14 of the ranked items above (`#1`, `#2`, `#6`, `#7`, `#8`, `#9`, `#11`, `#12`, `#13`, `#17`, `#18`, `#19`, `#20`, plus partial `#4` and `#5`). Full mapping (`#1`–`#21`) and practitioner lessons from real dogfooding are in [`notes/tempest-pr-review-field-notes-2026-12-06.md`](notes/tempest-pr-review-field-notes-2026-12-06.md).

Key additions surfaced by shipping (`practitioner` / `our own idea`, candidates to backport to `HR`):
- **Pre-comprehension triage gates (sidebar + header + `Ready only` filter):** CI checks rollup, mergeability/conflicts with base, reviewer approvals/changes-requested, and **waiting-for-review aging** measured from the latest `REVIEW_REQUESTED` / `READY_FOR_REVIEW` event (`<24h` neutral, `1–3d` yellow, `≥3d` red). Also gates opt-in background guide pre-building so tokens are never spent on drafts, failing CI, conflicts, or already-approved PRs.
- **Role-based diff breakdown (`Implementation / Tests / Documentation / Generated / Total`):** Extends `#8` beyond mechanical/move folding by defaulting headline diff size to **Implementation** (one-click alternating with **Total**) and making each category a live file filter in Changes.
- **Stay-in-flow review loop:** Inline Mermaid diagram rasterization (offscreen WebKit → Retina PNG with in-place Expand/Compact) instead of kicking the reviewer to a separate browser tab, plus persistent header **Submit Review** bar with persisted, batched GitHub pending inline comments (`POST /repos/.../pulls/.../reviews`).
- **Structurally distinct depth tiers (`#9`):** Keep `Brief` / `Standard` / `Deep` visibly distinct even without local git familiarity (`Deep` adds Subsystem Context + inline Chapter Roadmap).

## Changes (2026-11-23 sweep)

This section sits between the shipped table and the 2026-11-16 changelog. Open PR #31 inserts its
changelog after the 2026-11-17 section and before the second `## A. Ranked`, and appends to #1,
#2, #3, #5, #9, and #11. Open PR #33 inserts its changelog before the 2026-11-17 heading, and
appends to #1, #2, #5, #8, #9, #11, #12, and #16. Open PR #35 inserts item #19 between #14 and
#15, and its changelog after #17 and before the shipped table. The #3 source sits in the
course-evidence list, above the paragraph #31 appends after. The #11 pointer sits above "Why it
helps", above the lines #31 and #33 append around. #6 is in none of those diffs. The draft header
and the notes list are unchanged. Rank unchanged. No new numbered item. Notes:
[`notes/sweep-2026-11-23.md`](notes/sweep-2026-11-23.md).

- #6 "Ask about this". diffle 0.5.2, 2026-11-13. Pressing c comments on the selected words, and
  the comment reaches the agent. `diffle comments reply` answers in the thread. `diffle comments
  list` (0.5.0) prints the threads as JSON mid-review.
  [changelog](https://diffle.app/changelog/),
  [repo](https://github.com/moritzwilksch/diffle). Evidence: `vendor`. No X engagement found
  (X search 2026-11-10..23 returned nothing). The ordered tour is not a new item.
- Shipped. The same tour is an ordered walkthrough beside the diff. It shows the lines each
  section talks about, ends on the questions the reviewer needs to decide, and exports as one
  offline HTML file. Confirmation of the reading-order row, of "What I need from you", and of the
  one-HTML-file row. The reading-order cell records it. The other two rows are unchanged.
- #3 `teach-code` v2. Understand-Anything v2.9.8, published 2026-11-15T12:10:30Z.
  [release](https://github.com/Egonex-AI/Understand-Anything/releases/tag/v2.9.8). Per-file lessons
  aligned with the guided tour. Tour-covered files get detailed sections; others an overview.
  Lessons are generated on tour build, pruned when files leave the graph, kept on a partial
  update, and a tour rebuild refreshes their line ranges. The dashboard and the skills that read
  the graph report when saved analysis is stale. Evidence: `vendor`. A concrete design to copy
  for lessons that survive code changes. The same release's stdio MCP server is on the item.
- #11. Clicking a lesson section highlights its source lines. One-line pointer. Evidence:
  `vendor`. The lessons stay on #3.
- Notes only, not added to an item. intent-graph `ig`, an interactive architecture map and a diff
  view. Show HN 2026-11-21, no comments.
  [story](https://hackdot.org/story/50588411),
  [repo](https://github.com/mrzdevcore/intent-graph). Gnosis, Show HN 2026-03-03, 3 points, turns
  a pull request into a grouped, ordered slideshow walkthrough.
  [item](https://news.ycombinator.com/item?id=47230603). Older, not previously catalogued, the
  same pattern as the shipped reading order.
- X, 2026-11-20 through 2026-11-23. Mostly generic "comprehension debt" and "explain the diff
  before you ship" sentiment. No new tool or technique with real engagement. One practitioner
  habit post:
  [LiveLoveSEO](https://x.com/LiveLoveSEO/status/2124835605074858031) ("ask to explain the diff
  before i accept it", 4 likes). Noise-level. Note only.
- Rank: unchanged. The tool evidence is `vendor` only. No new row.

## Changes (2026-11-16 sweep)

The draft header, the notes list under it, and the shipped table rows are unchanged. Open PRs #13,
#17, #19, #21, #23, and #25 edit those. This section sits between the shipped table and the hand-off
list. The other sweep changelogs sit with the draft history, lower in this file. Headings #1 through
#17 stay numbered as they are. Notes:
[`notes/sweep-2026-11-16.md`](notes/sweep-2026-11-16.md).

- #9: GitHub Copilot Code Tour, in testing, from Lichin Lin (Design Engineer at GitHub), 2026-11-13.
  [post](https://x.com/lichinlin/status/2121233913406214200). X `public_metrics` read 2026-11-16
  ~13:35 UTC: likes 351, bookmarks 103, reposts 19, quotes 13, replies 28, impressions 18,223.
  Evidence: `vendor` + `engagement`. The strongest vendor evidence on this item so far. The demo's
  tone pad is secondhand. **Our own idea:** widen the two fixed depths to that two-axis re-render,
  still cost S. Echo, one social post, no official GitHub announcement:
  [vqv.me](https://vqv.me/s/qp7zi/).
- #11: the same demo's diagram. Nodes are the chapters. Edges are typed. A file:line chip opens the
  Diff tab. Wattenberger's prompt, on #14, asks for diagrams. The numbered chapters are a peer of the
  shipped reading order and of grouping. Those rows were left unchanged.
- #2: the demo's Diff tab shows "0/13 snippets". A peer of read-tracking. Secondhand. A count of
  snippets, not a timestamp.
- #14 and #3: Amelia Wattenberger, 2026-11-14.
  [post](https://x.com/Wattenberger/status/2121640552458281016). likes 122, bookmarks 170, reposts 6,
  replies 9, impressions 9,107. Bookmarks are above likes. Evidence: `practitioner` + `engagement`.
  **Our own idea** for the test: run that prompt verbatim against the current human-review page on
  one accelerate or limitless pull request, and score both with the #1 quiz.
- #7: Rasoi, Sahni et al., Columbia, including Lydia B. Chilton.
  [arXiv 2611.16293](https://arxiv.org/abs/2611.16293). The abs page says submitted 12 Nov 2026 (v1,
  2026-11-12T04:47:39Z). Qualitative field study, 12 developers, one week, their own codebases. No
  comprehension quiz in the abstract. Evidence: `measured-obs`. The structural map stays on #7.
- #17: Rasoi maps the architecture after each agent edit. That is a per-edit delta, beside this
  item's delta of the review page. The item body is unchanged. Open PRs #19, #21, #23, and #25 each
  insert on a line of that item. The study does not move it.
- #5 and #12: [gavel](https://github.com/photostructure/gavel), PhotoStructure, MIT, created
  2026-11-07, 4 stars and 0 forks (GitHub API 2026-11-16, matching the brief).
  [write-up](https://photostructure.com/coding/gavel/). The narrative's alternatives and why this
  approach are #5. Purpose-ordered parts, each with a tab and a brief, are #12. Per-part Approve and
  Reject, and the change-request loop, are in the hand-off list.
- Shipped HTML page: [krishhgg/pr-walkthrough](https://github.com/krishhgg/pr-walkthrough). GitHub API
  this session: 1 star, 0 forks, MIT. The brief said 0 stars. The backlog uses 1. One-line peer. The
  table row is unchanged. Open PR #21 edits it.
- Rank: unchanged. Measured evidence stays above vendor and practitioner evidence, so #9 stays below
  #1, #2, #4, #6, and #7. Rasoi is field evidence on #7. Code Tour is vendor. The rise the rules
  still allow is one place, above #8, which is cost M and a thin vendor source. The file leaves #9
  where it is. Moving that section would cut text open PRs #19 and #21 insert into. TARS, already on
  #9, was null on correctness. Nothing else moves. No new row. The tone pad widens #9 and stays cost S.

## Changes (2026-11-24 sweep)

This section sits after the 2026-11-16 changelog and before Hand off. Open PR #31 inserts its
changelog after the 2026-11-17 section and before the second `## A. Ranked`, and appends to #1,
#2, #3, #5, #9, and #11. Open PR #33 inserts its changelog before the 2026-11-17 heading, and
appends to #1, #2, #5, #8, #9, #11, #12, and #16. Open PR #35 inserts item #19 between #14 and
#15, and its changelog after #17 and before the shipped table. Open PR #37 inserts its changelog
between the shipped table and this 2026-11-16 section, and edits the reading-order cell. The #5
paper sits inside Sources, after Tracybot and before "The earlier report". The inline peer sits
after the Theseus paragraph on #5. The #9 line sits after the level-check bullet and before SAFE.
The #11 caution sits between "Why it sits here" and "Test". Those lines are in none of the four
diffs. The shipped table is unchanged. A trial merge with each of the four applied cleanly.
Rank unchanged. No new numbered item. Notes:
[`notes/sweep-2026-11-24.md`](notes/sweep-2026-11-24.md).

- #5 Decision log. Catalan et al., "Useful but Unwieldy: How Software Engineers Perceive the
  Design of Chain-of-Thought Explanations in Coding Agents"
  ([arXiv 2611.30894](https://arxiv.org/abs/2611.30894); Samsung R&D Philippines / Hanyang /
  UC Berkeley). Survey of 36, and semi-structured interviews, on chain-of-thought messages in
  Cline. Valued for transparency, scrutability, and trust. Too verbose, mismatched to expertise,
  and "detached" ("the agent monologue-ing, like it's talking to itself"). Engineers mostly skip
  them and "re-attach" only when they suspect an error, then scan the reasoning for the cause.
  They asked for "visual links of answers back to the chain of thought" and "grouping of relevant
  contexts and reasoning". The authors propose visible links from the chain of thought to the
  agent's output, building on Callisto. Takeaway: keep decisions short and collapsed by default,
  link each decision to the exact hunk it explains, and make the log the place to jump when a
  reader distrusts a hunk. Evidence: paper (qualitative, n=36, no controlled task measure). The
  method's interview count is 4. See the note.
- #9. One line. The same paper. Expertise mismatch was a main reason engineers abandoned the
  explanations. DC1 is an up-front "getting-to-know" step that asks expertise and goals.
- #11. Section 4.3 of the same paper. Fewer participants wanted visualizations for the source
  code (8.3%) than for the prose parts (19.4%). "Adding it (visualizations) to code would just
  be bloat". Diagrams should sit beside the code, not replace it. Filed here, not on #15. The
  interactive block already says it does not replace the page.
- Shipped reading order and grouping. [inline.dev Walkthroughs](https://inline.dev/docs/walkthrough.html).
  2–6 ordered layers, file ranges, and Mermaid diagrams; a visual recap with before/after
  wireframes and data-model and endpoint cards for UI and API changes; an "Ask inline" chat
  scoped to the diff. Off by default. Two passes by a fast model. The diff is frozen into a
  shareable link. Evidence: `vendor`. The bullet sits beside Theseus on #5, which already calls
  that change list a peer of these rows. The table cells are unchanged. Open PR #37 edits the
  reading-order cell.
- Rank: unchanged. No new numbered item.

## Hand off to Code Review Research Bot (review quality and bug finding, out of scope here)

- **Co-Review findings, verdict, and GitHub post (2026-11-11).** Proposed findings, a submit verdict, and an optional post of that review to GitHub. The audit guide, the check question, and coverage stay on #3, #1, and #2. [workflows](https://sdsvn.github.io/co-review/docs/guides/workflows/).
- **Greptile merge status and bulk approve (2026-11-11).** CI, conflicts, required approvals, and the Greptile review, plus sending an issue to a coding agent and approving or merging several pull requests together. The Tour tab and the ask stay on the understanding side. [post](https://www.greptile.com/blog/code-review-is-evolving).
- **CodeLens review actions (2026-11-11).** Comment, approve, or request changes through `gh`, and `codelens review --fail-on high`. The callers, the reach list, and the cache stay on #7, #8, and #17. [README](https://github.com/blong8334/codeLens).
- **Macroscope Check Run Agents**: custom agents on every PR as GitHub check runs
  ([X @svpino](https://x.com/svpino/status/2050262803475472687): 47 likes, 39 bookmarks;
  [X @ai_for_success](https://x.com/ai_for_success/status/2050261619939361210): 22 likes).
- **"Battle review"**: a second agent argues against each hunk's author explanation (nitpick / concern / blocking)
  ([hunk-review-changes](https://github.com/lucianghinda/hunk-review-changes)).
- **OpenAI's Codex plugin for Claude Code**: `/codex:review` and `/codex:adversarial-review` of uncommitted changes
  ([X](https://x.com/rezaul_arif/status/2043509181320413621), 1 like; not checked against OpenAI's docs).
- **OpenQodex**: OSS review CLI for unpushed and uncommitted changes ([X](https://x.com/DanKornas/status/2110154613680902197): 39 likes).
- **gavel, per-part verdicts (2026-11-16).** Approve lets the agent commit once comments are addressed
  and the required checks pass. Reject stops the agent. A change request on a line sends the agent
  back, and the reply stays in that thread. Each part keeps its own verdict. Review workflow. The
  brief and the split stay on #5 and #12.
  [write-up](https://photostructure.com/coding/gavel/).
  [repo](https://github.com/photostructure/gavel) (4 stars, 0 forks, GitHub API 2026-11-16).
- **Claude Code team review process**: incident-causing PRs used as a daily eval set; PRs merged more than doubled while
  the revert share fell by more than 40% (June–September). Article posted on @addyosmani's account
  ([X](https://x.com/addyosmani/status/2114604912520921136)).
- **Steinberger claim** (second-hand): auto-review in a separate session after the PR loses judgment
  ([X](https://x.com/4to1planner/status/2075105831230800376)). Unverified paraphrase of an interview.
- **LiveReview** (Hexmos, page dated 2026-11-07): a risk score, then automatic approval of a low-risk
  share of pull requests. The subtitle says 40–50%. The body says the lowest-risk 30–50%. Those figures
  are the page's. The same page describes summary decks and a short quiz on the diff. Both stay in this
  list. [post](https://journal.hexmos.com/introducing-livereview/).
- **lucidiff "Risks"**: severity plus failure mechanism, citations checked against the diff
  ([repo](https://github.com/Rishabjs03/pr-karpathy)).
- **Tembo automated review** that runs tests and builds before posting ([Tembo](https://www.tembo.io/blog/tembo-vs-boat));
  **Graphite AI Reviews** ([Graphite](https://graphite.com/)); **CodeRabbit** review findings
  ([docs](https://docs.coderabbit.ai/pr-reviews/walkthroughs)).
- Practitioner loop: Claude writes the code, then "codex to review uncommitted changes"
  ([X @dejavucoder](https://x.com/dejavucoder/status/2035238484261445807): 573 likes, 88 bookmarks).
- **Explainable AI and trust in AI-assisted code review**: within-subjects, n=34, three explanation levels. Full
  explanations gave the highest perceived trust (M=3.99/5) and moderate explanations gave the highest agreement
  with the AI recommendation (89.22%). No explanations were lowest on both. Explanation level did not
  significantly affect review time
  ([arXiv 2607.24601](https://arxiv.org/abs/2607.24601)).
- **Qodo's Codex plugin** (OpenAI, 2026-11-02): organizational context, codebase rules, and an independent review
  inside a Codex session, including across repositories, with findings returned before a pull request is opened
  ([post](https://openai.com/index/qodo-codex-plugin/)). A plain GET returned HTTP 403 on 2026-11-03; the page was
  read through a reader fetch the same day.
- **PR Explainer's severity findings** (critical, warning, good practice) shown in the editor
  ([site](https://prexplainer.com/)). The narrated tour stays on #15.
- **Level Up! AI-Driven Challenges and Adaptations to Code Review Practices** (Newman, Bird, Butler,
  Murphy-Hill). 24 interviews and a survey (n=2,590) at a large company. The reviewer role shifts
  to design and intent. AI-assisted authoring raises reviewer burden through a lack of author
  stewardship and PR size. Review quality, for the code-review backlog. Not a way for a person to
  understand a change
  ([arXiv 2611.18939](https://arxiv.org/abs/2611.18939)).
- **Proofline Maintainability and quality review (2026-11-20).** The 10 Nov 2026 post. It
  examines unnecessary complexity, implicit assumptions, duplicated responsibilities, and
  verification gaps introduced or worsened by a change. For each simplification candidate,
  the review must explain a concrete maintenance cost, cite the source, and suggest a
  smaller alternative. "Style preferences and unsupported concerns are excluded". The
  feature is off by default. Review quality. The walkthrough,
  Author check, Ask about this, and the Changed markers stay on #11, #18, #6, and #17.
  [post](https://proofline.sh/blog/faster-reviews-and-walkthroughs/).
- **CodeRabbit, code explainability for AI-generated PRs** (Brandon Gubitosa, 2026-08-13): check intent against the
  diff, read a walkthrough, trace blast radius, then read adversarially. The guide cites a 470-PR report for higher
  issue rates in AI-authored pull requests (10.83 issues per PR versus 6.45, readability more than 3×, logic and
  correctness 75% more common, error-handling nearly 2×, security up to 2.74×). Those figures are the guide's, and
  were not re-measured here
  ([guide](https://www.coderabbit.ai/guides/code-explainability-for-ai-generated-prs-a-reviewers-guide)).
- **PR Lens findings and autofix.** Bugs, security holes, and design notes on the diagram, with a one-click fix or a
  prompt for the coding agent ([site](https://prlens.dev/)). The animated diagrams stay on #7, #11, and #15.
- **Trail of Bits Review Walkthrough, findings half.** Each step can list bugs, security, validation, API design, or
  performance, with a severity, anchored to a diff line
  ([page](https://trailofbits.com/skills/review-walkthrough/)). The HTML walkthrough is a shipped peer.
- **Warp merge-risk, the score (2026-12-01).** Ben Holmes, 2026-11-29. A low, medium, or high
  merge risk from alignment, impact, verification, rollback cost, and error detection. The blog
  says impact and verification weigh the most. The skill keeps the numerical score out of the
  write-up. Review triage, for the code-review backlog. Impact, the recovery steps, error
  detection, and the show-me visuals stay on #7 and #11.
  [blog](https://www.warp.dev/blog/agent-risk-assessment-code-review),
  [skill](https://github.com/warpdotdev/common-skills/blob/main/.agents/skills/merge-risk/SKILL.md).
  [X](https://x.com/BHolmesDev/status/2127067108588618169): 250 likes, 419 bookmarks, 38 replies,
  17 reposts, 18,187 impressions (supplied 2026-12-01, not re-counted here).
- **Trail, review actions (2026-12-01).** Find problems on a selection, posting notes to GitHub as
  one review, and Edit mode, which lets Claude Code change files in Trail's checkout of the pull
  request. Explain in read-only Ask mode is #6. The fold is #20. Chapters are #8 and #11. Viewed
  marks are #17.
  [write-up](https://dev.to/johndiego/ai-writes-code-faster-than-i-can-review-it-so-i-built-trail-4jha).
- **f-labs html-code-review.** Severity-coded findings in the HTML artifact
  ([skill](https://github.com/f-labs-io/agent-html-skills/blob/main/plugins/html-skills/skills/html-code-review/SKILL.md)).
  The explainer half is a shipped peer.
- **th0rz05 pr-review-html.** Severity-rated findings the README says are tagged confirmed or plausible
  ([repo](https://github.com/th0rz05/claude-pr-review-html)). The reading-order report is a shipped peer.
- **ai-pr-review, review tips and the GitHub verdict** (2026-11-12). Tips are checked in a worktree and
  marked verified, concern, or blocked. The viewer can approve, request changes, or comment. The
  walkthrough was not added to #8. [repo](https://github.com/houshuang/ai-pr-review). GitHub API at
  2026-11-12T13:32:13Z: 9 stars, 4 forks, created 2026-03-12. The API returned no license.
- **GitWarren / prx.** Named on a tooling list. Not reviewed as products here
  ([X](https://x.com/vibeleaderboard/status/2117626768110596353): 1 like, 26 impressions, X API 2026-11-05).
- **Clipboard, evidence before the diff.** The post says an agent runs the change on a preview build and posts an
  evidence bundle (scenarios, what happened, screenshots, and what it could not cover) before a person opens the
  diff ([X](https://x.com/ClipboardEng/status/2117624478213537983): 1 like, 116 impressions, X API 2026-11-05).
  Those results are the post's. They were not re-measured here.
- **Warp, skip review when the effect is obvious (2026-12-03).** A software-factory post lets the
  agent skip adversarial code review when a change's full effect is obvious on sight (copy tweaks,
  flag flips, config), plus a security-check stage that escalates to human review
  ([X](https://x.com/BHolmesDev/status/2128230520068915221): 368 likes, 708 bookmarks, supplied with
  this sweep, not re-counted). Review policy. Not a way to understand a change.
- **Atlas Review, findings and verdict** (Loomtide, launch post 2026-11-10). Structured findings with file
  paths, severity, and suggested fixes. The app labels open high-severity findings as blocking approval.
  The marketing page says Atlas does not configure GitHub required checks or branch protection, and that
  the team decides when to merge. `reviewVerifier.js` describes two-pass verification for high and medium
  recommendations. An unsupported finding can be hidden or demoted. No measured false-positive rate was
  read. The walkthrough, the hunk question, the policy file, and the step-read marks stay on the
  understanding items. [site](https://loomtide.ai/atlasreview),
  [repo](https://github.com/Loomtide/atlas-review) (0 stars, GitHub API 2026-11-10T13:24:25Z).
  [X](https://x.com/avinashpdy/status/2119996488168231062): 3 likes, 0 bookmarks, 4 replies, 170 views,
  fxtwitter at that same clock read. X API `get_posts_by_id` returned `client-not-enrolled`.
- **Tufano et al., AI-generated code issues (2026-11-25).** "AI-Generated Code Issues: A Taxonomy
  from Repository Histories, AI Conversations, and Developer Interviews." 87 issue types from 914
  commits, 299 AI conversations, and 20 interviews. Review quality, out of scope here.
  [arXiv 2611.32676](https://arxiv.org/abs/2611.32676).
- **IronBee Code Review**: same launch post as Code Wiki. The post's note_tweet claims 67.4 F2 and 75.3 Recall
  on the Martian Code Review Benchmark ([X](https://x.com/serkan_ozal/status/2117633673461674225)).
- **Repowise v0.60 PR bot.** A reply on a review thread becomes a decision that later reviews apply, and the
  review names the decision it applied
  ([changelog](https://repowise.dev/changelog/v0-60-0), read 2026-11-06). The parsed-versus-drawn diagram rule
  stays on #7.
- **Qodo Auto Approval Workflows (Beta) (2026-11-19).** Same post as Agent Session Review on #5.
  Policy-based auto-approval as qodo-bot, from finding severity and category, blast radius, and
  Qodo rules. Guards for repositories, paths, and authors. On a new commit the approval is
  withdrawn if the PR no longer qualifies. The page also says a workflow can add a "Qodo approved"
  label without approving, and that an author who dismisses their own finding does not clear
  approval. The session-review half stays on #5, #8, and #16.
  [blog](https://www.qodo.ai/blog/introducing-auto-approval-workflows-and-agent-session-review/).
  Partnered article by @omarsar0, "Auto-Approving PRs for Coding Agents"
  ([X](https://x.com/omarsar0/status/2123054854100652258)). Counts supplied for this sweep, not
  re-counted: 179 likes, 356 bookmarks, 11 reposts, 11 replies, 31,076 impressions. The article
  says "Thanks to @QodoAI, for the partnership on this article." The Qodo launch post
  ([X](https://x.com/QodoAI/status/2123054786971152475)) was 13 likes, 2 bookmarks, 2 reposts,
  4 replies, 632 impressions.
- **When Passing Checks Do Not Establish Completion (2026-11-19).** Xueping Gao. Evidence
  interpretation in coding agents, not a person understanding a change.
  [arXiv 2611.22835](https://arxiv.org/abs/2611.22835), published 2026-11-17T14:17:43Z.
- **Corgi security and resilience (2026-12-07).** Corgi's security page (trust boundaries, where
  sensitive data goes, who may do what) and resilience page (fault trees, timing axis, sandboxed
  probes) are review-quality, out of scope here. The post is on #18.
- **ClaudeDevs, which PRs still need a human (2026-12-10).** Review policy, not a way to understand a change. The post says they wrote up how they decide which pull requests still need a human review ([X](https://x.com/ClaudeDevs/status/2130803209757458886), [blog](https://claude.dev/blog/our-prs-doubled-every-45-days/)). fxtwitter at 2026-12-10T13:34:12Z: 3,574 likes, 4,091 bookmarks, 199 reposts, 177 replies, 377,605 views. X API `get_posts_by_id` returned `client-forbidden`.

## Merged

- **Old #3 slice explainer, old #10 repo onboarding course, old #14 learner profile → #3 `teach-code`** (2026-11-01).
  They are the same skill at three sizes: one lesson, a course, and the state that connects them. `teach` shows the
  state layer is what makes a multi-session course work (mission, learning records, zone of proximal development).

## Changes (2026-12-01 sweep)

This section sits after Merged and before the 2026-11-10 changelog. The lines around that boundary
are in none of the open code-understanding diffs #31, #33, #35, #37, #39, #41, #43, #45, and #47.
Each of those that adds a changelog uses a different `##` boundary. #45 adds no changelog section.
A trial merge of this branch with each of the nine applied cleanly on 2026-12-01 and was not kept.
The draft header, the notes list, and the shipped table are unchanged. Open PRs edit them. Notes:
[`notes/sweep-2026-12-01.md`](notes/sweep-2026-12-01.md).

- #11 Grounded claims, and the HR build checks. explain-diff-html, Malav Shah, 2026-12-01.
  [write-up](https://dev.to/malav2110/i-built-an-ai-tool-that-explains-pull-requests-the-hard-part-was-making-it-checkable-2fc1),
  [repo](https://github.com/malav2110/explain-diff-html). GitHub API on 2026-12-01: 20 stars, 9
  forks, MIT. The shipped row still says 19 stars. That row was left unchanged. A check has to be
  shown to fail: the first grep/sed/awk validator passed every sample, adversarial pages exposed
  false passes and false fails, and the replacement parses the HTML into a tree. One broken page
  per check (short commit hash, Markdown link without `?plain=1`, quiz option named by position),
  each failing only its own check, plus one clean page. `file:line` links use the full commit
  hash, Markdown uses `?plain=1`, and the builder strips `x-access-token` and links only to
  github.com. 34 references across eight sample pages were unlinked before that. An unverified
  claim names the pull request, branch, or commit. Unresolved questions about a person's credit
  stay off the page. The bundle also has to load when the host project is CommonJS. Evidence:
  `practitioner`. show-me, read from
  [SKILL.md](https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md),
  is the text-diagram set on this row: call trees, component trees, shallow file trees,
  pseudocode, Mermaid, and `+`/`-` sketches that keep the surrounding structure. Evidence:
  `vendor`. Trail's rule that every hunk is in exactly one chapter, with a chapter of its own for
  anything unplaced, is a second source for hunk coverage. Diff Broker's "every hunk must be
  covered" is on open PR #47 and is not copied onto this branch. Evidence: `vendor`.
- #1 Quiz. The same write-up's blind quiz-taker, in progress: a second model sees the page without
  the answers. A miss means the explanation has a gap. An easy pass means the page gave the answer
  away. Evidence: `practitioner`. Cost unchanged.
- #2 Measure it. Six runs of one pull request produced 2,245 to 2,552 words, so one before/after
  pair cannot judge a prompt change. Also "should not trigger" evals (fix a test, review a pull
  request). The counts are the author's. Evidence: `practitioner`. The item stays the measurement
  row. Cost unchanged.
- #9 Two-depth. The same author is working on beginner and familiar levels, still in progress.
  Evidence: `practitioner`. TARS stays the measured result on this row. The row does not move.
- #5 Decision log. The credit rule above: a decision entry is the author's sourced why, and the
  page does not carry an unresolved question about someone's credit. Evidence: `practitioner`.
- #7 Blast radius. Warp's understanding half: a compact visual of what the change is wired into,
  impact including sensitive paths, a step-by-step rollback (two-way door or one-way door), and
  whether monitoring would catch a break. The "if this breaks" block is this note, not a new row.
  #10 keeps the fail-closed migration rollback. Evidence: `vendor` + `engagement`. X counts, as
  supplied for 2026-12-01 and not re-counted: 250 likes, 419 bookmarks, 38 replies, 17 reposts,
  18,187 impressions.
  [blog](https://www.warp.dev/blog/agent-risk-assessment-code-review),
  [post](https://x.com/BHolmesDev/status/2127067108588618169).
- #8 Lines to read. Trail's chapter order (data shapes, core, callers, tests, mechanical last) and
  the 8 chapters on the 29-file, 105-hunk pull request. Evidence: `vendor`. The row stays cost M.
- #20 Fold an unedited move. New row, cost S, target HR, status `proposed`. Confirmed absent on
  `main`: searches for `moved`, `relocat`, and `move-only` do not name a move-detection item. #8's
  idea already says "Collapse moves" inside a cost-M tree-sitter diff. The nine open pull requests
  were searched too. Their "moved" hits are diagrams of what moved, or an interdiff of lines that
  moved, not a pure-move fold. Trail, 0 stars, created 2026-11-25. The author's one pull request
  had 273 lines that only moved. Test: `git diff --color-moved=zebra` and `--color-moved-ws` on a
  real refactor in accelerate or limitless. An edited line that folds fails. Evidence: `vendor`.
- #6 Ask. Trail's Explain: Claude Code reads the repo at the head of the change, read-only Ask
  mode. Evidence: `vendor`.
- #17 Interdiff. Trail keys a Viewed mark to the hunk's content, so progress survives a new commit
  and only a hunk whose content changed comes back. The item body is unchanged. Open PRs #33, #35,
  #41, #43, and #47 insert on that item. Evidence: `vendor`. Cost unchanged.
- Hand-off: Warp's low/medium/high score, and Trail's Find problems, GitHub post, and Edit mode.
- Rank: existing rows stay in their order. Nothing moved up or down. #20 is the new row, placed
  after #10 and before #11. The reason is in that item. A 0-star write-up does not pass a measured
  row or a better-sourced cost-S row. #19 stays on open PR #35 and is not a heading on this branch.

## Changes (2026-11-10 sweep)

The ranked list is still 17 items, in the same order. No row was added, shipped, or rejected. Notes:
[`notes/sweep-2026-11-10.md`](notes/sweep-2026-11-10.md). The draft header on this branch is unchanged,
so it can merge with open PR #13, which rewrites that header. This section sits before the draft 2
changelog. Appending after Rejected shares an insertion point with open PR #17, and inserting before
Rejected shares one with #13. Trial merges of both branches, and of the two together, applied cleanly
and were not kept. The note has the commands.

- #2: White et al., arXiv 2611.12019, published 2026-11-09T07:56:58Z. Within-subjects, N=20 (22 completed,
  2 excluded). tDRT +11.2% with AI (chi-square 17.37, p<.001); quiz phase +6.9% in the results section
  (p=0.007; the introduction and the discussion print 6.93%). NASA-TLX p=0.180, SEQ p=0.161. Quiz 3.22
  vs 3.23 of 4 (p=.982), ceiling. Evidence is a within-subjects measurement on a small student sample,
  not `measured-RCT`. Self-reported ease and time-to-approve stay off the comprehension signal. The quiz
  and the extend task stay the guard.
- #1: the same paper's four-question quiz, after the reader's pass, with the AI closed. Ask harder
  mental-execution questions than a ceiling at about half perfect. `socratic-tutor`: a narrower question
  on a wrong answer, and unprompted recall before a level rises.
- Shipped hold-back: the paper's Displacement theme. Roughly a quarter, the paper's own phrase, read the
  explanation instead of the code. One quoted line is in the note.
- #3: Jane Street `socratic-tutor`. Diagnostic of 3–5 questions, a 0–5 map rendered after each change,
  earned levels, spaced review that can drop a level, then a final assessment. GitHub API at
  2026-11-10T13:24:25Z: 3140 stars. Compared with `teach`, already cited on this item: `teach` does not
  place the learner with that diagnostic or render this map. The skill is a generic tutor. X is a promo
  post by @0xRicker (fxtwitter views 3737 at the same clock read; the brief said 3732). Evidence:
  `practitioner` + `engagement`.
- #9: the 0–5 map is the level check, with earned levels. The paper does not vary explanation depth, so
  it is not cited on #9. #13 ("Who to ask") is unchanged: the skill never names a person.
- Shipped reading order: Atlas Review's step-by-step walkthrough, explanation beside the diff, for a
  local branch and for a pull request. [repo](https://github.com/Loomtide/atlas-review), 0 stars at
  2026-11-10T13:24:25Z, MIT, macOS and Windows. The README says Linux packages are not published. The
  launch post is 2026-11-10. `docs.atlasengine.dev` did not resolve (NXDOMAIN), so it is not cited.
- #6: Ask Atlas from a finding or a selected diff hunk. #10: versioned `.atlas/review-policy.json`.
  #17: walkthrough steps marked read, kept in the browser. The review target that was verified is a
  local branch's commits before push. A test in the repo says an uncommitted edit does not move the
  branch review's head SHA.
- Hand-off: Atlas findings, severity, the in-app "blocks approval" label, and two-pass verification.
  The marketing page says Atlas does not set GitHub branch protection.
- Ranking is unchanged. The paper tightens #1 and #2. 3140 stars and a promo post do not move #3 above
  them. Atlas is a peer of a shipped row, at 0 stars and 3 likes, so it does not enter the ranked list.

## Changes in draft 2 (2026-11-01)

- #3 rewritten as `teach-code` (merges old #3, #10, #14). Ranked #3, unchanged position.
- #1 quiz: added `teach`'s answer rules and the "shuffle in the renderer, not the prompt" fix.
- #6 Ask: added `teach` issue #519 context.
- #8 two-depth background: added the level check (`teach`'s most reported gap).
- New #10 "Who to ask" (from `teach`'s "wisdom → community" idea).
- Old #11–#13 keep their content as #11–#13. Old #10 and #14 removed (merged).

## Changes (2026-11-13 sweep)

The draft header stays draft 5. Headings #1 through #17 are unchanged, so open PRs #13, #17, #19,
#21, and #23 still cite them. PR #23 adds heading #18 on its own branch. This branch does not.
The 2026-11-13 changelog sits between the draft 2 and draft 3 sections. PR #23's changelog sits
between draft 3 and draft 4. A separate line above the ranked list links
[`notes/sweep-2026-11-13.md`](notes/sweep-2026-11-13.md). It is not under the notes list. PR #13
rewrites that list, and PR #23 already inserts its link there. The shipped-table rows are
unchanged. PR #13 edits the reading-order row, PR #21 edits the HTML-page row, and PR #19 edits
the visuals row. Rank is unchanged. Every finding folds into an item that is already ranked.
Notes: [`notes/sweep-2026-11-13.md`](notes/sweep-2026-11-13.md).

- #5: Theseus, a paid GitHub guide beside the diff. Starter is $99 a month for 100 guides
  ([pricing](https://theseus.dev/pricing)). Hooks in Claude Code, Codex, and OpenCode, plus Linear
  and Jira, feed a Motivation that includes alternatives considered. Evidence: `vendor`. No launch
  date on the homepage, the guides page, the pricing page, or the quickstart, read 2026-11-13.
  The change list is a peer of the shipped grouping and reading-order rows. Not a new row.
- #11: Theseus puts an explicit Unknown in the change list. The homepage demo is "6 changes · 1
  unknown", including "Unknown: does the production Worker have the new secret bound?"
  ([home](https://theseus.dev/)).
- #11, #1, and #4: "Does Confusing Code Confuse LLMs? A Pilot Study on C++"
  ([arXiv 2611.15575](https://arxiv.org/abs/2611.15575), published 2026-11-11T14:59:11Z).
  Explanation accuracy stayed about 100% across nearly all atoms. Output prediction fell on some
  atoms. Evidence: `measured-obs` (pilot, small). **Our own idea:** a fluent explanation is weak
  evidence the model traced the code. The quiz and the worked example should each include an
  output check. A confident explanation is not a grounded claim. One line on each item. Rank
  stays put.
- #6, #7, and #8: crisperity/code-walkthrough, a Claude Code plugin and a shipped peer of the HTML
  page. Ask in place can edit the page locally (#6). The call graph names a function called from
  everywhere versus a leaf (#7). Inside a theme, callers come before callees (#8). GitHub API at
  2026-11-13T13:21:22Z: 5 stars, 0 forks, created 2026-09-15, last push 2026-11-09, MIT.
  Evidence: `practitioner`, low popularity.
  [repo](https://github.com/crisperity/code-walkthrough).
- #17: Theseus's daily digest of codebase themes. It does not move the item. The guides page also
  keeps each push's guide and marks what changed.
- Cline v3.39 Explain Changes, published 2025-12-02, is an old shipped peer. Inline comments on a
  multi-file diff, including why, from the task conversation. `/explain-changes` covers any git
  diff. It was not in `notes/` on main. Not a new row
  ([post](https://cline.bot/blog/cline-v3-39-explain-changes)).
- Hand-off: nothing new for review quality. PR Explainer's findings half is already handed off.

## Changes (2026-12-02 sweep)

Notes: [`notes/sweep-2026-12-02.md`](notes/sweep-2026-12-02.md).

- #1 Quiz. Explanation Gate, arXiv 2602.20206: randomized, N=78 novices, teach-back judged on a SOLO rubric
  before AI code could be applied. AI-off maintenance failure 77% unrestricted vs 39% gated, median 14.2
  minutes added. Evidence: `measured-RCT` (novice sample). Proposes an optional "explain it back" box after
  the pass, scored against the `path:line` fact checklist, result in the export, no gate. Quiz cost unchanged;
  the box is S–M.
- #15 Animated explainer. Peter Yang's video-explainer: frame-pinned review comments, an eval checklist that
  asks for claims verified against the user's files, 10 automated QA checks, and a second agent that rejects
  slide-like frames. Its default "general" audience strips file paths, which a change video cannot do.
  Evidence: `vendor` + `engagement` (1,388 likes, 2,014 bookmarks, 79,365 impressions, X API 2026-12-02).
- #9 Two-depth. Chris Graffagnino's explain-diff: summary, teach-me, and expert modes, chosen by the reader.
  Evidence: `vendor` (28 stars).
- #5 Decision log. arXiv 2612.01940: decisions are the human contribution and agents leave traces of them;
  identifying them automatically is an open question. Evidence: position paper.
- Hand-off to Code Review Research Bot (not ranked here): arXiv 2612.01434 (Treude, review by exception),
  arXiv 2612.01914 (code slop in long-horizon agents), arXiv 2612.00544 (effort opacity in review of
  AI-assisted work).
- Rank: no row moves and no new row. The Explanation Gate strengthens #1, which is already first. #19 stays on
  open PR #35 and #20 on open PR #49; neither is a heading on this branch.

## Changes in draft 3 (2026-11-02)

- #1 and #2: (Im)Paired Programming added as supporting `measured-RCT` evidence. #2's test adds an "extend it
  without the agent" task beside the quiz. The same task is in #3's test.
- #3: Floorplan added as the map-style baseline, and as a second baseline arm in the v2 test (beside DeepWiki).
  "Start from a screen or endpoint the reader already knows" is folded into #3's opening. It is how the lesson
  starts, so it stays in this skill.
- #5: DiffNotes and Flatbread added as sources.
- #7: Floorplan's deterministic scan (model only for names; request-to-endpoint matching). Dyff noted on #7 and on
  the split advisor (#10).
- #8: TARS added as a caution. Cost stays S. Quiz score stays the guard.
- New #9 "Per-repo explanation rules file", from DiffNotes' `.diffnotes.yml`. Cost S, target HR. Placed under
  #6–#8 and above the split advisor: `build --check` makes it cheap, and it only fires when a rule matches, on
  one low-engagement source.
- New #12 "Explain the core change from two or three angles". Cost S, target HR + #3, below "Who to ask". The
  education RCT's open-ended gain was not significant after Bonferroni (p=0.095).
- "Who to ask" is now #11. The old #9–#13 are now #10–#11 and #13–#15.
- Shipped reading-order notes: Replicas Review guided tour.
- Hand-off: the XAI trust study ([arXiv 2607.24601](https://arxiv.org/abs/2607.24601)).

## Changes (2026-12-07 sweep)

This section sits before the 2026-12-04 changelog. Open PR #57 is a code-review sweep and does not
edit this file. Source lines were appended on #1, #3, #4, #6, #7, #9, #11, #15, #18, and #19. There
is no `RESEARCH.md`. The draft header is unchanged. Notes:
[`notes/sweep-2026-12-07.md`](notes/sweep-2026-12-07.md).

- #18 Intent map. Corgi (Saef Taher, DEV, posted 2026-12-05): before the lines, what the change is
  for, which components it touches, what the task asks for that the code does not have yet, and which
  edits the task does not mention. The architecture map marks the missing parts. That
  missing-from-the-task side is new to #18, which lists unexplained edits. Evidence: `practitioner`,
  unverified. No user study. GitHub API 2026-12-07T13:34:23Z: herdr-corgi 10 stars, 2 forks. No X
  engagement supplied. The post's claim, not evidence here: Chen and Stratton, a Harvard working
  paper, 655 companies, 12 months after adopting coding agents, pull requests opened +35.7%,
  review-request-to-merge time +56.1%. Self-reported cost on the demo pull request with Sonnet:
  about $0.80, $0.32 of it the analysis.
- #19 Attention and the five-minute path. Corgi groups the diff into layers by intent (data model,
  API, consumer), ordered by risk or by reading order. Each layer says how closely to read it. Files
  are ticked as viewed. legibify stops at the first enough layer and opens with a 3-line verdict
  (what, why, biggest risk). GitHub API at the same clock read: 7 stars (the brief said 0).
  Evidence: `vendor`, unverified. No re-rank.
- #4 and #15. Corgi shows sample values next to changed lines, "the way a debugger would," and draws
  a state diagram when a status move changes. code-slowmo runs real code line by line with changing
  values highlighted. Example pages `examples/puck-drop.html` and `examples/puck-undo.html` on the
  Puck editor. Evidence: `vendor`, unverified.
- #6 Ask. Corgi: ask the map about a card, a layer, or selected lines. The answer highlights the
  cards and edges and links evidence by `file:line`.
- #7 Blast radius. Corgi's architecture map of touched components and how calls between them
  changed, with click-through to the file and drill-down. Parts the task asks for that are missing
  are #18.
- #9 Two-depth. code-slowmo's checker refuses a page with jargon, overlong steps, or unexplained
  code names, and every code name gets a hover explanation. A cheap lint for the newcomer depth.
  The brief said 0 stars. GitHub API at the same clock read: 33 stars, 2 forks. Evidence: `vendor`,
  unverified.
- #1 Quiz. code-slowmo's "guess what happens next" steps, the same predict-then-run move as the
  PRIMM note. legibify's quiz turns into flashcards.
- #3 teach-code. code-slowmo explains an existing repo from one question, not only a diff.
- #11 Grounded claims. legibify: every claim traces to `file:line`, observations stay apart from
  hypotheses, and the page ends with what still needs verification. The agent writes a JSON model
  and `build.mjs` refuses to build on any error or warning. Same pattern as Glimpse. Karpathy's
  post (2026-10-02) is the origin of the layering, in the notes. No engagement numbers. Not cited
  here before this sweep.
- Motivation, notes only. No item change. *Why Johnny Can't Vibe: The Competence Paradox of
  AI-Assisted Software Development*, [arXiv 2611.36449](https://arxiv.org/abs/2611.36449). Mixed
  methods: 116 survey respondents, 14 observed developers. Developers delegate generation, keep
  critical decisions, take on planning and verification work, and sometimes accept AI code they
  cannot fully verify or explain. Background for why this backlog exists. This file has no
  Motivation heading. Evidence: `measured-obs`.
- Hand-off: Corgi's security page (trust boundaries, where sensitive data goes, who may do what)
  and resilience page (fault trees, timing axis, sandboxed probes). Review quality. Out of scope
  here.
- Rank: unchanged. No new row.

## Changes (2026-12-16 sweep)

This section sits after the 2026-12-07 changelog and before the 2026-12-04 changelog. Open
PR #62 inserts its 2026-12-09 changelog after the 2026-12-08 section and appends at the
ends of #1, #3, #5, #7, #8, #11, #16, #18, #19, and #20. Open PR #64 inserts its 2026-12-10
changelog after the 2026-12-03 section and appends on #1, #3, #6, #7, #8, #11, #15, #17,
and #21, plus one hand-off line. Open PR #66 inserts its 2026-12-11 changelog between the
2026-12-04 section and the 2026-12-08 heading, and inserts on #5, #8 (after LeadDev), #11
(before Why it helps), and #19 (before Why it helps). Open PR #68 inserts its 2026-12-14
changelog after the 2026-11-25 section, at the end of the file, and inserts on #4 before
Why it helps, on #8 before the Qodo reading plan, on #11 before Back to the code, on #19
before Test, and on #21 before Codex Capture. Open PR #70 inserts its 2026-12-15 changelog
after the 2026-11-09 section and before the 2026-11-25 heading, and inserts on #7 after
Nodeway, on #8 before LeadDev, on #11 between Glimpse and Graphify, and on #21 between
Why it helps and Why it sits here. This sweep's lines sit clear of those anchors: #4, #8,
#11, and #21 after each Idea bullet; #17 after Test and before Flyovers; #18 after the
Corgi bullet; #19 after the Garden sources bullet. #7 is not edited. The cross-ref is on
#21. The draft header is unchanged. There is no `RESEARCH.md`. Notes:
[`notes/sweep-2026-12-16.md`](notes/sweep-2026-12-16.md).

- #18 Intent map. grsp, native macOS app, open source
  ([site](https://grsp.app/), [docs](https://grsp.app/docs),
  [changelog](https://grsp.app/changelog)). Read-only worktree. "Runs on your Claude Code
  or Codex subscription." No API keys. 0.1.0 on 3 Oct 2026, 0.1.1 and 0.1.2 on 8 Oct 2026,
  0.2.0 on 9 Oct 2026. Gist: "Author says" next to "Code does", "with a callout when they
  disagree." Evidence: `vendor`. No user numbers on the pages read.
- #21 Before and after, and #7 blast radius. The same docs. "Every entry point whose
  behaviour changes, and the ones the PR should have touched and didn't." Change status
  comes from the diff, never from the model. The missed entry points are #7. #7's body is
  unchanged.
- #19 Five-minute path, and #4 worked example. The same docs. "Route, service, policy,
  write, event. Each block has a note, its code, and the branch that's taken." A What if
  offers two or three values and re-routes the chain. "Based on reading the code", not a
  captured run. That is #4's *inferred* label.
- #11 Grounded claims. The same docs. "Every reference the agent returns is checked
  against the worktree. What fails is dropped." The agent never supplies code text.
- #17 Since you last looked. 0.2.0 reviews a commit, or everything pushed to a branch
  since you last looked. "The commit message stands in for the PR description." The item
  stays the interdiff of hunks and notes since the last page.
- #8 Lines to read, and #19. [@vboykis](https://x.com/vboykis/status/2132853968422498530),
  2026-12-15. fxtwitter on 2026-12-16: 79 likes, 19 bookmarks, 6 reposts, 8 replies.
  Inside-out order: start with one method, increase complexity. LLMs work top-down. Offer
  the inside-out order as a choice. Garden's `bottom-up` layout, already in "Changes
  (2026-11-20 sweep)", is the closest prior art. The 2026-12-14 sweep's @vboykis post is a
  different status, on #4. Evidence: `practitioner` with real `engagement`.
- #11 Diagrams, and #21 before and after. [@tldraw](https://x.com/tldraw/status/2132869306639859825),
  2026-12-15. fxtwitter on 2026-12-16: 22 likes, 10 bookmarks. An agent in Cursor read a
  codebase and drew the video-processing flow as 54 shapes on a tldraw canvas via the
  tldraw MCP. Steve Ruiz, "Text is not enough", 30 Mar 2026: the canvas is editable and
  the agent sees the edits, and a change can be shown with the old approach on the left
  and the new approach on the right. Evidence: `vendor`, weak.
- Test, not run. Our own idea, on #8. On one real multi-file pull request, produce the
  same walkthrough top-down and inside-out, and time a reader answering the same three
  `path:line` questions.
- Hand-off. grsp's Review tab: AI findings, a verdict, post to GitHub. Code review. Not
  added to the hand-off list.
- Notes only. Molléri and Martini, "When Coding Outpaces Understanding: Making Cognitive
  Debt Observable in AI-Driven SE", PROFES 2026, LNCS 17339, pp. 503–510, first online
  28 Nov 2026
  ([chapter](https://link.springer.com/chapter/10.1007/978-3-032-45954-1_33)). The
  abstract argues for an "AI-induced comprehension gap" and to "treat understanding as a
  deliverable". Position paper. The abstract reports no measurements. No item line.
- Trial merges of #62, #64, #66, #68, and #70 into this branch were clean, including all
  five on one throwaway. The throwaway was deleted. Nothing from those branches is in this
  one.
- Rank: unchanged. No new row.

## Changes (2026-12-17 sweep)

This section sits after the 2026-12-16 changelog and before the 2026-12-04 changelog.
Open pull request
[#75](https://github.com/MattFlower/agentic-dev-research/pull/75) edits
`research/automated-code-review/` only. The understanding sweeps through
[#72](https://github.com/MattFlower/agentic-dev-research/pull/72) are on `main`. No
open branch was editing this file. The new item, #22, sits between #19 and #15. Source
lines were appended on #1 (after Productive Friction), #11 (after the tldraw bullet),
#15 (after GitDiagram), #16 (after PR Atlas), #17 (after Code Visualizer), #19 (after
PR Atlas), and #21 (after Codex Capture). The shipped table, the rejected items, and
the draft header are unchanged. There is no `RESEARCH.md`. Notes:
[`notes/sweep-2026-12-17.md`](notes/sweep-2026-12-17.md).

- New #22 "Publish the human-review walkthrough as a commit-pinned PR artifact, and mark
  it stale when the head moves", `proposed`, cost S, target HR. GitHub changelog, 15
  December 2026
  ([changelog](https://github.blog/changelog/2026-12-15-pull-request-artifacts-public-preview/)).
  Pull requests have an Artifacts tab. Each account enables it under Feature preview.
  Markdown, with images and video, or
  self-contained interactive HTML. "Each artifact can be tied to a specific commit, so
  you know which version it describes." Code tours, architecture diagrams, and
  before-and-after screenshots are listed uses. Publish with
  `PUT /repos/{owner}/{repo}/pulls/{pr_number}/artifacts/{name}`, `gh pr-artifact`
  ([repo](https://github.com/github/gh-pr-artifact)), or GitHub MCP Server v2.3.0 or
  later. The changelog and the docs both say v2.3.0. The release was published
  2026-11-24. REST types are `generic` (Markdown, the default) and `embedded_html`
  (HTML, required on every write)
  ([REST](https://docs.github.com/en/rest/pulls/artifacts),
  [reference](https://docs.github.com/en/pull-requests/reference/pull-request-artifacts)).
  The CLI pins to the current head unless `--commit` says otherwise. The default list
  keeps the head's version and an unassociated fallback, and omits an artifact with
  neither. The docs do not say the tab prints "stale". Our own idea: a version whose
  commit is not the head is stale, and the page names its commit. Getting-started
  recipes refuse to publish if the pull request has closed or its base or head
  changed during generation
  ([repo](https://github.com/github/pr-artifacts-getting-started)).
  Camilla Moraes (X bio "Product Manager @github") posted the repo and the Code Tour
  and PR Collision Detector examples. The README credits the GitHub pull requests team
  and does not name her. fxtwitter on 2026-12-17:
  [@github](https://x.com/github/status/2133372891727077869) 1,041 likes, 320 bookmarks
  (the brief's X API read said 1,040 likes);
  [@moraes_c_](https://x.com/moraes_c_/status/2133279420261556436) 117 likes, 151
  bookmarks;
  [@moraes_c_](https://x.com/moraes_c_/status/2132921524520956060) 118 likes, 91
  bookmarks. X API `get_posts_by_ids` returned `client-forbidden`. Evidence: `vendor`
  + strong `engagement`. No outcome data.
- Rank. #22 sits after #19 and before #15. Cost S, and it reuses the page, which is why
  it sits above #15 (cost M, gated) and #16 (cost M, limitless evidence report). It
  does not pass #19 or #14. #19 chooses what a five-minute reader opens. #14 has a
  measured result. This row is where the page is published, and which commit it names.
  Engagement does not move it higher. No other row moves. The heading is 22 so #1
  through #21 keep their numbers.
- #11. The commit-pinned `file:line` links stay on #11. The tab is #22.
- #15. Codex Capture still has no documented binding between a recording and a commit.
  PR TV is a note on this item, below.
- #21. Before-and-after screenshots are a listed artifact use. The behavior steps stay
  on #21.
- #1. The quiz stays on #1, including a re-quiz only on what changed. An artifact for
  an older SHA is not the quiz of the current head. The re-quiz was already #1 (Diff
  Broker, 2026-11-30), not #17.
- #19. The getting-started Assessment's "where to focus" line is not the two axes.
- #16 and #17. #16 stays the limitless evidence-report attach. The privacy rule on
  #16 still applies. #17 stays the interdiff of hunks and notes. The default list
  omitting an old pin is #22.
- #15, notes on the item. Scrimba PR TV,
  [pullrequest.tv](https://www.pullrequest.tv/). One MCP server, narrated pull-request
  videos. No launch date on the page. Evidence: `vendor`, weak. The 2026-11-03 sweep
  already left Scrimba Explain's vendor pitch off the ranked sources. The video
  warning on #14 still applies.
- Hand-off. Copilot code review's overview artifact summarizes findings. Review
  quality. Not added to the hand-off list. PR Collision Detector flags other open
  pull requests. Merge planning. Not filed here.
- Notes only. No item line. Santos, Magalhães, and de Souza Santos, "Software
  Professionals and AI: A Thinking Partner or a Substitute for Human Reasoning?",
  [arXiv 2612.21032](https://arxiv.org/abs/2612.21032), v1, 13 Dec 2026. Survey of
  239 software professionals from 30 countries. Results, WQ2: 64.0% reported that AI
  sometimes allows them to complete technical work without fully understanding it.
  The statement is "AI tools sometimes allow me to complete technical work without
  fully understanding it." Self-report. A different paper from arXiv 2611.24216,
  already on #2.
- Preview risk, on #22. The pull request artifact pages read this sweep do not state
  the HTML sandbox limits. The issue-artifact docs are a different feature and were
  not used as a limit.
- Rank: new #22 after #19 and before #15. No other row moves.

## Changes (2026-12-04 sweep)

This section sits before the 2026-12-03 changelog. Source lines were appended at the end of #5, #7,
#10, #11, and #19. Notes:
[`notes/sweep-2026-12-04.md`](notes/sweep-2026-12-04.md).

- New #21 "Behavior before/after per entry point", `proposed`, cost M (S–M for a v1), target HR.
  Ranked directly after #7. List every entry point the change touches and show plain-language behavior
  before and after, each step citing `file:line` at base and head. Coverage checks, and verified versus
  inferred, with a gap where a surface could not be traced. Test-only citations do not count as
  verified. Flowmaps pull-request previews, `vendor`, unverified
  ([previews](https://docs.flowmaps.ai/pull-requests/previews.md),
  [accuracy](https://docs.flowmaps.ai/trust/accuracy.md),
  [changelog](https://docs.flowmaps.ai/changelog), 2 December 2026, flow page as an editor, Overview of
  verification, endings, and gaps). Launch post
  ([X](https://x.com/flowmapsai/status/2128520699224432916), 0 likes). Practitioner reply
  ([X](https://x.com/enekes_abel/status/2128508707067560246), 1 like). Evidence: weak (`vendor` + one
  `practitioner`). The human-review shape is our synthesis. #7 and #11 each cross-link in one line.
- #5 Decision log. TraceMetis, [arXiv 2612.05953](https://arxiv.org/abs/2612.05953): a goal tree from
  unmodified agent logs; 14 agent users, 142 of their own sessions; 78.7% of trees judged helpful,
  86.8% for sessions longer than 450 actions. Lesson: group by goal, show only exceptions, link each
  line to the session step. Estes et al., [arXiv 2611.40622](https://arxiv.org/abs/2611.40622) (NC
  State, position paper, no user study): short trajectory summaries, every item traceable to trajectory
  steps, the agent's claims separate from recorded tool outputs, and a project's own test separate from
  a script the agent wrote. No re-rank.
- #19 Five-minute path. [@o_kwasniewski](https://x.com/o_kwasniewski/status/2128492364553494715) (34
  likes, 11 bookmarks) is building a walkthrough that highlights what to check, rendering Pierre diffs
  as HTML in T3 Code. Reply
  ([X](https://x.com/shikheronline/status/2128550637118058891), 0 likes): "the agent writes 40 files and
  i need to know which 3 to read". Another reply names Plannotator's guided review
  ([X](https://x.com/przytrzask/status/2128512436764332226), 1 like). Signal: moderate practitioner
  interest. No re-rank.
- #10 Rules file, notes only. Enji Guard Cognitive Debt audit
  ([X](https://x.com/pu3an0v/status/2128823335354069320), 2 likes, `vendor`, unverified): product rules
  and the reasons behind them, checked against docs, code, tests, and pull-request history, then saved
  beside the docs with a test. Low signal. No re-rank.
- Rank: new #21 directly after #7. No other row moves.

## Changes (2026-12-11 sweep)

This section sits after the 2026-12-04 changelog and before the 2026-12-08 changelog. Open
pull request [#62](https://github.com/MattFlower/agentic-dev-research/pull/62) inserts its
2026-12-09 changelog after the 2026-12-08 section, and appends on #1, #3, #5, #7, #8, #11,
#16, #18, #19, and #20. Open pull request
[#64](https://github.com/MattFlower/agentic-dev-research/pull/64) inserts its 2026-12-10
changelog after the 2026-12-03 section, and appends on #1, #3, #6, #7, #8, #11, #15, #17,
and #21. This sweep does not edit those anchors. Trial merges of each branch into this one
were clean, and a throwaway merge of #62 then #64 was clean. Those merges were aborted.
Nothing from them is in this branch. Source lines were added on #5 (before the
Estes bullet), #8 (before "Why it helps"), #11 (before "Why it helps"), and #19 (before
"Why it helps"). #5's tag list gains *inferred*. There is no `RESEARCH.md`. The draft
header is unchanged. Notes:
[`notes/sweep-2026-12-11.md`](notes/sweep-2026-12-11.md).

- #5 Decision log. Tracetoon, a skill and CLI
  ([site](https://tracetoon.com/), [repo](https://github.com/Tracetoon/tracetoon)). It
  writes the pull-request text from session logs already on disk. Before any model writes,
  it builds a deterministic evidence graph in Relate (an embedded graph database written in
  Rust, the successor of cypherlite). The homepage chain is request, agent edit, hunk,
  commit sentence, test run. The README diagram hangs the test run off the edit. The brief
  names the function that owns each behavior and marks new against only-changed. GitHub API
  at 2026-12-11T13:35:59Z: 5 stars, 1 fork, Apache-2.0. Evidence: `vendor`, self-reported.
  No re-rank.
- #11 Grounded claims. The same tool. Every sentence has a receipt. "All tests pass" is
  allowed only when a logged run shows it. A run that passed before the last edits is
  described that way. Vendor self-report on 61 real PRs: picks 72-9 (Opus 5.5) and 111-19
  (Sol 6.1) over the agent alone; factual errors per PR 0.16 vs 0.32 on Opus. The page says
  the same 61 PRs tuned the tool and evaluated it, with no held-out set. On the
  graph-versus-no-graph table, the page says Codex confirmed errors were 0.33 vs 0.16 per
  PR. The earlier 5-PR
  report: 18-1 (6 ties) and 12-1 (12 ties) against its no-graph workflow, at 59% and 65% of
  the token cost ([report](https://tracetoon.ai/evidence-graph.html)).
  [@AgenticAIFdn](https://x.com/AgenticAIFdn/status/2131048989076181263), fxtwitter at
  2026-12-11T13:35:59Z: 6 likes, 671 views. Low engagement. X API `get_posts_by_id` returned
  `client-forbidden`.
- #5, same item. wy, a Rust terminal UI
  ([DEV](https://dev.to/grandimam/wy-a-rust-terminal-tool-for-understanding-why-ai-generated-code-changed-385n),
  [repo](https://github.com/grandimam/wy)). It separates a recorded justification, an
  explanation generated afterward, and a choice whose motivation is unknown. The tag list
  gains *inferred* for the middle case. *not stated* stays the unknown case. GitHub API at
  the same clock: 8 stars, 0 forks, MIT, archived, last push 2026-10-15. Evidence: weak.
- #8 Lines to read. ndrstnd
  ([site](https://truizlop.github.io/ndrstnd/),
  [repo](https://github.com/truizlop/ndrstnd)). A dependency-ordered build path is an
  alternative reading order. Each step states its goal, what you now have, and what it
  defers. GitHub API at the same clock: 88 stars, 3 forks, Apache-2.0, created 2026-07-08,
  last push 2026-12-11. Evidence: open-source tool, no user study.
- #19 Five-minute path. The same tool's chapter tags (behavior, security, performance,
  refactor) are focus areas. A line says to know in ten seconds where to spend the next ten
  minutes. Its five attention colors are one scale for where the risk lives. This item keeps
  attention and risk apart.
- Test, not run. For #5 and #11: run Tracetoon on one real limitless or accelerate branch
  with a Claude Code session log, compare its hunk-to-prompt links with human-review's
  decisions block, and count hunks with a traced origin and any claim with no receipt. For
  #8 and #19: run ndrstnd and human-review on the same real agent branch, compare chapter
  count with human-review's groups, and check whether every hunk lands in a chapter.
- The zoom dial on the ndrstnd page was read. It moves one story from a summary down to the
  raw hunks. It is not an algorithm stepper and not a narrated tour, so it is not filed on
  #15.
- Rank: unchanged. No new row.

## Changes (2026-12-08 sweep)

This section sits after the 2026-12-04 changelog and before the 2026-12-03 changelog. Open PR
#58 inserts its 2026-12-07 changelog immediately before the 2026-12-04 heading, and appends on
#15 after the 2026-11-25 narrated-video bullet. This sweep's #15 line is after the Flyovers
bullet, which that pull request does not touch. #21's body is not in that diff. There is no
`RESEARCH.md`. The draft header is unchanged. Notes:
[`notes/sweep-2026-12-08.md`](notes/sweep-2026-12-08.md).

- #15 Narrated and video walkthrough. OpenAI Codex Capture, launched 2026-12-07 20:27 UTC
  ([X](https://x.com/OpenAIDevs/status/2130036423755780118)). fxtwitter at 2026-12-08T13:34:38Z:
  5,144 likes, 303 reposts, 345 quotes, 284 replies, 2,502 bookmarks, 396,139 views. X API
  `get_posts_by_id` returned `client-forbidden`. Evidence: `vendor` (first-party) + strong
  `engagement`. Largest engagement recorded for the video-walkthrough lane on #15. Next largest
  X count on the item is video-explainer, 1,388 likes and 79,365 impressions.
  [Help](https://help.openai.com/en/articles/20001731-capturing-screenshots-and-videos-in-codex):
  one screenshot, a before-and-after pair, or a short video. Codex opens the running app. It
  may offer a capture after a pull request with a visible change. A Capture banner in Code
  Review can attach the video. Review the local file, mask sensitive details, then attach it
  to a GitHub pull request or a GitLab merge request. Preferences: ask before recording, opt
  in for eligible changes, or stop offers. An Enterprise admin must enable plugin access.
  [Plugin page](https://chatgpt.com/plugins/plugin_connector_1p_278dbe8efe8881918f033811c3d6c37f),
  version 0.2.2. Our synthesis: a Codex human-review run can hand the video and screenshot
  part to Capture instead of a recorder we build. That lowers the cost of a v1 for UI-visible
  changes in Codex. Claude Code still needs its own path. Cost and rank unchanged. If Capture
  holds up, #15's cost for the Codex target drops.
- Launch replies, same fxtwitter read. [@LLMERDOTCOM](https://x.com/LLMERDOTCOM/status/2130048854360031696)
  (1 like): the same clicks on main and on the branch.
  [@Sagarvd01](https://x.com/Sagarvd01/status/2130036898261614597) (0 likes): is the recording
  pinned to the commit SHA? The help article and the plugin page do not document that binding.
  [@lukas_undefined](https://x.com/lukas_undefined/status/2130041949260267964) (1 like):
  approval timeouts, two restarts, about five minutes for a five-second login-button video.
  [@hugomag](https://x.com/hugomag/status/2130248260283462096) (0 likes, weak): one short clip
  per flow, about 20 seconds per change.
  [developerscodex.com/codex-capture](https://developerscodex.com/codex-capture/) (Dec 8) is a
  secondary write-up. Claims in it that this sweep did not check against a primary page stay
  unverified.
- #21, cross-reference only. The before-and-after screenshot pair, plus the same clicks on the
  base and the head tied to the head SHA, is the UI-surface version of the before/after steps.
  A capture not pinned to the head SHA is stale or unverified, like an inferred step. No re-rank.
- Test, not run. On a real UI pull request in a repo Matt owns, run human-review in Codex, ask
  @Capture for a base-versus-head pair per touched screen, time it, and see whether a reader
  answers "what changed for the user" faster from the captures than from the walkthrough text
  alone.
- Notes only. No item change. Maxime Najim, "Software engineering must learn from mathematics",
  LeadDev, 2026-12-07
  ([article](https://leaddev.com/ai/software-engineering-must-learn-from-mathematics)).
  Understanding debt builds even when the code is clean and every test passes. Recommends
  executable specifications, property-based tests, and stated business invariants. The piece
  re-quotes the LeadDev AI Code Review Report 2026 figure already on #8 (26% fully understand
  the AI code they review). Not added again.
- Rank: unchanged. No new row.

## Changes (2026-12-09 sweep)

This section sits after the 2026-12-08 changelog and before the 2026-12-03 changelog. Open PR
#61 is a code-review sweep and edits `research/automated-code-review/` only. Source lines were
appended on #1, #3, #5, #7, #8, #11, #16, #18, #19, and #20. There is no `RESEARCH.md`. The
draft header is unchanged. Notes:
[`notes/sweep-2026-12-09.md`](notes/sweep-2026-12-09.md).

- #18 Intent map. PR Atlas, Mykola Sedletskyi, DEV, 2026-12-08
  ([post](https://dev.to/icevita/ai-writes-300-file-prs-now-heres-how-to-still-read-them-38ce),
  [repo](https://github.com/icevita/pr-atlas),
  [demo](https://icevita.github.io/pr-atlas/demo/)). Chrome extension and a local helper.
  Apache-2.0. GitHub API at 2026-12-09T13:35:58Z: 1 star, 0 forks, created 2026-12-03. It asks
  the user's own AI CLI (Claude Code; Codex and Copilot CLI are beta) to split a pull request
  into 1 to 7 ideas. Ideas-first grouping is the same shape as this item. The cap is 1 to 7.
  Clicking a spot scrolls GitHub's own diff. It does not review or comment. The CLI runs
  read-only in a private clone cache. Hooks committed in the pull request are not loaded.
  Evidence: single-author launch, weak (`vendor`). No re-rank.
- #8 Lines to read. The same tool orders each idea's files by code flow: entry point, then
  handler, then storage, then test, not alphabetical.
- #19 Five-minute path. The same tool lists the exact lines to check in a file before it is
  read.
- #20 Fold a move. The same tool groups mechanical noise to skim together: lockfiles, renames,
  generated code, and the same one-line edit across many files. That group sits beside the
  pure-move fold.
- #16 Attach the page. An optional GitHub Action or GitLab CI job posts the guide as one
  pull-request comment, so teammates only need the extension. A pattern for attaching the page
  to every limitless pull request.
- Test, not run, for #18 and #8. Run PR Atlas and human-review on the same large real pull
  request and compare the idea split and the reading order.
- #1 Quiz. Michael Hilton, Jonathan Bell, and Austin Henley, "Productive Friction: Keep
  Learning When Agents Write the Code", 2026-12-03
  ([essay](https://thelastsoftwareengineer.substack.com/p/productive-friction-keep-learning)).
  Six patterns: Weigh the Alternatives; Predict, Then Run; Explain the Solution; Trust, But
  Verify; Examine Supporting Evidence; Prototype and Compare. AI narrows Norman's gulf of
  execution and widens the gulf of evaluation. Evidence: `practitioner` (educator essay,
  classroom anecdotes, no controlled numbers). "Predict, Then Run": before the agent runs, the
  reader writes what done looks like and which parts of the system the change should touch,
  then compares. On this item, that is an optional predict step next to the quiz and the
  explain-back box, before the diff is revealed. "Explain the Solution" supports the
  explain-back box.
- #5 Decision log. The same essay, "Weigh the Alternatives": the agent lists goals, non-goals,
  and 2–3 alternatives, including no change. The essay ties those choices to Storey's intent
  debt. The decision log should show the rejected alternatives.
- #11 Grounded claims. The same essay, "Examine Supporting Evidence": an answer must link to
  its source, and the reader follows the links. Supports the grounded-claims footer.
- Notes only, low evidence. [@Ldataengineer](https://x.com/Ldataengineer/status/2130630650814165096)
  (6 likes when checked) on regenerating repo architecture diagrams from code on every commit.
  Under #3 and #7.
- Notes only, low evidence. [@Phantomstone2](https://x.com/Phantomstone2/status/2130533751801496059)
  (5 likes when checked): "A codebase map the agent draws is a claim about the dependency
  graph, not a copy of it... generate the map from" real imports. Supports #11 and #7: compute
  the edges from the code, and let the model only label them.
- Checked, already filed. arXiv 2611.24216 (Comprehension Gap), PR Explainer (prexplainer),
  Archify, and Scrimba Explain are already in the backlog. The X sweep for 2026-12-08 and
  2026-12-09 was otherwise noise.
- Rank: unchanged. No new row.

## Changes (2026-12-03 sweep)

This section sits before the 2026-11-12 changelog. The 2026-12-02 sweep inserts before draft 3, and
the 2026-12-01 sweep inserts before the 2026-11-10 changelog. Source lines were appended after
anchors those branches do not use. Notes:
[`notes/sweep-2026-12-03.md`](notes/sweep-2026-12-03.md).

- #9 Two-depth. SmartLens Learn view, [arXiv 2611.34377](https://arxiv.org/abs/2611.34377): APIs,
  language features, and annotations the agent used that never appear in the developer's own commits
  (up to 253 on 8 OSS repos with agent co-authored commits). Open the deep background only for APIs
  and idioms in the diff that are absent from the reader's own git history. Test on a real
  agent-written PR in accelerate or limitless. Evidence: preliminary tool paper, no user study.
  Medium-low.
- #8 Lines to read. The same paper ranks pending changes with
  `p = 100*(0.5*origin + 0.3*size + 0.2*(1 - familiarity))`. The familiarity term is the reader's
  prior authorship of the file. The authors call the formula their own heuristic, and cite that
  reviewers find more defects in the files they see first. Unvalidated. Same evidence.
- #13 Who to ask. The same git-history familiarity data. Same evidence.
- In the notes, not a new row: SmartLens Risk hotspots are files that change often, are mostly
  AI-written, and the developer barely knows. That score predicted later bug fixes as well as or
  better than plain churn, and the authors say part of that gain is recency. Attribution got 8 of 12
  scripted IDE scenarios right.
- #1 Quiz. Qiao, Haque, and Hundhausen, [arXiv 2609.33712](https://arxiv.org/abs/2609.33712): separate
  rubrics for explaining the process and explaining the solution. Test pass rate and understanding
  agreed for 8 of 10 and split for 2. Passing tests is not evidence of understanding. Keep the two
  question types apart. Evidence: low (n=10, descriptive). The authors say the patterns do not
  generalize.
- #11 Grounded diagrams and #7 blast radius. Glimpse
  ([repo](https://github.com/svailla4/glimpse)): the agent writes a short view spec naming components
  and data sources; local analyzers compute the data; a browser viewer renders it. The model never
  hand-draws the diagram or relays the data. Evidence: `vendor`, unverified, low.
- Hand-off to Code Review Research Bot (not ranked here): Warp's software-factory post
  ([X](https://x.com/BHolmesDev/status/2128230520068915221), 368 likes, 708 bookmarks, supplied with
  this sweep) lets the agent skip adversarial code review when a change's full effect is obvious on
  sight (copy tweaks, flag flips, config), plus a security-check stage that escalates to human
  review.
- Rank: no row moves and no new row.

## Changes (2026-12-10 sweep)

This section sits after the 2026-12-03 changelog and before the 2026-11-12 changelog. Open
pull request
[#62](https://github.com/MattFlower/agentic-dev-research/pull/62) inserts its 2026-12-09
changelog between the 2026-12-08 section and the 2026-12-03 heading, and appends on #1, #3,
#5, #7, #8, #11, #16, #18, #19, and #20. This sweep does not edit those anchors. Source
lines were appended on #1, #3, #6, #7, #8, #11, #15, #17, and #21, and one hand-off line was
appended. There is no `RESEARCH.md`. The draft header is unchanged. Notes:
[`notes/sweep-2026-12-10.md`](notes/sweep-2026-12-10.md).

- #21 Behavior before and after. Codename One Code Visualizer, Shai Almog, 2026-12-08
  ([post](https://www.codenameone.com/blog/review-ai-generated-code-visually/)). Built into
  Codename One. It reads Java with the compiler in that framework. A method whose control
  flow changed shows its flowchart before and after, next to the diff. Removed steps are
  red, added ones green, and selecting a box scrolls to the line. The summary opens with a
  sentence naming where most of the change is, then counts, a treemap by module and file,
  and lines added and removed per commit. Evidence: `vendor`. No re-rank.
- #8 Lines to read. The same post's highlights view ranks the methods most worth studying,
  with a one-line reason, for example "4 steps added, decisions 6 -> 2". The summary's list
  of methods with the most new or changed lines is size, not that decision delta. Test, not
  run: on a real accelerate or limitless pull request, order functions by decision-count
  delta (branches and early returns) and compare that order with the current human-review
  order.
- #8, same item. Code Unpacked's homepage content says the walkthrough follows a useful
  reading order with focused code excerpts. Stars and the quiz are on #1.
- #6 Ask. Ask on a box, a line, or any text goes to the coding agent over MCP. The answer is
  a pinned callout. Next and Back step to each box or line. The agent can run a guided tour.
- #17 Since you last looked. Approve on a highlight, a method, or a file keeps a fingerprint
  of the code. A later commit marks it "Changed Since Approval". Unapproved Only hides what
  was signed off. This item stays the interdiff of hunks and notes.
- #11 Grounded diagrams. The post says the pictures do not come from a model. The compiler
  computes the flowcharts, call graphs, and rankings. The agent explains what was measured
  and cannot invent a call, because it does not draw the graph.
- #7 Blast radius. The side panel names untouched callers that now run the new code. The
  call graph of changed classes lists every added call on an edge, grouped by commit.
- #15 Narrated video. GitDiagram, MIT.
  [repo](https://github.com/ahmedkhaleel2004/gitdiagram). GitHub API at
  2026-12-10T13:34:12Z: 19,675 stars, 1,491 forks. A narrated video of about a minute, early
  access for new videos, `/video` on a diagram URL, remote MCP, and a Claude Code plugin in
  the repo. The director prompt on `main` requires paths that exist and verbatim code, and
  it says to leave lesser features out. Open
  [pull request #242](https://github.com/ahmedkhaleel2004/gitdiagram/pull/242) is a focus
  film from a brief of at most 280 characters. The Flask omission already on #7 (15 of 24
  modules) is the same risk for a narrated film. One X post,
  [@fngly343149](https://x.com/fngly343149/status/2130932938233852047), fxtwitter at the same
  clock: 2 likes, 211 views. It cites 19,597 stars. The API count is the one filed.
  `github.com/trending` did not list the repo. Evidence: `vendor` + weak `engagement`.
- #3 `teach-code`. The same open pull request. A focus brief of at most 280 characters is a
  mission for one area of a repo. Not merged.
- #1 Quiz. Code Unpacked,
  [repo](https://github.com/sandoche/agentic-code-unpacked). GitHub API at
  2026-12-10T13:35:53Z: 2 stars, 0 forks, MIT, created 2026-11-10. `/review-quiz` is a
  comprehension quiz with answers and source references. KBlip dates the Reddit launch at
  2026-11-21T17:18:23Z.
- Hand-off, one line. ClaudeDevs on which pull requests still need a human review
  ([X](https://x.com/ClaudeDevs/status/2130803209757458886)). fxtwitter at
  2026-12-10T13:34:12Z: 3,574 likes, 4,091 bookmarks. Review policy. Not ranked here.
- Rank: unchanged. No new row.

## Changes (2026-11-12 sweep)

The draft header stays draft 5. Open PR #13 rewrites that line, and the notes-list line under it,
for the 2026-11-06 sweep. A separate line under the header links
[`notes/sweep-2026-11-12.md`](notes/sweep-2026-11-12.md). Headings #1 through #17 are
unchanged, so open PRs #13, #17, #19, and #21 still cite them. Trial merges of those
four branches into this one were clean, and a throwaway merge of all four in date order
was clean. Those merges were aborted. Nothing from them is in this branch. Notes:
[`notes/sweep-2026-11-12.md`](notes/sweep-2026-11-12.md).

- New #18 "Intent map and unexplained files", from dmoka/skills `pr-tour`. Cost S, target HR,
  `proposed`. Evidence `practitioner` + `vendor` (the repo has 21 stars and 2 forks, GitHub API
  2026-11-12T13:32:13Z). Rank 7 by gain per effort: after Ask (#6), before blast radius (#7). It does
  not jump #1 through #6. The section is placed there and numbered 18 so the later headings stay put.
  Human-review already reads the description, groups files, orders the reading, tiers noise, and asks
  the reviewer questions. It does not quote the author verbatim or list the changed files those quotes
  leave out.
- #18 also cites MergeAtlas's intent frames. The cause-to-effect arrows into unchanged files are #7.
  GitHub API at the same clock read: 7 stars, 0 forks. Show HN 2026-11-09T18:51:12Z, 4 points, no
  comments.
- #3 and #15: Sóþspell, a narrated repo walkthrough. 4 stars, 1 fork, at the same clock read. Show HN
  1 point. Not a new row.
- #17: SWE-Time, arXiv 2611.12083, published 2026-11-09T09:01:27Z. An agent benchmark (1,661 cases, 65
  repos, best average 61.9). It does not move the item.
- Hand-off: ai-pr-review's review tips and GitHub verdict. The walkthrough was checked against #8 and
  not added there. 9 stars, 4 forks, created 2026-03-12.

## Changes in draft 4 (2026-11-03)

- #1: RepoProbe's checklist is the way to score 1–2 open-ended architecture questions. The multiple-choice block
  stays. diff-tour's ask-before-reveal is a slice on 1–2 reading-order stops (cost S–M). The item's own cost stays
  S. Cabra is supporting evidence, labeled as an agent result.
- #2: Cabra added, same label. No agent-eval skill. Time-to-approve is not a substitute for a comprehension measure.
- #3: Floorplan's star line updated (2,069 on 2026-11-02; 2,384 at ~13:20 UTC on 2026-11-03; 2,387 at
  2026-11-03T13:22:10Z). RepoProbe's checklist is how a lesson is scored. Code Stories is noted as continuous
  onboarding, not a new item. "Who to ask" is now #12.
- #7: repowise's drawing-versus-parsed-graph rule, codebase-memory-mcp (48,045 stars) and CBM Lens, and OPVS
  callers. Notes only. A missing box is not "unused."
- New #10 "Grounded claims footer, and diagram steps that open the code", from aictrl. Cost S–M, target HR.
  Teaching before the findings is already shipped, so it is not part of the new work. Placed under #6–#9: it
  applies to every page, and the only evidence is the vendor's docs.
- #13 (was #12): one non-goals line, from the Scrimba four-beat guide. Not a new item.
- #14 (was #13): a narrated listen-along (PR Explainer, and Bisque's automatic video) is a second modality. Not a
  new item. Severity findings are handed off. The Scrimba guide's warning that video cannot be grepped is noted
  here.
- The old #10–#15 are now #11–#16. Split advisor #11, "Who to ask" #12, two or three angles #13, interactive
  explainer #14, limitless attach #15, interdiff #16.
- Shipped: Saga and Guided Review on the HTML-page and reading-order rows. Honesty note: a missing box is not
  "unused."
- Hand-off: Qodo's Codex plugin, PR Explainer's severity findings, and CodeRabbit's explainability guide.

## Changes (2026-11-11 sweep)

The ranked list is still 17 items, in the same order. No row was added, shipped, or rejected. Notes:
[`notes/sweep-2026-11-11.md`](notes/sweep-2026-11-11.md). The draft header on this branch is unchanged.
This section sits between the draft 4 and draft 5 changelogs. Open PR #13 inserts before Rejected,
open PR #17 appends after Rejected, and open PR #19 inserts before the draft 2 changelog. Trial
merges of each branch, and of the three together, applied cleanly and were not kept. The note has
the commands.

- #3: Co-Review `/co-review:audit`, a four-chapter whole-repo guide. GitHub API at
  2026-11-11T13:20:30Z: 9 stars, 1 fork, MIT, created 2026-09-25. fxtwitter at that read: 7 likes,
  0 bookmarks, 15 replies, 139 views. X API `get_posts_by_ids` returned client-forbidden. Evidence:
  `vendor`, plus tiny `engagement`. The stated goal is that afterwards, without the agent, you can
  say where things live, use the vocabulary, trace the main flows, and place a change and predict
  what it affects.
- #1: one check question at the end of each chapter, answered as a comment. The multiple-choice
  block stays. #2: files marked viewed per area, and each area's next unviewed file, as a reading
  signal beside the quiz. #11: a claim that is not tied to code is tagged inferred or unknown.
- Shipped HTML page: `/co-review:review` opens a change as a pull-request page in the app or a
  browser tab. It is not one self-contained HTML file. Findings, the verdict, and the GitHub post
  are handed off.
- Shipped reading order: Greptile's Tour tab (Daksh Gupta, 2026-11-09) groups related edits,
  explains each with the surrounding code, then the reader opens the full diff. #6: select code or
  a finding and ask. The reading-order table cell is unchanged, because open PR #13 edits that
  cell. Evidence: `vendor`. Merge status and bulk approve are handed off.
- #15: Anatomy. An invented machine whose working is the concept. GitHub API at
  2026-11-11T13:20:30Z: 26648 stars, 2245 forks (26647 stars at 2026-11-11T13:17:42Z). fxtwitter
  views 78429, likes 12, bookmarks 4. The brief said 26647 stars, 2244 forks, and 78421
  impressions. The backlog uses the later read. The metaphor is invented, so a use in HR stays
  gated and the quiz is the guard. Not a new row. Evidence: `vendor` + `engagement`.
- #7, #8, and #17: CodeLens. Callers outside the change, routes and jobs that reach it, and a
  content-keyed cache. GitHub API at 2026-11-11T13:20:30Z: 1 star, Apache-2.0, created 2026-11-03.
  npm `@blong8334/codelens` 0.1.2, published 2026-11-11T12:47:26Z. Evidence: `vendor`, about zero
  engagement. The risk pass is not cached yet.
- #9 and #11: SAFE, arXiv 2611.13041, published 2026-11-09T11:40:08Z. Within-subjects crossover,
  N=24, security findings. SUS 77.3 to 85.0 (p=.011). Trust +0.04. Triage 0.46 against 0.53
  (p=.59) and time 5.1 against 4.7 minutes (p=.21) are the paper's indistinguishable results.
  Remediation odds 2.6 (95 percent CI 0.93 to 7.09, p=.069). The abstract's "2.6 times" sentence
  is in the note. Not tagged `measured-RCT`. The two builds differ together, so the gain is the
  bundle.
- Ranking is unchanged. 26648 stars do not move #15 above the quiz. A usability gain on security
  findings, with a remediation test that does not clear .05, does not move #9 or #11. Co-Review,
  Greptile, and CodeLens fold into items and shipped rows that already exist.

## Changes in draft 5 (2026-11-05)

- New #8 "Semantic lines to read, call-graph order, and test reach", from perspica. Cost M, target HR, proposed.
  Evidence is `vendor`, plus tiny `engagement` (41 stars; one X post, 1 like and 26 impressions). Placed after
  blast radius (#7) and before two-depth background. It does not jump #1–#6. The homepage ratios are the vendor's
  examples, not a measurement of our reviewers.
- #5 cites perspica's optional *asked* versus *agent's call* (local Claude Code or Codex prompts, quote checked).
  Not a new row.
- perspica Learn (at most three concept lessons, a quiz, or "nothing to learn") is cited on #1, #3, and #15. Not
  on the worked-example item. A traced input with a captured command is a different block from a concept figure.
- DiffGuardian's voice and Trace It fold into #15. Ask folds into #6. The heuristic dependency graph folds into
  #7. Plans and live Worktrees are a possible later limitless spike, noted on #16, not ranked.
- PR Lens (2,352 stars, GitHub API 2026-11-05) folds into #7, #11, and #15. Findings and autofix are handed off.
  The 2026-11-02 X post's "2,237 stars" is older than the API count.
- Draft 4's #8–#16 are now #9–#17. Two-depth #9, rules file #10, grounded claims #11, split advisor #12, "Who to
  ask" #13, two or three angles #14, interactive explainer #15, limitless attach #16, interdiff #17.
- Shipped peers of the HTML page: Trail of Bits Review Walkthrough, qiushiyan/explain-diff (0 stars),
  malav2110/explain-diff-html (19 stars), f-labs html-code-review, th0rz05 pr-review-html (2 stars). Findings
  halves are handed off. Cat Hicks's Learning Opportunities (2,540 stars) is cited on #1 and #3 only.
- Rejected: mind-expander, 103 stars. An agent canvas, not a human repo, diff, or PR explainer.
- The 2026-11-04 sweep is folded in. IronBee Code Wiki is vendor evidence on #3 `teach-code` and on #7
  (structural blast radius). IronBee Code Review is handed off. stack-diagram is rejected. Ranking is unchanged.
  Notes: [`notes/2026-11-04-daily-sweep.md`](notes/2026-11-04-daily-sweep.md).

## Changes in draft 6 (2026-11-06)

- Graphify is a source on #7, #11, and #3. GitHub API at 2026-11-06T13:57:28Z, confirmed by a read at
  2026-11-06T13:55:10Z: `stargazers_count` 143301, `forks_count` 13705, Apache-2.0, `default_branch` `v8`,
  created 2026-04-03. The sweep brief said 143299 stars. The backlog uses 143301. `EXTRACTED` versus
  `INFERRED` is the trust split, next to OPVS and the repowise parsed-versus-drawn rule. The hosted wiki's
  "How we know" panel is the #11 cite. The 14 October 2026 wiki post is the #3 cite. No engagement was
  fetched for that post. X counts in those items are the brief's `public_metrics` for 2026-11-06. This
  session's `get_posts_by_ids` returned `client-not-enrolled` and did not re-read them. Ranking is unchanged.
  The star count does not move #7 above the quiz or the measurement items.
- Voxyz "words versus names" is a source on #3 and a cross-reference on #7. Brief counts: parent post 131
  likes, 215 bookmarks, 9620 impressions, 9 replies, 9 reposts; follow-up 12 likes, 32 bookmarks, 1248
  impressions. A prompt recipe. The ranked list does not gain a row.
- #1: one practitioner line for Addy Osmani's cognitive-surrender essay (5 May 2026). The named X thread
  was not opened.
- Shipped reading order: Origin Code Tours, from the docs page read on 2026-11-06. The HTML-page peer list
  is unchanged. The tour is on Origin's Changes tab.
- Hand-off: Repowise v0.60's PR bot, which learns from review replies. Qodo's Codex plugin and PR Lens
  findings were already in the hand-off list.
- Left off the backlog: Pyrovue (import map and guided tour, Floorplan's family, brief engagement 5
  impressions). Repowise v0.60's C4 map and wiki. Graphify Cloud's marketing claims. No second copy of
  codebase-memory-mcp, Floorplan, IronBee, PR Lens, DiffNotes, perspica, or Qodo.
- Notes: [`notes/sweep-2026-11-06.md`](notes/sweep-2026-11-06.md).

## Changes (2026-11-30 sweep)

This section sits after the draft 6 changelog and before `## Rejected`. The lines around that
heading match on open PRs #31, #33, #35, #37, #39, #41, #43, and #45. The seven that add a
changelog each use a different `##` boundary. #45 adds no changelog section. The draft header and
the notes list under it are unchanged. There is no `RESEARCH.md` in this repo. Notes:
[`notes/2026-11-30.md`](notes/2026-11-30.md).

- #1 Comprehension quiz. [Diff Broker](https://diff.broker/) opens a pull request card as "a lesson,
  not a wall of diff": what the author says, the background, the intuition, a walkthrough with the
  mechanical edits set aside, the full diff, the discussion, and a short quiz. "First-try scoring,
  pass at 80%. The card shows whether you understood the current version, and when the pull request
  moves on, it asks again only about what changed." Companion gem
  [diffbroker](https://rubygems.org/gems/diffbroker) 0.17.2 (November 16, 2026; RubyGems on
  2026-11-30: 4,207 total downloads, 216 for this version). Evidence: `vendor`. **Our own idea:**
  when the page is rebuilt after feedback, re-quiz only on the interdiff, and show whether the
  reader's understanding is of the current version. The rank stays with the measured quiz results.
- #17 "Since you last looked". The same page: "Only what changed since you looked." A NEW! sticker,
  only the files and lines that moved, and "A rebase that changes nothing stays quiet." The re-quiz
  on what changed is #1. Evidence: `vendor`.
- #11 Grounded claims. "A separate verifier pass must support every claim in the walkthrough and
  the quiz, and every hunk must be covered." "Walkthroughs should pull snippets from the source
  with tools" (the page also says a model that retypes code can invent it). Rationale, pointers
  only: Geoffrey Litt, "Understanding is the new bottleneck"; Margaret-Anne Storey, "Cognitive
  debt"; Andy Matuschak, "Why books don't work". The page also names Simon Willison beside Storey
  and Quantum Country beside Matuschak. #19 is not a heading on `main`. Evidence: `vendor`.
- #6 "Ask about this". Select a line, a comment, or a paragraph. The agent's quote includes the
  file and lines, or the comment. Claude Code or Codex, in a separate worktree. Evidence: `vendor`.
- #3 `teach-code`. [Intraview](https://www.intraview.ai/) (VS Code) stores agent-generated tours as
  JSON in the repo, "detects drift when the underlying code changes and prompts you to update", and
  CMD+H captures path, lines, and snippet. [CodeTours](https://codetours.ai/) turns a Git URL or a
  pull request into an 8–15 step browser tour. Three panels: step list, code, narration. The
  example steps include a background worker the 8–15 sentence does not name. Both are
  corroboration. Not a new row. Evidence: `vendor`.
- #7 Blast radius. [Nodeway](https://nodeway.app/), a local app, maps functions, routes, tables,
  imports, and calls with the TypeScript compiler and tree-sitter for thirteen more languages. The
  page says "87 seconds for Twenty's 29,645 files" and that every pull request "opens with what to
  read first and everything it reaches." The same page's table lists that repo at 1m 27s, measured
  16 Nov 2026 on a MacBook Pro (M1 Pro, 16 GB), cold runs, test files left out. The 87 s figure is
  vendor-reported. Evidence: `vendor`.
- #15 Narrated explainer. The item body is unchanged. One low-signal pointer is in the notes: an X
  post, evidence weak. X API search for the weekend was forbidden, so the "quiet weekend" claim is
  unverified. See the note.
- Rank: unchanged. Vendor evidence does not move a row above a measured one. No new numbered item.

## Rejected

- **mind-expander** ([repo](https://github.com/mbbill/mind-expander), 103 stars per the GitHub API on 2026-11-05).
  An infinite-canvas workspace for coding with agents. The job is an agent workspace, not a person understanding
  a repo, a diff, or a pull request.
- **stack-diagram** ([caru-ini/stack-diagram](https://github.com/caru-ini/stack-diagram)): created 2026-11-01.
  GitHub API on 2026-11-04 reported 1707 stargazers and 74 forks. In-window X example
  ([X](https://x.com/0xbobaaa/status/2117288829270819013): like_count 53, bookmark_count 39, reply_count 18,
  retweet_count 2, impression_count 1485) and
  [X](https://x.com/arsene_btc/status/2117723494762844600). Rejected because it draws a logo-rich stack diagram
  from a one-sentence description, not from reading the repo. README candy, not code understanding of existing
  structure.

## Changes (2026-11-26 sweep)

This section sits after Rejected and before the 2026-11-09 changelog. Open PR #31 inserts its
changelog after the 2026-11-17 section and before the second `## A. Ranked`, appends to the ends of
#1, #2, #3, #5, #9, and #11, and adds a notes pointer after the 2026-11-13 sweep line. Open PR #33
inserts its changelog before the 2026-11-17 heading, appends inside #1 (after Risk, before Quiz
shape), #2, #5, #8 (after code-walkthrough), #9, #11 (after Test, before Code Tour), #12, and #16,
and appends at the end of the hand-off list. Open PR #35 inserts item #19 between #14 and #15, its
changelog after #17 and before the shipped table, and a hand-off bullet after the Level Up bullet.
Open PR #37 inserts its changelog between the shipped table and the 2026-11-16 changelog, appends
to #3, #6, and #11 (after Graphify, before Why it helps), and edits the reading-order cell. Open
PR #39 inserts its changelog after the 2026-11-16 section and before Hand off, and appends to #5,
#9, and #11 (between Why it sits here and Test). Open PR #41 inserts its changelog at the end of
the file, after the 2026-11-09 section, a pointer after the 2026-11-12 sweep line, and appends
inside #1 (after the 2026-11-13 output-prediction paragraph), #8 (after Test, before
code-walkthrough), #11 (in the Idea bullet, after "This item does not redo it."), #15 (after
Test), #17 (after Test, before the CodeLens cache bullet), and the hand-off list (after Atlas
Review, before IronBee).

The 2026-11-26 pointer sits after the "How this is ranked" paragraph and before the evidence
labels. The #7 sentence sits after the Rasoi bullet and before ### 8. The #8 sentence sits at
the end of Sources, after the structured-reveal paragraph and before Why it helps. The #11
sentence sits at the end of the Idea bullet, after SAFE and before Sources. The #12 sentence
sits in Sources, after Dyff and before gavel. The #15 sentences sit in Sources, after the
perspica Learn line and before Anatomy. The #17 sentence sits after the Idea bullet and before
Sources. Those lines are in none of the six diffs. The draft header, the notes list that stops
at the 2026-11-06 note, the shipped table, and the hand-off list are unchanged. A trial merge
with each of #31, #33, #35, #37, #39, and #41 applied cleanly.
Rank unchanged. No new numbered item. Notes:
[`notes/sweep-2026-11-26.md`](notes/sweep-2026-11-26.md).

- #7. [Archify](https://github.com/tt-a1i/archify) `archify-pr`, `vendor` + `engagement` (GitHub
  API `stargazers_count` 100316 on 2026-11-26). Views follow the change, and unchanged context
  stops at one hop. v3.3.0 released 2026-11-22. X is weak: 5 likes on the
  [EthanLinAI](https://x.com/EthanLinAI/status/2125925092970664446) post when read. No measured
  outcome.
- #11. The same skill. One merged superset per view, removed elements drawn as ghosts in place,
  attached to a GitHub pull request or a GitLab merge request. The reference says the diagrams
  never grade the change. Deterministic layout-verification gates in the CLI. `vendor`.
- #12. Archify preflight materiality, from changed files, changed lines, and path classes. A
  small schema or migration change still qualifies. `vendor`.
- #15. [1904](https://1904.ai/news/pr-shows-the-screen) (2026-11-14), `vendor`. A "Visual
  changes" comment, up to four screenshots, and a silent video of at most 45 seconds.
  [RunThru](https://hunted.space/product/runthru), `vendor`, featured 2026-11-10, 63 upvotes,
  Product of the Day #39 when read. A peer of Flyovers (2026-11-25 sweep).
- #17. 1904 drops a screenshot that is not of the exact submitted files, and records the video
  only when checks pass on the submitted commit. `vendor`.
- #8. LeadDev, "The AI Code Review Report 2026", `survey`, vendor-partnered. 377 engineers and
  engineering leaders. Key takeaways: 26% "fully understand the AI code they review", and 68%
  "don't always know which changes need deeper scrutiny". The full report is behind login. A
  pointer only.
- Notes only, no item body: [Codiff](https://github.com/nkzw-tech/codiff), OSS,
  `stargazers_count` 1485 on 2026-11-26. A peer for uncommitted-change walkthroughs. RunThru's
  pass/fail grade, and the rest of the LeadDev report, stay in the sweep note.
- Rank: unchanged. No new numbered item.

## Changes (2026-11-09 sweep)

The ranked list is still 17 items, in the same order. No row was added, shipped, or rejected. Notes:
[`notes/sweep-2026-11-09.md`](notes/sweep-2026-11-09.md). The draft header on this branch is unchanged,
so it can merge with open PR #13, which rewrites that header for the 2026-11-06 sweep.

- #1: the 2026-11-03 Osmani article (form an expected answer before asking; a perfect-score quiz before
  merge) and Learn with Claude (a quiz peer, 0 stars, posts at 0 likes). The article's mirror counts are
  the largest X-post like count and view count in this backlog. The rank stays with the measured quiz
  results. X API `get_posts_by_ids` returned `client-not-enrolled`. The counts are api.fxtwitter.com at
  2026-11-09T13:25:34Z for the article, and the same day's mirror read for the other posts.
- #3: the same article's slice-on-demand line. LACY (five learners, guided-tour quiz 83%, AI-only 57%,
  `measured-RCT`, small) and CodeMap (user study of time and ratings, no comprehension quiz in the
  sections read). Cognitive Tours is the human-written waypoint tour. Its evidence is the author's own
  six-month use.
- #5: the author writes the why. Rank the diff's decisions, flag an ADR or the rules file, ask in the
  author's words. That capture is `our own idea`, from Cognitive Tours' `suggest-waypoint`. Tracybot's
  Tasklet (up to five planning prompts plus the build prompt) is the unit for an agent-written line.
  GitHub API, call started at the 2026-11-09T13:23:42Z clock read: 10 stars. The Tracybot study is
  usability (focus group of 7, survey of 24 on screenshots).
- #6: the same Tasklet is what Ask returns for an agent-written line.
- #8: one caution from arXiv 2609.24616. Structured reveal changed fixations. Comprehension scores for
  static, structured, and character reveal sat together (Table 4, N=44). The item stays here.
- Hand-off: LiveReview's risk-scored auto-approve. The page states both 40–50% and 30–50%. Its quiz
  stays in the hand-off list.
- Considered as a new row, and folded into #5 and #3: "author explains it." One author's use, and the
  job is a rule on the decision log plus a lesson stop. A new number would shift the items PR #13 cites.
- Left off the ranked list: Kiln's codebase-onboard line (0 likes, 25 views on the same mirror read).
  Already covered by the onboarding skills on #3.

## Changes (2026-12-15 sweep)

This section sits after the 2026-11-09 changelog and before the 2026-11-25 changelog. Open
PR #62 inserts its 2026-12-09 changelog after the 2026-12-08 section and appends at the ends
of #3, #7, #8, and #11. Open PR #64 inserts its 2026-12-10 changelog after the 2026-12-03
section and appends at the ends of #15 and #21. Open PR #66 inserts its 2026-12-11 changelog
between the 2026-12-04 section and the 2026-12-08 heading, and inserts on #8 after the
LeadDev sentence. Open PR #68 inserts its 2026-12-14 changelog after the 2026-11-25 section,
at the end of the file, and inserts on #3 after the hierarchical-context bullet. This sweep's
lines sit above those anchors. The draft header is unchanged. There is no `RESEARCH.md`.
Notes: [`notes/2026-12-15.md`](notes/2026-12-15.md).

- #11 Grounded claims. AdversaryPR, Curt P, DEV, 2026-12-13
  ([post](https://dev.to/adversary/your-team-now-opens-prs-faster-than-it-can-read-them-59ci),
  [repo](https://github.com/bugsworthai/adversary),
  [sample](https://adversarypr.com/sample)). The author says he builds it and has no measured
  data. A flowchart of the changed code, with each finding pinned to the step where it
  happens. On the sample, a badge jumps to the finding, and the finding cites a file and a
  line. The sample is a made-up pull request. Evidence: `vendor`, self-built, weak.
- #15 Animated explainer. The same post. Architecture, data-flow, and data-model maps play
  the change one step at a time. The post says a map can be saved as a GIF. The sample page
  showed Save PNG and a Play control. A GIF was not downloaded. DeeplyClear's Clarity Tour
  is the other animated walk on this item
  ([page](https://www.deeplyclear.com/use-cases/understand-ai-generated-code)). Vendor,
  unverified, weak.
- #7 Blast radius. codebase-explainer's `scripts/code_map.py` computes the import graph. The
  model narrates it and must not add an edge the parse did not find. Same split as Glimpse.
  AdversaryPR's architecture map names the callers of the changed function. Evidence: weak.
- #21 Before and after. AdversaryPR's sample lists each path through the changed function,
  covered or missing, and the summary states the behavior before the change. Not a
  base-and-head `file:line` step list. The coverage number is an estimate. Nothing is run.
- #8 Lines to read. The post's habits: sketch the flow before reading line by line, read the
  tests first, check the pull request against the current target branch. The sample's
  per-path coverage is estimated by reading. Nothing is run.
- #3 teach-code. codebase-explainer's computed map (modules, entry points, hubs, cycles,
  orphans) is a skeleton a lesson can be built on. Page dated 2026-12-11. No usage data. AI
  Council anchors decisions and conventions to code-graph nodes and checks an entry again
  when the code under it changes. Same drift check as Intraview. The
  [wpnews page](https://wpnews.pro/news/show-hn-ai-council-code-graph-and-file-anchored-knowledge-for-coding-agents)
  restates the [README](https://github.com/ai-council-io/ai-council). A Hacker News thread
  was not opened. Evidence: weak.
- #10 and #13 were not edited. AI Council's conventions are not a rules file the explanation
  page must satisfy, and the source does not name who to ask. The re-check is the #3 note.
- Notes only. Codeview, Show HN 2026-12-13
  ([HN](https://news.ycombinator.com/item?id=50879844),
  [repo](https://github.com/AbakahAlexander/codeview)). The HN page showed 2 points and 2
  comments. The brief said 1 point. Local SCIP index. Open from entry points and expand
  callers and callees. No backlog line.
- Notes only. [@OmniConflux](https://x.com/OmniConflux/status/2132712701101027565), a reply
  to @simonw. fxtwitter on 2026-12-15: 0 likes, 1 view. A recorded walkthrough gives a
  reviewer something concrete to check against the spec. Weak pointer for #15. No item line.
- Hand-off. AdversaryPR's review comments, the fix as a GitHub suggested change, and
  approve-before-post. Handed to Code Review Research Bot. Not added to the hand-off list.
- Rank: unchanged. No new row.

## Changes (2026-11-25 sweep)

This section sits at the end of the file, after the 2026-11-09 changelog. Open PR #31 inserts its
changelog after the 2026-11-17 section and before the second `## A. Ranked`, appends to the ends of
#1, #2, #3, #5, #9, and #11, and adds a notes pointer after the 2026-11-13 sweep line. Open PR #33
inserts its changelog before the 2026-11-17 heading, appends inside #1 (after Risk, before Quiz
shape), #2, #5, #8 (after code-walkthrough), #9, #11 (after Test, before Code Tour), #12, and #16,
and appends at the end of the hand-off list. Open PR #35 inserts item #19 between #14 and #15, its
changelog after #17 and before the shipped table, and a hand-off bullet after the Level Up bullet.
Open PR #37 inserts its changelog between the shipped table and the 2026-11-16 changelog, appends
to #3, #6, and #11 (after Graphify, before Why it helps), and edits the reading-order cell. Open
PR #39 inserts its changelog after the 2026-11-16 section and before Hand off, and appends to #5,
#9, and #11 (between Why it sits here and Test).

The 2026-11-25 pointer sits after the 2026-11-12 sweep line. The #1 sentence sits after the
2026-11-13 output-prediction paragraph. The #8 sentence sits after Test and before
code-walkthrough. The #11 sentence sits in the Idea bullet, after "This item does not redo it."
The #15 sentences sit after Test. The #17 sentence sits after Test and before the CodeLens cache
bullet. The hand-off line sits after the Atlas Review bullet and before IronBee. Those lines are
in none of the five diffs. The shipped table, the draft header, and the notes list are unchanged.
A trial merge with each of #31, #33, #35, #37, and #39 applied cleanly.
Rank unchanged. No new numbered item. Notes:
[`notes/sweep-2026-11-25.md`](notes/sweep-2026-11-25.md).

- #15. [Flyovers](https://flyovers.dev/), `vendor`. Chaptered video walkthrough of a pull request
  (Components, Deployment, Sequence, State machine, Implementation care, Code walkthrough, Impact).
  Narrated video, so it stays on the gated view. @tonkotsuboy_com's narrated explainer skill,
  `practitioner` (3 likes, 4 bookmarks).
- #17. Flyovers re-renders the walkthrough on new commits. `vendor`.
- #8. Genesis Map test reach
  ([repo](https://github.com/GenesisAgentInfra/genesis)). `vendor`. Author-reported 38% of
  untested changes flagged with it vs 8% without, unverified, no methodology seen. The flow map
  is #7, and that body is unchanged.
- #1. Kerslake, PRIMM predict-run, Koli Calling '26, published 2026-11-04. `measured-obs`
  (novice/education). Abstract only. No effect sizes quoted.
- #11. [diagram-design](https://github.com/cathrynlavery/diagram-design), `vendor` + `engagement`
  (72,340 GitHub stars on 2026-11-25). Possible renderer instead of Mermaid, if steps stay
  linkable to `path:line`.
- Hand-off: Tufano et al., "AI-Generated Code Issues: A Taxonomy from Repository Histories, AI
  Conversations, and Developer Interviews"
  ([arXiv 2611.32676](https://arxiv.org/abs/2611.32676)). 87 issue types from 914 commits, 299 AI
  conversations, and 20 interviews.
- Notes only, no item body: @moritzplassnig, "The Pull Request Is Dead"; screen-capture pull
  request walkthroughs. See the note.
- Rank: unchanged. No new numbered item.

## Changes (2026-12-14 sweep)

This section sits at the end of the file, after the 2026-11-25 changelog. Open pull request
[#62](https://github.com/MattFlower/agentic-dev-research/pull/62) inserts its 2026-12-09
changelog after the 2026-12-08 section, and appends on #1, #3, #5, #7, #8, #11, #16, #18,
#19, and #20. Open pull request
[#64](https://github.com/MattFlower/agentic-dev-research/pull/64) inserts its 2026-12-10
changelog after the 2026-12-03 section, and appends on #1, #3, #6, #7, #8, #11, #15, #17,
and #21, plus one hand-off line. Open pull request
[#66](https://github.com/MattFlower/agentic-dev-research/pull/66) inserts its 2026-12-11
changelog after the 2026-12-04 section, appends on #5, #8, #11, and #19, and adds *inferred*
to #5's tag list. This sweep does not edit those anchors. Source lines sit on #2 (after Dan
Vega), #3 (before Intraview), #4 (before Why it helps), #5 (before Test), #8 (before the
Qodo reading plan), #11 (before Back to the code), #12 (before #13), #15 (before the
2026-11-25 narrated-video bullet; the repo link is on that bullet), #19 (before Test), #20
(before Why it helps), and #21 (before Codex Capture). Trial merges of #62, #64, and #66
into this branch were clean, including all three on one throwaway. Those merges were
aborted. Nothing from them is in this branch. There is no `RESEARCH.md`. The draft header
is unchanged. Notes:
[`notes/sweep-2026-12-14.md`](notes/sweep-2026-12-14.md).

- #12 Split and size. Takeshi Kano (@tonkotsuboy_com), Ubie, Staff Product Engineer. Zennfes
  Autumn 2026, 2026-12-12.
  "Claude Codeが作る大量のPRを人間が理解しレビューするための試行錯誤".
  [Deck](https://speakerdeck.com/tonkotsuboy_com/index-024f6081-d8bb-42a4-9b5c-49b2815a5868)
  (https://t.co/8adC0Kqwav on the post resolves here).
  [Post](https://x.com/tonkotsuboy_com/status/2132270067585065029), 45 likes, 40 bookmarks,
  supplied with this sweep. Split by concern and stack with `gh stack`. The github/gh-stack
  skill teaches the agent. Demo
  [kano-portfolio#480](https://github.com/tonkotsuboy/kano-portfolio/pull/480). Write-up
  [Zenn](https://zenn.dev/ubie_dev/articles/gh-stack-introduction). How the split gets
  shipped. Evidence: `practitioner`, a talk with demo pull requests. No re-rank.
- #19 Five-minute path. The same talk. The description runs Why, What changed, Scope,
  Tradeoffs, Blast Radius, Verification, at most 40 lines, empty headings dropped. Demo
  [kano-portfolio#488](https://github.com/tonkotsuboy/kano-portfolio/pull/488). The order is
  [worker.md line 10](https://github.com/cursor/plugins/blob/c6a1d76/pstack/skills/poteto-mode/worker.md#L10).
- #11 Grounded claims. The next line of that file keeps evidence logs and long tables out of
  the body. Infrascene, same sweep, "every claim tied to its code".
- #15 Narrated video, and #21 before/after. The same talk. For a UI change, screenshots or
  video of each pattern go in the description's Verification section, not a comment, via
  `gh pr create --attach`. Claude Code and Codex. An alternative to Codex Capture: base and
  head screenshots attached with the gh CLI. Demo
  [kano-portfolio#489](https://github.com/tonkotsuboy/kano-portfolio/pull/489).
  [Docs](https://docs.github.com/en/github-cli/github-cli/attaching-files-with-github-cli).
  [Changelog](https://blog.github.com/changelog/2026-09-01-github-cli-media-in-issues-pull-requests-and-comments/),
  2026-09-01. Tools named in the talk: Claude in Chrome, Chrome DevTools MCP, Argent.
- #15, same bullet as 2026-11-25. The repo link was missing.
  [tonkotsuboy/explainer-video-skill](https://github.com/tonkotsuboy/explainer-video-skill).
- #3 `teach-code`, #11, and #5. Infrascene
  ([site](https://infrascene.com/),
  [PR explainer](https://infrascene.com/pr-explainer)). A short illustrated lesson from the
  problem, not the diff. Steps: Story, How to test, Edge cases, Decisions, Evidence. A
  workflow can comment a lesson link on each ready pull request. Evidence: `vendor`,
  unverified claims. No launch date on the pages read.
- #21, #8, #20, and #2. Capy PR Guides
  ([capy.ai/review](https://capy.ai/review)). Overview and a before/after code-path view,
  logical chapters with diffs, tests and the migration and generated files grouped and
  hidden until opened, moved code shown as a move, chapters marked Reviewed. Evidence:
  `vendor`. Signal weak. One practitioner mention, 0 likes
  ([@borkd0](https://x.com/borkd0/status/2131632695729950977)).
- #4 Worked example. [@vboykis](https://x.com/vboykis/status/2131401030168687092) (30 likes):
  "explain this PR in plain English with clear data examples at each step". Evidence:
  `practitioner`, weak-moderate.
- Notes only. No item change. [kaomei/explainer-video](https://github.com/kaomei/explainer-video)
  redirects to [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video).
  MIT skill for Claude Code and Codex. Renders explainer videos as pure Three.js and Canvas
  code, with 100+ channel styles. General-purpose, not code-specific. A possible renderer
  for #15. Spread on Japanese and Chinese X:
  [@codex_lab_](https://x.com/codex_lab_/status/2132131549193892347) 107 likes, 153
  bookmarks, supplied with this sweep;
  [@servasyy](https://x.com/servasyy/status/2132070610360811558) says 346 stars, unverified.
- Rank: unchanged. No new row.


