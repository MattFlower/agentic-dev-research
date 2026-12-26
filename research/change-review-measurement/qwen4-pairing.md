# Qwen4 oQ6h on independent reviewer lists

2026-12-19 · [Prior controls and comparison plan](partner-swap.md) · [Native parser check](tools/local_reply_probe.rs)

I compared `Jundot/Qwen4-35B-A3B-oQ6h-mtp` to the earlier NemoChonk
pilot using the same seven development reports. Each report ran once in
the original order and once after the same deterministic shuffle.
Pairing joins two reviewers' accounts of a common failure. A new match
can replace one account's scenario with the other's before checking.
The recorded pairs are a reference for agreement, with no independent
judgment of the correctness of every pair.

## Does the same partner survive both orders?

| Model and effort | Original /30 | Shuffled /30 | Recorded partner in both /30 | Same set of links in both /7 reports | Total seconds for 14 calls |
|---|---:|---:|---:|---:|---:|
| NemoChonk oQ4e low | 30 | 25 | 25 | 3 | 814.6 |
| Qwen4 oQ6h off | 29 | 27 | 26 | 4 | 39.9 |
| Qwen4 oQ6h low | 27 | 27 | 26 | 5 | 161.7 |

All three runs preserved the 19 recorded partners that had no other
Codex pass on the same line. Among the 11 with competing accounts, Qwen
retained seven in both orders at each setting. The other four account
for the difference between stability and agreement.

* With reasoning off, four links switched between the recorded and an
  alternative partner. The model also joined 093 A5/B15 in the original
  order. [Executable controls](partner-swap.md#two-extra-links) show
  that the behaviors can be changed independently.
* With low reasoning, two links switched. The other two selected an
  alternative consistently. One was 053 A7/B27, where the unselected
  B10 describes a missing check that the other two descriptions omit.
  That account could still appear as its own finding. Neither order
  joined 093 A5/B15.
* All three runs joined 052 A6/B9 in both orders. This deserves a
  separate check of whether one repair addresses both rerun states.

Selecting a partner more consistently can still select the wrong
account consistently. Preserve the existing live pairing step.
Measure the scenarios reaching the checker before changing it.

The timing totals sum request durations and exclude loading. A local
Rust build overlapped some low-effort pairing and early harm ranking
with reasoning off. Treat timings as indicative. The two models
also differ in architecture and quantization. This test cannot tell us
the effect of switching only the quantizer or separate order effects
from variation between generations.

## Offline verification

The 28 Qwen replies to the unmerged pairing task wrapped JSON in Markdown
code fences. I passed each response's message content to Tempest's
own `parse_pairs` in a
disposable archive at `b8c92be`. I used `decide_tracking` with synthetic
assessments to check which links it accepts. All 125 links matched the
benchmark before remapping shuffled IDs.

**The archived control exposed a scoring difference.** When the reply
reuses a reviewer slot, the benchmark rejects every link involving the
repeated slot. Tempest accepts the first valid available pair and skips
later conflicts. With reasoning off, this changed two archived reports.
Across 15 parseable replies, the benchmark kept 82 links and Tempest kept 85.
All three extra links connected different archived findings. One reply
was unreadable. The probe excludes the separate text fallback that would
run on a parser failure. Keep this result separate from raw reviewer
lists, since the archive repeats identical wording on both sides. With
low reasoning both paths retained the same 87 archived links. Future
comparisons should report repeated slots before filtering and include
the links the native selector would accept.

**Harm ranking was most reliable with reasoning off.** Tempest's
`parse_harms` matched the 80 ratings with reasoning off and all 69
returned with low reasoning. Two low batches exhausted the 16,384-token
limit before returning any ratings. Seven missing findings were agreed
limited and four disputed. Among 35 agreed-limited findings answered by
both modes, off promoted one to serious and low promoted three.
Both correctly prioritized all five agreed-serious findings on three
reports. On the separate historical defect labels, low marked six of
nine serious versus five for off. The reference readers sometimes
disagreed and these data cannot establish model equivalence.

| Local harm run | Ratings returned | Agreed serious in top three | False serious among answered agreed limited | Median batch | 95th percentile |
|---|---:|---:|---:|---:|---:|
| Qwen4 off | 80/80 | 5/5 | 1/42 | 5.5 s | 9.0 s |
| Qwen4 low | 69/80 | 5/5 | 3/35 | 17.4 s | 104.8 s |
| NemoChonk low | 80/80 | 5/5 | 4/42 | 19.9 s | 113.0 s |

The [two Haiku runs](corrected-ranking.md) used repository tools. They
both put all five agreed serious findings in the top three and promoted
four and two agreed limited findings respectively. Local runs used text
only. Test Qwen4 off next on additional reports with serious findings.

This checks the parser and slot selection. Actual lead selection, the
checker and end-to-end provider integration would need separate testing.
Post-check duplicate detection is a research prompt with its own response
format and is excluded from the native parser test.

## Does specifying the output format solve duplicate detection?

With reasoning off, only one of 16 reports produced usable answers in
each original pass. The instruction to return an empty list could be
read literally, even though the parser requires a JSON object with an
`overlaps` field. I compared each saved exploratory prompt to the original
for that report. All 16 added exactly the same suffix specifying the
outer object with positive and empty examples. The decision criteria
and parser stayed fixed.

| Setting | Usable replies | Known Fix/Ask conflicts found | Partial matches proposed |
|---|---:|---:|---:|
| Off, each of two original runs | 1/16 | 1/8 | 0 |
| Low, each of two original runs | 13/16 | 6/8 | 3 |
| Off, one explicit-format run | 16/16 | 6/8 | 4 |

The four partial matches in the exploratory pass included one same-line
Fix/Ask link. Combining those findings risks leaving a scenario
unaddressed. The apparent absence of partial matches in the first row
comes with very little usable output. Treat this as a reason to test
explicit formatting on fresh reports and keep automatic consolidation
disabled.

## Reproduction

Follow the [comparison commands](partner-swap.md#reproduction) on
the private `results-qwen4-35b-oq6h-mtp.json` export for each effort. To check parsing, use absolute paths for a private empty
directory `COPY`, the Tempest repository `TEMPEST`, the saved export
`REPLAY_EXPORT` and its corresponding private raw run directory
`REPLAY_ROOT`. Run from this research directory. This uses no provider
calls and keeps all raw responses out of the repository.

```sh
set -e
umask 077
export REPLAY_EXPORT REPLAY_ROOT
git -C "$TEMPEST" archive b8c92becd93236364d8eb76c6d60096f8feea539 | tar -xf - -C "$COPY"
cat tools/local_reply_probe.rs >> "$COPY/crates/tempest-core/src/change_review/mod.rs"
(cd "$COPY" && RUSTC_WRAPPER= CARGO_BUILD_JOBS=2 cargo test --offline --locked \
  -p tempest-core --lib replay_local_output -- --nocapture)
```
