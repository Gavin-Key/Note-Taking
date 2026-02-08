@echo off
echo ==================================================
echo Testing Ollama Connection
echo ==================================================
echo.

echo 1. Checking if Ollama is running...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo    X Ollama is not running
    echo    Please start Ollama: ollama serve
    exit /b 1
)
echo    ✓ Ollama is running
echo.

echo 2. Getting available models...
curl -s http://localhost:11434/api/tags
echo.
echo.

echo 3. Testing text generation with llama3.2:latest...
curl -X POST http://localhost:11434/api/generate -H "Content-Type: application/json" -d "{\"model\": \"llama3.2:latest\", \"prompt\": \"Say Hello\", \"stream\": false}"
echo.
echo.

echo 4. Checking .env configuration...
type backend\.env | findstr OLLAMA_MODEL
echo.

echo ==================================================
echo Test complete!
echo ==================================================
pause
