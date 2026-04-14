@echo off
REM Charity Platform - Quick Start Script for Windows

echo.
echo ================================================
echo      Charity Platform - Windows Setup
echo ================================================
echo.

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    echo.
    pause
    exit /b 1
)

echo Python found:
python --version
echo.

REM Install dependencies
echo Installing Python dependencies...
cd API
pip install -r requirements.txt
cd ..
echo Dependencies installed!
echo.

REM Display instructions
echo.
echo ================================================
echo           Setup Complete!
echo ================================================
echo.
echo To run the application:
echo.
echo 1. Start the Backend Server:
echo    - Open Command Prompt
echo    - Navigate to: Donation_Portal\API
echo    - Run: python app.py
echo.
echo 2. Start the Frontend Server (new Command Prompt):
echo    - Navigate to: Donation_Portal\UI
echo    - Run: python -m http.server 8000
echo.
echo 3. Open your browser:
echo    - Go to: http://localhost:8000
echo.
echo ================================================
echo          Happy Donating!
echo ================================================
echo.
pause
