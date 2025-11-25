#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJ_ROOT="${SCRIPT_DIR}/.."
cd "$PROJ_ROOT"
source .venv/bin/activate || true
export PYTHONPATH="$PROJ_ROOT:$PROJ_ROOT/src:${PYTHONPATH:-}"
GAMES=${GAMES:-6}
DEPTH=${DEPTH:-3}
python run_policy_battle.py --games "$GAMES" --depth "$DEPTH"
