from fastapi import APIRouter, HTTPException, status
from typing import List
import logging

from pydantic import BaseModel

from app.services.topic_organizer import get_all_topics, delete_topic, rename_topic
from app.services.storage_service import list_notes, get_note_by_id
from app.services.vector_service import vector_service, VectorServiceError
from app.services.tags_service import update_tags_file
from app.models.note import NoteSummary


class RenameTopicRequest(BaseModel):
    name: str

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/topics", tags=["topics"])


@router.get("", response_model=List[dict])
async def get_topics():
    """
    Get all topics with note counts.

    Returns a list of topics sorted by note count (descending).
    Each topic includes:
    - name: Display name (e.g., "Machine Learning")
    - slug: URL-safe slug (e.g., "machine-learning")
    - note_count: Number of notes in this topic
    """
    try:
        topics = get_all_topics()
        logger.info(f"Retrieved {len(topics)} topics")
        return topics

    except Exception as e:
        logger.error(f"Failed to get topics: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve topics: {str(e)}"
        )


@router.get("/{topic_slug}/notes", response_model=List[NoteSummary])
async def get_notes_by_topic(topic_slug: str):
    """
    Get all notes for a specific topic.

    Path parameters:
    - topic_slug: The topic slug (e.g., "machine-learning")

    Returns notes sorted by update time (most recent first).
    """
    try:
        notes = list_notes(topic=topic_slug)
        logger.info(f"Retrieved {len(notes)} notes for topic: {topic_slug}")
        return notes

    except Exception as e:
        logger.error(f"Failed to get notes for topic {topic_slug}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve notes for topic: {str(e)}"
        )


@router.put("/{topic_slug}")
async def rename_topic_endpoint(topic_slug: str, body: RenameTopicRequest):
    """
    Rename a topic folder and update all notes inside it.

    Path parameters:
    - topic_slug: The current topic slug (e.g., "machine-learning")

    Request body:
    - name: The new display name for the topic
    """
    try:
        result = rename_topic(topic_slug, body.name)

        # Update ChromaDB metadata for affected notes
        notes = list_notes(topic=result["slug"])
        for note_summary in notes:
            try:
                note = get_note_by_id(note_summary.id)
                if note:
                    metadata = {
                        "title": note.title,
                        "topics": ", ".join(note.topics),
                        "source_url": note.source_url or "",
                    }
                    content = f"{note.summary}\n{' '.join(note.key_points)}\n{note.detailed_notes}"
                    vector_service.update_note_in_vector_db(note.id, content, metadata)
            except VectorServiceError as e:
                logger.warning(f"Failed to update note {note_summary.id} in vector DB: {e}")

        # Rebuild tags file
        try:
            update_tags_file()
        except Exception as e:
            logger.warning(f"Failed to update tags file: {e}")

        logger.info(f"Renamed topic '{topic_slug}' to '{result['slug']}'")
        return result

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

    except FileExistsError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Failed to rename topic {topic_slug}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to rename topic: {str(e)}"
        )


@router.delete("/{topic_slug}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_topic_endpoint(topic_slug: str):
    """
    Delete a topic folder and all notes inside it.

    Path parameters:
    - topic_slug: The topic slug (e.g., "machine-learning")
    """
    try:
        # Get all notes in the topic first so we can clean up vector DB
        notes = list_notes(topic=topic_slug)
        note_ids = [note.id for note in notes]

        # Delete the topic folder and all files
        delete_topic(topic_slug)

        # Clean up vector DB entries (graceful failure)
        for note_id in note_ids:
            try:
                vector_service.delete_note_from_vector_db(note_id)
            except VectorServiceError as e:
                logger.warning(f"Failed to delete note {note_id} from vector DB: {e}")

        logger.info(f"Deleted topic '{topic_slug}' with {len(note_ids)} notes")
        return None

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Failed to delete topic {topic_slug}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete topic: {str(e)}"
        )
