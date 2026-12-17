# Change Review measurement data

Results of measuring Tempest's Change Review on Limitless's review cases (dev split only). What they
show is written up in [the report](../report.md). Copied from the eval folder by
[`../tools/sync-data.py`](../tools/sync-data.py); run it again after new runs.

- `labels.json`: every judgement of a finding an arm showed. Two independent read-only judges per
  finding, with their evidence; its `notes` field says what was judged when.
- `subset.txt`: the 17 dev cases most comparisons use.
- `arms/`: whole-review arms of 2026-12-05 and 2026-12-06 (Claude + Codex, Codex + Codex,
  Codex + Antigravity, the check and the focused pass built in).
- `models/`: the model and effort arms of 2026-12-12 onward. Each is named for its reviewers, for
  example `opus-xhigh+codex-6.2`; `-run2` is a repeat of the same arm.
- `stages/`: one stage replayed on saved findings at a given model and effort (`check-`, `reading-`,
  `harm-`); `-1` and `-2` are two runs of the same setting, which show its noise.
- `eval-dev/`: the first run over all 49 dev cases.

In each arm, `<arm>.txt` is the printed scorecard, `summary.json` the same in figures, and
`reports/<case>.<n>.json` the saved review reports, with each reviewer's model and effort. The
`.sh` files are the scripts that ran them.

Not here: the cases file (it holds the held-out split), the Limitless clone the reviews ran in, the
agents' working folders and raw logs.
