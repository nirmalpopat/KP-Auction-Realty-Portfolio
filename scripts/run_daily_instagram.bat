@echo off
REM ==============================================================================
REM KP Auction Realty - Daily Instagram Automation Runner (Windows)
REM Publishes top verified upcoming auction properties to Instagram.
REM Can be scheduled in Windows Task Scheduler or run on demand.
REM ==============================================================================

setlocal
cd /d "%~dp0..\backend"

echo [KP Instagram Automation] Starting daily publication...
python manage.py post_daily_instagram --limit 5

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Instagram publication encountered an error.
    exit /b %ERRORLEVEL%
)

echo [KP Instagram Automation] Done!
exit /b 0
