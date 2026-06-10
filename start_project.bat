@echo off
echo ============================================
echo   RouteWise AI - Full Start
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    pause
    exit /b 1
)

REM Create venv if needed
if not exist "venv" (
    echo [SETUP] Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat

REM Install deps if needed
pip show fastapi >nul 2>&1
if %errorlevel% neq 0 (
    echo [SETUP] Installing dependencies...
    pip install -r requirements.txt
)

REM Create .env if missing
if not exist ".env" (
    copy .env.example .env
)

REM Init DB if needed
if not exist "routewise.db" (
    echo [SETUP] Initializing database...
    python init_db.py
)

echo.
echo Starting RouteWise AI...
echo Visit: http://localhost:8000
echo.
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
