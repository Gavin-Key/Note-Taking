from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Optional
import logging

from app.models.note import Note, NoteUpdate, NoteSummary, NoteWithFullArticle
from app.services.storage_service import (
    list_notes,
    get_note_by_id,
    update_note,
    delete_note,
    get_full_article,
    StorageError
)
from app.services.vector_service import (
    vector_service,
    prepare_note_content_for_embedding,
    prepare_note_metadata,
    VectorServiceError
)
from app.services.llm_service import ollama_service, LLMServiceError
from app.services.tags_service import read_tags, update_tags_file

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("", response_model=List[NoteSummary])
async def get_notes(
    topic: Optional[str] = Query(None, description="Filter by topic slug"),
    limit: int = Query(50, ge=1, le=200, description="Maximum number of notes to return"),
    sort: str = Query("updated", description="Sort by: updated, created, title")
):
    """
    List all notes, optionally filtered by topic.

    Query parameters:
    - topic: Optional topic slug to filter by
    - limit: Maximum number of notes (1-200)
    - sort: Sort order (updated, created, title)
    """
    try:
        notes = list_notes(topic=topic, limit=limit)

        # Apply sorting
        if sort == "created":
            notes.sort(key=lambda x: x.created_at, reverse=True)
        elif sort == "title":
            notes.sort(key=lambda x: x.title.lower())
        # Default is already updated (most recent first)

        logger.info(f"Retrieved {len(notes)} notes")
        return notes

    except Exception as e:
        logger.error(f"Failed to list notes: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve notes: {str(e)}"
        )


@router.get("/{note_id}", response_model=Note)
async def get_note(note_id: str):
    """
    Get a specific note by ID.
    """
    try:
        note = get_note_by_id(note_id)

        if not note:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Note not found: {note_id}"
            )

        return note

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get note {note_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve note: {str(e)}"
        )


@router.put("/{note_id}", response_model=Note)
async def update_note_endpoint(note_id: str, note_update: NoteUpdate):
    """
    Update an existing note.

    Updatable fields:
    - title
    - summary
    - key_points
    - detailed_notes
    - topics
    """
    try:
        # Prepare update dict (only include provided fields)
        updates = note_update.model_dump(exclude_unset=True)

        if not updates:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields to update"
            )

        # Update note
        updated_note = update_note(note_id, updates)

        # Update vector database
        try:
            content = prepare_note_content_for_embedding(updated_note)
            metadata = prepare_note_metadata(updated_note)
            vector_service.update_note_in_vector_db(updated_note.id, content, metadata)
            logger.info(f"Updated note in vector DB: {note_id}")
        except VectorServiceError as e:
            logger.warning(f"Failed to update vector DB for note {note_id}: {e}")
            # Continue - note is updated even if vector update fails

        # Update tags registry if topics changed
        if 'topics' in updates:
            update_tags_file()

        return updated_note

    except StorageError as e:
        if "not found" in str(e).lower():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update note: {str(e)}"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update note {note_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update note: {str(e)}"
        )


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note_endpoint(note_id: str):
    """
    Delete a note and its associated files.
    """
    try:
        # Delete from storage
        delete_note(note_id)

        # Delete from vector database
        try:
            vector_service.delete_note_from_vector_db(note_id)
            logger.info(f"Deleted note from vector DB: {note_id}")
        except VectorServiceError as e:
            logger.warning(f"Failed to delete from vector DB: {e}")
            # Continue - note is deleted from storage

        return None

    except StorageError as e:
        if "not found" in str(e).lower():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete note: {str(e)}"
        )

    except Exception as e:
        logger.error(f"Failed to delete note {note_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete note: {str(e)}"
        )


@router.get("/{note_id}/full-article", response_model=dict)
async def get_note_full_article(note_id: str):
    """
    Get the full article content for a note.

    Returns the original article text if available.
    """
    try:
        # Verify note exists
        note = get_note_by_id(note_id)
        if not note:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Note not found: {note_id}"
            )

        # Get full article
        full_content = get_full_article(note_id)

        if not full_content:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Full article content not available for this note"
            )

        return {
            "note_id": note_id,
            "title": note.title,
            "full_content": full_content
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get full article for {note_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve full article: {str(e)}"
        )


@router.post("/{note_id}/retake", response_model=Note)
async def retake_note(note_id: str):
    """
    Re-process a note's stored article content through the LLM to generate
    fresh summary, key points, notes, and topics.
    """
    try:
        # Get existing note
        note = get_note_by_id(note_id)
        if not note:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Note not found: {note_id}"
            )

        # Get stored full article content
        full_content = get_full_article(note_id)
        if not full_content:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Full article content not available for this note. Cannot retake notes without the original article."
            )

        # Re-run LLM extraction
        logger.info(f"Retaking notes for: {note.title}")
        summary, key_points, detailed_notes = await ollama_service.extract_notes(
            full_content, note.title
        )
        existing_tags = read_tags()
        topics = await ollama_service.extract_topics(full_content, note.title, existing_tags)

        # Update the note
        updates = {
            "summary": summary,
            "key_points": key_points,
            "detailed_notes": detailed_notes,
            "topics": topics,
        }
        updated_note = update_note(note_id, updates)

        # Update vector database
        try:
            content = prepare_note_content_for_embedding(updated_note)
            metadata = prepare_note_metadata(updated_note)
            vector_service.update_note_in_vector_db(updated_note.id, content, metadata)
            logger.info(f"Updated note in vector DB after retake: {note_id}")
        except VectorServiceError as e:
            logger.warning(f"Failed to update vector DB for retaken note {note_id}: {e}")

        # Update tags registry
        update_tags_file()

        return updated_note

    except HTTPException:
        raise
    except LLMServiceError as e:
        logger.error(f"LLM service failed during retake for {note_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"LLM service error: {str(e)}. Make sure Ollama is running."
        )
    except StorageError as e:
        logger.error(f"Storage error during retake for {note_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update note: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Failed to retake notes for {note_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retake notes: {str(e)}"
        )
