@echo off
echo 🚀 Starting DeepSeek Fine-Tuning Pipeline...
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python first.
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Run the fine-tuning script
python fine_tune_model.py

echo.
echo 🎯 Script execution completed.
pause
