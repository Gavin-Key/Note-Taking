from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Optional
import logging

from app.services.vector_service import vector_service, VectorServiceError
from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=List[dict])
async def search_notes(
    q: str = Query(..., min_length=1, description="Search query"),
    topic: Optional[str] = Query(None, description="Filter by topic"),
    limit: int = Query(10, ge=1, le=50, description="Maximum number of results")
):
    """
    Semantic search across all notes.

    Query parameters:
    - q: Search query (required)
    - topic: Optional topic filter
    - limit: Maximum number of results (1-50)

    Returns notes ranked by semantic similarity to the query.
    """
    try:
        logger.info(f"Search query: '{q}' (topic: {topic}, limit: {limit})")

        results = vector_service.search_notes(
            query=q,
            limit=limit,
            topic_filter=topic
        )

        logger.info(f"Search returned {len(results)} results")
        return results

    except VectorServiceError as e:
        logger.error(f"Vector search failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Search service error: {str(e)}"
        )

    except Exception as e:
        logger.error(f"Search failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/{note_id}/similar", response_model=List[dict])
async def get_similar_notes(
    note_id: str,
    limit: int = Query(5, ge=1, le=20, description="Maximum number of similar notes")
):
    """
    Find notes similar to a given note.

    Path parameters:
    - note_id: The note ID to find similar notes for

    Query parameters:
    - limit: Maximum number of similar notes (1-20)

    Returns notes ranked by similarity to the specified note.
    """
    try:
        logger.info(f"Finding similar notes for: {note_id} (limit: {limit})")

        similar_notes = vector_service.find_similar_notes(
            note_id=note_id,
            limit=limit
        )

        logger.info(f"Found {len(similar_notes)} similar notes")
        return similar_notes

    except VectorServiceError as e:
        logger.error(f"Similar notes search failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Similar notes service error: {str(e)}"
        )

    except Exception as e:
        logger.error(f"Similar notes search failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to find similar notes: {str(e)}"
        )
