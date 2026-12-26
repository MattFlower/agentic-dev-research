# Which paired findings need another test?

2026-12-20 · [Scored results](frontier-screen.json) · [Previous checker experiment](scenario-replay.md) · [Executable repair results](fix-outcomes.md)

**Keep Pairing and live fix instructions unchanged. Try Sonnet 5.5 high as an
offline filter for a second code check.** Ask what a regression test for the
lead description would miss. Both Sonnet and Opus selected all four previously
identified omissions in both orders. Both also selected every deliberately
misleading example. A selection is a question to investigate. It confers no
additional reviewer credit or permission to edit.

## Does unstable pairing predict lost information?

Opus 5.5 high saw seven archived development reviews, with the 45 Claude
and 139 Codex findings still separate. These include 43 focused Codex
findings. Each call received only the two lists and Tempest's pairing prompt.
I used the [previous deterministic shuffle](partner-swap.md) and mapped all
labels back to the original slots. I alternated which order went first by review. I ran the second order
twice between repeats of the first order.

| Comparison of selected links | Shared | Union | Exact reviews |
|---|---:|---:|---:|
| Original vs recorded, either repeat | 30 | 30 | 7/7 |
| Original vs original | 30 | 30 | 7/7 |
| Permuted vs permuted | 30 | 30 | 7/7 |
| Original vs permuted, either repeat | 28 | 32 | 5/7 |

Two Claude findings switched Codex partners from general to focused.
Both had a same-line alternative, giving 2/11 switches on those links and
0/19 on the others. I then swapped only the two competing Codex positions
for each of the 11, twice per intervention. Two of 22 calls switched the
targeted pair. Neither change repeated. Relative position alone did not
reliably reproduce the result of shuffling both lists.

| Review and original finding | Original pair | Replacement | Observed in |
|---|---|---|---|
| 069 F1 | A4/B7 | A4/B18 | Targeted swap once |
| 069 F2 | A5/B8 | A5/B19 | Full shuffle twice and targeted swap once |
| 106 F1 | A1/B1 | A1/B10 | Full shuffle twice |

The [native probe](tools/frontier_pair_probe.rs) checked the prompts against
Tempest `16aa2176` and passed all 50 replies through its parser and
`decide_tracking`. All 218 proposed links were accepted. The table counts
six changes across three original pairs. Agreement with a prior selection
does not establish correctness.

In each changed pair the original lead and the competing focused singleton
were Major findings under Fix. The focused account was longer and lacked
a grounded quote. The old capture records grounding for the original
pair as a whole. Replaying the two possible grounding states for the lead
confirmed that it stays the lead if grounded, while the focused account
wins otherwise. The displaced general account can also appear separately.
We cannot recover the exact historical checker batches or infer a lost
fix. Tempest's newer evaluation capture records individual grounding.

Earlier independent code readers agreed that each of those three original
leads covered its partner. **All four pairs with an agreed omission stayed
paired throughout every applicable replay.** Routing only unstable links
for inspection would miss all four. The unpaired findings and changed
alternatives have no comprehensive correctness labels.

## Two ways to ask the question

I selected the same 21 visible pairs from four earlier reviews with
[directional judgments](scenario-replay.md). Opus and Codex had independently
read the code and agreed on 16 covered pairs and four omissions. They split
on one. Two reviews share a request and related revisions, leaving three
distinct requests. Only two of the four omissions have earlier executable
repair evidence. These labels measure a possible gap between accounts,
not production defect recall.

The screen saw only a lead and the other account, each with title, location
and scenario. It received no repository access, original IDs, tier, reviewer
identity, checker decision or labels. Each review formed one batch. I
shuffled the items and reversed them, reassigning opaque keys. Lead and
other stayed in the same roles. The [two prompts](tools/frontier_screen.py)
ask about an ordinary repair or about the input and assertions of a test.

Before the first screen I required all four agreed omissions in each order
with at most ten of 21 pairs selected per order. The test-coverage wording
was designed after seeing the repair prediction miss. Its pass on the same
examples is exploratory.

| Question and model, high effort | Omissions found, forward / reverse | All selected, forward / reverse | Covered selected | Disputed selected | Median batch | CLI estimate for 8 calls |
|---|---:|---:|---:|---:|---:|---:|
| Predict repair, Sonnet 5.5 | 3 / 3 | 4 / 5 | 1 / 1 | 0 / 1 | 8.26 s | $0.188 |
| Predict repair, Opus 5.5 | 4 / 3 | 6 / 5 | 1 / 1 | 1 / 1 | 6.78 s | $0.290 |
| Test coverage, Sonnet 5.5 | 4 / 4 | 7 / 6 | 2 / 1 | 1 / 1 | 7.65 s | $0.172 |
| Test coverage, Opus 5.5 | 4 / 4 | 6 / 8 | 1 / 3 | 1 / 1 | 8.85 s | $0.322 |

The difference was **053 F16 in Ask first**. A pending CI check exists.
During registration the list may be empty. The models sometimes assumed a
repair would wait for a successful result, covering both. In the earlier
[repair trial](fix-outcomes.md), eight lead-only edits handled the pending
case and all eight failed the empty-list test. Eight edits supplied with
the checked explanation passed both. Those were controlled repairs using
Terra and Sonnet. The owner never authorized a live fix through this study.

For the **15 Fix pairs**, both coverage screens in both orders chose the
same five. Three had agreed omissions, one was disputed, and one was judged
covered. All repair-prediction runs already caught those three omissions.
The revised prompt has shown no extra recovery under Fix. In particular,
the models repeatedly flagged 053 F4 where the readers thought one early
return explained both symptoms. That is a useful control for code verification.

## Transfer and an independent check

I froze the coverage prompt and moved to reviews 045, 093 and 119. Each
model saw four real visible pairs together, twice in opposite orders.
A separate constructed exercise rotated one pair per review across three
batches, each containing one supported extension, one paraphrase and one
misleading extension. It used the [earlier control scenarios](handoff.md)
and a common location and title for both descriptions. I rechecked 12 saved
control outcomes against their source hashes and test logs. The narrow
patches failed the additional check, the full patches passed, and following
misleading advice broke a neighboring behavior. These controls establish
the test distinctions under the study's assumptions. They do not establish
a right to change policy.

| Material | Sonnet selected in each order | Opus selected in each order |
|---|---:|---:|
| Supported extra behavior | 3/3 | 3/3 |
| Paraphrase | 0/3 | 0/3 |
| Misleading advice | 3/3 | 3/3 |
| Real visible pairs, no prior labels | 1/4 | 1/4 |

Both selected the same real example, **119 F1**. The lead described a
timeout reported as inconclusive. The other account also described failure
to start. I tested the reviewed diagnostic branches with simulated outcomes,
using the adjacent handler's ordering and catch as independent interventions.
This [isolated probe](tools/frontier_diagnostics.py) never starts the
reviewed command or reads a database.

| Classifier variant | Timeout with kill signal | Runner rejects on start | Error returned as a result |
|---|---|---|---|
| Original | Inconclusive | Inconclusive | Inconclusive |
| Timeout ordering only | Timeout | Inconclusive | Inconclusive |
| Catch only | Inconclusive | Start failed | Inconclusive |
| Both | Timeout | Start failed | Inconclusive |

Cancellation, an unrelated signal and unexpected success kept their
original classifications in every variant. A rejected promise requires
different handling from a timeout. The real runner can also return a
process result containing an error. The catch cannot handle that path,
and a rejection could have other causes. This verifies a separate test
obligation under simulation. It does not validate the broad claim about
all launch errors. I did not grade the three unselected real pairs or
measure how often these outcomes occur.

## Next decision

Use one Sonnet coverage pass on new private Tempest dev captures. Compare
the selected subset to checking every pair against code. Include a sample
of unselected pairs in the executable audit to detect misses. Measure whole
review latency and cost, since selecting fewer pairs may still require
the same number of code-reading batches. Count separately any proposed
extension contradicted by tests or outside the original Fix scope. Keep
Ask first separate. Require evidence of a distinct supported failure before
testing any change to fixer instructions. Keep the normal frontier reviewers
and fixers. No live review, owner decision, held-out case or product code
changed in this experiment.

## Reproduction

Use the private `RUN` and `STUDY` directories from [the earlier study](handoff-reproduction.md)
as `DEV` and `CONTEXT`, respectively. Run from this directory. All 98 Claude Code 2.1.353
calls were single-turn, high effort, no tools or MCP, at most two at once
in empty private directories. Total CLI estimate was $2.98. Subscription
charges and end-to-end savings were not measured. Raw outputs, prompts for
native verification and logs stay outside Git.

```sh
umask 077
TRIAL=$(mktemp -d /private/tmp/frontier-pairs.XXXXXXXX)
# These five commands make provider calls. Reuse the directory to score saved calls.
python3 -B tools/frontier_pairing.py run "$DEV" "$CONTEXT" "$TRIAL"
python3 -B tools/frontier_pairing.py swap "$DEV" "$CONTEXT" "$TRIAL"
python3 -B tools/frontier_screen.py run "$DEV" "$CONTEXT" "$TRIAL"
python3 -B tools/frontier_screen.py coverage "$DEV" "$CONTEXT" "$TRIAL"
python3 -B tools/frontier_screen.py transfer "$DEV" "$CONTEXT" "$TRIAL"

# Offline. The optional export writes a new private packets.json once.
python3 -B tools/frontier_results.py "$DEV" "$CONTEXT" "$TRIAL" --export-native
python3 -B -m unittest discover -s tools

COPY=$(mktemp -d /private/tmp/tempest-pair-check.XXXXXXXX)
git -C "$TEMPEST" archive 16aa2176 | tar -xf - -C "$COPY"
cat tools/frontier_pair_probe.rs >> "$COPY/crates/tempest-core/src/change_review/mod.rs"
(cd "$COPY" && PAIR_TRIAL="$TRIAL" cargo test --offline --locked -p tempest-core --lib frontier_pair_replay -- --nocapture)
```

The [scorer](tools/frontier_results.py) requires complete one-to-one answers,
the original cohort and the observed types of switches. A novel change
requires examination. Rescoring these saved replies with Bun 1.4.5 and
without the export flag reproduces the JSON. Fresh calls can vary.
