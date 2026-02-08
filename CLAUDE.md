# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI-powered note-taking app that extracts and summarizes articles using a local LLM. Users submit URLs or text, the backend extracts content, generates structured notes via Ollama, stores them as Markdown files, and indexes them in ChromaDB for semantic search.

**Stack:** Python/FastAPI backend, React 18/Vite frontend, ChromaDB (vector DB), Ollama (local LLM), TailwindCSS.

## Development Commands

### Backend
```bash
cd backend
venv\Scripts\activate          # Windows venv activation
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev       # Dev server on :5173
npm run build     # Production build
npm run preview   # Preview production build
```

### Quick Start (Windows)
```bash
start.bat   # Starts Ollama check, backend, frontend, opens browser
stop.bat    # Stops all services
setup.bat   # First-time setup (venv, dependencies)
```

### Verification
- Health check: `GET /api/v1/health`
- Ollama test: `GET /api/v1/test-ollama`
- API docs: http://localhost:8000/docs

## Architecture

```
Frontend (React + Vite, :5173)
  └─ Axios API client → proxied /api → Backend (FastAPI, :8000)
       ├─ Article Extractor (trafilatura → newspaper4k fallback, YouTube transcripts)
       ├─ LLM Service → Ollama (:11434) → generates summary, key points, notes, topics
       ├─ Storage Service → Markdown files with YAML frontmatter in notes/{topic}/
       ├─ Vector Service → ChromaDB (chroma_db/) for semantic search & similarity
       ├─ File Watcher → watchdog monitors notes/ for external edits, syncs to ChromaDB
       └─ Topic Organizer → manages topic folders
```

**Data flow:** URL/text submitted → content extracted → LLM generates structured notes + topics → saved as Markdown with frontmatter → indexed in ChromaDB → available for semantic search.

**File watcher:** External edits to `.md` files in `notes/` are detected (2s debounce) and re-synced to ChromaDB automatically.

## Key Conventions

- **API versioning:** All endpoints under `/api/v1` (prefix defined in `config.py`)
- **Backend services:** Singleton instances (`ollama_service`, `vector_service`); each service owns one domain
- **Error handling:** Custom exceptions (`ArticleExtractionError`, `LLMServiceError`, `StorageError`, `VectorServiceError`) mapped to HTTP status codes; notes save even if vector indexing fails
- **Frontend state:** TanStack Query manages all server state; custom hooks in `useNotes.js` with `QUERY_KEYS` constants; automatic cache invalidation on mutations
- **Note storage format:** Markdown with YAML frontmatter (id, title, topics, timestamps), structured sections (Summary, Key Points, Notes), companion `.full.md` for original article content
- **Config:** Backend uses Pydantic `BaseSettings` loaded from `backend/.env`

## Configuration (backend/.env)

Key settings: `OLLAMA_URL` (default localhost:11434), `OLLAMA_MODEL` (llama3.2:latest), `OLLAMA_TIMEOUT` (120s), `NOTES_DIR`, `CHROMA_DB_PATH`, `SEARCH_LIMIT`, `MAX_TOPICS_PER_NOTE`.

## Ports

- Frontend: 5173
- Backend: 8000
- Ollama: 11434
