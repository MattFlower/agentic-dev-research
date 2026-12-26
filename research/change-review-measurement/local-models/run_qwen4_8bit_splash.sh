#!/usr/bin/env bash
# Identical 176-call offline dev-only replay script for mlx-community/Qwen4-35B-A3B-8bit via oMLX Splash.
#
# Requires Qwen4-35B-A3B-8bit to be the SOLE resident model in oMLX (http://127.0.0.1:8989)
# AND served through external_engine="splash". Every request performs a pre-flight
# GET /v1/models/status check asserting loaded_count == 1, loaded == ["Qwen4-35B-A3B-8bit"],
# is_loading == False, and external_engine == "splash".
# Concurrency is strictly 1 (sequential), loopback-only, HTTP 3xx redirects refused, no cloud fallback.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODEL="Qwen4-35B-A3B-8bit"
RESUME_FLAG=()

for arg in "$@"; do
  case "$arg" in
    --resume) RESUME_FLAG=(--resume) ;;
    *)
      echo "Unknown argument: $arg" >&2
      echo "Usage: $0 [--resume]" >&2
      exit 2
      ;;
  esac
done

echo "=== Preflight check: verifying ${MODEL} is sole resident via Splash ==="
python3 -B "${SCRIPT_DIR}/benchmark.py" --model "${MODEL}" --require-engine splash --stage preflight

for EFFORT in off low; do
  echo "=== [effort=${EFFORT}] Stage A: Unmerged real-input pairing (original order, 7 dev reports) ==="
  python3 -B "${SCRIPT_DIR}/benchmark.py" \
    --model "${MODEL}" --require-engine splash --stage pairing-unmerged --order original \
    --reasoning-effort "${EFFORT}" --temperature 0.0 --max-tokens 16384 --timeout 240 \
    --run-name "pairing-unmerged-orig-${EFFORT}" "${RESUME_FLAG[@]}"

  echo "=== [effort=${EFFORT}] Stage B: Unmerged real-input pairing (permuted order, 7 dev reports) ==="
  python3 -B "${SCRIPT_DIR}/benchmark.py" \
    --model "${MODEL}" --require-engine splash --stage pairing-unmerged --order permuted \
    --reasoning-effort "${EFFORT}" --temperature 0.0 --max-tokens 16384 --timeout 240 \
    --run-name "pairing-unmerged-perm-${EFFORT}" "${RESUME_FLAG[@]}"

  echo "=== [effort=${EFFORT}] Stage C: Harm ranking (18 dev batches, 80 findings) ==="
  python3 -B "${SCRIPT_DIR}/benchmark.py" \
    --model "${MODEL}" --require-engine splash --stage harm \
    --reasoning-effort "${EFFORT}" --temperature 0.0 --max-tokens 16384 --timeout 180 \
    --run-name "harm-${EFFORT}-1" "${RESUME_FLAG[@]}"

  echo "=== [effort=${EFFORT}] Stage D1: Post-check duplicate detection pass 1 (16 stratified dev reports) ==="
  python3 -B "${SCRIPT_DIR}/benchmark.py" \
    --model "${MODEL}" --require-engine splash --stage postcheck --cohort stratified \
    --reasoning-effort "${EFFORT}" --temperature 0.0 --max-tokens 16384 --timeout 180 \
    --run-name "postcheck-${EFFORT}-1" "${RESUME_FLAG[@]}"

  echo "=== [effort=${EFFORT}] Stage D2: Post-check duplicate detection pass 2 (repeat & cache) ==="
  python3 -B "${SCRIPT_DIR}/benchmark.py" \
    --model "${MODEL}" --require-engine splash --stage postcheck --cohort stratified \
    --reasoning-effort "${EFFORT}" --temperature 0.0 --max-tokens 16384 --timeout 180 \
    --run-name "postcheck-${EFFORT}-2" "${RESUME_FLAG[@]}"

  echo "=== [effort=${EFFORT}] Stage E: Mirrored archive pairing control (16 stratified dev reports) ==="
  python3 -B "${SCRIPT_DIR}/benchmark.py" \
    --model "${MODEL}" --require-engine splash --stage pairing --cohort stratified \
    --reasoning-effort "${EFFORT}" --temperature 0.0 --max-tokens 16384 --timeout 180 \
    --run-name "pairing-${EFFORT}-1" "${RESUME_FLAG[@]}"
done

echo "=== Exploratory: Post-check duplicate detection at effort=off with post-data JSON-object reminder (16 reports) ==="
python3 -B "${SCRIPT_DIR}/benchmark.py" \
  --model "${MODEL}" --require-engine splash --stage postcheck --cohort stratified \
  --reasoning-effort off --temperature 0.0 --max-tokens 16384 --timeout 180 \
  --postcheck-schema-reminder --run-name "postcheck-off-exploratory-schema-reminder" "${RESUME_FLAG[@]}"

echo "=== Side-by-side summary vs cloud baselines and prior local models ==="
python3 -B "${SCRIPT_DIR}/compare.py"
