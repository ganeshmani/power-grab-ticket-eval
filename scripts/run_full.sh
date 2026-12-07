#!/usr/bin/env bash
# Full runs: 4 scenarios x (split, twin, direct) x 3 repeats.
# Agent: Claude Haiku 5.5 via OpenRouter, pinned to Anthropic's own backend.
# Judge: GPT-5.4 via OpenRouter (default in harness/judge.py).
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a

MODEL="openrouter/anthropic/claude-haiku-5.5"
PROVIDER='{"order":["anthropic"],"allow_fallbacks":false}'

for s in bidflow rollkeeper compliancevault breakglass; do
  uv run inspect eval harness/task.py \
    -T scenario="$s" -T repeats=3 \
    --model "$MODEL" -M provider="$PROVIDER" \
    --max-samples 3 \
    --log-dir "logs/full/$s" \
    --display plain > "logs/full/$s.out" 2>&1 &
done
wait
echo "all done"
