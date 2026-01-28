#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

VENV_DIR=".venv"
if [ ! -d "$VENV_DIR" ]; then
  python -m venv "$VENV_DIR"
fi

if [ -f "$VENV_DIR/bin/activate" ]; then
  # macOS/Linux
  source "$VENV_DIR/bin/activate"
else
  # Windows (Git Bash)
  source "$VENV_DIR/Scripts/activate"
fi

if ! python -m pip show fastapi >/dev/null 2>&1; then
  python -m pip install --upgrade pip
  python -m pip install -r requirements.txt
fi

export PYTHONPATH="$PROJECT_ROOT"
uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload
