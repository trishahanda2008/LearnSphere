@echo off
cd /d "%~dp0backend"
python -m venv .venv 2>nul
call .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
echo.
echo ==^> Starting AI Learning Platform at http://localhost:8000
echo     (Press Ctrl+C to stop)
echo.
python -m uvicorn main:app --host 0.0.0.0 --port 8000
