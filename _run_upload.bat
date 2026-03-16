@echo off
REM Lance par start_backend.bat - ne pas lancer a la main.
cd /d "%~dp0"
if exist "%~dp0.venv\Scripts\activate.bat" call "%~dp0.venv\Scripts\activate.bat"
if exist "%~dp0venv\Scripts\activate.bat" call "%~dp0venv\Scripts\activate.bat"
set PORT=8502
if defined FRUIT_UPLOAD_PORT set PORT=%FRUIT_UPLOAD_PORT%
echo.
echo API Upload - http://127.0.0.1:%PORT%/docs
echo.
python -m uvicorn fruit.api_upload:app --host 127.0.0.1 --port %PORT%
echo.
echo API Upload arretee. Fermez cette fenetre ou appuyez sur une touche.
pause
