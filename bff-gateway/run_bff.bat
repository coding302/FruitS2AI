@echo off
REM Demarrer le BFF (Executive Suite, MongoDB) - port 8000
REM Double-clic ou: run_bff.bat

cd /d "%~dp0"
if not exist ".env" (
    if exist "..\.env" (
        echo Using .env from project root.
    ) else (
        echo Warning: no .env. Set MONGODB_URI for BFF.
    )
)
echo Starting BFF on http://127.0.0.1:8000
echo Docs: http://127.0.0.1:8000/docs
echo.
python -m uvicorn app.main:app --reload --port 8000
pause
