#!/bin/sh
# Usage: sh run.sh          (needs Python 3.10+ and Ollama)
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
./.venv/bin/pip install -q -r requirements.txt
./.venv/bin/python prepare.py
ollama pull qwen2.5:1.5b
./.venv/bin/python assistant.py data/document.pdf
