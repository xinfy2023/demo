#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJ_ROOT="${SCRIPT_DIR}/.."
cd "$PROJ_ROOT"
source .venv/bin/activate || true
export PYTHONPATH="$PROJ_ROOT:$PROJ_ROOT/src:${PYTHONPATH:-}"
DATA=${DATA:-res/datasets/self_play_games/policy_dataset.txt}
OUT=${OUT:-res/models/policy/policy_net_v1.pth}
EPOCHS=${EPOCHS:-5}
BATCH=${BATCH:-256}
LR=${LR:-1e-3}
LIMIT=${LIMIT:-200000}
DEVICE=${DEVICE:-cuda}
python src/learning/train_policy_net.py --data "$DATA" --out "$OUT" --epochs "$EPOCHS" --batch "$BATCH" --lr "$LR" --limit "$LIMIT" --device "$DEVICE"
