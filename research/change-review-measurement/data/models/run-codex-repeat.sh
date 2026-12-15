#!/bin/sh
# Repeat of 2026-12-12's Codex gpt-6.2-astra vs gpt-6.3-astra pair, run the same way:
# same build (review_eval3), Opus at xhigh for every Claude step, 17 dev cases, both arms at once.
E=~/tempest/change-review-eval
cd "$E/models" || exit 1
arm() { # name, codex model
  TEMPEST_REVIEW_CLAUDE_MODEL=claude-opus-5-5 TEMPEST_REVIEW_CODEX_MODEL="$2" \
    TEMPEST_REVIEW_CLAUDE_REVIEWER_EFFORT=xhigh \
    ./review_eval3 --cases "$E/cases.backup.json" --repo "$E/limitless-eval" \
    --out "$E/models/$1" --split dev --ids "$(cat "$E/subset.txt")" --jobs 3 \
    --agent claude --agent codex \
    --labels "$E/labels.json" >> "$E/models/$1.txt" 2>&1
  echo "$1 exit $?" >> "$E/models/progress.txt"
}
arm opus-xhigh+codex-6.2-run2 gpt-6.2-astra &
arm opus-xhigh+codex-6.3-run2 gpt-6.3-astra &
wait
echo "codex repeat done" >> "$E/models/progress.txt"
