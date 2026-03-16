@echo off
REM Install dependencies then start Angular dev server (fix: dev-server builder not found)
cd /d "%~dp0"
echo Installing dependencies (npm install)...
call npm install
if errorlevel 1 (
  echo npm install failed.
  pause
  exit /b 1
)
echo.
echo Starting Angular (ng serve)...
call npm run start
