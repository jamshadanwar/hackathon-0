"""
File System Watcher - Monitors folders for new files.

This watcher uses the watchdog library to monitor the Inbox folder (and optionally
other drop folders) for new files. When a file is created or modified, it creates
an action file in the Needs_Action folder for processing.

Features:
- Real-time file system monitoring using watchdog
- Supports multiple file types (PDF, images, CSV, documents)
- Extracts file metadata (size, type, created date)
- Copies files to secure processing location
- Creates structured action files with YAML frontmatter
- Configurable watch folders

Usage:
    python src/watchers/filesystem_watcher.py

Or with PM2 (production):
    pm2 start src/watchers/filesystem_watcher.py --interpreter python --name file_watcher
"""

import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import base class
from watchers.base_watcher import BaseWatcher

# Import watchdog for file system monitoring
try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler, FileCreatedEvent, FileModifiedEvent
    WATCHDOG_AVAILABLE = True
except ImportError:
    WATCHDOG_AVAILABLE = False
    print("Warning: watchdog not installed. Install with: pip install watchdog")


class DropFolderHandler(FileSystemEventHandler):
    """
    Event handler for file system changes.
    
    This class handles file creation and modification events in the watched folders.
    """

    def __init__(self, watcher: "FileSystemWatcher"):
        """
        Initialize the event handler.

        Args:
            watcher: Parent FileSystemWatcher instance
        """
        super().__init__()
        self.watcher = watcher
        self.logger = watcher.logger
        # Track recently processed files to avoid duplicates
        self._recent_files: Dict[str, float] = {}
        self._debounce_seconds = 2.0

    def _should_process(self, file_path: str) -> bool:
        """
        Check if file should be processed (debounce check).

        Args:
            file_path: Path to the file

        Returns:
            True if should process, False if recently processed
        """
        current_time = time.time()
        
        # Check if recently processed
        if file_path in self._recent_files:
            if current_time - self._recent_files[file_path] < self._debounce_seconds:
                return False
        
        self._recent_files[file_path] = current_time
        
        # Clean old entries (older than 1 minute)
        cutoff = current_time - 60
        self._recent_files = {
            path: t for path, t in self._recent_files.items() if t > cutoff
        }
        
        return True

    def on_created(self, event):
        """Handle file creation events."""
        if event.is_directory:
            return
        
        if not self._should_process(event.src_path):
            self.logger.debug(f"Skipping recently processed file: {event.src_path}")
            return
        
        self.logger.info(f"File created: {event.src_path}")
        self.watcher.process_file(Path(event.src_path))

    def on_modified(self, event):
        """Handle file modification events."""
        if event.is_directory:
            return
        
        if not self._should_process(event.src_path):
            return
        
        self.logger.info(f"File modified: {event.src_path}")
        self.watcher.process_file(Path(event.src_path))


class FileSystemWatcher(BaseWatcher):
    """
    File System Watcher - Monitors folders for new files.
    """

    def __init__(
        self,
        vault_path: Optional[str] = None,
        watch_folders: Optional[List[str]] = None,
        check_interval: int = 60,
        log_level: str = "INFO",
    ):
        """
        Initialize the File System Watcher.

        Args:
            vault_path: Path to the Obsidian vault
            watch_folders: List of folders to watch (defaults to Inbox)
            check_interval: Not used (event-driven), kept for API compatibility
            log_level: Logging level
        """
        super().__init__(vault_path, check_interval, log_level)

        # Watch folders
        if watch_folders:
            self.watch_folders = [Path(f) for f in watch_folders]
        else:
            # Default to Inbox folder
            self.watch_folders = [self.inbox_path]

        # File types to process
        self.supported_extensions = {
            ".pdf": "PDF Document",
            ".doc": "Word Document",
            ".docx": "Word Document",
            ".xls": "Excel Spreadsheet",
            ".xlsx": "Excel Spreadsheet",
            ".csv": "CSV File",
            ".txt": "Text File",
            ".md": "Markdown File",
            ".png": "Image",
            ".jpg": "Image",
            ".jpeg": "Image",
            ".gif": "Image",
            ".bmp": "Image",
            ".tiff": "Image",
            ".zip": "Archive",
            ".rar": "Archive",
        }

        # Processing folder
        self.processing_path = self.vault_path / "_Processing"
        self.processing_path.mkdir(parents=True, exist_ok=True)

        # Observer for watchdog
        self.observer = None
        if WATCHDOG_AVAILABLE:
            self.observer = Observer()
            self.handler = DropFolderHandler(self)

        self.logger.info(f"Watching folders: {self.watch_folders}")
        self.logger.info(f"Supported extensions: {list(self.supported_extensions.keys())}")

    def process_file(self, file_path: Path) -> Optional[Path]:
        """
        Process a newly created/modified file.

        Args:
            file_path: Path to the file

        Returns:
            Path to the created action file, or None if failed
        """
        try:
            # Validate file exists
            if not file_path.exists():
                self.logger.warning(f"File no longer exists: {file_path}")
                return None

            # Skip hidden files and temp files
            if file_path.name.startswith(".") or file_path.suffix in [".tmp", ".part"]:
                self.logger.debug(f"Skipping temp/hidden file: {file_path}")
                return None

            # Get file metadata
            stat = file_path.stat()
            file_size = stat.st_size
            created_time = datetime.fromtimestamp(stat.st_ctime).isoformat()
            modified_time = datetime.fromtimestamp(stat.st_mtime).isoformat()

            # Determine file type
            file_type = self.supported_extensions.get(
                file_path.suffix.lower(), "Unknown"
            )

            # Copy file to processing folder
            dest_path = self.processing_path / f"{file_path.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{file_path.suffix}"
            shutil.copy2(file_path, dest_path)
            self.logger.info(f"Copied file to processing: {dest_path}")

            # Create action file
            file_name = f"FILE_{file_path.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            frontmatter = {
                "type": "file_drop",
                "original_name": file_path.name,
                "file_type": file_type,
                "extension": file_path.suffix.lower(),
                "size": file_size,
                "size_human": self._format_size(file_size),
                "created": created_time,
                "modified": modified_time,
                "status": "pending",
            }

            content = f"""## File Dropped for Processing

**Original Name:** {file_path.name}  
**File Type:** {file_type}  
**Size:** {self._format_size(file_size)}  
**Created:** {created_time}

---

**Original Location:** {file_path}  
**Processing Location:** {dest_path}

## Content Summary

[AI to analyze file content and summarize]

## Processing Notes

"""

            # Suggested actions based on file type
            suggested_actions = self._get_suggested_actions(file_path, file_type)

            action_file = self.create_action_file_template(
                file_name=file_name,
                frontmatter=frontmatter,
                content=content,
                suggested_actions=suggested_actions,
            )

            # Log the action
            self.log_action(
                "file_processed",
                {
                    "original_path": str(file_path),
                    "processing_path": str(dest_path),
                    "file_type": file_type,
                    "size": file_size,
                    "action_file": str(action_file),
                },
            )

            return action_file

        except Exception as e:
            self.logger.error(f"Error processing file {file_path}: {e}")
            return None

    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ["B", "KB", "MB", "GB"]:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"

    def _get_suggested_actions(self, file_path: Path, file_type: str) -> List[str]:
        """
        Get suggested actions based on file type.

        Args:
            file_path: Path to the file
            file_type: Detected file type

        Returns:
            List of suggested action strings
        """
        actions = ["Analyze file content"]

        name_lower = file_path.name.lower()

        # Invoice/receipt detection
        if any(kw in name_lower for kw in ["invoice", "receipt", "bill"]):
            actions.insert(0, "Extract invoice/receipt data")
            actions.append("Add to accounting records")
            actions.append("Check if payment required")

        # Contract/agreement detection
        if any(kw in name_lower for kw in ["contract", "agreement", "proposal"]):
            actions.insert(0, "Review contract terms")
            actions.append("Extract key dates and obligations")

        # Bank statement detection
        if any(kw in name_lower for kw in ["statement", "bank", "transaction"]):
            actions.insert(0, "Parse transactions")
            actions.append("Reconcile with accounting records")

        # Image handling
        if "Image" in file_type:
            actions.append("Extract text from image (OCR)")
            actions.append("Categorize image content")

        # Generic actions
        actions.append("Categorize and file appropriately")
        actions.append("Archive original if no longer needed")

        return actions

    def check_for_updates(self) -> List[Any]:
        """
        Not used for file system watcher (event-driven).

        Returns:
            Empty list (file system watcher is event-driven)
        """
        return []

    def create_action_file(self, item: Any) -> Path:
        """
        Not used for file system watcher (uses process_file directly).

        Raises:
            NotImplementedError: This watcher uses process_file instead
        """
        raise NotImplementedError(
            "FileSystemWatcher uses process_file() directly instead of create_action_file()"
        )

    def run(self) -> None:
        """
        Run the file system watcher in a continuous loop.

        Sets up watchdog observers for all watch folders.
        """
        if not WATCHDOG_AVAILABLE:
            self.logger.error("watchdog library not available. Install with: pip install watchdog")
            return

        self.logger.info(f"Starting {self.__class__.__name__}")

        try:
            # Set up observers for all watch folders
            for folder in self.watch_folders:
                if not folder.exists():
                    folder.mkdir(parents=True, exist_ok=True)
                    self.logger.info(f"Created watch folder: {folder}")

                self.observer.schedule(
                    self.handler,
                    str(folder),
                    recursive=False,  # Set to True for recursive watching
                )
                self.logger.info(f"Watching folder: {folder}")

            # Start the observer
            self.observer.start()
            self.logger.info("File system observer started")

            # Keep running until interrupted
            while True:
                time.sleep(1)

        except KeyboardInterrupt:
            self.logger.info(f"{self.__class__.__name__} stopped by user")
            self.observer.stop()
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            self.observer.stop()
            raise
        finally:
            self.observer.join()
            self.logger.info("File system observer stopped")


def main():
    """Main entry point for running the File System Watcher."""
    print("=" * 60)
    print("File System Watcher - Personal AI Employee")
    print("=" * 60)

    if not WATCHDOG_AVAILABLE:
        print("\n⚠️  watchdog library not installed!")
        print("\nTo install:")
        print("  pip install watchdog")
        return

    print("\nStarting File System Watcher...")
    print("Watching: vault/Inbox folder")
    print("Press Ctrl+C to stop\n")

    watcher = FileSystemWatcher(
        check_interval=60  # Not used, but kept for API compatibility
    )
    watcher.run()


if __name__ == "__main__":
    main()
