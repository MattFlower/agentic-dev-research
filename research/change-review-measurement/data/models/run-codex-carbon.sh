#!/bin/sh
# Codex (gpt-6.3-astra, medium) + Antigravity (Gemini 4 Carbon high) on the 17-case dev subset.
# Claude still checks the findings (pinned to claude-opus-5-5 at xhigh). Codex also makes its focused pass.
E=~/tempest/change-review-eval
cd "$E/models" || exit 1
OUT=codex-6.3+gemini-4-carbon-high
TEMPEST_REVIEW_CLAUDE_MODEL=claude-opus-5-5 TEMPEST_REVIEW_CODEX_MODEL=gpt-6.3-astra \
  TEMPEST_REVIEW_ANTIGRAVITY_MODEL=gemini-4-carbon-high \
  ./review_eval --cases "$E/cases.backup.json" --repo "$E/limitless-eval" \
  --out "$E/models/$OUT" --split dev --ids "$(cat "$E/subset.txt")" --jobs 2 \
  --agent codex --agent antigravity \
  --labels "$E/labels.json" > "$E/models/$OUT.txt" 2>&1
echo "$OUT exit $?" >> "$E/models/progress.txt"
