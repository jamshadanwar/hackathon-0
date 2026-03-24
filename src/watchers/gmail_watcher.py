"""
Gmail Watcher - Silver Tier (Production Ready)

Monitors Gmail for unread/important emails and creates action files.

Features:
- OAuth2 authentication with token refresh
- Polls Gmail API every 2 minutes (configurable)
- Filters for unread + important messages
- Keyword detection for urgency
- Creates structured action files
- Tracks processed message IDs
- Logs all actions for audit trail
- Supports dry-run mode for testing

Silver Tier Requirements:
- Gmail API credentials (see docs/GMAIL_SETUP.md)
- OAuth2 token stored securely
- Automatic token refresh

Usage:
    python src/watchers/gmail_watcher.py

First-time authentication:
    python src/watchers/gmail_watcher.py --auth

With PM2 (production):
    pm2 start src/watchers/gmail_watcher.py --interpreter python --name gmail_watcher
"""

import os
import sys
import pickle
import base64
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from email import message_from_bytes
from email.utils import parsedate_to_datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

# Import base class
from watchers.base_watcher import BaseWatcher


class GmailWatcher(BaseWatcher):
    """
    Gmail Watcher - Silver Tier (Production Ready)
    """

    def __init__(
        self,
        vault_path: Optional[str] = None,
        check_interval: int = 120,
        log_level: str = "INFO",
        dry_run: bool = False,
    ):
        """
        Initialize the Gmail Watcher.

        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between Gmail checks (default: 120)
            log_level: Logging level
            dry_run: If True, don't mark emails as read (for testing)
        """
        super().__init__(vault_path, check_interval, log_level)

        # Gmail API configuration
        self.credentials_path = os.getenv("GMAIL_CREDENTIALS_PATH", "")
        self.token_path = os.getenv("GMAIL_TOKEN_PATH", str(self.vault_path / ".gmail_token.json"))
        self.scopes = [
            "https://www.googleapis.com/auth/gmail.readonly",
            "https://www.googleapis.com/auth/gmail.modify",
        ]

        # Keywords for urgency detection
        self.urgent_keywords = [
            keyword.strip().lower()
            for keyword in os.getenv("URGENT_KEYWORDS", "urgent,asap,invoice,payment,help,pricing,interested").split(",")
        ]

        # Dry run mode
        self.dry_run = dry_run or os.getenv("DRY_RUN", "false").lower() == "true"

        # Initialize Gmail service
        self.service = None
        self._initialize_service()

        self.logger.info(f"Gmail Watcher initialized (dry_run={self.dry_run})")
        self.logger.info(f"Keywords: {self.urgent_keywords}")

    def _initialize_service(self) -> bool:
        """Initialize the Gmail API service."""
        try:
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
            from google.auth.transport.requests import Request

            creds = None

            # Load existing token
            token_file = Path(self.token_path)
            if token_file.exists():
                try:
                    with open(token_file, "rb") as token:
                        creds = pickle.load(token)
                    self.logger.info("Loaded existing Gmail token")
                except Exception as e:
                    self.logger.warning(f"Failed to load token: {e}")

            # Refresh or get new credentials
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    self.logger.info("Refreshing expired token...")
                    try:
                        creds.refresh(Request())
                        # Save refreshed token
                        with open(token_file, "wb") as token:
                            pickle.dump(creds, token)
                        self.logger.info("Token refreshed successfully")
                    except Exception as e:
                        self.logger.error(f"Token refresh failed: {e}")
                        return False
                else:
                    self.logger.warning("Gmail authentication required")
                    self.logger.warning("Run: python src/watchers/gmail_watcher.py --auth")
                    return False

            # Build the Gmail service
            self.service = build("gmail", "v1", credentials=creds)
            self.logger.info("Gmail API service initialized successfully")
            return True

        except FileNotFoundError:
            self.logger.warning(f"Credentials file not found: {self.credentials_path}")
            return False
        except Exception as e:
            self.logger.error(f"Failed to initialize Gmail API: {e}")
            return False

    def authenticate(self) -> bool:
        """
        Run interactive OAuth flow for Gmail API.

        Returns:
            True if authentication successful
        """
        try:
            from google_auth_oauthlib.flow import InstalledAppFlow
            import pickle

            # Check credentials file exists
            creds_path = Path(self.credentials_path)
            if not creds_path.exists():
                self.logger.error(f"Credentials file not found: {creds_path}")
                self.logger.error("Download from: https://console.cloud.google.com/apis/credentials")
                return False

            self.logger.info("Starting Gmail OAuth authentication...")
            self.logger.info(f"Credentials: {creds_path}")
            self.logger.info(f"Scopes: {self.scopes}")

            flow = InstalledAppFlow.from_client_secrets_file(
                str(creds_path), self.scopes
            )

            # Run local server for OAuth flow
            print("\n" + "="*60)
            print("GMAIL AUTHENTICATION")
            print("="*60)
            print("\n1. Your browser will open")
            print("2. Sign in to your Google account")
            print("3. Grant permissions to the app")
            print("4. You'll be redirected to localhost:8080")
            print("5. Authentication will complete automatically")
            print("\nIf browser doesn't open, copy the URL and paste in browser manually.")
            print("="*60)
            print("\nOpening browser...")

            creds = flow.run_local_server(
                port=8080,
                open_browser=True,
                success_message="Authentication successful! You can close this window.",
            )

            # Save credentials
            token_file = Path(self.token_path)
            token_file.parent.mkdir(parents=True, exist_ok=True)
            with open(token_file, "wb") as token:
                pickle.dump(creds, token)

            self.logger.info(f"Token saved to: {token_file}")
            self.logger.info("✓ Gmail authentication successful!")

            # Initialize service with new credentials
            return self._initialize_service()

        except Exception as e:
            self.logger.error(f"Authentication failed: {e}")
            return False

    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check Gmail for new unread/important messages.

        Returns:
            List of message dictionaries
        """
        if not self.service:
            self.logger.warning("Gmail service not initialized, skipping check")
            return []

        try:
            # Search for unread, important messages
            results = (
                self.service.users()
                .messages()
                .list(
                    userId="me",
                    q="is:unread is:important",
                    maxResults=10,
                )
                .execute()
            )

            messages = results.get("messages", [])
            self.logger.info(f"Found {len(messages)} unread important messages")

            # Filter out already processed
            new_messages = [
                msg for msg in messages if msg["id"] not in self.processed_ids
            ]

            if new_messages:
                self.logger.info(f"{len(new_messages)} new messages to process")

            return new_messages

        except Exception as e:
            self.logger.error(f"Error checking Gmail: {e}")
            return []

    def _get_message_details(self, message_id: str) -> Dict[str, Any]:
        """
        Get full message details from Gmail API.

        Args:
            message_id: Gmail message ID

        Returns:
            Dictionary with message details
        """
        if not self.service:
            return {}

        try:
            message = (
                self.service.users()
                .messages()
                .get(userId="me", id=message_id, format="full")
                .execute()
            )

            # Extract headers
            headers = message.get("payload", {}).get("headers", [])
            header_dict = {}
            for header in headers:
                header_dict[header["name"]] = header["value"]

            # Get body
            body = self._extract_body(message)

            # Get attachments info
            attachments = self._get_attachments_info(message)

            # Determine priority based on keywords
            subject = header_dict.get("Subject", "").lower()
            from_email = header_dict.get("From", "").lower()
            body_preview = body[:200].lower() if body else ""
            
            priority = "high" if any(
                keyword in subject or keyword in from_email or keyword in body_preview
                for keyword in self.urgent_keywords
            ) else "normal"

            # Parse date
            date_str = header_dict.get("Date", "")
            try:
                date_obj = parsedate_to_datetime(date_str)
                date_iso = date_obj.isoformat()
            except:
                date_iso = datetime.now().isoformat()

            return {
                "id": message_id,
                "from": header_dict.get("From", "Unknown"),
                "to": header_dict.get("To", ""),
                "subject": header_dict.get("Subject", "No Subject"),
                "date": date_str,
                "date_iso": date_iso,
                "snippet": message.get("snippet", ""),
                "body": body,
                "priority": priority,
                "timestamp": datetime.now().isoformat(),
                "attachments": attachments,
                "labels": message.get("labelIds", []),
            }

        except Exception as e:
            self.logger.error(f"Error getting message details: {e}")
            return {}

    def _extract_body(self, message: Dict) -> str:
        """Extract plain text body from message."""
        try:
            parts = message.get("payload", {}).get("parts", [])
            
            # Try to find plain text part
            for part in parts:
                if part.get("mimeType") == "text/plain":
                    data = part.get("body", {}).get("data", "")
                    if data:
                        return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")
            
            # If no plain text, try HTML
            for part in parts:
                if part.get("mimeType") == "text/html":
                    data = part.get("body", {}).get("data", "")
                    if data:
                        html = base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")
                        # Simple HTML to text conversion
                        return html.replace("<br>", "\n").replace("<p>", "\n")
            
            # Fallback to snippet
            return message.get("snippet", "")
            
        except Exception as e:
            self.logger.error(f"Error extracting body: {e}")
            return ""

    def _get_attachments_info(self, message: Dict) -> List[Dict]:
        """Get attachment information from message."""
        attachments = []
        try:
            parts = message.get("payload", {}).get("parts", [])
            for part in parts:
                if part.get("body", {}).get("attachmentId"):
                    attachments.append({
                        "filename": part.get("filename", "unknown"),
                        "size": part.get("body", {}).get("size", 0),
                        "attachment_id": part.get("body", {}).get("attachmentId"),
                    })
        except Exception as e:
            self.logger.error(f"Error getting attachments: {e}")
        return attachments

    def create_action_file(self, item: Dict[str, Any]) -> Path:
        """
        Create an action file for a Gmail message.

        Args:
            item: Message dictionary from check_for_updates()

        Returns:
            Path to the created action file
        """
        # Get full message details
        message_details = self._get_message_details(item["id"])

        if not message_details:
            self.logger.warning(f"Could not get details for message {item['id']}")
            return None

        # Create file name
        safe_subject = "".join(
            c for c in message_details["subject"][:30]
            if c.isalnum() or c in " -_"
        ).strip()
        file_name = f"EMAIL_{item['id']}_{safe_subject}"

        # Create frontmatter
        frontmatter = {
            "type": "email",
            "from": message_details["from"],
            "to": message_details["to"],
            "subject": message_details["subject"],
            "received": message_details["timestamp"],
            "date": message_details["date"],
            "priority": message_details["priority"],
            "status": "pending",
            "gmail_id": item["id"],
        }

        # Add attachments info if present
        if message_details.get("attachments"):
            frontmatter["has_attachments"] = True
            frontmatter["attachment_count"] = len(message_details["attachments"])

        # Create content
        content = f"""## Email Content

**From:** {message_details['from']}  
**To:** {message_details['to']}  
**Date:** {message_details['date']}  
**Priority:** {message_details['priority']}

---

{message_details['body'] or message_details['snippet']}

---

## Processing Notes

"""

        # Add attachments section if present
        if message_details.get("attachments"):
            content += "\n## Attachments\n\n"
            for att in message_details["attachments"]:
                content += f"- 📎 {att['filename']} ({att['size']} bytes)\n"
            content += "\n"

        # Suggested actions based on content
        suggested_actions = self._get_suggested_actions(message_details)

        # Create the action file
        file_path = self.create_action_file_template(
            file_name=file_name,
            frontmatter=frontmatter,
            content=content,
            suggested_actions=suggested_actions,
        )

        # Mark as processed
        self.processed_ids.add(item["id"])

        # Mark as read if not in dry run mode
        if not self.dry_run:
            self.mark_as_read(item["id"])

        # Log the action
        self.log_action(
            "email_processed",
            {
                "gmail_id": item["id"],
                "from": message_details["from"],
                "subject": message_details["subject"],
                "priority": message_details["priority"],
                "file_path": str(file_path),
                "dry_run": self.dry_run,
            },
        )

        return file_path

    def _get_suggested_actions(self, message_details: Dict[str, Any]) -> List[str]:
        """Get suggested actions based on message content."""
        actions = []
        subject_lower = message_details["subject"].lower()
        body_lower = (message_details.get("body", "") or "").lower()
        full_content = subject_lower + " " + body_lower

        # Invoice detection
        if "invoice" in full_content or "billing" in full_content:
            actions.extend([
                "Generate invoice response",
                "Review payment terms",
                "Forward to accounting",
            ])

        # Payment detection
        if "payment" in full_content or "pay" in full_content:
            actions.extend([
                "Review payment request",
                "Verify amount and recipient",
                "Process payment or create approval",
            ])

        # Urgent detection
        if any(kw in full_content for kw in ["urgent", "asap", "immediately"]):
            actions.insert(0, "⚠️ HANDLE AS HIGH PRIORITY")

        # Meeting detection
        if "meeting" in full_content or "schedule" in full_content:
            actions.extend([
                "Check calendar availability",
                "Respond with available times",
                "Create calendar event",
            ])

        # Default actions
        if not actions:
            actions = ["Reply to sender", "Archive after processing"]

        # Always add archive
        actions.append("Archive after processing")

        return actions

    def mark_as_read(self, message_id: str) -> bool:
        """
        Mark a Gmail message as read.

        Args:
            message_id: Gmail message ID

        Returns:
            True if successful
        """
        if not self.service:
            return False

        if self.dry_run:
            self.logger.info(f"[DRY RUN] Would mark {message_id} as read")
            return True

        try:
            (
                self.service.users()
                .messages()
                .modify(userId="me", id=message_id, body={"removeLabelIds": ["UNREAD"]})
                .execute()
            )
            self.logger.debug(f"Marked message {message_id} as read")
            return True
        except Exception as e:
            self.logger.error(f"Failed to mark message as read: {e}")
            return False

    def get_status(self) -> Dict[str, Any]:
        """Get the current status of the watcher."""
        status = super().get_status()
        status.update({
            "dry_run": self.dry_run,
            "credentials_configured": bool(self.credentials_path),
            "token_exists": Path(self.token_path).exists(),
            "service_initialized": bool(self.service),
            "urgent_keywords": self.urgent_keywords,
        })
        return status


def main():
    """Main entry point for running the Gmail Watcher."""
    print("=" * 60)
    print("Gmail Watcher - Silver Tier")
    print("=" * 60)

    # Check for --auth flag
    if len(sys.argv) > 1 and sys.argv[1] == "--auth":
        print("\n🔐 Starting Gmail authentication flow...\n")
        watcher = GmailWatcher()
        success = watcher.authenticate()
        if success:
            print("\n✅ Authentication successful! You can now run the watcher.")
        else:
            print("\n❌ Authentication failed. Check logs for details.")
        return

    # Check for --dry-run flag
    dry_run = len(sys.argv) > 1 and sys.argv[1] == "--dry-run"

    # Check if credentials are configured
    if not os.getenv("GMAIL_CREDENTIALS_PATH"):
        print("\n⚠️  Gmail credentials not configured!")
        print("\nTo set up Gmail Watcher:")
        print("1. Copy .env.example to .env")
        print("2. Get Gmail API credentials from Google Cloud Console")
        print("   See: docs/GMAIL_SETUP.md for detailed guide")
        print("3. Set GMAIL_CREDENTIALS_PATH in .env")
        print("4. Run: python src/watchers/gmail_watcher.py --auth")
        return

    # Run the watcher
    mode = "DRY RUN" if dry_run else "LIVE"
    print(f"\nStarting Gmail Watcher ({mode} mode)...")
    print("Press Ctrl+C to stop\n")

    watcher = GmailWatcher(
        check_interval=int(os.getenv("GMAIL_CHECK_INTERVAL", "120")),
        dry_run=dry_run,
    )
    
    if watcher.service:
        watcher.run()
    else:
        print("\n❌ Gmail service not initialized.")
        print("Run: python src/watchers/gmail_watcher.py --auth")


if __name__ == "__main__":
    main()
