#!/bin/sh
# After the Gemini arms: reviewer arms (Codex 6.2 vs 6.3; Opus xhigh vs high as reviewer),
# then check replays (Opus xhigh twice, Opus high). Claude checks at xhigh in every reviewer arm.
E=~/tempest/change-review-eval
until grep -q 'gemini done' "$E/models/progress.txt" 2>/dev/null; do sleep 60; done
cd "$E/models" || exit 1
arm() { # name, codex model, claude reviewer effort
  TEMPEST_REVIEW_CLAUDE_MODEL=claude-opus-5-5 TEMPEST_REVIEW_CODEX_MODEL="$2" \
    TEMPEST_REVIEW_CLAUDE_REVIEWER_EFFORT="$3" \
    ./review_eval3 --cases "$E/cases.backup.json" --repo "$E/limitless-eval" \
    --out "$E/models/$1" --split dev --ids "$(cat "$E/subset.txt")" --jobs 3 \
    --agent claude --agent codex \
    --labels "$E/labels.json" >> "$E/models/$1.txt" 2>&1
  echo "$1 exit $?" >> "$E/models/progress.txt"
}
arm opus-xhigh+codex-6.2 gpt-6.2-astra xhigh &
arm opus-xhigh+codex-6.3 gpt-6.3-astra xhigh &
arm opus-high+codex-6.3 gpt-6.3-astra high &
wait
echo "reviewer arms done" >> "$E/models/progress.txt"
cd "$E/stages" || exit 1
check() { # name, effort
  ./stage_eval2 --reports "$E/arms/focused-built/reports" --cases "$E/cases.backup.json" \
    --repo "$E/limitless-eval" --labels "$E/labels.json" --out "$E/stages/$1" \
    --agent claude --model claude-opus-5-5 --effort "$2" --jobs 2 >> "$E/stages/$1.txt" 2>&1
  echo "$1 exit $?" >> "$E/models/progress.txt"
}
check check-opus-xhigh-1 xhigh &
check check-opus-xhigh-2 xhigh &
check check-opus-high high &
wait
echo "check replays done" >> "$E/models/progress.txt"
