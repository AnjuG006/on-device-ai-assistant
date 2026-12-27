@echo off
cd /d "%~dp0"
if not exist .venv python -m venv .venv || exit /b 1
.venv\Scripts\python -m pip install -q -r requirements.txt || exit /b 1
.venv\Scripts\python prepare.py || exit /b 1
ollama pull qwen2.5:1.5b || exit /b 1
.venv\Scripts\python assistant.py data\document.pdf
