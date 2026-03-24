@echo off
REM Generate CEO Briefing
REM Analyzes completed tasks and generates weekly briefing

cd /d "%~dp0"

echo ===============================================
echo AI Employee - CEO Briefing Generator
echo ===============================================
echo.

python scripts\ceo_briefing.py .

echo.
echo ===============================================
echo Briefing generation complete!
echo ===============================================
pause
