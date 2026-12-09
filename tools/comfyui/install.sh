#!/usr/bin/env bash
# ComfyUI + the custom nodes and models used by thumbnails/comfy_person.py.
set -euo pipefail
cd "$(dirname "$0")"
[ -d ComfyUI ] || git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git ComfyUI
cd ComfyUI
PY=${PYTHON:-python3}
[ -d venv ] || "$PY" -m venv venv
venv/bin/python -m pip install --upgrade pip
if command -v nvidia-smi >/dev/null 2>&1; then
  venv/bin/python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu126
else
  venv/bin/python -m pip install torch torchvision torchaudio   # Apple Silicon (MPS) or CPU
fi
venv/bin/python -m pip install -r requirements.txt requests
cd custom_nodes
for r in ltdrdata/ComfyUI-Manager kijai/ComfyUI-IC-Light 1038lab/ComfyUI-RMBG mav-rik/facerestore_cf; do
  d=$(basename "$r"); [ -d "$d" ] || git clone --depth 1 "https://github.com/$r.git"
  [ -f "$d/requirements.txt" ] && ../venv/bin/python -m pip install -r "$d/requirements.txt"
done
cd ..
venv/bin/python ../dl_models.py "$PWD"
echo "Start ComfyUI with: comfyui/ComfyUI/venv/bin/python comfyui/ComfyUI/main.py --listen 127.0.0.1 --port 8188"
