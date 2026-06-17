@echo off
setlocal

REM One-button-ish launcher (sets env, sets up DB, starts backend+frontend).
REM You still need PostgreSQL already installed & running.

set REPO_ROOT=%~dp0..

echo 1) Writing environment files...
call "%REPO_ROOT%\scripts\setup_env.bat"
if errorlevel 1 exit /b 1

echo 2) Setting up database (creates DB + runs init/seed)...
call "%REPO_ROOT%\scripts\setup_db.bat"
if errorlevel 1 exit /b 1

echo 3) Starting backend + frontend in parallel...

start "texttosql-backend" cmd /k "call %REPO_ROOT%\scripts\run_backend.bat"

start "texttosql-frontend" cmd /k "call %REPO_ROOT%\scripts\run_frontend.bat"

echo Done. Backend should be on http://localhost:8000 and frontend on http://localhost:3000
endlocal

