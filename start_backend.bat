@echo off
REM ============================================================
REM Lance BFF (8000) et API Upload (8502) dans 2 fenetres.
REM Si rien ne s'ouvre ou les fenetres se ferment : lancez ce fichier
REM depuis l'invite de commandes (cmd) pour voir les erreurs.
REM ============================================================
set "ROOT=%~dp0"
cd /d "%ROOT%"

REM Verifier que Python est disponible (venv ou system)
if exist "%ROOT%.venv\Scripts\python.exe" (set "PY=%ROOT%.venv\Scripts\python.exe") else if exist "%ROOT%venv\Scripts\python.exe" (set "PY=%ROOT%venv\Scripts\python.exe") else (set "PY=python")
"%PY%" --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR : Python introuvable. Installez Python ou activez le venv du projet.
    echo Chemin verifie : .venv\Scripts\python.exe et venv\Scripts\python.exe
    pause
    exit /b 1
)

echo.
echo [Backend] Ouverture des fenetres BFF (8000) et API Upload (8502)...
echo.

start "BFF-8000" cmd /k call "%ROOT%_start_bff_window.bat"
timeout /t 2 /nobreak >nul
start "API-Upload-8502" cmd /k call "%ROOT%_start_upload_window.bat"

echo.
echo Deux fenetres doivent etre ouvertes. Si une fenetre affiche une erreur,
echo lisez le message (ex. "python n'est pas reconnu", "ModuleNotFoundError").
echo.
echo BFF        : http://127.0.0.1:8000/docs
echo API Upload : http://127.0.0.1:8502/docs
echo.
pause
