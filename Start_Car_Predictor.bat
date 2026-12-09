@echo off
cd /d "%~dp0"
echo Starting CarValuate Used Car Price Predictor...
python app.py
if errorlevel 1 (
    echo.
    echo Failed to start the server. Make sure Python is installed and on PATH.
    pause
)
