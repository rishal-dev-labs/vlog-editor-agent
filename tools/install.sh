#!/usr/bin/env bash
# Installs the local vlog tools on macOS / Linux. Re-run any time to repair.
#   ./install.sh            shared venv + fonts + face model + Whisper
#   ./install.sh comfyui    also ComfyUI + image models (about 8 GB download)
set -euo pipefail
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { echo "ffmpeg not found (brew install ffmpeg / sudo apt install ffmpeg)"; exit 1; }
PY=${PYTHON:-python3}
echo "[1/4] shared venv"; [ -d venv ] || "$PY" -m venv venv
venv/bin/python -m pip install --upgrade pip
venv/bin/python -m pip install -r requirements.txt
echo "[2/4] fonts and face model"; venv/bin/python download_assets.py || true
venv/bin/python -c "from rembg import new_session; new_session('u2net_human_seg'); print('cut-out model OK')"
echo "[3/4] whisper"; bash whisper/install.sh
if [ "${1:-}" = "comfyui" ]; then echo "[4/4] comfyui"; bash comfyui/install.sh; else echo "[4/4] comfyui skipped - run: ./install.sh comfyui"; fi
[ -f TOOLS.md ] || cp TOOLS.md.template TOOLS.md
venv/bin/python healthcheck.py
