@echo off
echo ==================================================
echo Ollama Connection Fix Utility
echo ==================================================
echo.

echo This script will help diagnose and fix Ollama connection issues.
echo.
pause

echo Step 1: Checking if Ollama is running...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo    X Ollama is NOT running!
    echo.
    echo    Please start Ollama:
    echo      1. Open a new terminal
    echo      2. Run: ollama serve
    echo      3. Come back and run this script again
    echo.
    pause
    exit /b 1
)
echo    ✓ Ollama is running
echo.

echo Step 2: Checking available models...
curl -s http://localhost:11434/api/tags > temp_models.json
type temp_models.json
echo.
echo.

echo Step 3: Testing text generation...
curl -X POST http://localhost:11434/api/generate -H "Content-Type: application/json" -d "{\"model\": \"llama3.2:latest\", \"prompt\": \"Say Hello\", \"stream\": false}" > temp_test.json
echo.
type temp_test.json | findstr "response" >nul 2>&1
if %errorlevel% equ 0 (
    echo    ✓ Text generation works!
    type temp_test.json
) else (
    echo    X Text generation failed
    type temp_test.json
)
echo.
echo.

echo Step 4: Checking backend configuration...
if exist backend\.env (
    echo    Current OLLAMA_MODEL setting:
    type backend\.env | findstr OLLAMA_MODEL
    echo.
) else (
    echo    X backend\.env file not found!
    echo    Creating from example...
    copy backend\.env.example backend\.env
)
echo.

echo Step 5: Checking if backend is running...
curl -s http://localhost:8000/api/v1/health >nul 2>&1
if %errorlevel% equ 0 (
    echo    ✓ Backend is running
    echo    Testing Ollama through backend...
    curl -s http://localhost:8000/api/v1/test-ollama
    echo.
) else (
    echo    X Backend is not running
    echo    Please start it with: start.bat
)
echo.

echo Step 6: Cleanup...
del temp_models.json 2>nul
del temp_test.json 2>nul
echo.

echo ==================================================
echo Diagnostic complete!
echo ==================================================
echo.
echo Next steps:
echo   1. If Ollama test worked but backend didn't, restart backend
echo   2. Check TROUBLESHOOTING.md for detailed help
echo   3. Make sure model in .env matches an installed model
echo.
pause
