@echo off
REM ============================================================
REM Une seule commande : lancer le front (HTML Executive Suite)
REM Ouvre un serveur HTTP sur le dossier des prototypes HTML.
REM ============================================================
set ROOT=%~dp0
cd /d "%ROOT%front-end-angular\mockups\html-prototypes\executive-suite"

echo.
echo [Front] Serveur HTML Executive Suite sur http://localhost:5500
echo.
echo Ouvrez dans le navigateur :
echo   http://localhost:5500/upload-video.html
echo   http://localhost:5500/executive-dashboard.html
echo.
echo Arreter avec Ctrl+C
echo.

python -m http.server 5500
pause
