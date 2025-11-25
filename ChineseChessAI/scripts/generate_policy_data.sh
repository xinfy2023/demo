#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJ_ROOT="${SCRIPT_DIR}/.."
cd "$PROJ_ROOT"
source .venv/bin/activate || true
export PYTHONPATH="$PROJ_ROOT:$PROJ_ROOT/src:${PYTHONPATH:-}"
GAMES=${GAMES:-50}
DEPTH=${DEPTH:-3}
MAX_PLIES=${MAX_PLIES:-160}
OUT=${OUT:-res/datasets/self_play_games/policy_dataset.txt}
python src/learning/generate_policy_data.py --games "$GAMES" --depth "$DEPTH" --max-plies "$MAX_PLIES" --out "$OUT" --append
