@echo off
echo ============================================
echo   RouteWise AI - Setup Script for Windows
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Create virtual environment
if not exist "venv" (
    echo [1/4] Creating virtual environment...
    python -m venv venv
) else (
    echo [1/4] Virtual environment already exists.
)

REM Activate venv
echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo [3/4] Installing dependencies...
pip install -r requirements.txt

REM Create .env if missing
if not exist ".env" (
    echo [3.5/4] Creating .env from .env.example...
    copy .env.example .env
)

REM Initialize database
echo [4/4] Initializing database with transport data...
python init_db.py

echo.
echo ============================================
echo   Setup Complete!
echo   Run 'run.bat' to start the application.
echo ============================================
pause
