"""
Approval Manager - Silver Tier

Manages human-in-the-loop approval workflow for sensitive actions.

Features:
- Creates approval request files
- Monitors Approved/Rejected folders
- Executes approved actions
- Tracks approval history
- Enforces approval rules

Silver Tier Requirements:
- Approval workflow for emails, payments, posts
- Human review before execution
- Audit logging

Usage:
    python src/orchestration/approval_manager.py

With PM2 (production):
    pm2 start src/orchestration/approval_manager.py --interpreter python --name approval_manager
"""

import os
import sys
import shutil
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

# Import utilities
from utils.logger import get_logger, AuditLogger


class ApprovalManager:
    """
    Manages human-in-the-loop approval workflow.
    """

    def __init__(
        self,
        vault_path: Optional[Path] = None,
        check_interval: int = 30,
    ):
        """
        Initialize Approval Manager.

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
            "ApprovalManager",
            log_dir=self.vault_path / "Logs",
        )

        # Audit logger
        self.audit = AuditLogger(logs_path=self.vault_path / "Logs")

        # Folder paths
        self.pending_path = self.vault_path / "Pending_Approval"
        self.approved_path = self.vault_path / "Approved"
        self.rejected_path = self.vault_path / "Rejected"
        self.done_path = self.vault_path / "Done"

        # Ensure folders exist
        for path in [
            self.pending_path,
            self.approved_path,
            self.rejected_path,
            self.done_path,
        ]:
            path.mkdir(parents=True, exist_ok=True)

        # Approval rules
        self.rules = self._load_approval_rules()

        # Expiry tracking
        self.expiry_hours = int(os.getenv("APPROVAL_EXPIRY_HOURS", "24"))

        self.logger.info("Approval Manager initialized")
        self.logger.info(f"Check interval: {check_interval}s")
        self.logger.info(f"Approval expiry: {self.expiry_hours} hours")

    def _load_approval_rules(self) -> Dict[str, Any]:
        """Load approval rules from configuration."""
        return {
            "email": {
                "auto_approve_known_contacts": os.getenv("EMAIL_AUTO_APPROVE_KNOWN", "false").lower() == "true",
                "require_approval_new_contacts": True,
                "require_approval_bulk": True,
                "max_recipients_auto": 5,
            },
            "payment": {
                "auto_approve_under": float(os.getenv("PAYMENT_AUTO_APPROVE_UNDER", "0")),
                "require_approval_over": float(os.getenv("PAYMENT_APPROVAL_THRESHOLD", "100")),
            },
            "social_post": {
                "auto_approve_scheduled": os.getenv("SOCIAL_AUTO_APPROVE_SCHEDULED", "false").lower() == "true",
                "require_approval_replies": True,
            },
        }

    def create_approval_request(
        self,
        action_type: str,
        details: Dict[str, Any],
        source_file: Optional[str] = None,
    ) -> Path:
        """
        Create an approval request file.

        Args:
            action_type: Type of action (email, payment, social_post, etc.)
            details: Action details
            source_file: Original file that triggered this

        Returns:
            Path to created approval file
        """
        timestamp = datetime.now()
        file_name = f"APPROVAL_{action_type.upper()}_{timestamp.strftime('%Y%m%d_%H%M%S')}"
        file_path = self.pending_path / f"{file_name}.md"

        # Calculate expiry
        expiry = timestamp + timedelta(hours=self.expiry_hours)

        # Build frontmatter
        frontmatter = {
            "type": "approval_request",
            "action": action_type,
            "created": timestamp.isoformat(),
            "expires": expiry.isoformat(),
            "status": "pending",
            "source_file": source_file or "",
        }

        # Add action-specific details
        if action_type == "email":
            frontmatter["to"] = details.get("to", "")
            frontmatter["subject"] = details.get("subject", "")
        elif action_type == "payment":
            frontmatter["amount"] = details.get("amount", 0)
            frontmatter["recipient"] = details.get("recipient", "")
        elif action_type == "social_post":
            frontmatter["platform"] = details.get("platform", "")
            frontmatter["scheduled_time"] = details.get("scheduled_time", "")

        # Build content
        content = self._build_approval_content(action_type, details)

        # Combine frontmatter and content
        full_content = "---\n"
        for key, value in frontmatter.items():
            if isinstance(value, list):
                full_content += f"{key}:\n"
                for item in value:
                    full_content += f"  - {item}\n"
            elif isinstance(value, bool):
                full_content += f"{key}: {str(value).lower()}\n"
            else:
                full_content += f"{key}: {value}\n"
        full_content += "---\n\n"
        full_content += content

        # Write file
        file_path.write_text(full_content, encoding="utf-8")

        self.logger.info(f"Created approval request: {file_path.name}")

        # Log to audit
        self.audit.log_action(
            "approval_requested",
            {
                "action_type": action_type,
                "file": file_path.name,
                "details": details,
            },
        )

        return file_path

    def _build_approval_content(self, action_type: str, details: Dict[str, Any]) -> str:
        """Build approval request content based on action type."""
        if action_type == "email":
            return f"""## Email Details

**To:** {details.get('to', 'Unknown')}  
**Subject:** {details.get('subject', 'No Subject')}  
**CC:** {details.get('cc', '')}  
**BCC:** {details.get('bcc', '')}

---

## Email Body

{details.get('body', 'No content')}

---

## Attachments

{self._format_attachments(details.get('attachments', []))}

---

## Risk Assessment

- **New Contact:** {'Yes' if details.get('is_new_contact', False) else 'No'}
- **Bulk Send:** {'Yes' if details.get('is_bulk', False) else 'No'}
- **Recipient Count:** {details.get('recipient_count', 1)}

---

## To Approve

Move this file to the `/Approved` folder

## To Reject

Move this file to the `/Rejected` folder

## To Modify

Edit this file and move to `/Approved`

"""

        elif action_type == "payment":
            return f"""## Payment Details

**Amount:** ${details.get('amount', 0):.2f}  
**Recipient:** {details.get('recipient', 'Unknown')}  
**Bank:** {details.get('bank', 'Unknown')}  
**Reference:** {details.get('reference', '')}

---

## Payment Description

{details.get('description', 'No description')}

---

## Risk Assessment

- **Amount:** ${details.get('amount', 0):.2f}
- **New Recipient:** {'Yes' if details.get('is_new_recipient', False) else 'No'}
- **Recurring:** {'Yes' if details.get('is_recurring', False) else 'No'}

---

## To Approve

Move this file to the `/Approved` folder

## To Reject

Move this file to the `/Rejected` folder

"""

        elif action_type == "social_post":
            return f"""## Post Details

**Platform:** {details.get('platform', 'Unknown')}  
**Scheduled:** {details.get('scheduled_time', 'Immediate')}

---

## Post Content

{details.get('content', 'No content')}

---

## Media

{self._format_attachments(details.get('media', []))}

---

## To Approve

Move this file to the `/Approved` folder

## To Reject

Move this file to the `/Rejected` folder

"""

        else:
            return f"""## Action Details

Type: {action_type}

{self._format_dict(details)}

---

## To Approve

Move this file to the `/Approved` folder

## To Reject

Move this file to the `/Rejected` folder

"""

    def _format_attachments(self, attachments: List[Dict]) -> str:
        """Format attachments list."""
        if not attachments:
            return "No attachments"
        
        result = ""
        for att in attachments:
            if isinstance(att, dict):
                result += f"- 📎 {att.get('filename', 'Unknown')} ({att.get('size', 0)} bytes)\n"
            else:
                result += f"- 📎 {att}\n"
        return result

    def _format_dict(self, data: Dict) -> str:
        """Format dictionary as text."""
        result = ""
        for key, value in data.items():
            result += f"- **{key}:** {value}\n"
        return result

    def check_approved_actions(self) -> List[Path]:
        """Check for approved actions ready to execute."""
        try:
            approved_files = list(self.approved_path.glob("*.md"))
            
            if approved_files:
                self.logger.info(f"Found {len(approved_files)} approved actions")
            
            return approved_files

        except Exception as e:
            self.logger.error(f"Error checking approved actions: {e}")
            return []

    def check_rejected_actions(self) -> List[Path]:
        """Check for rejected actions."""
        try:
            rejected_files = list(self.rejected_path.glob("*.md"))
            
            if rejected_files:
                self.logger.info(f"Found {len(rejected_files)} rejected actions")
            
            return rejected_files

        except Exception as e:
            self.logger.error(f"Error checking rejected actions: {e}")
            return []

    def check_expired_approvals(self) -> List[Path]:
        """Check for expired approval requests."""
        expired = []
        now = datetime.now()

        try:
            pending_files = list(self.pending_path.glob("*.md"))

            for file_path in pending_files:
                try:
                    content = file_path.read_text(encoding="utf-8")
                    
                    # Parse expiry from frontmatter
                    if "expires:" in content:
                        for line in content.split("\n"):
                            if line.startswith("expires:"):
                                expiry_str = line.split(":", 1)[1].strip()
                                try:
                                    expiry = datetime.fromisoformat(expiry_str)
                                    if expiry < now:
                                        expired.append(file_path)
                                        self.logger.warning(
                                            f"Approval expired: {file_path.name}"
                                        )
                                except:
                                    pass
                except Exception as e:
                    self.logger.debug(f"Error checking expiry: {e}")

            return expired

        except Exception as e:
            self.logger.error(f"Error checking expired approvals: {e}")
            return []

    def process_approved_action(self, file_path: Path) -> bool:
        """
        Process an approved action.

        Args:
            file_path: Path to approved file

        Returns:
            True if processed successfully
        """
        try:
            # Read the file
            content = file_path.read_text(encoding="utf-8")
            
            # Extract action type
            action_type = "unknown"
            for line in content.split("\n"):
                if line.startswith("action:"):
                    action_type = line.split(":", 1)[1].strip()
                    break

            self.logger.info(f"Processing approved action: {action_type}")

            # Execute based on action type
            if action_type == "email":
                success = self._execute_email_approval(file_path, content)
            elif action_type == "payment":
                success = self._execute_payment_approval(file_path, content)
            elif action_type == "social_post":
                success = self._execute_social_approval(file_path, content)
            else:
                self.logger.warning(f"Unknown action type: {action_type}")
                success = False

            # Move to Done or back to Pending
            if success:
                dest = self.done_path / file_path.name
                file_path.rename(dest)
                self.logger.info(f"Moved {file_path.name} to Done")

                # Log to audit
                self.audit.log_action(
                    "approval_executed",
                    {
                        "action_type": action_type,
                        "file": file_path.name,
                        "result": "success",
                    },
                )
            else:
                # Move back to pending for manual review
                dest = self.pending_path / file_path.name
                file_path.rename(dest)
                self.logger.warning(f"Moved {file_path.name} back to Pending")

            return success

        except Exception as e:
            self.logger.error(f"Error processing approved action: {e}")
            return False

    def _execute_email_approval(self, file_path: Path, content: str) -> bool:
        """Execute approved email action."""
        self.logger.info("Would send email via Email MCP")
        # In Silver Tier, this would call the Email MCP server
        # For now, just log that approval was granted
        return True

    def _execute_payment_approval(self, file_path: Path, content: str) -> bool:
        """Execute approved payment action."""
        self.logger.info("Would process payment via Payment MCP")
        # In Gold Tier, this would call Odoo MCP or Browser MCP
        return True

    def _execute_social_approval(self, file_path: Path, content: str) -> bool:
        """Execute approved social post action."""
        self.logger.info("Would post to social media via Social MCP")
        # In Silver/Gold Tier, this would call LinkedIn MCP
        return True

    def process_rejected_action(self, file_path: Path) -> None:
        """Process a rejected action."""
        try:
            # Move to Done with rejected status
            dest = self.done_path / f"REJECTED_{file_path.name}"
            file_path.rename(dest)
            
            self.logger.info(f"Moved rejected {file_path.name} to Done")

            # Log to audit
            self.audit.log_action(
                "approval_rejected",
                {
                    "file": file_path.name,
                    "result": "rejected",
                },
            )

        except Exception as e:
            self.logger.error(f"Error processing rejected action: {e}")

    def process_expired_approval(self, file_path: Path) -> None:
        """Process an expired approval request."""
        try:
            # Add expiry notice to file
            content = file_path.read_text(encoding="utf-8")
            content += f"\n\n---\n\n**EXPIRED:** {datetime.now().isoformat()}\n\nThis approval request expired without action."
            file_path.write_text(content, encoding="utf-8")

            # Move to Done
            dest = self.done_path / f"EXPIRED_{file_path.name}"
            file_path.rename(dest)

            self.logger.warning(f"Moved expired {file_path.name} to Done")

        except Exception as e:
            self.logger.error(f"Error processing expired approval: {e}")

    def get_pending_count(self) -> int:
        """Get count of pending approvals."""
        return len(list(self.pending_path.glob("*.md")))

    def get_status(self) -> Dict[str, Any]:
        """Get current status of approval manager."""
        return {
            "pending": self.get_pending_count(),
            "approved": len(list(self.approved_path.glob("*.md"))),
            "rejected": len(list(self.rejected_path.glob("*.md"))),
            "done": len(list(self.done_path.glob("*.md"))),
        }

    def run(self) -> None:
        """Main approval manager loop."""
        self.logger.info("Starting Approval Manager main loop")

        try:
            while True:
                try:
                    # Check approved actions
                    approved_files = self.check_approved_actions()
                    for file_path in approved_files:
                        self.process_approved_action(file_path)

                    # Check rejected actions
                    rejected_files = self.check_rejected_actions()
                    for file_path in rejected_files:
                        self.process_rejected_action(file_path)

                    # Check expired approvals
                    expired_files = self.check_expired_approvals()
                    for file_path in expired_files:
                        self.process_expired_approval(file_path)

                    # Log status periodically
                    status = self.get_status()
                    self.logger.debug(f"Approval status: {status}")

                    # Wait for next check
                    time.sleep(self.check_interval)

                except KeyboardInterrupt:
                    self.logger.info("Approval Manager stopped by user")
                    break
                except Exception as e:
                    self.logger.error(f"Error in main loop: {e}")
                    time.sleep(self.check_interval)

        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            raise


def main():
    """Main entry point."""
    print("=" * 60)
    print("Approval Manager - Silver Tier")
    print("=" * 60)

    check_interval = int(os.getenv("APPROVAL_CHECK_INTERVAL", "30"))

    print(f"\nStarting Approval Manager...")
    print(f"Check interval: {check_interval}s")
    print("Press Ctrl+C to stop\n")

    manager = ApprovalManager(check_interval=check_interval)
    manager.run()


if __name__ == "__main__":
    main()
