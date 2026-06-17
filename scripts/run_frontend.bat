@echo off
setlocal

REM Installs frontend deps (if needed) and starts Vite on :3000

set REPO_ROOT=%~dp0..
cd "%REPO_ROOT%\frontend"

echo Installing frontend requirements...
npm install

echo Starting React app...
npm run dev -- --port 3000
endlocal

