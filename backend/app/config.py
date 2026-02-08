from pydantic_settings import BaseSettings
from pathlib import Path
from typing import Optional


class Settings(BaseSettings):
    """Application configuration settings."""

    # API Settings
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "Note Taking App"
    VERSION: str = "1.0.0"

    # CORS Settings
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # Ollama Settings
    OLLAMA_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama2"
    OLLAMA_TIMEOUT: int = 120  # seconds

    # Storage Settings
    NOTES_DIR: Path = Path("D:/Code/Note Taking/notes")
    CHROMA_DB_PATH: Path = Path("D:/Code/Note Taking/chroma_db")

    # File Watcher Settings
    FILE_WATCH_DEBOUNCE: int = 2  # seconds

    # Search Settings
    SEARCH_LIMIT: int = 10
    SIMILAR_NOTES_LIMIT: int = 5

    # Note Settings
    MAX_TOPICS_PER_NOTE: int = 5

    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()


# Ensure required directories exist
def initialize_directories():
    """Create required directories if they don't exist."""
    settings.NOTES_DIR.mkdir(parents=True, exist_ok=True)
    settings.CHROMA_DB_PATH.mkdir(parents=True, exist_ok=True)
