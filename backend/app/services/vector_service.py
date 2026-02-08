import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Optional, Dict
import logging

from app.config import settings
from app.models.note import Note, NoteSummary, SearchResult

logger = logging.getLogger(__name__)


class VectorServiceError(Exception):
    """Exception raised when vector service operations fail."""
    pass


class VectorService:
    """Service for managing ChromaDB vector database operations."""

    def __init__(self):
        self.client = None
        self.collection = None

    def initialize_collection(self):
        """Initialize ChromaDB client and collection."""
        try:
            # Create persistent client
            self.client = chromadb.PersistentClient(
                path=str(settings.CHROMA_DB_PATH),
                settings=ChromaSettings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )

            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="notes",
                metadata={"description": "Note embeddings for semantic search"}
            )

            logger.info(f"ChromaDB collection initialized: {self.collection.count()} documents")

        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise VectorServiceError(f"Failed to initialize vector database: {e}")

    def add_note_to_vector_db(
        self,
        note_id: str,
        content: str,
        metadata: Dict
    ):
        """
        Add a note to the vector database.

        Args:
            note_id: Unique note ID
            content: The note content to embed (summary + key points + notes)
            metadata: Additional metadata (title, topics, source_url, etc.)
        """
        if not self.collection:
            self.initialize_collection()

        try:
            # Add to collection
            self.collection.add(
                ids=[note_id],
                documents=[content],
                metadatas=[metadata]
            )

            logger.info(f"Added note to vector DB: {note_id}")

        except Exception as e:
            logger.error(f"Failed to add note to vector DB: {e}")
            raise VectorServiceError(f"Failed to add note to vector database: {e}")

    def update_note_in_vector_db(
        self,
        note_id: str,
        content: str,
        metadata: Dict
    ):
        """
        Update a note in the vector database.

        Args:
            note_id: Unique note ID
            content: Updated note content
            metadata: Updated metadata
        """
        if not self.collection:
            self.initialize_collection()

        try:
            # Update in collection (Chroma's update is upsert)
            self.collection.update(
                ids=[note_id],
                documents=[content],
                metadatas=[metadata]
            )

            logger.info(f"Updated note in vector DB: {note_id}")

        except Exception as e:
            logger.error(f"Failed to update note in vector DB: {e}")
            raise VectorServiceError(f"Failed to update note in vector database: {e}")

    def delete_note_from_vector_db(self, note_id: str):
        """
        Delete a note from the vector database.

        Args:
            note_id: Unique note ID
        """
        if not self.collection:
            self.initialize_collection()

        try:
            self.collection.delete(ids=[note_id])
            logger.info(f"Deleted note from vector DB: {note_id}")

        except Exception as e:
            logger.error(f"Failed to delete note from vector DB: {e}")
            raise VectorServiceError(f"Failed to delete note from vector database: {e}")

    def search_notes(
        self,
        query: str,
        limit: int = 10,
        topic_filter: Optional[str] = None
    ) -> List[Dict]:
        """
        Search notes using semantic similarity.

        Args:
            query: Search query
            limit: Maximum number of results
            topic_filter: Optional topic to filter by

        Returns:
            List of search results with scores
        """
        if not self.collection:
            self.initialize_collection()

        try:
            # Build where clause for topic filtering
            where = None
            if topic_filter:
                where = {"topics": {"$contains": topic_filter}}

            # Clamp n_results to collection size to avoid ChromaDB errors
            count = self.collection.count()
            if count == 0:
                logger.info("No documents in vector DB, returning empty results")
                return []
            n_results = min(limit, count)

            # Query the collection
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where
            )

            # Format results
            search_results = []
            if results['ids'] and results['ids'][0]:
                for i, note_id in enumerate(results['ids'][0]):
                    metadata = results['metadatas'][0][i]
                    distance = results['distances'][0][i]

                    # Convert distance to similarity score (0-1, higher is better)
                    # Chroma uses L2 distance, convert to similarity
                    similarity = 1 / (1 + distance)

                    # Convert topics back from comma-separated string to list
                    topics_raw = metadata.get("topics", "")
                    topics = [t.strip() for t in topics_raw.split(",") if t.strip()] if isinstance(topics_raw, str) else topics_raw

                    search_results.append({
                        "note_id": note_id,
                        "title": metadata.get("title", ""),
                        "summary": metadata.get("summary", ""),
                        "topics": topics,
                        "source_url": metadata.get("source_url"),
                        "updated_at": metadata.get("updated_at"),
                        "primary_topic": metadata.get("primary_topic"),
                        "relevance_score": round(similarity, 3),
                        "matched_content": results['documents'][0][i][:200] + "..."
                    })

            logger.info(f"Search returned {len(search_results)} results for query: {query}")
            return search_results

        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise VectorServiceError(f"Search failed: {e}")

    def find_similar_notes(
        self,
        note_id: str,
        limit: int = 5
    ) -> List[Dict]:
        """
        Find notes similar to a given note.

        Args:
            note_id: The note ID to find similar notes for
            limit: Maximum number of similar notes to return

        Returns:
            List of similar notes with scores
        """
        if not self.collection:
            self.initialize_collection()

        try:
            # Get the note's document
            result = self.collection.get(ids=[note_id])

            if not result['documents']:
                logger.warning(f"Note not found in vector DB: {note_id}")
                return []

            # Clamp n_results to collection size
            count = self.collection.count()
            n_results = min(limit + 1, count)  # +1 because the note itself will be included

            # Query for similar documents
            similar = self.collection.query(
                query_texts=[result['documents'][0]],
                n_results=n_results
            )

            # Format results (exclude the query note itself)
            similar_notes = []
            if similar['ids'] and similar['ids'][0]:
                for i, similar_id in enumerate(similar['ids'][0]):
                    if similar_id == note_id:
                        continue  # Skip the note itself

                    metadata = similar['metadatas'][0][i]
                    distance = similar['distances'][0][i]
                    similarity = 1 / (1 + distance)

                    topics_raw = metadata.get("topics", "")
                    topics = [t.strip() for t in topics_raw.split(",") if t.strip()] if isinstance(topics_raw, str) else topics_raw

                    similar_notes.append({
                        "note_id": similar_id,
                        "title": metadata.get("title", ""),
                        "summary": metadata.get("summary", ""),
                        "topics": topics,
                        "source_url": metadata.get("source_url"),
                        "relevance_score": round(similarity, 3)
                    })

            logger.info(f"Found {len(similar_notes)} similar notes for {note_id}")
            return similar_notes[:limit]

        except Exception as e:
            logger.error(f"Failed to find similar notes: {e}")
            raise VectorServiceError(f"Failed to find similar notes: {e}")

    def reindex_all_notes(self):
        """
        Reindex all notes from disk into the vector database.
        Upserts every note to ensure metadata is up to date.
        """
        from app.services.storage_service import list_notes, get_note_by_id

        if not self.collection:
            self.initialize_collection()

        notes = list_notes(limit=1000)
        indexed = 0

        for note_summary in notes:
            try:
                note = get_note_by_id(note_summary.id)
                if note is None:
                    continue

                content = prepare_note_content_for_embedding(note)
                metadata = prepare_note_metadata(note)
                self.collection.upsert(
                    ids=[note.id],
                    documents=[content],
                    metadatas=[metadata]
                )
                indexed += 1
            except Exception as e:
                logger.error(f"Failed to reindex note {note_summary.id}: {e}")

        logger.info(f"Reindex complete: {indexed} notes indexed")

    def get_collection_stats(self) -> Dict:
        """Get statistics about the vector database."""
        if not self.collection:
            self.initialize_collection()

        return {
            "total_notes": self.collection.count(),
            "collection_name": self.collection.name
        }


# Global service instance
vector_service = VectorService()


def prepare_note_content_for_embedding(note: Note) -> str:
    """
    Prepare note content for embedding.
    Combines all relevant text fields.

    Args:
        note: The Note model

    Returns:
        Combined content string
    """
    parts = [
        f"Title: {note.title}",
        f"Summary: {note.summary}",
        "Key Points: " + " ".join(note.key_points),
        f"Notes: {note.detailed_notes}"
    ]

    return "\n\n".join(parts)


def prepare_note_metadata(note: Note) -> Dict:
    """
    Prepare metadata for vector database storage.

    Args:
        note: The Note model

    Returns:
        Metadata dictionary
    """
    return {
        "title": note.title,
        "summary": note.summary,
        "topics": ", ".join(note.topics) if note.topics else "",
        "source_url": str(note.source_url) if note.source_url else "",
        "updated_at": note.updated_at.isoformat(),
        "primary_topic": note.primary_topic
    }
