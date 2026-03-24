"""
WhatsApp Watcher - Silver Tier

Monitors WhatsApp Web for messages containing keywords.

Features:
- Playwright-based WhatsApp Web automation
- Keyword detection (urgent, invoice, payment, etc.)
- Session persistence (stay logged in)
- Creates action files in Needs_Action/
- Runs continuously in background

Silver Tier Requirements:
- Playwright installed
- WhatsApp Web session
- Chromium browser

Usage:
    python src/watchers/whatsapp_watcher.py

First-time setup:
    playwright install
    python src/watchers/whatsapp_watcher.py --login

With PM2 (production):
    pm2 start src/watchers/whatsapp_watcher.py --interpreter python --name whatsapp_watcher

Note: Be aware of WhatsApp's terms of service. Consider using WhatsApp Business API for production.
"""

import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

# Import base class
from watchers.base_watcher import BaseWatcher


class WhatsAppWatcher(BaseWatcher):
    """
    WhatsApp Watcher - Silver Tier (Playwright-based)
    """

    def __init__(
        self,
        vault_path: Optional[str] = None,
        check_interval: int = 30,
        log_level: str = "INFO",
        headless: bool = True,
    ):
        """
        Initialize the WhatsApp Watcher.

        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between checks (default: 30)
            log_level: Logging level
            headless: Run browser in headless mode (default: True)
        """
        super().__init__(vault_path, check_interval, log_level)

        # Session configuration
        self.session_path = os.getenv(
            "WHATSAPP_SESSION_PATH",
            str(self.vault_path / ".whatsapp_session")
        )

        # Keywords for detection
        self.keywords = [
            keyword.strip().lower()
            for keyword in os.getenv("URGENT_KEYWORDS", "urgent,asap,invoice,payment,help,pricing,interested").split(",")
        ]

        # Browser configuration
        self.headless = headless

        # Playwright browser context
        self.browser = None
        self.page = None

        # Processed messages tracking
        self.processed_chats: Dict[str, str] = {}  # chat_id -> last_message

        self.logger.info(f"WhatsApp Watcher initialized (headless={headless})")
        self.logger.info(f"Keywords: {self.keywords}")
        self.logger.info(f"Session path: {self.session_path}")

    def _initialize_browser(self) -> bool:
        """Initialize Playwright browser with WhatsApp Web session."""
        try:
            from playwright.sync_api import sync_playwright

            self.logger.info("Starting Playwright browser...")

            # Start Playwright
            self.playwright = sync_playwright().start()

            # Launch Chromium with persistent context (for session storage)
            session_dir = Path(self.session_path)
            session_dir.mkdir(parents=True, exist_ok=True)

            self.browser = self.playwright.chromium.launch_persistent_context(
                user_data_dir=str(session_dir),
                headless=self.headless,
                args=[
                    "--disable-gpu",
                    "--disable-dev-shm-usage",
                    "--disable-setuid-sandbox",
                    "--no-sandbox",
                ],
            )

            # Get or create page
            if len(self.browser.pages) > 0:
                self.page = self.browser.pages[0]
            else:
                self.page = self.browser.new_page()

            # Navigate to WhatsApp Web
            self.logger.info("Navigating to WhatsApp Web...")
            self.page.goto("https://web.whatsapp.com", wait_until="networkidle")

            # Wait for chat list (indicates login)
            try:
                self.page.wait_for_selector('[data-testid="chat-list"]', timeout=30000)
                self.logger.info("✓ WhatsApp Web loaded (session active)")
                return True
            except Exception:
                self.logger.warning("WhatsApp Web not loaded - may need to scan QR code")
                self.logger.info("Scan QR code with WhatsApp on your phone")
                self.logger.info("Waiting 60 seconds for authentication...")

                # Wait for chat list to appear (user scans QR)
                try:
                    self.page.wait_for_selector('[data-testid="chat-list"]', timeout=60000)
                    self.logger.info("✓ QR code scanned - WhatsApp Web authenticated")
                    return True
                except Exception:
                    self.logger.error("QR code not scanned within timeout")
                    return False

        except Exception as e:
            self.logger.error(f"Failed to initialize browser: {e}")
            return False

    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check WhatsApp for new messages with keywords.

        Returns:
            List of message dictionaries
        """
        if not self.page:
            if not self._initialize_browser():
                return []

        try:
            # Wait for chat list
            self.page.wait_for_selector('[data-testid="chat-list"]', timeout=5000)

            # Find all chat items
            chat_items = self.page.query_selector_all('[data-testid="chat-list"] > div')

            messages = []

            for chat in chat_items:
                try:
                    # Get chat name
                    name_elem = chat.query_selector('[data-testid="chat-info"]')
                    chat_name = name_elem.inner_text() if name_elem else "Unknown"

                    # Get last message
                    msg_elem = chat.query_selector('[data-testid="message"]')
                    if not msg_elem:
                        continue

                    last_message = msg_elem.inner_text().strip()
                    if not last_message:
                        continue

                    # Check if message contains keywords
                    message_lower = last_message.lower()
                    matched_keywords = [kw for kw in self.keywords if kw in message_lower]

                    if matched_keywords:
                        # Check if this is a new message (not already processed)
                        chat_key = f"{chat_name}:{last_message[:50]}"
                        if chat_key not in self.processed_chats:
                            messages.append({
                                "chat_name": chat_name,
                                "last_message": last_message,
                                "matched_keywords": matched_keywords,
                                "timestamp": datetime.now().isoformat(),
                                "chat_element": chat,
                            })
                            self.processed_chats[chat_key] = last_message

                            # Keep only last 100 messages in memory
                            if len(self.processed_chats) > 100:
                                self.processed_chats = dict(list(self.processed_chats.items())[-100:])

                except Exception as e:
                    self.logger.debug(f"Error processing chat: {e}")
                    continue

            if messages:
                self.logger.info(f"Found {len(messages)} messages with keywords")

            return messages

        except Exception as e:
            self.logger.error(f"Error checking WhatsApp: {e}")
            # Try to reinitialize
            self._initialize_browser()
            return []

    def create_action_file(self, item: Dict[str, Any]) -> Path:
        """
        Create an action file for a WhatsApp message.

        Args:
            item: Message dictionary

        Returns:
            Path to the created action file
        """
        # Create file name
        safe_name = "".join(
            c for c in item["chat_name"][:20]
            if c.isalnum() or c in " -_"
        ).strip().replace(" ", "_")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"WHATSAPP_{safe_name}_{timestamp}"

        # Create frontmatter
        frontmatter = {
            "type": "whatsapp",
            "from": item["chat_name"],
            "received": item["timestamp"],
            "keywords_matched": item["matched_keywords"],
            "priority": "high" if "urgent" in item["matched_keywords"] or "asap" in item["matched_keywords"] else "normal",
            "status": "pending",
        }

        # Create content
        content = f"""## WhatsApp Message

**From:** {item['chat_name']}  
**Received:** {item['timestamp']}  
**Keywords:** {', '.join(item['matched_keywords'])}  
**Priority:** {frontmatter['priority']}

---

## Message Content

{item['last_message']}

---

## Processing Notes

"""

        # Suggested actions
        suggested_actions = self._get_suggested_actions(item)

        # Create the action file
        file_path = self.create_action_file_template(
            file_name=file_name,
            frontmatter=frontmatter,
            content=content,
            suggested_actions=suggested_actions,
        )

        # Log the action
        self.log_action(
            "whatsapp_processed",
            {
                "from": item["chat_name"],
                "keywords": item["matched_keywords"],
                "priority": frontmatter["priority"],
                "file_path": str(file_path),
            },
        )

        return file_path

    def _get_suggested_actions(self, item: Dict[str, Any]) -> List[str]:
        """Get suggested actions based on message content."""
        actions = []
        message_lower = item["last_message"].lower()

        # Urgent detection
        if "urgent" in message_lower or "asap" in message_lower:
            actions.append("⚠️ RESPOND IMMEDIATELY - High Priority")

        # Invoice/Payment detection
        if "invoice" in message_lower or "payment" in message_lower:
            actions.extend([
                "Review invoice/payment request",
                "Verify amount and details",
                "Create approval if needed",
            ])

        # Pricing inquiry
        if "pricing" in message_lower or "price" in message_lower or "cost" in message_lower:
            actions.extend([
                "Prepare pricing information",
                "Send pricing details",
            ])

        # Help request
        if "help" in message_lower:
            actions.extend([
                "Assess help request",
                "Provide assistance or escalate",
            ])

        # Default actions
        if not actions:
            actions = ["Reply via WhatsApp", "Follow up as needed"]

        # Always add these
        actions.extend([
            "Archive after processing",
            "Log to CRM (if applicable)",
        ])

        return actions

    def run(self) -> None:
        """Run the WhatsApp watcher in a continuous loop."""
        self.logger.info(f"Starting {self.__class__.__name__}")
        self.logger.info(f"Check interval: {self.check_interval} seconds")

        # Initialize browser
        if not self._initialize_browser():
            self.logger.error("Failed to initialize browser, exiting")
            return

        try:
            while True:
                try:
                    # Check for new messages
                    messages = self.check_for_updates()

                    # Process each message
                    for msg in messages:
                        try:
                            self.create_action_file(msg)
                        except Exception as e:
                            self.logger.error(f"Error processing message: {e}")

                    # Wait for next check
                    time.sleep(self.check_interval)

                except KeyboardInterrupt:
                    self.logger.info(f"{self.__class__.__name__} stopped by user")
                    break
                except Exception as e:
                    self.logger.error(f"Error in main loop: {e}")
                    time.sleep(self.check_interval)

        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            raise
        finally:
            # Clean up
            if self.browser:
                self.browser.close()
            if hasattr(self, 'playwright'):
                self.playwright.stop()

    def login(self) -> bool:
        """
        Interactive login to WhatsApp Web.

        Returns:
            True if login successful
        """
        self.headless = False  # Show browser for QR code scanning
        return self._initialize_browser()


def main():
    """Main entry point for running the WhatsApp Watcher."""
    print("=" * 60)
    print("WhatsApp Watcher - Silver Tier")
    print("=" * 60)

    # Check for --login flag
    if len(sys.argv) > 1 and sys.argv[1] == "--login":
        print("\n🔐 Starting WhatsApp Web login...\n")
        print("Scan the QR code with your WhatsApp mobile app:")
        print("1. Open WhatsApp on your phone")
        print("2. Tap Menu or Settings → Linked Devices")
        print("3. Tap Link a Device")
        print("4. Point your phone at this screen to scan the QR code")
        print("\nOpening browser...")

        watcher = WhatsAppWatcher(headless=False)
        if watcher.login():
            print("\n✅ Login successful! WhatsApp Web is authenticated.")
            print("Future runs will use the saved session.")
        else:
            print("\n❌ Login failed. Check logs for details.")
        return

    # Check if Playwright is installed
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("\n⚠️  Playwright not installed!")
        print("\nTo install:")
        print("  pip install playwright")
        print("  playwright install")
        return

    # Run the watcher
    print("\nStarting WhatsApp Watcher...")
    print("Press Ctrl+C to stop\n")

    watcher = WhatsAppWatcher(
        check_interval=int(os.getenv("WHATSAPP_CHECK_INTERVAL", "30")),
        headless=os.getenv("WHATSAPP_HEADLESS", "true").lower() == "true",
    )
    watcher.run()


if __name__ == "__main__":
    main()
