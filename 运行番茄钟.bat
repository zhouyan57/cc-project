@echo off
REM Use ASCII only in this file so cmd.exe parses correctly on Chinese Windows (GBK default).
cd /d "%~dp0"
echo Starting Pomodoro timer...
python tomato_timer.py
if errorlevel 1 (
    echo.
    echo Failed. Install Python 3.6+ and ensure "python" is in PATH, then try again.
    echo.
    pause
)
