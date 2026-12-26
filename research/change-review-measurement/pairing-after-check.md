# When should Change Review look for duplicates?

2026-12-18 · [First trial](pairing-trial.md) · [Paired results](pairing-after-check.json) · [Experiment code](tools/pairing_after_check.py)

**Keep the existing Pairing call responsible for corroboration.** If we try
duplicate warnings, start after the checker and show only a possible conflict
between a Fix and an Ask first on the same line. Keep both instructions and
their evidence intact. Same-tier grouping and automatic deduplication are still
unsafe. A single repair can clear one trigger and leave the other in place.

## Comparing the two designs

The [previous experiment](pairing-trial.md) asked the same model to perform
two tasks together. In addition to matching independent reviewers it compared
Codex's general list with its own focused pass. This trial adds a separate call
after the ordinary review. That call receives only visible Codex claims, labelled
by pass and stripped of tier, reviewer votes and checker text. It cannot change
the original corroboration or send a hidden claim back to an owner.

I used the same 50 selected reports from 13 dev PRs and the same deterministic
order as before. This time I removed withheld findings before the separate call,
and filtered the old proposals to visible pairs for comparison. Both designs
meet the same owner-facing eligibility rule. The old reports preserve only the
lead account of a corroborated issue. Both replays therefore share a limitation
when the other reviewer's wording led. The selection favors known overlaps.

| Visible proposals | Links | Same repair | Partial | Readers split | Known Fix/Ask matches |
|---|---:|---:|---:|---:|---:|
| Extended Pairing | 109 | 94 | 4 | 11 | 7/8 |
| Separate, after checking | 110 | 95 | 4 | 11 | 7/8 |
| Suggested by both | 108 | 94 | 3 | 11 | 7/8 |

I reused the earlier independent code judgements and sent the two newly
proposed links to the same two readers without either prediction. Both
readers called one a shared repair and one partial. The denominators include
disagreements. We do not have labels for all unproposed pairs.

The separate pass proposed nine Fix/Ask links. All seven where the cited
path and line matched were agreed shared repairs. The others were disputed.
This is a useful screening rule for a warning. Same line alone identified
[32 candidates, only eight agreed](decision-study.md). The same-line filter
would still keep all four partial matches in the separate pass across tiers.
Do not apply it as a general merge rule. This threshold was examined on the
same data used to propose it and needs prospective validation.

All 50 reports had both types of visible claim. The separate Opus 5.5 high
call took a median 3.09 seconds and cost an estimated $2.38 across the sample.
Previously, extending Pairing added a median 3.03 seconds over its baseline.
These timings came from different runs with different contention and cache
conditions. They do not establish a speed advantage. A warning restricted to
same-line conflicts could skip reviews without candidates, which we did not
benchmark.

## Original reviewer lists

I ran two fresh full dev reviews in isolated copies with Tempest `5203e33`.
I selected review-053 for a previous partial match and review-106 for an earlier
miss. These are stress cases. The original issues need not recur. I captured
the pairing prompt and the two distinct accounts before the checker, without
changing the live review's decisions. Both used Claude Opus 5.5 high and Codex
GPT-6.2 Astra medium, with the focused Codex pass. I kept the original order,
replayed baseline, extended, extended, baseline and ran the separate pass twice
after ordinary placement. No replay controlled a fix or an owner decision.

| Case | Claude | Codex general | Codex focused | Independent pairs | Codex entries still visible |
|---|---:|---:|---:|---:|---:|
| 053 | 9 | 23 | 6 | 6 | 22 |
| 106 | 6 | 9 | 8 | 3 | 14 |

Every replay retained the nine original cross-reviewer matches. Neither fresh
review contained a proposed visible Fix/Ask conflict. We cannot use these two
reviews as fresh confirmation of the seven historical matches.

The two readers independently checked 11 pairs, including unlinked controls up
to three lines away. Both separate runs proposed the same three visible links.
Two were agreed shared repairs. The third was **partial**. Extended Pairing
suggested the same three and, in one repeat, one more agreed shared repair.
It also proposed three links involving a withheld entry in both repeats.

The partial pair on review-053, B10 and B27, is the important failure. Keeping
a previously failing check marked red while a new run is pending addresses one
path. A missing check name follows another path that can still clear the state.
Both models identified the residual obligation when reading the code. Both
Pairing approaches linked the findings on every attempt. Repetition alone
would not protect the owner.

## Can Terra reject incomplete repairs?

**Follow-up.** The [controlled comparison](conflict-context.md) found
that the displayed account of B10 omitted its extra trigger. The results
below measure what can be recovered from that displayed text. Terra
identified the residual work when given B10's original scenario.

I asked GPT-6.1 Terra medium to describe the narrowest repair for each side
and reject equivalence if either repair leaves work behind. It saw the visible
claim text and location only, including the lead account on paired findings.
I repeated the test with both the packet and the sides of each pair reversed.
This tests sensitivity to the whole repeat. It cannot isolate order from
sampling variation. The [scorer](tools/repair_filter.py) and
[individual decisions](repair-filter.json) cover the union of proposals.

| Source | Proposed | Accepted twice | Of those, agreed same repair | Partial | Disputed |
|---|---:|---:|---:|---:|---:|
| Archive | 111 | 59 | 58 | 0 | 1 |
| Fresh | 4 | 3 | 2 | 1 | 0 |

On the archive, the decision to accept changed in 24 of 111 pairs. Requiring
both answers to agree retained only five of the seven known conflicts found
by both designs. It removed the four archived partial matches from the
separate pass, then **accepted B10 and B27 twice**. Even a second model
asking about residual work misses the extra obligation without the code.
The 36 calls took a median 10.84 seconds per packet. Neither those timings
nor this accuracy estimate generalize to a single conflict in a new review.

Keep B10/B27 as a negative test. For the next trial, record original accounts
and show proposed Fix/Ask conflicts to a reader with the relevant code. Count
distinct PRs with a useful warning, spurious warnings, and extra work that
would survive the suggested fix. Do this before adding an owner-facing step.
This result concerns duplicate detection only. It does not evaluate the
separate Terra shadow trial on pre-existing issues.

## Reproduction

Use a private run directory outside the repository with a dev-only `dev.json`
and an evaluation clone. Use the first trial's saved judgements as committed.
Keep all raw prompts, responses and snapshots private.

1. In a disposable Tempest copy, instrument the original `change_review/mod.rs`
   using [capture_pairing.py](tools/capture_pairing.py). Write stdout to a
   separate file before replacing the copy. Build the `review_eval` example.
   Set `PAIRING_CAPTURE` to an empty private directory named `lists` under
   the run root. Run `review_eval` with `--split dev --ids review-053,review-106
   --agent claude --agent codex --jobs 2`, the isolated clone, dev definitions,
   labels and output under `fresh`.
2. Run `python3 -B tools/pairing_after_check.py "$RUN" TASK` for `post`,
   `original` and `visible`. Send each generated text file under `compare`
   to Claude Opus 5.5 high once in the empty directory with no tools or MCP,
   safe mode and no session persistence. Save JSON and wall seconds by replacing
   the text extension with `.out` and `.seconds`. I used up to two processes.
3. Use `tools/prepare_judging.py "$RUN" "$REPO" MODE` with modes `postcheck` and
   `originals` and the same isolated blind judging procedure as in the
   [first comparison](pairing-trial.md#reproduction). Save each reader's JSON,
   Claude's raw output and the Codex model log by packet. The readers received
   the request, the two claims, and access to the base and head without evals.
4. `python3 -B tools/pairing_after_check.py "$RUN" score | cmp - pairing-after-check.json`
   verifies the packets and results. Run from this directory.
5. Run `python3 -B tools/repair_filter.py "$RUN" --prepare`. Send each
   `judge-text/*.txt` packet on stdin from the empty directory with
   `codex exec --disable shell_tool --disable unified_exec --skip-git-repo-check
   --ephemeral --ignore-user-config --no-subagents -s read-only -m gpt-6.1-terra
   -c 'model_reasoning_effort="medium"' -`. Keep stderr as `.log` and the
   answer object with wall time added as `seconds` in `.json`. Run
   `python3 -B tools/repair_filter.py "$RUN" | cmp - repair-filter.json`.
