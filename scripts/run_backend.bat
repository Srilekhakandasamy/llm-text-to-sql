@echo off
setlocal

REM Installs backend deps (if needed) and starts FastAPI on :8000

set REPO_ROOT=%~dp0..
cd "%REPO_ROOT%\backend"

if not exist .venv (
  echo Creating python virtualenv...
  python -m venv .venv
)

call .venv\Scripts\activate

echo Installing backend requirements...
pip install -r requirements.txt

echo Starting FastAPI...
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
endlocal

