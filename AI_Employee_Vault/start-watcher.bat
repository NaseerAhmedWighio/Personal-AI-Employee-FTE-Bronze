@echo off
REM Start File System Watcher for AI Employee
REM Bronze Tier - File Drop Monitoring

cd /d "%~dp0"

echo ===============================================
echo AI Employee - File System Watcher
echo ===============================================
echo.
echo Monitoring Drop folder for new files...
echo Press Ctrl+C to stop
echo.

python scripts\filesystem_watcher.py
