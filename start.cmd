@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv || exit /b 1
if not exist .venv\Scripts\uvicorn.exe .venv\Scripts\python.exe -m pip install -r backend\requirements.txt || exit /b 1
if not exist node_modules\@dagrejs\dagre call npm ci || exit /b 1
call npm run build || exit /b 1
echo http://127.0.0.1:8000
.venv\Scripts\python.exe backend\run.py
