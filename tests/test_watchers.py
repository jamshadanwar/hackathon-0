"""
Test suite for Personal AI Employee watchers.

Run with:
    pytest tests/test_watchers.py -v

Or:
    python -m pytest tests/test_watchers.py -v
"""

import os
import sys
import tempfile
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import pytest


class TestBaseWatcher:
    """Test the BaseWatcher abstract class."""

    def test_base_watcher_initialization(self):
        """Test that BaseWatcher initializes correctly."""
        from watchers.base_watcher import BaseWatcher

        # Can't instantiate abstract class directly
        with pytest.raises(TypeError):
            BaseWatcher()

    def test_base_watcher_subclass(self):
        """Test creating a subclass of BaseWatcher."""
        from watchers.base_watcher import BaseWatcher

        class TestWatcher(BaseWatcher):
            def check_for_updates(self):
                return []

            def create_action_file(self, item):
                return None

        # Should be able to instantiate concrete subclass
        with tempfile.TemporaryDirectory() as tmpdir:
            watcher = TestWatcher(vault_path=tmpdir)
            assert watcher.vault_path == Path(tmpdir)
            assert watcher.check_interval == 60  # default


class TestGmailWatcher:
    """Test Gmail Watcher functionality."""

    @pytest.fixture
    def temp_vault(self):
        """Create a temporary vault structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            vault_path = Path(tmpdir)
            # Create required folders
            (vault_path / "Needs_Action").mkdir()
            (vault_path / "Logs").mkdir()
            yield vault_path

    def test_gmail_watcher_initialization(self, temp_vault):
        """Test GmailWatcher initialization."""
        from watchers.gmail_watcher import GmailWatcher

        # Mock environment
        os.environ["GMAIL_CREDENTIALS_PATH"] = ""
        os.environ["GMAIL_TOKEN_PATH"] = str(temp_vault / ".token.json")

        watcher = GmailWatcher(vault_path=str(temp_vault), check_interval=60)
        
        assert watcher.vault_path == Path(temp_vault)
        assert watcher.check_interval == 60
        assert watcher.urgent_keywords == ["urgent", "asap", "invoice", "payment", "help"]

    def test_gmail_watcher_action_file_template(self, temp_vault):
        """Test GmailWatcher action file creation."""
        from watchers.gmail_watcher import GmailWatcher

        os.environ["GMAIL_CREDENTIALS_PATH"] = ""
        watcher = GmailWatcher(vault_path=str(temp_vault))

        # Create test action file
        frontmatter = {
            "type": "email",
            "from": "test@example.com",
            "subject": "Test Subject",
            "received": "2026-03-17T10:00:00",
            "priority": "high",
            "status": "pending",
        }

        content = "## Test Content\n\nThis is a test email."
        
        suggested_actions = [
            "Reply to sender",
            "Archive after processing",
        ]

        file_path = watcher.create_action_file_template(
            file_name="TEST_EMAIL_001",
            frontmatter=frontmatter,
            content=content,
            suggested_actions=suggested_actions,
        )

        assert file_path.exists()
        assert file_path.name == "TEST_EMAIL_001.md"
        
        file_content = file_path.read_text()
        assert "type: email" in file_content
        assert "test@example.com" in file_content
        assert "Reply to sender" in file_content


class TestFileSystemWatcher:
    """Test File System Watcher functionality."""

    @pytest.fixture
    def temp_vault(self):
        """Create a temporary vault structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            vault_path = Path(tmpdir)
            # Create required folders
            (vault_path / "Inbox").mkdir()
            (vault_path / "Needs_Action").mkdir()
            (vault_path / "Logs").mkdir()
            (vault_path / "_Processing").mkdir()
            yield vault_path

    def test_filesystem_watcher_initialization(self, temp_vault):
        """Test FileSystemWatcher initialization."""
        from watchers.filesystem_watcher import FileSystemWatcher

        watcher = FileSystemWatcher(vault_path=str(temp_vault))
        
        assert watcher.vault_path == Path(temp_vault)
        assert len(watcher.watch_folders) == 1
        assert watcher.watch_folders[0] == temp_vault / "Inbox"

    def test_filesystem_watcher_format_size(self, temp_vault):
        """Test file size formatting."""
        from watchers.filesystem_watcher import FileSystemWatcher

        watcher = FileSystemWatcher(vault_path=str(temp_vault))

        assert watcher._format_size(500) == "500.0 B"
        assert watcher._format_size(1024) == "1.0 KB"
        assert watcher._format_size(1048576) == "1.0 MB"
        assert watcher._format_size(1073741824) == "1.0 GB"

    def test_filesystem_watcher_process_file(self, temp_vault):
        """Test file processing."""
        from watchers.filesystem_watcher import FileSystemWatcher

        watcher = FileSystemWatcher(vault_path=str(temp_vault))

        # Create a test file
        test_file = temp_vault / "Inbox" / "test_document.txt"
        test_file.write_text("Test content")

        # Process the file
        action_file = watcher.process_file(test_file)

        assert action_file is not None
        assert action_file.exists()
        assert "test_document" in action_file.name

        # Check processing folder
        processing_files = list((temp_vault / "_Processing").glob("*"))
        assert len(processing_files) > 0


class TestActionFileFormats:
    """Test action file format standards."""

    @pytest.fixture
    def temp_vault(self):
        """Create a temporary vault structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            vault_path = Path(tmpdir)
            (vault_path / "Needs_Action").mkdir()
            (vault_path / "Logs").mkdir()
            yield vault_path

    def test_email_action_file_format(self, temp_vault):
        """Test email action file format."""
        from watchers.base_watcher import BaseWatcher

        class TestWatcher(BaseWatcher):
            def check_for_updates(self):
                return []

            def create_action_file(self, item):
                return None

        watcher = TestWatcher(vault_path=str(temp_vault))

        frontmatter = {
            "type": "email",
            "from": "client@example.com",
            "subject": "Invoice Request",
            "received": datetime.now().isoformat(),
            "priority": "high",
            "status": "pending",
            "gmail_id": "msg_12345",
        }

        content = """## Email Content

**From:** client@example.com  
**Subject:** Invoice Request

---

Client is requesting an invoice for services rendered.

---

## Processing Notes

"""

        suggested_actions = [
            "Generate invoice",
            "Send to client",
            "Log to accounting",
        ]

        file_path = watcher.create_action_file_template(
            file_name="EMAIL_Invoice_Request",
            frontmatter=frontmatter,
            content=content,
            suggested_actions=suggested_actions,
        )

        # Verify file content
        text = file_path.read_text()
        
        # Check frontmatter
        assert text.startswith("---")
        assert "type: email" in text
        assert "client@example.com" in text
        
        # Check content
        assert "## Email Content" in text
        assert "Invoice Request" in text
        
        # Check actions
        assert "- [ ] Generate invoice" in text
        assert "- [ ] Send to client" in text


class TestSecurityScan:
    """Test security scanning functionality."""

    def test_security_scanner_initialization(self):
        """Test SecurityScanner initialization."""
        from utils.security import SecurityScanner

        scanner = SecurityScanner()
        assert scanner.vault_path is not None
        assert len(scanner.secret_patterns) > 0

    def test_security_scanner_pattern_matching(self):
        """Test secret pattern matching."""
        from utils.security import SecurityScanner

        scanner = SecurityScanner()

        # Test file with secret
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("api_key = 'sk_test_abcdefghijklmnopqrstuvwxyz123456'")
            temp_path = Path(f.name)

        try:
            issues = scanner.scan_file(temp_path)
            assert len(issues) > 0
            assert issues[0]["type"] == "API Key"
        finally:
            temp_path.unlink()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
