# Quick Start Guide

## ✅ Ollama is Already Running!

Good news! If you got the error about port 11434 already being in use, it means **Ollama is already running as a service**. You don't need to run `ollama serve` manually.

## 🚀 Simple Start

Just run:

```bash
start.bat
```

That's it! The script will:
- ✅ Detect that Ollama is already running
- 🚀 Start the backend server
- 🚀 Start the frontend server
- 🌐 Open your browser to http://localhost:5173

## 📝 First Time Setup

If you haven't set up yet:

```bash
# 1. Run setup once
setup.bat

# 2. Start the app
start.bat
```

## 🎯 Your Ollama Models

You have these models installed:
- **llama3.2:latest** ✅ (configured to use this)
- deepseek-r1:7b
- deepseek-r1:14b
- phi4:latest
- gemma3:12b
- And others...

The app is configured to use `llama3.2:latest` which is fast and works great for note extraction.

## 🔧 Change Model (Optional)

To use a different model, edit `backend/.env`:

```env
OLLAMA_MODEL=deepseek-r1:7b
# or
OLLAMA_MODEL=phi4:latest
# or any model you have installed
```

## ❌ Common Issues

### "Ollama not running" error
**Solution:** Ollama is running as a Windows service. You don't need to do anything!

### "Port 11434 already in use"
**Solution:** This is normal - Ollama is already running. Just ignore this message and use `start.bat`.

### Want to check if Ollama is working?
```bash
curl http://localhost:11434/api/tags
```

## 🛑 Stopping the App

```bash
stop.bat
```

Or just close the terminal windows.

## 📚 Full Documentation

See [README.md](README.md) for complete documentation.
