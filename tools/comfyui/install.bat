@echo off
rem ComfyUI + the custom nodes and models used by thumbnails\comfy_person.py (NVIDIA, CUDA 12.6 wheels).
setlocal
cd /d "%~dp0"
where git >nul 2>nul || (echo git not found. Install it: winget install Git.Git & exit /b 1)
if not exist ComfyUI git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git ComfyUI
cd ComfyUI
if not exist venv py -3.12 -m venv venv
set PY=venv\Scripts\python.exe
%PY% -m pip install --upgrade pip
%PY% -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu126
%PY% -m pip install -r requirements.txt requests
cd custom_nodes
if not exist ComfyUI-Manager git clone --depth 1 https://github.com/ltdrdata/ComfyUI-Manager.git
if not exist ComfyUI-IC-Light git clone --depth 1 https://github.com/kijai/ComfyUI-IC-Light.git
if not exist ComfyUI-RMBG git clone --depth 1 https://github.com/1038lab/ComfyUI-RMBG.git
if not exist facerestore_cf git clone --depth 1 https://github.com/mav-rik/facerestore_cf.git
cd ..
for %%d in (ComfyUI-Manager ComfyUI-IC-Light ComfyUI-RMBG facerestore_cf) do if exist custom_nodes\%%d\requirements.txt %PY% -m pip install -r custom_nodes\%%d\requirements.txt
%PY% ..\dl_models.py "%CD%"
%PY% -c "import torch;print('CUDA',torch.cuda.is_available(),torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')"
echo Start ComfyUI hidden with:  ComfyUI\venv\Scripts\python.exe ComfyUI\main.py --listen 127.0.0.1 --port 8188
