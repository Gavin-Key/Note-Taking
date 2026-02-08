from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from datetime import datetime


class ArticleBase(BaseModel):
    """Base article model."""
    title: str
    content: str
    url: Optional[HttpUrl] = None
    author: Optional[str] = None
    publish_date: Optional[datetime] = None


class ArticleFromURL(BaseModel):
    """Model for article submission from URL."""
    url: HttpUrl


class ArticleFromText(BaseModel):
    """Model for article submission from raw text."""
    title: str
    content: str


class ArticleExtracted(ArticleBase):
    """Extracted article with metadata."""
    word_count: int = 0
    extraction_method: str = "unknown"  # trafilatura, newspaper4k, or manual


class ArticleProcessed(BaseModel):
    """Article after processing with LLM."""
    article: ArticleExtracted
    summary: str
    key_points: list[str]
    detailed_notes: str
    topics: list[str]
    note_id: str
