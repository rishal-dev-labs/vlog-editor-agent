#!/usr/bin/env bash
# Builds whisper/env with faster-whisper. NVIDIA GPU: CUDA 12 libraries come from pip. Apple/CPU: runs with --cpu.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
rm -rf env && "$PY" -m venv env
env/bin/python -m pip install --upgrade pip
env/bin/python -m pip install faster-whisper
if command -v nvidia-smi >/dev/null 2>&1; then env/bin/python -m pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"; fi
env/bin/python -c "import faster_whisper,ctranslate2;print('faster-whisper',faster_whisper.__version__,'CUDA devices',ctranslate2.get_cuda_device_count())"
echo INSTALL_DONE
