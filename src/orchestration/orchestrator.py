"""
Orchestrator - Master process for Personal AI Employee.

Coordinates all components:
- Manages watcher processes
- Triggers Claude Code for reasoning
- Monitors approval folders
- Executes MCP server actions
- Updates Dashboard.md

Usage:
    python src/orchestration/orchestrator.py

Or with PM2 (production):
    pm2 start src/orchestration/orchestrator.py --interpreter python --name orchestrator
"""

import os
import sys
import time
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

# Import utilities
from utils.logger import get_logger, AuditLogger
from utils.security import check_security_on_startup


class Orchestrator:
    """
    Main orchestrator for Personal AI Employee.
    """

    def __init__(
        self,
        vault_path: Optional[Path] = None,
        check_interval: int = 30,
    ):
        """
        Initialize the orchestrator.

        Args:
            vault_path: Path to Obsidian vault
            check_interval: Seconds between checks
        """
        # Vault path
        if vault_path:
            self.vault_path = Path(vault_path)
        else:
            self.vault_path = Path(
                os.getenv("VAULT_PATH", "D:/Agentic AI/AI Employee FTE/vault")
            )

        self.check_interval = check_interval

        # Set up logging
        self.logger = get_logger(
            "Orchestrator",
            log_dir=self.vault_path / "Logs",
        )

        # Audit logger
        self.audit = AuditLogger(logs_path=self.vault_path / "Logs")

        # Folder paths
        self.needs_action_path = self.vault_path / "Needs_Action"
        self.in_progress_path = self.vault_path / "In_Progress"
        self.plans_path = self.vault_path / "Plans"
        self.pending_approval_path = self.vault_path / "Pending_Approval"
        self.approved_path = self.vault_path / "Approved"
        self.rejected_path = self.vault_path / "Rejected"
        self.done_path = self.vault_path / "Done"

        # Ensure folders exist
        for path in [
            self.needs_action_path,
            self.in_progress_path,
            self.plans_path,
            self.pending_approval_path,
            self.approved_path,
            self.rejected_path,
            self.done_path,
        ]:
            path.mkdir(parents=True, exist_ok=True)

        # Process tracking
        self.watcher_processes: Dict[str, subprocess.Popen] = {}

        self.logger.info(f"Orchestrator initialized with vault: {self.vault_path}")

    def check_needs_action(self) -> List[Path]:
        """
        Check for new items in Needs_Action folder.

        Returns:
            List of new action files
        """
        try:
            action_files = list(self.needs_action_path.glob("*.md"))
            
            if action_files:
                self.logger.info(f"Found {len(action_files)} items in Needs_Action")
            
            return action_files

        except Exception as e:
            self.logger.error(f"Error checking Needs_Action: {e}")
            return []

    def check_approved_actions(self) -> List[Path]:
        """
        Check for approved actions ready to execute.

        Returns:
            List of approved action files
        """
        try:
            approved_files = list(self.approved_path.glob("*.md"))
            
            if approved_files:
                self.logger.info(f"Found {len(approved_files)} approved actions")
            
            return approved_files

        except Exception as e:
            self.logger.error(f"Error checking Approved: {e}")
            return []

    def process_approved_action(self, file_path: Path) -> bool:
        """
        Process an approved action file.

        Args:
            file_path: Path to approved action file

        Returns:
            True if processed successfully
        """
        try:
            # Read the file to determine action type
            content = file_path.read_text(encoding="utf-8")

            # Extract action type from frontmatter or filename
            action_type = self._extract_action_type(content, file_path.name)

            self.logger.info(f"Processing approved action: {action_type}")

            # Execute based on action type
            if action_type == "email":
                # Would call Email MCP here
                self.logger.info("Email action detected - would call Email MCP")
                # For now, just log and move to Done
                self._move_to_done(file_path)
                return True

            elif action_type == "social":
                # Would call Social MCP here
                self.logger.info("Social media action detected - would call Social MCP")
                self._move_to_done(file_path)
                return True

            elif action_type == "payment":
                # Would call Odoo MCP or Browser MCP here
                self.logger.info("Payment action detected - would call Payment MCP")
                self._move_to_done(file_path)
                return True

            else:
                # Generic action - log and move to Done
                self.logger.info(f"Generic action: {action_type}")
                self._move_to_done(file_path)
                return True

        except Exception as e:
            self.logger.error(f"Error processing approved action: {e}")
            return False

    def _extract_action_type(self, content: str, filename: str) -> str:
        """Extract action type from file content or name."""
        filename_lower = filename.lower()

        if "email" in filename_lower:
            return "email"
        elif "social" in filename_lower or "linkedin" in filename_lower:
            return "social"
        elif "payment" in filename_lower or "invoice" in filename_lower:
            return "payment"
        elif "whatsapp" in filename_lower:
            return "whatsapp"
        elif "file" in filename_lower:
            return "file"
        else:
            return "generic"

    def _move_to_done(self, file_path: Path) -> None:
        """Move file to Done folder."""
        try:
            dest = self.done_path / file_path.name
            file_path.rename(dest)
            self.logger.info(f"Moved {file_path.name} to Done")

            # Log to audit
            self.audit.log_action(
                "action_completed",
                {"file": file_path.name, "destination": str(dest)},
            )

        except Exception as e:
            self.logger.error(f"Failed to move file to Done: {e}")

    def trigger_claude_processing(self, action_files: List[Path]) -> None:
        """
        Trigger Claude Code to process action files.

        Args:
            action_files: List of action files to process
        """
        if not action_files:
            return

        self.logger.info(f"Triggering Claude Code for {len(action_files)} files")

        # In a real implementation, this would:
        # 1. Create a state file for Ralph Wiggum loop
        # 2. Call Claude Code with appropriate prompt
        # 3. Wait for processing to complete

        # For now, just log that we would trigger Claude
        for file_path in action_files:
            self.logger.info(f"Would process: {file_path.name}")

            # Move to In_Progress
            try:
                dest = self.in_progress_path / file_path.name
                file_path.rename(dest)
                self.logger.info(f"Moved {file_path.name} to In_Progress")
            except Exception as e:
                self.logger.error(f"Failed to move file: {e}")

    def update_dashboard(self) -> None:
        """Update Dashboard.md with current status."""
        try:
            dashboard_path = self.vault_path / "Dashboard.md"

            if not dashboard_path.exists():
                self.logger.warning("Dashboard.md not found")
                return

            # Count items in each folder
            counts = {
                "needs_action": len(list(self.needs_action_path.glob("*.md"))),
                "in_progress": len(list(self.in_progress_path.glob("*.md"))),
                "pending_approval": len(list(self.pending_approval_path.glob("*.md"))),
                "approved": len(list(self.approved_path.glob("*.md"))),
                "done": len(list(self.done_path.glob("*.md"))),
            }

            # Read current dashboard
            content = dashboard_path.read_text(encoding="utf-8")

            # Update status section (simple string replacement)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Add update note
            update_note = f"\n*Last updated: {timestamp}*\n"
            update_note += f"\n## Current Queue Status\n"
            update_note += f"- Needs Action: {counts['needs_action']}\n"
            update_note += f"- In Progress: {counts['in_progress']}\n"
            update_note += f"- Pending Approval: {counts['pending_approval']}\n"
            update_note += f"- Approved: {counts['approved']}\n"
            update_note += f"- Done: {counts['done']}\n"

            # Append to dashboard (in real implementation, would update specific sections)
            if "## Current Queue Status" not in content:
                content += update_note
                dashboard_path.write_text(content, encoding="utf-8")

            self.logger.debug("Dashboard updated")

        except Exception as e:
            self.logger.error(f"Error updating dashboard: {e}")

    def start_watchers(self) -> None:
        """Start watcher processes."""
        self.logger.info("Starting watcher processes...")

        # In a real implementation, this would start:
        # - Gmail Watcher
        # - File System Watcher
        # - WhatsApp Watcher (if configured)

        # For now, just log that we would start them
        self.logger.info("Watcher processes would start here")

    def run(self) -> None:
        """
        Run the orchestrator main loop.
        """
        self.logger.info("Starting Orchestrator main loop")
        self.logger.info(f"Check interval: {self.check_interval} seconds")

        # Security check on startup
        if not check_security_on_startup():
            self.logger.error("Security check failed, aborting startup")
            return

        # Start watchers
        self.start_watchers()

        try:
            while True:
                try:
                    # Check for new items in Needs_Action
                    action_files = self.check_needs_action()
                    if action_files:
                        self.trigger_claude_processing(action_files)

                    # Check for approved actions
                    approved_files = self.check_approved_actions()
                    for file_path in approved_files:
                        self.process_approved_action(file_path)

                    # Update dashboard
                    self.update_dashboard()

                    # Wait for next check
                    time.sleep(self.check_interval)

                except KeyboardInterrupt:
                    self.logger.info("Orchestrator stopped by user")
                    break
                except Exception as e:
                    self.logger.error(f"Error in main loop: {e}")
                    time.sleep(self.check_interval)

        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            raise
        finally:
            # Clean up watcher processes
            self.stop_watchers()

    def stop_watchers(self) -> None:
        """Stop all watcher processes."""
        self.logger.info("Stopping watcher processes...")

        for name, process in self.watcher_processes.items():
            try:
                process.terminate()
                self.logger.info(f"Stopped {name}")
            except Exception as e:
                self.logger.error(f"Error stopping {name}: {e}")


def main():
    """Main entry point."""
    print("=" * 60)
    print("Personal AI Employee - Orchestrator")
    print("=" * 60)

    # Get check interval from environment
    check_interval = int(os.getenv("ORCHESTRATOR_CHECK_INTERVAL", "30"))

    print(f"\nStarting Orchestrator...")
    print(f"Vault: {os.getenv('VAULT_PATH', 'default')}")
    print(f"Check interval: {check_interval}s")
    print("Press Ctrl+C to stop\n")

    orchestrator = Orchestrator(check_interval=check_interval)
    orchestrator.run()


if __name__ == "__main__":
    main()
