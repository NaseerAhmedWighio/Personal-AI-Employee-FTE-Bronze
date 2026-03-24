@echo off
REM Ralph Wiggum Loop - Autonomous Task Completion
REM Keeps iterating until all tasks are complete

cd /d "%~dp0"

echo ===============================================
echo AI Employee - Ralph Wiggum Loop
echo ===============================================
echo.
echo This will keep running Qwen Code until all tasks
echo in Needs_Action are moved to Done.
echo.

set /p max_iterations="Enter maximum iterations (default 10): "
if "%max_iterations%"=="" set max_iterations=10

python scripts\ralph_loop.py . --max-iterations %max_iterations%

echo.
echo ===============================================
echo Loop complete!
echo ===============================================
pause
