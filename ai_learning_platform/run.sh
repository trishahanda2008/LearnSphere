#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/backend"
python3 -m venv .venv 2>/dev/null || true
source .venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo ""
echo "==> Starting AI Learning Platform at http://localhost:8000"
echo "    (Press Ctrl+C to stop)"
echo ""
python -m uvicorn main:app --host 0.0.0.0 --port 8000
