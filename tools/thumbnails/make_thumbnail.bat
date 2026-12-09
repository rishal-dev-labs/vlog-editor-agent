@echo off
rem Drag a thumbnail job .json onto this file.
"%~dp0..\venv\Scripts\python.exe" "%~dp0thumbmaker.py" %1
pause
