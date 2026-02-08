import asyncio
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Set
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent

from app.config import settings
from app.services.storage_service import read_note, StorageError
from app.services.vector_service import (
    vector_service,
    prepare_note_content_for_embedding,
    prepare_note_metadata,
    VectorServiceError
)

logger = logging.getLogger(__name__)


class NoteFileHandler(FileSystemEventHandler):
    """Handler for note file modifications."""

    def __init__(self):
        self.pending_updates: Dict[str, datetime] = {}
        self.debounce_seconds = settings.FILE_WATCH_DEBOUNCE
        self.processed_files: Set[str] = set()

    def on_modified(self, event):
        """Handle file modification events."""
        if event.is_directory:
            return

        file_path = Path(event.src_path)

        # Only process .md files, ignore .full.md files
        if file_path.suffix != '.md' or file_path.name.endswith('.full.md'):
            return

        logger.info(f"File modified: {file_path}")

        # Add to pending updates with timestamp
        self.pending_updates[str(file_path)] = datetime.now()

    async def process_pending_updates(self):
        """Process pending file updates after debounce period."""
        now = datetime.now()
        to_process = []

        # Find files that have passed the debounce period
        for file_path, modified_time in list(self.pending_updates.items()):
            if (now - modified_time).total_seconds() >= self.debounce_seconds:
                to_process.append(file_path)
                del self.pending_updates[file_path]

        # Process each file
        for file_path_str in to_process:
            await self._update_note_in_vector_db(Path(file_path_str))

    async def _update_note_in_vector_db(self, file_path: Path):
        """Update a note in the vector database after external edit."""
        try:
            # Read the updated note
            logger.info(f"Processing external edit: {file_path}")
            note = read_note(file_path)

            # Update vector database
            content = prepare_note_content_for_embedding(note)
            metadata = prepare_note_metadata(note)

            vector_service.update_note_in_vector_db(note.id, content, metadata)
            logger.info(f"Updated vector DB for externally edited note: {note.id}")

        except StorageError as e:
            logger.error(f"Failed to read note {file_path}: {e}")

        except VectorServiceError as e:
            logger.error(f"Failed to update vector DB for {file_path}: {e}")

        except Exception as e:
            logger.error(f"Unexpected error processing {file_path}: {e}", exc_info=True)


class FileWatcherService:
    """Service for monitoring note file changes."""

    def __init__(self):
        self.observer = None
        self.handler = None
        self.running = False

    async def start(self):
        """Start watching the notes directory."""
        if self.running:
            logger.warning("File watcher already running")
            return

        # Ensure notes directory exists
        if not settings.NOTES_DIR.exists():
            logger.warning(f"Notes directory does not exist: {settings.NOTES_DIR}")
            settings.NOTES_DIR.mkdir(parents=True, exist_ok=True)

        # Create handler and observer
        self.handler = NoteFileHandler()
        self.observer = Observer()
        self.observer.schedule(
            self.handler,
            str(settings.NOTES_DIR),
            recursive=True
        )

        # Start observer
        self.observer.start()
        self.running = True
        logger.info(f"File watcher started on: {settings.NOTES_DIR}")

        # Start processing loop
        asyncio.create_task(self._processing_loop())

    async def _processing_loop(self):
        """Background loop to process pending updates."""
        while self.running:
            try:
                await self.handler.process_pending_updates()
                await asyncio.sleep(1)  # Check every second
            except Exception as e:
                logger.error(f"Error in file watcher processing loop: {e}", exc_info=True)
                await asyncio.sleep(5)  # Wait longer on error

    def stop(self):
        """Stop watching the notes directory."""
        if not self.running:
            return

        if self.observer:
            self.observer.stop()
            self.observer.join(timeout=5)

        self.running = False
        logger.info("File watcher stopped")


# Global file watcher instance
file_watcher = FileWatcherService()


async def start_file_watcher():
    """Start the file watcher service."""
    await file_watcher.start()


def stop_file_watcher():
    """Stop the file watcher service."""
    file_watcher.stop()
