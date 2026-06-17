@echo off
setlocal

REM Writes environment files for local (non-Docker) run

set REPO_ROOT=%~dp0..

set POSTGRES_DB=texttosql
set POSTGRES_USER=postgres
set POSTGRES_PASSWORD=dev_password

REM Repo root .env (used by backend)
if not exist "%REPO_ROOT%\.env" (
  echo Creating %REPO_ROOT%\.env
) else (
  echo Updating %REPO_ROOT%\.env
)

(
  echo POSTGRES_DB=%POSTGRES_DB%
  echo POSTGRES_USER=%POSTGRES_USER%
  echo POSTGRES_PASSWORD=%POSTGRES_PASSWORD%
  echo
  echo SECRET_KEY=your-secret-key-here
  echo DATABASE_URL=postgresql://%POSTGRES_USER%:%POSTGRES_PASSWORD%@localhost:5432/%POSTGRES_DB%
  echo
  echo MODEL_PATH=./ml-training/checkpoints/codellama-7b-lora-v1
) > "%REPO_ROOT%\.env"

REM Frontend env (Vite)
if not exist "%REPO_ROOT%\frontend\.env" (
  echo Creating %REPO_ROOT%\frontend\.env
) else (
  echo Updating %REPO_ROOT%\frontend\.env
)

(
  echo VITE_API_URL=http://localhost:8000/api
) > "%REPO_ROOT%\frontend\.env"

echo Done.
endlocal

