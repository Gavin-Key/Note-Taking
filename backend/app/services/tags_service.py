import frontmatter
import logging
from pathlib import Path
from typing import List, Set

from app.config import settings

logger = logging.getLogger(__name__)

TAGS_FILE = settings.NOTES_DIR / "tags.md"


def read_tags() -> List[str]:
    """Parse notes/tags.md and return all tag names."""
    if not TAGS_FILE.exists():
        return []

    try:
        content = TAGS_FILE.read_text(encoding="utf-8")
        tags = []
        for line in content.splitlines():
            line = line.strip()
            if line.startswith("- "):
                tag = line[2:].strip()
                if tag:
                    tags.append(tag)
        return tags
    except Exception as e:
        logger.error(f"Failed to read tags file: {e}")
        return []


def write_tags(tags: List[str]) -> None:
    """Write sorted, deduplicated tags to notes/tags.md as a bulleted list."""
    unique = sorted(set(tags), key=str.lower)
    lines = ["# Tags", ""]
    for tag in unique:
        lines.append(f"- {tag}")
    lines.append("")  # trailing newline

    try:
        settings.NOTES_DIR.mkdir(parents=True, exist_ok=True)
        TAGS_FILE.write_text("\n".join(lines), encoding="utf-8")
        logger.info(f"Updated tags file with {len(unique)} tags")
    except Exception as e:
        logger.error(f"Failed to write tags file: {e}")


def collect_all_tags() -> Set[str]:
    """Scan all note files in notes/ and collect every unique tag from frontmatter."""
    tags: Set[str] = set()

    if not settings.NOTES_DIR.exists():
        return tags

    for folder in settings.NOTES_DIR.iterdir():
        if not folder.is_dir():
            continue
        for file_path in folder.iterdir():
            if file_path.suffix == ".md" and not file_path.name.endswith(".full.md"):
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        post = frontmatter.load(f)
                    for topic in post.metadata.get("topics", []):
                        if topic:
                            tags.add(topic)
                except Exception as e:
                    logger.error(f"Failed to read tags from {file_path}: {e}")
                    continue

    return tags


def update_tags_file() -> None:
    """Collect all tags from notes and write them to tags.md."""
    tags = collect_all_tags()
    write_tags(list(tags))
