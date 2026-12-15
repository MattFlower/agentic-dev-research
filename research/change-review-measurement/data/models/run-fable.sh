#!/bin/sh
# Fable in Claude's reviewer seat (Codex 6.3 the other reviewer; Opus xhigh still checks),
# then Fable as the checker on the 247 judged findings.
E=~/tempest/change-review-eval
until grep -q 'gemini done' "$E/models/progress.txt" 2>/dev/null; do sleep 60; done
cd "$E/models" || exit 1
TEMPEST_REVIEW_CLAUDE_MODEL=claude-opus-5-5 TEMPEST_REVIEW_CLAUDE_REVIEWER_MODEL=claude-fable-5-2 \
  TEMPEST_REVIEW_CODEX_MODEL=gpt-6.3-astra \
  ./review_eval4 --cases "$E/cases.backup.json" --repo "$E/limitless-eval" \
  --out "$E/models/fable-xhigh+codex-6.3" --split dev --ids "$(cat "$E/subset.txt")" --jobs 3 \
  --agent claude --agent codex \
  --labels "$E/labels.json" >> "$E/models/fable-xhigh+codex-6.3.txt" 2>&1
echo "fable-xhigh+codex-6.3 exit $?" >> "$E/models/progress.txt"
until grep -q 'reviewer arms done' "$E/models/progress.txt" 2>/dev/null; do sleep 60; done
cd "$E/stages" || exit 1
./stage_eval2 --reports "$E/arms/focused-built/reports" --cases "$E/cases.backup.json" \
  --repo "$E/limitless-eval" --labels "$E/labels.json" --out "$E/stages/check-fable-xhigh" \
  --agent claude --model claude-fable-5-2 --effort xhigh --jobs 2 >> "$E/stages/check-fable-xhigh.txt" 2>&1
echo "check-fable-xhigh exit $?" >> "$E/models/progress.txt"
echo "fable done" >> "$E/models/progress.txt"
