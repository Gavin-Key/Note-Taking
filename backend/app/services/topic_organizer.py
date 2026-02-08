from pathlib import Path
from typing import List, Dict
from slugify import slugify
import logging
import os
import stat
import shutil

from app.config import settings

logger = logging.getLogger(__name__)


def normalize_topic(topic: str) -> str:
    """
    Normalize a topic name to a consistent format.

    Args:
        topic: Raw topic name

    Returns:
        Slugified topic name suitable for folder names
    """
    # Slugify and clean
    normalized = slugify(topic, separator='-', lowercase=True)

    # Remove any invalid characters
    normalized = ''.join(c for c in normalized if c.isalnum() or c == '-')

    # Ensure it's not empty
    if not normalized:
        normalized = "general"

    return normalized


def create_topic_folder(topic: str) -> Path:
    """
    Create a folder for a topic if it doesn't exist.

    Args:
        topic: The topic name (will be normalized)

    Returns:
        Path to the topic folder
    """
    normalized = normalize_topic(topic)
    folder_path = settings.NOTES_DIR / normalized

    folder_path.mkdir(parents=True, exist_ok=True)
    logger.info(f"Topic folder ensured: {folder_path}")

    return folder_path


def get_all_topics() -> List[Dict[str, any]]:
    """
    Get all existing topics with note counts.

    Returns:
        List of dicts with topic info: {name, slug, note_count}
    """
    topics = []

    if not settings.NOTES_DIR.exists():
        return topics

    # Iterate through all subdirectories
    for folder in settings.NOTES_DIR.iterdir():
        if folder.is_dir():
            # Count markdown files (excluding .full.md files)
            note_count = sum(
                1 for f in folder.iterdir()
                if f.is_file() and f.suffix == '.md' and not f.name.endswith('.full.md')
            )

            # Convert slug back to readable name
            name = folder.name.replace('-', ' ').title()

            topics.append({
                "name": name,
                "slug": folder.name,
                "note_count": note_count,
                "path": str(folder)
            })

    # Sort by note count (descending) then by name
    topics.sort(key=lambda x: (-x["note_count"], x["name"]))

    logger.info(f"Found {len(topics)} topics")
    return topics


def delete_topic(topic_slug: str) -> int:
    """
    Delete a topic folder and all notes inside it.

    Args:
        topic_slug: The topic slug (folder name)

    Returns:
        Number of notes deleted

    Raises:
        ValueError: If the topic folder doesn't exist
    """
    topic_path = settings.NOTES_DIR / topic_slug

    if not topic_path.exists() or not topic_path.is_dir():
        raise ValueError(f"Topic not found: {topic_slug}")

    # Count note files before deletion
    note_files = [
        f for f in topic_path.iterdir()
        if f.is_file() and f.suffix == '.md' and not f.name.endswith('.full.md')
    ]
    deleted_count = len(note_files)

    # On Windows, files may be locked by other processes (e.g. file watcher).
    # Use onerror handler to force-remove read-only files.
    def handle_remove_error(func, path, exc_info):
        os.chmod(path, stat.S_IWRITE)
        func(path)

    shutil.rmtree(topic_path, onerror=handle_remove_error)

    if topic_path.exists():
        raise RuntimeError(f"Failed to delete topic folder: {topic_path}")

    logger.info(f"Deleted topic folder '{topic_slug}' with {deleted_count} notes")
    return deleted_count


def rename_topic(old_slug: str, new_name: str) -> Dict[str, any]:
    """
    Rename a topic folder and update frontmatter in all its notes.

    Args:
        old_slug: The current topic slug (folder name)
        new_name: The new display name for the topic

    Returns:
        Dict with new topic info: {name, slug, note_count}

    Raises:
        ValueError: If old topic not found, new name is empty, or new slug conflicts
    """
    import frontmatter

    old_path = settings.NOTES_DIR / old_slug

    if not old_path.exists() or not old_path.is_dir():
        raise ValueError(f"Topic not found: {old_slug}")

    new_slug = normalize_topic(new_name)
    if not new_slug:
        raise ValueError("New topic name cannot be empty")

    new_path = settings.NOTES_DIR / new_slug

    if new_slug != old_slug and new_path.exists():
        raise FileExistsError(f"A topic with the name '{new_name}' already exists")

    # Derive the old display name the same way get_all_topics does
    old_display_name = old_slug.replace('-', ' ').title()

    # Rename folder on disk (skip if slug didn't change, e.g. just case change)
    if new_slug != old_slug:
        old_path.rename(new_path)
        logger.info(f"Renamed topic folder '{old_slug}' -> '{new_slug}'")
    else:
        new_path = old_path

    # Update frontmatter in all note files
    note_files = [
        f for f in new_path.iterdir()
        if f.is_file() and f.suffix == '.md' and not f.name.endswith('.full.md')
    ]

    for note_file in note_files:
        try:
            with open(note_file, 'r', encoding='utf-8') as f:
                post = frontmatter.load(f)

            topics = post.metadata.get('topics', [])
            updated = False
            for i, t in enumerate(topics):
                # Match by slug comparison or exact display name
                if normalize_topic(t) == old_slug:
                    topics[i] = new_name
                    updated = True

            if updated:
                post.metadata['topics'] = topics
                with open(note_file, 'w', encoding='utf-8') as f:
                    f.write(frontmatter.dumps(post))

        except Exception as e:
            logger.warning(f"Failed to update frontmatter in {note_file}: {e}")

    note_count = len(note_files)
    new_display_name = new_slug.replace('-', ' ').title()

    logger.info(f"Renamed topic '{old_slug}' to '{new_slug}' ({note_count} notes updated)")
    return {
        "name": new_display_name,
        "slug": new_slug,
        "note_count": note_count,
    }


def get_topic_path(topic: str) -> Path:
    """
    Get the path to a topic folder.

    Args:
        topic: The topic name (will be normalized)

    Returns:
        Path to the topic folder
    """
    normalized = normalize_topic(topic)
    return settings.NOTES_DIR / normalized


def find_primary_topic(topics: List[str]) -> str:
    """
    Determine the primary topic from a list of topics.
    Uses the first topic as the primary one for folder organization.

    Args:
        topics: List of topic names

    Returns:
        The primary topic (first one, or "general" if empty)
    """
    if not topics:
        return "general"

    return topics[0]
