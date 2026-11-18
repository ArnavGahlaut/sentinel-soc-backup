@echo off
cls
echo ============================================================================
echo                    SENTINEL AI - CYBER SECURITY SOC
echo                    Final Year Major Project - COMPLETE START
echo ============================================================================
echo.

:: Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [OK] Python found
python --version
echo.

:: Check Flask
echo [CHECK] Installing required Python packages...
pip install flask flask-cors scapy scikit-learn pandas joblib --break-system-packages 2>nul
echo.

:: Install Node modules if needed
echo [CHECK] Checking Node.js dependencies...
if not exist "node_modules\" (
    echo [INFO] Installing npm packages...
    npm install
)

echo.
echo ============================================================================
echo                    Starting all services...
echo ============================================================================
echo.
echo PORT 5001: Flask Backend (Python)
echo PORT 8080: React Frontend (Vite)
echo.
echo Press Ctrl+C to stop any service
echo.
echo ============================================================================
echo.

:: Start backend in a new window
start "Sentinel Backend" cmd /k "python app.py"

:: Wait a moment for backend to start
timeout /t 3 /nobreak >nul

:: Start frontend in a new window
start "Sentinel Frontend" cmd /k "npm run dev"

echo.
echo [SUCCESS] All services started!
echo.
echo Open your browser and go to: http://localhost:8080
echo.
echo Backend API: http://localhost:5001
echo.
echo ============================================================================
echo.
echo To stop services: Close the backend/frontend command windows
echo.
pause
