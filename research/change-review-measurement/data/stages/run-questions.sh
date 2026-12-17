#!/bin/sh
# The reading and harm questions, replayed on the Dec 6 reports with their check answers held.
E=~/tempest/change-review-eval
cd "$E/stages" || exit 1
q() { # stage, name, model, effort
  ./stage_eval3 --stage "$1" --reports "$E/arms/focused-built/reports" --cases "$E/cases.backup.json" \
    --repo "$E/limitless-eval" --labels "$E/labels.json" --out "$E/stages/$1-$2" \
    --agent claude --model "$3" --effort "$4" --jobs 1 >> "$E/stages/$1-$2.txt" 2>&1
  echo "$1-$2 exit $?" >> "$E/models/progress.txt"
}
for stage in reading harm; do
  q $stage opus-xhigh-1 claude-opus-5-5 xhigh &
  q $stage opus-xhigh-2 claude-opus-5-5 xhigh &
  q $stage opus-high claude-opus-5-5 high &
  q $stage opus-medium claude-opus-5-5 medium &
  q $stage sonnet-high claude-sonnet-5-5 high &
  q $stage haiku-high claude-haiku-5-5 high &
  wait
done
echo "questions done" >> "$E/models/progress.txt"
