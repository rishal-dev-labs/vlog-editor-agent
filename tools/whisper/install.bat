@echo off
rem Builds whisper\env on Python 3.12 with faster-whisper + NVIDIA CUDA 12 libraries. Re-run to rebuild.
setlocal
cd /d "%~dp0"
echo START %date% %time% > install.log
if exist env rmdir /s /q env
py -3.12 -m venv env >> install.log 2>&1 || (echo Python 3.12 not found. Install it with: winget install Python.Python.3.12 & exit /b 1)
env\Scripts\python.exe -m pip install --upgrade pip >> install.log 2>&1
env\Scripts\python.exe -m pip install faster-whisper nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*" >> install.log 2>&1
env\Scripts\python.exe -c "import faster_whisper,ctranslate2;print('faster-whisper',faster_whisper.__version__,'CUDA devices',ctranslate2.get_cuda_device_count())" >> install.log 2>&1
echo INSTALL_DONE >> install.log
type install.log
