@echo off
echo ============================================================
echo    SENTINEL AI - Backend Startup Script
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH!
    echo Please install Python 3.10+ from python.org
    pause
    exit /b 1
)

echo [1/4] Checking Python version...
python --version

echo.
echo [2/4] Checking Flask backend location...
if not exist "app.py" (
    echo ERROR: app.py not found!
    echo Please run this script from sentinel-soc-main directory
    pause
    exit /b 1
)

echo.
echo [3/4] Installing required packages...
pip install flask flask-cors scikit-learn pandas joblib --quiet

echo.
echo [4/4] Starting Flask backend on port 5001...
echo.
echo ============================================================
echo  Backend will start in 3 seconds...
echo  Press Ctrl+C to stop the server
echo ============================================================
timeout /t 3

python app.py

pause
