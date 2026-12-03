@echo off
setlocal
cd /d "%~dp0..\.."

echo ======================================================================
echo  KP AUCTION REALTY - DAILY INSTAGRAM PUBLISHING JOB
echo ======================================================================

python repo\scripts\daily_instagram_job.py %*

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Instagram job encountered an error (Code: %ERRORLEVEL%)
    exit /b %ERRORLEVEL%
)

echo.
echo [SUCCESS] Instagram job completed successfully.
exit /b 0
