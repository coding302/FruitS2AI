@echo off
REM Quick check: are Upload API and BFF running?
REM Run from project root: scripts\check_services.bat

echo Checking services...
echo.

curl -s -m 3 http://127.0.0.1:8502/health >nul 2>&1
if %ERRORLEVEL% equ 0 (
    echo [OK] Upload API (8502) is running.
) else (
    echo [--] Upload API (8502): not running. Start with: cd fruit ^& uvicorn api_upload:app --host 127.0.0.1 --port 8502
)

curl -s -m 3 http://127.0.0.1:8000/health >nul 2>&1
if %ERRORLEVEL% equ 0 (
    echo [OK] BFF (8000) is running.
) else (
    echo [--] BFF (8000): not running (optional for HTML prototypes).
)

echo.
echo See TEST_APP.md for full test steps.
pause
