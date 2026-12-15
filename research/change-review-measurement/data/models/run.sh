#!/bin/sh
# Codex gpt-6.2-astra vs gpt-6.3-astra on the 17-case dev subset, run at the same time.
# Claude pinned to claude-opus-5-5; effort pinned (Claude xhigh, Codex medium).
E=~/tempest/change-review-eval
cd "$E/models" || exit 1
arm() {
  TEMPEST_REVIEW_CLAUDE_MODEL=claude-opus-5-5 TEMPEST_REVIEW_CODEX_MODEL="$1" \
    ./review_eval --cases "$E/cases.backup.json" --repo "$E/limitless-eval" \
    --out "$E/models/$1" --split dev --ids "$(cat "$E/subset.txt")" --jobs 2 \
    --labels "$E/labels.json" > "$E/models/$1.txt" 2>&1
  echo "$1 exit $?" >> "$E/models/progress.txt"
}
arm gpt-6.2-astra &
arm gpt-6.3-astra &
wait
echo "all done" >> "$E/models/progress.txt"
