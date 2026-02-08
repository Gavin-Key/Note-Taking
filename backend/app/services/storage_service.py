import frontmatter
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict
from uuid import uuid4
from slugify import slugify
import logging

from app.config import settings
from app.models.note import Note, NoteCreate, NoteSummary
from app.services.topic_organizer import (
    create_topic_folder,
    normalize_topic,
    find_primary_topic
)

logger = logging.getLogger(__name__)


class StorageError(Exception):
    """Exception raised when storage operations fail."""
    pass


def save_note(note_data: NoteCreate, topics: List[str]) -> Note:
    """
    Save a note as a markdown file with YAML frontmatter.

    Args:
        note_data: The note data to save
        topics: List of topic tags

    Returns:
        Note model with metadata
    """
    # Generate unique ID
    note_id = str(uuid4())

    # Determine primary topic and create folder
    primary_topic = find_primary_topic(topics)
    topic_folder = create_topic_folder(primary_topic)

    # Generate filename from title
    filename = slugify(note_data.title) + ".md"
    file_path = topic_folder / filename

    # Handle duplicate filenames
    counter = 1
    while file_path.exists():
        filename = f"{slugify(note_data.title)}-{counter}.md"
        file_path = topic_folder / filename
        counter += 1

    # Create timestamps
    now = datetime.utcnow()

    # Build markdown content
    metadata = {
        "id": note_id,
        "title": note_data.title,
        "source_url": str(note_data.source_url) if note_data.source_url else None,
        "topics": topics,
        "created_at": now.isoformat(),
        "updated_at": now.isoformat(),
        "author": note_data.author,
        "publish_date": note_data.publish_date.isoformat() if note_data.publish_date else None
    }

    # Create content
    content = f"""# Summary
{note_data.summary}

# Key Points & Notable Quotes
{chr(10).join(f"- {point}" for point in note_data.key_points)}

# Notes
{note_data.detailed_notes}
"""

    # Create frontmatter post
    post = frontmatter.Post(content, **metadata)

    # Save to file
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(frontmatter.dumps(post))

        logger.info(f"Saved note: {file_path}")

        # Save full article if provided
        if note_data.full_article_content:
            save_full_article(note_data.full_article_content, note_id, file_path)

        # Return Note model
        return Note(
            id=note_id,
            title=note_data.title,
            summary=note_data.summary,
            key_points=note_data.key_points,
            detailed_notes=note_data.detailed_notes,
            topics=topics,
            source_url=note_data.source_url,
            created_at=now,
            updated_at=now,
            file_path=str(file_path),
            primary_topic=primary_topic,
            author=note_data.author,
            publish_date=note_data.publish_date
        )

    except Exception as e:
        logger.error(f"Failed to save note: {e}")
        raise StorageError(f"Failed to save note: {e}")


def save_full_article(content: str, note_id: str, note_file_path: Path) -> Path:
    """
    Save the full article content as a separate .full.md file.

    Args:
        content: The full article content
        note_id: The note ID
        note_file_path: Path to the main note file

    Returns:
        Path to the full article file
    """
    # Create .full.md filename
    full_file_path = note_file_path.with_suffix('.full.md')

    try:
        with open(full_file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        logger.info(f"Saved full article: {full_file_path}")
        return full_file_path

    except Exception as e:
        logger.error(f"Failed to save full article: {e}")
        raise StorageError(f"Failed to save full article: {e}")


def read_note(file_path: Path) -> Note:
    """
    Read a note from a markdown file.

    Args:
        file_path: Path to the markdown file

    Returns:
        Note model

    Raises:
        StorageError: If reading fails
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            post = frontmatter.load(f)

        metadata = post.metadata
        content = post.content

        # Parse timestamps
        created_at = datetime.fromisoformat(metadata.get('created_at'))
        updated_at = datetime.fromisoformat(metadata.get('updated_at'))

        publish_date = None
        if metadata.get('publish_date'):
            try:
                publish_date = datetime.fromisoformat(metadata.get('publish_date'))
            except Exception:
                pass

        # Parse content sections
        summary, key_points, detailed_notes = _parse_note_content(content)

        # Get primary topic from file path
        primary_topic = file_path.parent.name

        return Note(
            id=metadata.get('id'),
            title=metadata.get('title'),
            summary=summary,
            key_points=key_points,
            detailed_notes=detailed_notes,
            topics=metadata.get('topics', []),
            source_url=metadata.get('source_url'),
            created_at=created_at,
            updated_at=updated_at,
            file_path=str(file_path),
            primary_topic=primary_topic,
            author=metadata.get('author'),
            publish_date=publish_date
        )

    except Exception as e:
        logger.error(f"Failed to read note {file_path}: {e}")
        raise StorageError(f"Failed to read note: {e}")


def _parse_note_content(content: str) -> tuple[str, List[str], str]:
    """Parse note content into sections."""
    lines = content.strip().split('\n')

    summary = ""
    key_points = []
    detailed_notes = ""

    current_section = None

    for line in lines:
        line_stripped = line.strip()

        if line_stripped.startswith("# Summary"):
            current_section = "summary"
            continue
        elif line_stripped.startswith("# Key Points")  or line_stripped.startswith("# Key Points & Notable Quotes"):
            current_section = "key_points"
            continue
        elif line_stripped.startswith("# Notes"):
            current_section = "notes"
            continue

        if current_section == "summary" and line_stripped:
            summary += line_stripped + " "
        elif current_section == "key_points" and line_stripped.startswith("-"):
            key_points.append(line_stripped[1:].strip())
        elif current_section == "notes":
            detailed_notes += line + "\n"

    return summary.strip(), key_points, detailed_notes.strip()


def list_notes(topic: Optional[str] = None, limit: int = 50) -> List[NoteSummary]:
    """
    List all notes, optionally filtered by topic.

    Args:
        topic: Optional topic slug to filter by
        limit: Maximum number of notes to return

    Returns:
        List of NoteSummary models
    """
    notes = []

    # Determine which folders to search
    if topic:
        folders = [settings.NOTES_DIR / normalize_topic(topic)]
    else:
        folders = [f for f in settings.NOTES_DIR.iterdir() if f.is_dir()]

    # Collect all note files
    for folder in folders:
        if not folder.exists():
            continue

        for file_path in folder.iterdir():
            if file_path.suffix == '.md' and not file_path.name.endswith('.full.md'):
                try:
                    note = read_note(file_path)
                    notes.append(NoteSummary(
                        id=note.id,
                        title=note.title,
                        summary=note.summary,
                        topics=note.topics,
                        primary_topic=note.primary_topic,
                        created_at=note.created_at,
                        updated_at=note.updated_at,
                        source_url=note.source_url,
                        author=note.author
                    ))
                except Exception as e:
                    logger.error(f"Error reading note {file_path}: {e}")
                    continue

    # Sort by updated_at (most recent first)
    notes.sort(key=lambda x: x.updated_at, reverse=True)

    return notes[:limit]


def get_note_by_id(note_id: str) -> Optional[Note]:
    """
    Find and return a note by its ID.

    Args:
        note_id: The note ID to search for

    Returns:
        Note model or None if not found
    """
    # Search all folders
    for folder in settings.NOTES_DIR.iterdir():
        if not folder.is_dir():
            continue

        for file_path in folder.iterdir():
            if file_path.suffix == '.md' and not file_path.name.endswith('.full.md'):
                try:
                    note = read_note(file_path)
                    if note.id == note_id:
                        return note
                except Exception:
                    continue

    return None


def update_note(note_id: str, updates: Dict) -> Note:
    """
    Update an existing note.

    Args:
        note_id: The note ID
        updates: Dictionary of fields to update

    Returns:
        Updated Note model

    Raises:
        StorageError: If note not found or update fails
    """
    note = get_note_by_id(note_id)
    if not note:
        raise StorageError(f"Note not found: {note_id}")

    file_path = Path(note.file_path)

    try:
        # Read current file
        with open(file_path, 'r', encoding='utf-8') as f:
            post = frontmatter.load(f)

        # Update metadata
        if 'title' in updates:
            post.metadata['title'] = updates['title']
            note.title = updates['title']

        if 'topics' in updates:
            post.metadata['topics'] = updates['topics']
            note.topics = updates['topics']

        post.metadata['updated_at'] = datetime.utcnow().isoformat()
        note.updated_at = datetime.utcnow()

        # Update content if provided
        if any(k in updates for k in ['summary', 'key_points', 'detailed_notes']):
            summary = updates.get('summary', note.summary)
            key_points = updates.get('key_points', note.key_points)
            detailed_notes = updates.get('detailed_notes', note.detailed_notes)

            content = f"""# Summary
{summary}

# Key Points & Notable Quotes
{chr(10).join(f"- {point}" for point in key_points)}

# Notes
{detailed_notes}
"""
            post.content = content

            note.summary = summary
            note.key_points = key_points
            note.detailed_notes = detailed_notes

        # Save updated file
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(frontmatter.dumps(post))

        logger.info(f"Updated note: {note_id}")
        return note

    except Exception as e:
        logger.error(f"Failed to update note {note_id}: {e}")
        raise StorageError(f"Failed to update note: {e}")


def delete_note(note_id: str) -> bool:
    """
    Delete a note and its full article file.

    Args:
        note_id: The note ID

    Returns:
        True if deleted successfully

    Raises:
        StorageError: If note not found or deletion fails
    """
    note = get_note_by_id(note_id)
    if not note:
        raise StorageError(f"Note not found: {note_id}")

    file_path = Path(note.file_path)
    full_file_path = file_path.with_suffix('.full.md')

    try:
        # Delete main note file
        if file_path.exists():
            file_path.unlink()
            logger.info(f"Deleted note file: {file_path}")

        # Delete full article file if exists
        if full_file_path.exists():
            full_file_path.unlink()
            logger.info(f"Deleted full article file: {full_file_path}")

        return True

    except Exception as e:
        logger.error(f"Failed to delete note {note_id}: {e}")
        raise StorageError(f"Failed to delete note: {e}")


def get_full_article(note_id: str) -> Optional[str]:
    """
    Get the full article content for a note.

    Args:
        note_id: The note ID

    Returns:
        Full article content or None if not found
    """
    note = get_note_by_id(note_id)
    if not note:
        return None

    file_path = Path(note.file_path)
    full_file_path = file_path.with_suffix('.full.md')

    if not full_file_path.exists():
        return None

    try:
        with open(full_file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logger.error(f"Failed to read full article for {note_id}: {e}")
        return None
