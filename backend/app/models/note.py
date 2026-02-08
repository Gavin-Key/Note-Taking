from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from datetime import datetime
from uuid import UUID, uuid4


class NoteBase(BaseModel):
    """Base note model."""
    title: str
    summary: str
    key_points: list[str]
    detailed_notes: str
    topics: list[str]
    source_url: Optional[HttpUrl] = None


class NoteCreate(NoteBase):
    """Model for creating a new note."""
    full_article_content: Optional[str] = None
    author: Optional[str] = None
    publish_date: Optional[datetime] = None


class NoteUpdate(BaseModel):
    """Model for updating an existing note."""
    title: Optional[str] = None
    summary: Optional[str] = None
    key_points: Optional[list[str]] = None
    detailed_notes: Optional[str] = None
    topics: Optional[list[str]] = None


class Note(NoteBase):
    """Complete note model with metadata."""
    id: str
    created_at: datetime
    updated_at: datetime
    file_path: str
    primary_topic: str
    author: Optional[str] = None
    publish_date: Optional[datetime] = None

    class Config:
        from_attributes = True


class NoteWithFullArticle(Note):
    """Note with full article content included."""
    full_article_content: Optional[str] = None


class NoteSummary(BaseModel):
    """Lightweight note summary for list views."""
    id: str
    title: str
    summary: str
    topics: list[str]
    primary_topic: str
    created_at: datetime
    updated_at: datetime
    source_url: Optional[HttpUrl] = None
    author: Optional[str] = None


class SearchResult(BaseModel):
    """Search result with relevance score."""
    note: NoteSummary
    relevance_score: float = Field(ge=0, le=1)
    matched_content: Optional[str] = None
