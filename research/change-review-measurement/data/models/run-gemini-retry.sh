#!/bin/sh
# After Antigravity's 5-hour window resets: redo every Gemini review whose Antigravity
# reviewer failed, the held-back case, and the rest of Codex + Carbon high.
E=~/tempest/change-review-eval
START=$(date -j -f '%Y-%m-%d %H:%M' "$(date +%Y-%m-%d) 20:45" +%s)
until [ "$(date +%s)" -ge "$START" ]; do sleep 60; done
cd "$E/models" || exit 1
# Reports where Antigravity did not finish hold one reviewer's findings: they go, to be redone.
python3 - <<'PY'
import json, glob, os
for f in glob.glob('*/reports/*.json'):
    r = json.load(open(f))
    if any(x['agent'] == 'Antigravity' and x.get('error') for x in r['reviewers']):
        os.rename(f, f + '.antigravity-failed')
        print('redo', f)
PY
rm -rf gemini-4-carbon-*/work codex-6.3+gemini-4-carbon-high/work
gem() {
  TEMPEST_REVIEW_CLAUDE_MODEL=claude-opus-5-5 TEMPEST_REVIEW_ANTIGRAVITY_MODEL="$1" \
    ./review_eval4 --cases "$E/cases.backup.json" --repo "$E/limitless-eval" \
    --out "$E/models/$1" --split dev --ids "$(cat "$E/subset.txt")" --jobs 3 \
    --agent claude --agent antigravity --labels "$E/labels.json" >> "$E/models/$1.txt" 2>&1
  echo "$1 retry exit $?" >> "$E/models/progress.txt"
}
for level in low medium high; do gem "gemini-4-carbon-$level" & done
OUT=codex-6.3+gemini-4-carbon-high
TEMPEST_REVIEW_CLAUDE_MODEL=claude-opus-5-5 TEMPEST_REVIEW_CODEX_MODEL=gpt-6.3-astra \
  TEMPEST_REVIEW_ANTIGRAVITY_MODEL=gemini-4-carbon-high \
  ./review_eval4 --cases "$E/cases.backup.json" --repo "$E/limitless-eval" \
  --out "$E/models/$OUT" --split dev --ids "$(cat "$E/subset.txt")" --jobs 3 \
  --agent codex --agent antigravity --labels "$E/labels.json" >> "$E/models/$OUT.txt" 2>&1 &
wait
echo "$OUT retry exit, gemini retry done" >> "$E/models/progress.txt"
