from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from contextlib import asynccontextmanager

from app.config import settings, initialize_directories
from app.api.routes import articles, notes, search, topics
from app.services.vector_service import vector_service
from app.services.file_watcher import start_file_watcher, stop_file_watcher

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup
    logger.info("Starting Note Taking App...")

    # Initialize directories
    initialize_directories()
    logger.info("Directories initialized")

    # Initialize vector database and reindex any unindexed notes
    vector_service.initialize_collection()
    vector_service.reindex_all_notes()
    logger.info("Vector database initialized")

    # Start file watcher
    await start_file_watcher()
    logger.info("File watcher started")

    logger.info("Note Taking App started successfully")

    yield

    # Shutdown
    logger.info("Shutting down Note Taking App...")
    stop_file_watcher()
    logger.info("Note Taking App shut down")


# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(articles.router, prefix=settings.API_V1_PREFIX)
app.include_router(notes.router, prefix=settings.API_V1_PREFIX)
app.include_router(search.router, prefix=settings.API_V1_PREFIX)
app.include_router(topics.router, prefix=settings.API_V1_PREFIX)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Note Taking App API",
        "version": settings.VERSION,
        "docs": "/docs"
    }


@app.get(f"{settings.API_V1_PREFIX}/health")
async def health_check():
    """Health check endpoint."""
    import httpx

    try:
        # Check vector database
        stats = vector_service.get_collection_stats()

        # Check Ollama connection
        ollama_status = "unknown"
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{settings.OLLAMA_URL}/api/tags")
                if response.status_code == 200:
                    ollama_status = "connected"
                    data = response.json()
                    models = [m['name'] for m in data.get('models', [])]
                else:
                    ollama_status = f"error: {response.status_code}"
        except Exception as e:
            ollama_status = f"error: {str(e)}"

        return {
            "status": "healthy",
            "version": settings.VERSION,
            "vector_db": {
                "status": "connected",
                "total_notes": stats["total_notes"]
            },
            "ollama": {
                "url": settings.OLLAMA_URL,
                "model": settings.OLLAMA_MODEL,
                "status": ollama_status,
                "available_models": models if ollama_status == "connected" else []
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@app.get(f"{settings.API_V1_PREFIX}/test-ollama")
async def test_ollama():
    """Test Ollama connection and generation."""
    from app.services.llm_service import ollama_service

    try:
        logger.info("Testing Ollama connection...")
        result = await ollama_service._generate("Say 'Hello, I am working!' and nothing else.")

        return {
            "status": "success",
            "ollama_url": settings.OLLAMA_URL,
            "model": settings.OLLAMA_MODEL,
            "response": result
        }
    except Exception as e:
        logger.error(f"Ollama test failed: {e}", exc_info=True)
        return {
            "status": "error",
            "ollama_url": settings.OLLAMA_URL,
            "model": settings.OLLAMA_MODEL,
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
