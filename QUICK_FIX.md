# Quick Fix for Ollama 404 Error

## The Error
```
ERROR - LLM service failed: LLM service error:
Client error '404 Not Found' for url 'http://localhost:11434/api/generate'
```

## Quick Solution

### Option 1: Simple Restart (Try This First)

1. **Stop everything:**
   - Close both backend and frontend terminal windows
   - OR run `stop.bat`

2. **Start fresh:**
   ```bash
   start.bat
   ```

### Option 2: Run the Fix Utility

```bash
fix_ollama_connection.bat
```

This will:
- Check if Ollama is running
- Test Ollama API directly
- Verify backend configuration
- Test backend connection

### Option 3: Manual Verification

1. **Test Ollama directly:**
   ```bash
   curl http://localhost:11434/api/tags
   ```
   Should show list of models.

2. **Test generation:**
   ```bash
   curl -X POST http://localhost:11434/api/generate -H "Content-Type: application/json" -d "{\"model\": \"llama3.2:latest\", \"prompt\": \"Hello\", \"stream\": false}"
   ```
   Should return generated text.

3. **Check backend health:**
   Open in browser: http://localhost:8000/api/v1/health

4. **Test backend Ollama connection:**
   Open in browser: http://localhost:8000/api/v1/test-ollama

## Why This Happens

1. **Backend started before Ollama** - Restart fixes this
2. **Wrong model name** - Check backend/.env has `OLLAMA_MODEL=llama3.2:latest`
3. **Network blocking** - Firewall/antivirus might be blocking
4. **Stale connection** - Simple restart usually fixes

## Still Not Working?

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for detailed help.

## Prevention

Always make sure Ollama is running before starting the app:
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# If not running, it will start automatically
# Or you can start it manually: ollama serve
```

Then run:
```bash
start.bat
```
