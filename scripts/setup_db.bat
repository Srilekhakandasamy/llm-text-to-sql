@echo off
setlocal

REM Creates DB + runs init/seed SQL scripts.
REM Assumes `psql` is in PATH.

set REPO_ROOT=%~dp0..
set POSTGRES_USER=postgres
set POSTGRES_PASSWORD=srilekha
set POSTGRES_DB=texttosql

REM Ensure password is available to psql
set PGPASSWORD=%POSTGRES_PASSWORD%

echo Checking PostgreSQL connectivity...
psql -U %POSTGRES_USER% -d postgres -c "SELECT 1;" >nul 2>&1
if errorlevel 1 (
  echo ERROR: Cannot connect to Postgres. Start PostgreSQL and retry.
  exit /b 1
)

echo Creating database if needed...
psql -U %POSTGRES_USER% -d postgres -c "SELECT 1 FROM pg_database WHERE datname='%POSTGRES_DB%'" | findstr /i "%POSTGRES_DB%" >nul
if errorlevel 1 (
  psql -U %POSTGRES_USER% -d postgres -c "CREATE DATABASE %POSTGRES_DB%;"
)

REM Run SQL scripts
echo Running init_db.sql...
psql -U %POSTGRES_USER% -d %POSTGRES_DB% -f "%REPO_ROOT%\database\scripts\init_db.sql"
if errorlevel 1 (
  echo ERROR: init_db.sql failed.
  exit /b 1
)

echo Running seed_data.sql...
psql -U %POSTGRES_USER% -d %POSTGRES_DB% -f "%REPO_ROOT%\database\scripts\seed_data.sql"
if errorlevel 1 (
  echo ERROR: seed_data.sql failed.
  exit /b 1
)

echo DB setup complete.
endlocal

