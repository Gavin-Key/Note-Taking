# Troubleshooting Guide

## Error: 404 Not Found from Ollama

### Symptoms
```
ERROR - LLM service failed: LLM service error: Client error '404 Not Found'
for url 'http://localhost:11434/api/generate'
```

### Possible Causes and Solutions

#### 1. Restart the Backend

The backend might have started before Ollama or with stale configuration.

**Solution:**
```bash
# Stop the backend
# Close the backend terminal window or run stop.bat

# Restart everything
start.bat
```

#### 2. Verify Ollama is Running and Accessible

**Test Ollama directly:**
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Test text generation
curl -X POST http://localhost:11434/api/generate ^
  -H "Content-Type: application/json" ^
  -d "{\"model\": \"llama3.2:latest\", \"prompt\": \"Hello\", \"stream\": false}"
```

If these fail, Ollama isn't running properly.

#### 3. Check Backend Health

While the backend is running, visit:
```
http://localhost:8000/api/v1/health
```

This will show:
- Ollama connection status
- Available models
- Vector database status

#### 4. Test Ollama Connection Through Backend

Visit this endpoint to test:
```
http://localhost:8000/api/v1/test-ollama
```

This will attempt to generate text and show you exactly what's failing.

#### 5. Verify Model Name in .env

Check `backend/.env`:
```env
OLLAMA_MODEL=llama3.2:latest
```

Make sure this matches an installed model. To see installed models:
```bash
ollama list
```

#### 6. Check for Firewall or Antivirus Blocking

Some antivirus software blocks localhost connections between applications.

**Solution:**
- Temporarily disable antivirus and test
- Add exception for Python and Node.js
- Add exception for ports 8000, 5173, and 11434

#### 7. Port Conflicts

Make sure port 11434 is actually Ollama and not something else.

**Check what's on port 11434:**
```bash
netstat -ano | findstr :11434
```

You should see one or more processes listening on 11434.

#### 8. Virtual Environment Issues

Make sure the backend virtual environment is activated and has all dependencies.

**Solution:**
```bash
cd backend
venv\Scripts\activate
pip install --upgrade httpx
```

#### 9. Network/Proxy Issues

If you're behind a corporate proxy, it might be interfering.

**Solution:**
Try setting NO_PROXY:
```bash
set NO_PROXY=localhost,127.0.0.1
```

Add this to `backend/.env`:
```env
NO_PROXY=localhost,127.0.0.1
```

### Complete Reset

If nothing works, try a complete reset:

```bash
# 1. Stop everything
stop.bat

# 2. Restart Ollama
# Close any running ollama processes
# Open new terminal and run: ollama serve

# 3. Verify Ollama
curl http://localhost:11434/api/tags

# 4. Delete and recreate venv
cd backend
rmdir /s /q venv
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 5. Restart everything
cd ..
start.bat
```

## Other Common Issues

### Frontend Can't Connect to Backend

**Error:** Network Error or 404 on frontend

**Solution:**
1. Make sure backend is running on port 8000
2. Check `http://localhost:8000/api/v1/health` in browser
3. Look for CORS errors in browser console

### "No module named 'httpx'" or Import Errors

**Solution:**
```bash
cd backend
venv\Scripts\activate
pip install -r requirements.txt
```

### ChromaDB Issues

**Error:** "Cannot connect to ChromaDB"

**Solution:**
```bash
# Delete ChromaDB and let it recreate
rmdir /s /q chroma_db
# Restart backend
```

### File Watcher Not Working

**Error:** External edits not syncing

**Solution:**
1. Check backend logs for watchdog errors
2. Make sure you're editing `.md` files, not `.full.md`
3. Wait 2 seconds after saving
4. Check file permissions

## Getting Help

If you're still stuck:

1. **Check backend logs** - Look at the terminal where backend is running
2. **Check browser console** - Press F12 in browser
3. **Test each component**:
   - Ollama: `curl http://localhost:11434/api/tags`
   - Backend: `http://localhost:8000/api/v1/health`
   - Frontend: `http://localhost:5173`

4. **Collect error logs**:
   - Backend terminal output
   - Browser console errors
   - Network tab in browser DevTools
