#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJ_ROOT="${SCRIPT_DIR}/.."
cd "$PROJ_ROOT"
source .venv/bin/activate || true
export PYTHONPATH="$PROJ_ROOT:$PROJ_ROOT/src:${PYTHONPATH:-}"
ITERS=${ITERS:-10}
LAMBDA=${LAMBDA:-6}
GAMES=${GAMES:-8}
DEPTH=${DEPTH:-2}
python src/learning/tuner.py --iterations "$ITERS" --lambda_ "$LAMBDA" --games "$GAMES" --depth "$DEPTH"
