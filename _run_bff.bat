@echo off
REM Lance par start_backend.bat - ne pas lancer a la main.
cd /d "%~dp0bff-gateway"
if exist "%~dp0.venv\Scripts\activate.bat" call "%~dp0.venv\Scripts\activate.bat"
if exist "%~dp0venv\Scripts\activate.bat" call "%~dp0venv\Scripts\activate.bat"
echo.
echo BFF Gateway - http://127.0.0.1:8000/docs
echo.
python -m uvicorn app.main:app --reload --port 8000
echo.
echo BFF arrete. Fermez cette fenetre ou appuyez sur une touche.
pause
