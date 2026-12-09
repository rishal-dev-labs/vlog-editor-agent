@echo off
rem Installs the local vlog tools on Windows (NVIDIA GPU recommended). Re-run any time to repair.
rem   install.bat            shared venv + fonts + face model + Whisper
rem   install.bat comfyui    also ComfyUI + image models (about 8 GB download)
setlocal
cd /d "%~dp0"
where ffmpeg >nul 2>nul || (echo ffmpeg not found. Install it: winget install Gyan.FFmpeg   then open a new terminal. & exit /b 1)
py -3.12 --version >nul 2>nul || (echo Python 3.12 not found. Install it: winget install Python.Python.3.12 & exit /b 1)
echo [1/4] shared venv
if not exist venv py -3.12 -m venv venv
venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\python.exe -m pip install -r requirements.txt || exit /b 1
echo [2/4] fonts and face model
venv\Scripts\python.exe download_assets.py
venv\Scripts\python.exe -c "from rembg import new_session; new_session('u2net_human_seg'); print('cut-out model OK')"
echo [3/4] whisper
call whisper\install.bat
if /i "%1"=="comfyui" (echo [4/4] comfyui & call comfyui\install.bat) else (echo [4/4] comfyui skipped - run: install.bat comfyui)
if not exist TOOLS.md copy TOOLS.md.template TOOLS.md >nul
venv\Scripts\python.exe healthcheck.py
