#!/bin/sh
# Claude + Antigravity (Gemini 4 Carbon low/medium/high) on the 17-case dev subset, all at once.
# Claude pinned to claude-opus-5-5 at xhigh; no Codex, so no focused pass.
E=~/tempest/change-review-eval
cd "$E/models" || exit 1
arm() {
  TEMPEST_REVIEW_CLAUDE_MODEL=claude-opus-5-5 TEMPEST_REVIEW_ANTIGRAVITY_MODEL="$1" \
    ./review_eval2 --cases "$E/cases.backup.json" --repo "$E/limitless-eval" \
    --out "$E/models/$1" --split dev --ids "$(cat "$E/subset.txt")" --jobs 5 \
    --agent claude --agent antigravity \
    --labels "$E/labels.json" >> "$E/models/$1.txt" 2>&1
  echo "$1 exit $?" >> "$E/models/progress.txt"
}
for level in low medium high; do arm "gemini-4-carbon-$level" & done
wait
echo "gemini done" >> "$E/models/progress.txt"
