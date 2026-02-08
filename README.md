# Note-Taking App

AI-powered note extraction from articles with semantic search capabilities.

## Features

- **AI-Powered Note Extraction**: Automatically extract summaries, key points, and detailed notes from articles using Ollama (local LLM)
- **Semantic Search**: Find notes using natural language queries with ChromaDB vector database
- **Topic Organization**: Automatically categorize notes by AI-extracted topics
- **External Edit Sync**: Edit markdown files in your favorite editor (e.g., Sublime Text) and changes sync automatically
- **Full Article Storage**: Keep original article text alongside extracted notes
- **Similar Notes**: Discover related notes based on semantic similarity
- **Modern Web Interface**: React-based UI with TailwindCSS styling

## Tech Stack

### Backend
- FastAPI (Python) - Async API server
- Ollama - Local LLM for note extraction
- ChromaDB - Vector database for semantic search
- Trafilatura + newspaper4k - Article extraction
- Watchdog - File system monitoring
- python-frontmatter - YAML frontmatter in markdown

### Frontend
- React 18 with Vite
- TanStack Query - Server state management
- TailwindCSS - Styling
- Axios - API client

## Prerequisites

1. **Python 3.10+** installed
2. **Node.js 18+** installed
3. **Ollama installed and running**:
   ```bash
   # Install Ollama from https://ollama.ai
   ollama --version

   # Check available models
   ollama list

   # Pull a model if needed (llama3.2 recommended, or deepseek-r1, phi4, etc.)
   ollama pull llama3.2

   # Ollama usually runs as a service automatically
   # If not, start it manually: ollama serve
   # Note: If you get "port already in use" - Ollama is already running!
   ```

## Installation & Setup

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. The `.env` file is already configured with default settings. You can modify it if needed:
   ```env
   OLLAMA_URL=http://localhost:11434
   OLLAMA_MODEL=llama3.2:latest  # Use any model you have installed
   NOTES_DIR=D:/Code/Note Taking/notes
   CHROMA_DB_PATH=D:/Code/Note Taking/chroma_db
   ```

   To see your installed models: `ollama list`

6. Start the backend server:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   The API will be available at: `http://localhost:8000`
   API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

   The app will be available at: `http://localhost:5173`

## Usage

### Adding Notes

1. **From URL**:
   - Paste an article URL in the input field
   - Click "Extract Notes"
   - Wait for AI processing (may take 30-60 seconds)
   - Note will be created and displayed in the dashboard

2. **From Text**:
   - Switch to "From Text" mode
   - Paste article content and add a title
   - Click "Extract Notes"

### Viewing & Managing Notes

- **Browse**: View all notes on the home page
- **Filter by Topic**: Click topics in the sidebar to filter
- **Search**: Use the search bar for semantic search
- **View Details**: Click a note card to see full details
- **Edit**: Click "Edit" on the detail page to modify
- **Delete**: Click "Delete" to remove a note

### External Editing

1. Navigate to the `notes/` directory
2. Open any `.md` file in your text editor (e.g., Sublime Text, VS Code)
3. Edit and save the file
4. Changes automatically sync to the vector database within 2 seconds
5. Search results will reflect your edits

### Markdown File Format

Notes are stored as markdown files with YAML frontmatter:

```markdown
---
id: unique-uuid
title: "Article Title"
source_url: "https://..."
topics: ["AI", "Machine Learning"]
created_at: "2026-01-26T10:00:00Z"
updated_at: "2026-01-26T10:00:00Z"
---

# Summary
AI-generated summary here...

# Key Points
- Point 1
- Point 2
- Point 3

# Notes
Detailed notes here...
```

## API Endpoints

### Articles
- `POST /api/v1/articles/from-url` - Submit article from URL
- `POST /api/v1/articles/from-text` - Submit article from text

### Notes
- `GET /api/v1/notes` - List all notes
- `GET /api/v1/notes/{id}` - Get note details
- `PUT /api/v1/notes/{id}` - Update note
- `DELETE /api/v1/notes/{id}` - Delete note
- `GET /api/v1/notes/{id}/full-article` - Get full article text

### Search
- `GET /api/v1/search?q=query` - Semantic search
- `GET /api/v1/search/{id}/similar` - Find similar notes

### Topics
- `GET /api/v1/topics` - List all topics
- `GET /api/v1/topics/{slug}/notes` - Get notes by topic

### System
- `GET /api/v1/health` - Health check

## Project Structure

```
note-taking-app/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI entry point
│   │   ├── config.py                  # Configuration
│   │   ├── models/                    # Pydantic models
│   │   │   ├── article.py
│   │   │   └── note.py
│   │   ├── services/                  # Business logic
│   │   │   ├── article_extractor.py   # URL/text extraction
│   │   │   ├── llm_service.py         # Ollama integration
│   │   │   ├── storage_service.py     # Markdown file ops
│   │   │   ├── vector_service.py      # ChromaDB ops
│   │   │   ├── file_watcher.py        # External edit detection
│   │   │   └── topic_organizer.py     # Topic management
│   │   └── api/routes/                # API endpoints
│   │       ├── articles.py
│   │       ├── notes.py
│   │       ├── search.py
│   │       └── topics.py
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/                # React components
│   │   │   ├── ArticleInput.jsx
│   │   │   ├── NoteCard.jsx
│   │   │   ├── TopicSidebar.jsx
│   │   │   └── SearchBar.jsx
│   │   ├── pages/                     # Page components
│   │   │   ├── Home.jsx
│   │   │   └── NoteDetail.jsx
│   │   ├── services/
│   │   │   └── api.js                 # API client
│   │   ├── hooks/
│   │   │   └── useNotes.js            # React Query hooks
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── package.json
├── notes/                             # Generated markdown files
│   └── [topic-folders]/
│       ├── article-slug.md
│       └── article-slug.full.md
└── chroma_db/                         # Vector DB storage
```

## Testing

### Backend Testing

1. **Health check**:
   ```bash
   curl http://localhost:8000/api/v1/health
   ```

2. **Submit test article**:
   ```bash
   curl -X POST http://localhost:8000/api/v1/articles/from-url \
     -H "Content-Type: application/json" \
     -d '{"url": "https://en.wikipedia.org/wiki/Artificial_intelligence"}'
   ```

3. **List notes**:
   ```bash
   curl http://localhost:8000/api/v1/notes
   ```

4. **Search**:
   ```bash
   curl "http://localhost:8000/api/v1/search?q=machine%20learning"
   ```

### End-to-End Testing

1. Start both backend and frontend servers
2. Open http://localhost:5173 in your browser
3. Submit an article via URL (try a news article or blog post)
4. Verify note appears in the dashboard
5. Click the note to view details
6. Test search functionality
7. Filter by topic in the sidebar
8. Open a note file in `notes/` folder with a text editor
9. Make an edit and save
10. Search for your edited content to verify sync worked

## Troubleshooting

### Ollama Issues
- Ensure Ollama is running: `ollama serve`
- Check model is pulled: `ollama list`
- Verify connection: `curl http://localhost:11434/api/tags`

### Backend Issues
- Check logs in the terminal where uvicorn is running
- Verify Python virtual environment is activated
- Ensure all dependencies are installed

### Frontend Issues
- Clear browser cache
- Check browser console for errors
- Verify backend is running and accessible

### File Watcher Not Working
- Check that the `notes/` directory exists
- Verify file permissions
- Look for errors in backend logs

## Future Enhancements

- Manual tagging in addition to AI topics
- Export notes to PDF/DOCX
- Browser extension for quick capture
- Advanced filters (date range, source domain)
- Note linking and backlinks
- Full-text search alongside semantic search
- Multi-user support with authentication

## License

MIT

## Contributing

Contributions welcome! Please open an issue or pull request.
