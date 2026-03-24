"""
Base Watcher - Abstract base class for all watcher scripts.

All watchers (Gmail, WhatsApp, File System) inherit from this base class
which provides common functionality like logging, vault paths, and action file creation.

Usage:
    class GmailWatcher(BaseWatcher):
        def check_for_updates(self) -> list:
            # Implementation here
            pass
        
        def create_action_file(self, item) -> Path:
            # Implementation here
            pass
"""

import logging
import sys
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class BaseWatcher(ABC):
    """
    Abstract base class for all watcher scripts.
    
    Provides common functionality:
    - Vault path management
    - Logging setup
    - Action file creation
    - Error handling
    - Run loop
    """

    def __init__(
        self,
        vault_path: Optional[str] = None,
        check_interval: int = 60,
        log_level: str = "INFO",
    ):
        """
        Initialize the base watcher.

        Args:
            vault_path: Path to the Obsidian vault. Defaults to env VAULT_PATH.
            check_interval: Seconds between checks. Defaults to 60.
            log_level: Logging level. Defaults to INFO.
        """
        # Set up vault paths
        if vault_path:
            self.vault_path = Path(vault_path)
        else:
            # Try to get from environment
            import os
            self.vault_path = Path(
                os.getenv(
                    "VAULT_PATH",
                    "D:/Agentic AI/AI Employee FTE/vault"
                )
            )

        self.check_interval = check_interval
        
        # Define folder paths
        self.inbox_path = self.vault_path / "Inbox"
        self.needs_action_path = self.vault_path / "Needs_Action"
        self.in_progress_path = self.vault_path / "In_Progress"
        self.plans_path = self.vault_path / "Plans"
        self.done_path = self.vault_path / "Done"
        self.logs_path = self.vault_path / "Logs"

        # Set up logging FIRST (before _ensure_directories uses it)
        self.logger = self._setup_logging(log_level)

        # Ensure directories exist
        self._ensure_directories()

        # Track processed items to avoid duplicates
        self.processed_ids: set = set()

        self.logger.info(f"Initialized {self.__class__.__name__}")
        self.logger.info(f"Vault path: {self.vault_path}")

    def _ensure_directories(self) -> None:
        """Create vault directories if they don't exist."""
        directories = [
            self.inbox_path,
            self.needs_action_path,
            self.in_progress_path,
            self.plans_path,
            self.done_path,
            self.logs_path,
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            self.logger.debug(f"Ensured directory exists: {directory}")

    def _setup_logging(self, log_level: str) -> logging.Logger:
        """
        Set up logging with JSON format.

        Args:
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)

        Returns:
            Configured logger instance
        """
        logger = logging.getLogger(self.__class__.__name__)
        logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)

        # Formatter
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        console_handler.setFormatter(formatter)

        # Add handler if not already present
        if not logger.handlers:
            logger.addHandler(console_handler)

        return logger

    def log_action(self, action_type: str, details: Dict[str, Any]) -> None:
        """
        Log an action to the daily log file.

        Args:
            action_type: Type of action (e.g., 'email_received', 'file_processed')
            details: Dictionary of action details
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "watcher": self.__class__.__name__,
            "action_type": action_type,
            **details,
        }

        # Write to daily log file
        log_file = self.logs_path / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        
        try:
            import json
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry) + "\n")
            self.logger.debug(f"Logged action to {log_file}")
        except Exception as e:
            self.logger.error(f"Failed to log action: {e}")

    @abstractmethod
    def check_for_updates(self) -> List[Any]:
        """
        Check for new items to process.

        Returns:
            List of new items (emails, messages, files, etc.)

        Raises:
            NotImplementedError: Must be implemented by subclass
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement check_for_updates()"
        )

    @abstractmethod
    def create_action_file(self, item: Any) -> Path:
        """
        Create an action file in the Needs_Action folder.

        Args:
            item: The item to create an action file for

        Returns:
            Path to the created action file

        Raises:
            NotImplementedError: Must be implemented by subclass
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement create_action_file()"
        )

    def create_action_file_template(
        self,
        file_name: str,
        frontmatter: Dict[str, Any],
        content: str,
        suggested_actions: Optional[List[str]] = None,
    ) -> Path:
        """
        Create a standardized action file with YAML frontmatter.

        Args:
            file_name: Name of the file (without .md extension)
            frontmatter: Dictionary of frontmatter fields
            content: Main content of the file
            suggested_actions: List of suggested action checkboxes

        Returns:
            Path to the created file
        """
        # Build frontmatter YAML
        frontmatter_text = "---\n"
        for key, value in frontmatter.items():
            if isinstance(value, list):
                frontmatter_text += f"{key}:\n"
                for item in value:
                    frontmatter_text += f"  - {item}\n"
            elif isinstance(value, bool):
                frontmatter_text += f"{key}: {str(value).lower()}\n"
            else:
                frontmatter_text += f"{key}: {value}\n"
        frontmatter_text += "---\n\n"

        # Build suggested actions
        actions_text = ""
        if suggested_actions:
            actions_text = "\n## Suggested Actions\n"
            for action in suggested_actions:
                actions_text += f"- [ ] {action}\n"

        # Combine all parts
        full_content = frontmatter_text + content + actions_text

        # Write file
        file_path = self.needs_action_path / f"{file_name}.md"
        file_path.write_text(full_content, encoding="utf-8")

        self.logger.info(f"Created action file: {file_path}")
        self.log_action("action_file_created", {"file_path": str(file_path)})

        return file_path

    def process_all(self) -> int:
        """
        Check for updates and process all new items.

        Returns:
            Number of items processed
        """
        try:
            items = self.check_for_updates()
            self.logger.info(f"Found {len(items)} new items to process")

            processed_count = 0
            for item in items:
                try:
                    self.create_action_file(item)
                    processed_count += 1
                except Exception as e:
                    self.logger.error(f"Failed to process item: {e}")

            return processed_count

        except Exception as e:
            self.logger.error(f"Error in process_all: {e}")
            return 0

    def run(self) -> None:
        """
        Run the watcher in a continuous loop.

        This is the main entry point for running the watcher as a daemon process.
        """
        self.logger.info(f"Starting {self.__class__.__name__}")
        self.logger.info(f"Check interval: {self.check_interval} seconds")

        try:
            while True:
                try:
                    self.process_all()
                except Exception as e:
                    self.logger.error(f"Error processing items: {e}")

                # Wait for next check
                import time
                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info(f"{self.__class__.__name__} stopped by user")
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            raise

    def get_status(self) -> Dict[str, Any]:
        """
        Get the current status of the watcher.

        Returns:
            Dictionary with status information
        """
        return {
            "watcher": self.__class__.__name__,
            "vault_path": str(self.vault_path),
            "check_interval": self.check_interval,
            "processed_count": len(self.processed_ids),
            "status": "running",
        }


if __name__ == "__main__":
    # This is an abstract class - show usage example
    print("BaseWatcher is an abstract base class.")
    print("Create a subclass and implement:")
    print("  - check_for_updates()")
    print("  - create_action_file()")
    print("\nExample:")
    print("  class GmailWatcher(BaseWatcher):")
    print("      def check_for_updates(self):")
    print("          # Your implementation")
    print("          pass")
