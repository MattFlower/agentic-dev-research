#!/bin/sh
E=~/tempest/change-review-eval
cd "$E/stages" || exit 1
check() { # name, model, effort
  ./stage_eval2 --reports "$E/arms/focused-built/reports" --cases "$E/cases.backup.json" \
    --repo "$E/limitless-eval" --labels "$E/labels.json" --out "$E/stages/$1" \
    --agent claude --model "$2" --effort "$3" --jobs 2 >> "$E/stages/$1.txt" 2>&1
  echo "$1 exit $?" >> "$E/models/progress.txt"
}
check check-opus-medium claude-opus-5-5 medium &
check check-sonnet-high claude-sonnet-5-5 high &
wait
