from fastapi import APIRouter, HTTPException, status
from typing import Dict
import logging

from app.models.article import ArticleFromURL, ArticleFromText, ArticleProcessed
from app.models.note import NoteCreate
from app.services.article_extractor import extract_from_url, process_raw_text, ArticleExtractionError
from app.services.llm_service import ollama_service, LLMServiceError
from app.services.storage_service import save_note, StorageError
from app.services.vector_service import (
    vector_service,
    prepare_note_content_for_embedding,
    prepare_note_metadata,
    VectorServiceError
)
from app.services.tags_service import read_tags, update_tags_file

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/articles", tags=["articles"])


@router.post("/from-url", response_model=Dict, status_code=status.HTTP_201_CREATED)
async def submit_article_from_url(article_input: ArticleFromURL):
    """
    Submit an article from a URL for processing.

    Process:
    1. Extract article content from URL
    2. Extract notes and topics using LLM
    3. Save as markdown file
    4. Add to vector database
    5. Return note ID
    """
    try:
        # Step 1: Extract article
        logger.info(f"Processing article from URL: {article_input.url}")
        article = await extract_from_url(str(article_input.url))

        # Step 2: Extract notes using LLM
        logger.info(f"Extracting notes with LLM for: {article.title}")
        summary, key_points, detailed_notes = await ollama_service.extract_notes(
            article.content,
            article.title
        )

        # Step 3: Extract topics (with existing tags for reuse)
        logger.info(f"Extracting topics for: {article.title}")
        existing_tags = read_tags()
        topics = await ollama_service.extract_topics(article.content, article.title, existing_tags)

        # Step 4: Save note
        note_data = NoteCreate(
            title=article.title,
            summary=summary,
            key_points=key_points,
            detailed_notes=detailed_notes,
            topics=topics,
            source_url=article.url,
            full_article_content=article.content,
            author=article.author,
            publish_date=article.publish_date
        )

        note = save_note(note_data, topics)
        logger.info(f"Saved note: {note.id}")

        # Update tags registry
        update_tags_file()

        # Step 5: Add to vector database
        content = prepare_note_content_for_embedding(note)
        metadata = prepare_note_metadata(note)
        vector_service.add_note_to_vector_db(note.id, content, metadata)
        logger.info(f"Added note to vector DB: {note.id}")

        return {
            "success": True,
            "note_id": note.id,
            "title": note.title,
            "topics": note.topics,
            "primary_topic": note.primary_topic,
            "file_path": note.file_path
        }

    except ArticleExtractionError as e:
        logger.error(f"Article extraction failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to extract article: {str(e)}"
        )

    except LLMServiceError as e:
        logger.error(f"LLM service failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"LLM service error: {str(e)}. Make sure Ollama is running."
        )

    except StorageError as e:
        logger.error(f"Storage failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save note: {str(e)}"
        )

    except VectorServiceError as e:
        logger.error(f"Vector service failed: {e}")
        # Note was saved but not indexed - log but don't fail
        logger.warning(f"Note saved but not indexed in vector DB: {note.id}")
        return {
            "success": True,
            "note_id": note.id,
            "title": note.title,
            "topics": note.topics,
            "primary_topic": note.primary_topic,
            "file_path": note.file_path,
            "warning": "Note saved but vector indexing failed"
        }

    except Exception as e:
        logger.error(f"Unexpected error processing article: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}"
        )


@router.post("/from-text", response_model=Dict, status_code=status.HTTP_201_CREATED)
async def submit_article_from_text(article_input: ArticleFromText):
    """
    Submit an article from raw text for processing.

    Process:
    1. Process raw text
    2. Extract notes and topics using LLM
    3. Save as markdown file
    4. Add to vector database
    5. Return note ID
    """
    try:
        # Step 1: Process text
        logger.info(f"Processing article from text: {article_input.title}")
        article = process_raw_text(article_input.content, article_input.title)

        # Step 2: Extract notes using LLM
        logger.info(f"Extracting notes with LLM for: {article.title}")
        summary, key_points, detailed_notes = await ollama_service.extract_notes(
            article.content,
            article.title
        )

        # Step 3: Extract topics (with existing tags for reuse)
        logger.info(f"Extracting topics for: {article.title}")
        existing_tags = read_tags()
        topics = await ollama_service.extract_topics(article.content, article.title, existing_tags)

        # Step 4: Save note
        note_data = NoteCreate(
            title=article.title,
            summary=summary,
            key_points=key_points,
            detailed_notes=detailed_notes,
            topics=topics,
            source_url=None,
            full_article_content=article.content,
            author=article.author,
            publish_date=article.publish_date
        )

        note = save_note(note_data, topics)
        logger.info(f"Saved note: {note.id}")

        # Update tags registry
        update_tags_file()

        # Step 5: Add to vector database
        content = prepare_note_content_for_embedding(note)
        metadata = prepare_note_metadata(note)
        vector_service.add_note_to_vector_db(note.id, content, metadata)
        logger.info(f"Added note to vector DB: {note.id}")

        return {
            "success": True,
            "note_id": note.id,
            "title": note.title,
            "topics": note.topics,
            "primary_topic": note.primary_topic,
            "file_path": note.file_path
        }

    except LLMServiceError as e:
        logger.error(f"LLM service failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"LLM service error: {str(e)}. Make sure Ollama is running."
        )

    except StorageError as e:
        logger.error(f"Storage failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save note: {str(e)}"
        )

    except VectorServiceError as e:
        logger.error(f"Vector service failed: {e}")
        logger.warning(f"Note saved but not indexed in vector DB: {note.id}")
        return {
            "success": True,
            "note_id": note.id,
            "title": note.title,
            "topics": note.topics,
            "primary_topic": note.primary_topic,
            "file_path": note.file_path,
            "warning": "Note saved but vector indexing failed"
        }

    except Exception as e:
        logger.error(f"Unexpected error processing article: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}"
        )
