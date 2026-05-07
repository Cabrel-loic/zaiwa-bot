@echo off
title DeepSeek Fine-Tuning Pipeline
color 0A

echo.
echo ========================================
echo   DeepSeek Chat Fine-Tuning Pipeline
echo ========================================
echo.

echo [STEP 1] Checking Python installation...
python --version 2>nul
if errorlevel 1 (
    echo ❌ ERROR: Python not found!
    echo Please install Python and add it to PATH
    pause
    exit /b 1
) else (
    echo ✅ Python is available
)

echo.
echo [STEP 2] Checking current directory...
echo Current directory: %CD%
echo.

echo [STEP 3] Running data collection...
python data_collector.py
if errorlevel 1 (
    echo ❌ Data collection failed
    pause
    exit /b 1
) else (
    echo ✅ Data collection completed
)

echo.
echo [STEP 4] Running fine-tuning...
python fine_tune_model.py
if errorlevel 1 (
    echo ❌ Fine-tuning failed
    pause
    exit /b 1
) else (
    echo ✅ Fine-tuning completed
)

echo.
echo ========================================
echo   🎉 FINE-TUNING COMPLETED SUCCESSFULLY!
echo ========================================
echo.
echo Next steps:
echo 1. Restart your Django application
echo 2. Test the enhanced model responses
echo 3. Monitor performance improvements
echo.
pause
