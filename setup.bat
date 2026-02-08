@echo off
echo ========================================
echo   Note-Taking App - First Time Setup
echo ========================================
echo.

:: Check Python
echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://www.python.org/
    pause
    exit /b 1
)
echo ✓ Python is installed
echo.

:: Check Node.js
echo Checking Node.js installation...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 18+ from https://nodejs.org/
    pause
    exit /b 1
)
echo ✓ Node.js is installed
echo.

:: Check Ollama
echo Checking Ollama installation...
ollama --version >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Ollama is not installed or not in PATH
    echo Please install Ollama from https://ollama.ai/
    echo.
)

:: Backend Setup
echo ========================================
echo Setting up Backend...
echo ========================================
cd /d "%~dp0backend"

if exist venv (
    echo Virtual environment already exists, skipping creation...
) else (
    echo Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo ✓ Virtual environment created
)

echo Installing Python dependencies...
call venv\Scripts\activate
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)
echo ✓ Python dependencies installed
echo.

:: Frontend Setup
echo ========================================
echo Setting up Frontend...
echo ========================================
cd /d "%~dp0frontend"

echo Installing Node dependencies...
call npm install
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Node dependencies
    pause
    exit /b 1
)
echo ✓ Node dependencies installed
echo.

:: Ollama Setup
cd /d "%~dp0"
echo ========================================
echo Ollama Setup
echo ========================================
echo.
echo Checking if Ollama is running...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo Ollama is not running. Please:
    echo 1. Open a new terminal
    echo 2. Run: ollama serve
    echo 3. In another terminal, run: ollama pull llama2
    echo.
    echo Then come back and run start.bat
    echo.
) else (
    echo ✓ Ollama is running
    echo.
    echo Checking if llama2 model is installed...
    ollama list | findstr llama2 >nul 2>&1
    if %errorlevel% neq 0 (
        echo.
        echo llama2 model not found. Installing...
        echo This may take a few minutes...
        ollama pull llama2
        echo ✓ llama2 model installed
    ) else (
        echo ✓ llama2 model is installed
    )
)

echo.
echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Make sure Ollama is running: ollama serve
echo 2. Run start.bat to launch the application
echo.
pause
