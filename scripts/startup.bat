@echo off
REM ========================================
REM CSMJU Robot - Windows Startup Script
REM ========================================

echo.
echo ========================================
echo   CSMJU Robot - Starting...
echo ========================================
echo.

REM Set working directory to script location
cd /d "%~dp0\.."

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo [1/4] Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo [WARNING] Virtual environment not found. Using system Python.
)

REM Run health check first
echo.
echo [2/4] Running health check...
python scripts\health_check.py
if errorlevel 1 (
    echo.
    echo [ERROR] Health check failed. Please fix issues above.
    echo Press any key to exit...
    pause > nul
    exit /b 1
)

echo.
echo [3/4] Starting Ollama (if local)...
REM Check if using local Ollama
python -c "import config; exit(0 if getattr(config, 'LLM_PROVIDER', 'ollama') == 'ollama' else 1)" 2>nul
if not errorlevel 1 (
    REM Try to start Ollama in background
    start /b "" ollama serve 2>nul
    timeout /t 2 > nul
)

echo.
echo [4/4] Starting CSMJU Robot...
echo.
echo ========================================
echo   Press 'q' to quit, 'r' to reset
echo ========================================
echo.

python main.py

echo.
echo Robot stopped.
pause
