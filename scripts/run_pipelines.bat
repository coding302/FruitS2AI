@echo off
REM Run BFF/MongoDB pipelines (use with Task Scheduler or double-click)
REM Ensure .env is in project root and Python is on PATH.

cd /d "%~dp0\.."
python scripts\run_pipelines.py %*
exit /b %ERRORLEVEL%
