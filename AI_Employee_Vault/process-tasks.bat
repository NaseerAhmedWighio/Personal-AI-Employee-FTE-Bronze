@echo off
REM Process pending tasks with Qwen Code
REM Bronze Tier - Orchestrator

cd /d "%~dp0"

echo ===============================================
echo AI Employee - Task Processor
echo ===============================================
echo.

python scripts\orchestrator.py . --auto

echo.
echo ===============================================
echo Task processing complete!
echo ===============================================
pause
