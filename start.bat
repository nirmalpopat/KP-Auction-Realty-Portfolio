@echo off
title BankAuction.AI - Django REST Server
echo ========================================================
echo   Starting BankAuction.AI Django REST Server
echo   Directory: %~dp0backend_django
echo   Frontend:  %~dp0frontend\public
echo   API:       http://localhost:8001/api/properties
echo   Web App:   http://localhost:8001
echo ========================================================

cd /d "%~dp0backend_django"

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not found in PATH. Please install Python 3.10+.
    pause
    exit /b 1
)

start "" http://localhost:8001
python manage.py runserver 0.0.0.0:8001
