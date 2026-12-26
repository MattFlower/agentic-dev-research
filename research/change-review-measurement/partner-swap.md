# When a different reviewer gets paired

2026-12-19 · [Results](partner-swap.json) · [Replay](tools/partner_swap.py) · [Behavior checks](tools/partner_swap.ts)

**Keep the original accounts available and measure the effect of a
changed pairing before using a local replacement.** Seven dev reports
contained 30 recorded cross-reviewer links. NemoChonk Q4 selected all
30 in original order and 25 after shuffling both lists. All 30 Claude
findings retained a partner. Five got a different Codex account.

## Where selection changed

| Recorded Codex partner | Recorded links | Changed partners |
|---|---:|---:|
| Other Codex pass also cited the same file and line | 11 | 5 |
| No such alternative | 19 | 0 |

All five changed from general to focused. Six links with the same
ambiguity stayed stable. This is an exploratory split after observing
the changes. There was one run per ordering, so sampling variation
and ordering effects are confounded. Recorded links measure agreement
with a prior review. They do not define correct answers.

The historical reports show what was paired and what was displayed.
In all five swaps the Claude account originally supplied the displayed
scenario, while the focused account was a separate finding without a
grounded quote. Four pairs were visible alongside that focused finding.
On review-106, the fifth Claude account led a withheld minor finding
and the focused account appeared separately under Fix. An unselected
general account can resurface separately when its partner changes.
On review-053 that account describes the [empty-check case](conflict-context.md)
that the other two descriptions omit. We cannot infer the final tier
or count this as a lost fix from the swapped link alone.

The existing checker sees a single title, location, scenario and quote.
The old paired reports store group grounding. They do not identify each
reviewer's grounding. The Tempest evaluator's new capture should let
us compare actual checker inputs under the two pairings before rerunning
any checker that receives a changed input.

## Two extra links

* **052 A6/B9** appeared in both runs. The two Ask first entries
  describe repeated inspection while a rerun is pending and a related
  main-branch outage. The longer account mentions both. Stable agreement
  across orders leaves the equivalence of the underlying repairs open.
* **093 A5/B15** appeared only in the shuffled run. One original finding
  was withheld as minor. The other was Ask first. The first concerns log
  prose beginning with a test-result prefix. The second concerns ten
  numbered TODO results consuming all excerpt slots before a real failure.
  The same line also handles a third behavior, a repeated failure recap
  reported separately by A2/B5.

I changed the isolated parser one behavior at a time. Each row passed
the five original excerpt tests and a numbered-result guard.

| Intervention | Preserve ordinary prose | Keep actual failure after TODOs | Deduplicate recap |
|---|---|---|---|
| Original | Fail | Fail | Fail |
| Require numbers on result lines | Pass | Fail | Fail |
| Exclude TODOs from failure slots | Fail | Pass | Fail |
| Stop before the recap | Fail | Fail | Pass |
| Combine the three | Pass | Pass | Pass |

These are counterexamples to treating the repairs as interchangeable.
The checks describe the behavior suggested by each report. They do
not establish the desired parsing policy. The original checker cited
the request's treatment of every negative result in the TODO decision.
Keep the owner decision intact. This study changed no reviewed code.

## Qwen4 oQ6h comparison plan

Use the downloaded `Jundot/Qwen4-35B-A3B-oQ6h-mtp` for the Qwen4 replay.
Compare low effort and reasoning off on the same original and permuted
inputs, using the same model and inference settings within each pair.
Check the reported reasoning token counts. Keep each pass separate and
report unusable batches, rejected pairs and latency including the slowest
cases. A comparison with NemoChonk alone cannot isolate quantization
effects because the underlying models differ.

Count recorded partners retained in **both** orders, in just one, or in
neither. Break out stable omissions and stable replacement partners so
consistency alone gets no credit. Count extra links separately. Report
the same 11 links with same-line alternatives and the remaining 19.
NemoChonk low retained 6/11 and 19/19 respectively in both orders. One
extra link appeared in both orders and six only after shuffling. Check
093 A5/B15 separately because the parser controls distinguish those
repairs. Keep recorded agreement separate from executable evidence.

## Reproduction

Use the private `RUN` and `STUDY` from the [repair replay](handoff-reproduction.md)
and the original private NemoChonk pairing export. Set `NEMO` to the
path of that file. The [anonymous study](local-inference/report.md)
retains the comparison without the per-review inputs.
The script only reads the saved pairing results. It uses temporary
source copies and the network-blocked Bun sandbox on macOS.

```sh
python3 -B tools/partner_swap.py "$RUN" "$STUDY" "$NEMO" > "$STUDY/swaps.json"
cmp "$STUDY/swaps.json" partner-swap.json
python3 -B -m unittest discover -s tools
```

For a saved model export with both orders, set `RESULTS` to its path.
The following only reads the stored results and private dev captures.
Use `--effort off` for a run made with reasoning disabled. The comparison
rejects incomplete cohorts, unusable responses and rejected edges.

```sh
python3 -B tools/partner_swap.py "$RUN" "$STUDY" "$RESULTS" --compare-orders --effort low
```
