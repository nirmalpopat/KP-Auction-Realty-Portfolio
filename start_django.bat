@echo off
title BankAuction.AI - Django REST Backend (Port 8000)
echo ========================================================
echo   Starting BankAuction.AI Django REST Framework Server
echo   Directory: %~dp0backend_django
echo   API:       http://localhost:8000/api/v1/health
echo   Admin:     http://localhost:8000/admin/
echo   Swagger:   http://localhost:8000/api/v1/properties
echo ========================================================

cd /d "%~dp0backend_django"

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python 3.10+ is not found in PATH.
    pause
    exit /b 1
)

start "" http://localhost:8000/admin/
python manage.py runserver 0.0.0.0:8000
