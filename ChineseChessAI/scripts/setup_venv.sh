#!/usr/bin/env bash
set -euo pipefail

# Project root = this script's parent directory/.. (ChineseChessAI)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJ_ROOT="${SCRIPT_DIR}/.."
cd "$PROJ_ROOT"

PY=${PYTHON:-python3}
VENV_DIR=".venv"

echo "[setup] Creating venv at ${VENV_DIR}"
$PY -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"
python -m pip install -U pip

echo "[setup] Installing base requirements"
pip install -r requirements.txt || true

# Optional: install PyTorch (edit CUDA version as needed)
if command -v nvidia-smi >/dev/null 2>&1; then
  echo "[setup] Detected NVIDIA GPU. Installing PyTorch (CUDA 11.8 by default)."
  # You may change the index-url to match your CUDA version
  pip install --index-url https://download.pytorch.org/whl/cu118 torch torchvision torchaudio || true
else
  echo "[setup] No NVIDIA GPU detected. Skipping CUDA PyTorch install."
  pip install torch --extra-index-url https://download.pytorch.org/whl/cpu || true
fi

echo "[setup] Done. Activate venv: source ${VENV_DIR}/bin/activate"
