@echo off
echo ============================================
echo   RouteWise AI - Starting Server
echo ============================================
echo.

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

echo Starting uvicorn server...
echo Visit: http://localhost:8000
echo Press Ctrl+C to stop.
echo.
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
