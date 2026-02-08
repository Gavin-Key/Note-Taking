@echo off
setlocal EnableDelayedExpansion
echo ========================================
echo   Note-Taking App Launcher
echo ========================================
echo.

:: Check if Ollama is running, start it if not
echo Checking if Ollama is running...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo Ollama is not running. Attempting to start it...
    start "" /min "ollama" serve
    :: Wait for Ollama to become available
    set OLLAMA_READY=0
    for /L %%i in (1,1,15) do (
        if !OLLAMA_READY! equ 0 (
            timeout /t 2 /nobreak >nul
            curl -s http://localhost:11434/api/tags >nul 2>&1
            if !errorlevel! equ 0 set OLLAMA_READY=1
        )
    )
    if !OLLAMA_READY! equ 0 (
        echo.
        echo ERROR: Failed to start Ollama!
        echo Please ensure Ollama is installed and available on your PATH.
        echo.
        pause
        exit /b 1
    )
    echo ✓ Ollama started successfully
    echo.
) else (
    echo ✓ Ollama is already running
    echo.
)

:: Start Backend
echo Starting Backend Server...
start "Note-Taking Backend" cmd /k "cd /d "%~dp0backend" && venv\Scripts\activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo Backend starting in new window...

:: Wait a bit for backend to initialize
timeout /t 3 /nobreak >nul

:: Start Frontend
echo Starting Frontend Server...
start "Note-Taking Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev -- --host"
echo Frontend starting in new window...

:: Wait for servers to fully start
echo.
echo Waiting for servers to start...
timeout /t 8 /nobreak >nul

:: Open browser
echo Opening browser...
start http://localhost:5173

echo.
echo ========================================
echo   All servers started!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo.
echo To stop the servers, close the terminal windows
echo or run stop.bat
echo.
pause
