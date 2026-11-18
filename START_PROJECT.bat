@echo off
cls
echo ============================================================================
echo                    SENTINEL AI - CYBER SECURITY SOC
echo                    Final Year Major Project
echo ============================================================================
echo.

REM Check if running as Administrator (needed for packet capture)
net session >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Running as Administrator - Real packet capture will work!
) else (
    echo [WARNING] Not running as Administrator
    echo           Packet capture might not work
 echo           Right-click this file and "Run as Administrator" for full features
)

echo.
echo ============================================================================
echo                           STEP 1: Backend
echo ============================================================================
echo.
echo Starting Python Flask Backend on http://localhost:5001
echo.
echo [INFO] Make sure port 5001 is not in use
echo.
echo Press Ctrl+C to stop the backend
echo.
cmd /c "python app.py"
echo.
echo ============================================================================
echo                         BACKEND STOPPED
echo ============================================================================
echo.
pause