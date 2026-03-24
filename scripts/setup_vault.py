#!/usr/bin/env python3
"""
Setup Vault Script - Initialize Obsidian vault structure for Personal AI Employee.

This script:
1. Creates all required folders
2. Initializes template files
3. Validates configuration
4. Runs security check
5. Provides setup instructions

Usage:
    python scripts/setup_vault.py
"""

import os
import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from dotenv import load_dotenv
load_dotenv()


def print_header(text: str):
    """Print formatted header."""
    print("\n" + "=" * 60)
    print(f" {text}")
    print("=" * 60)


def print_success(text: str):
    """Print success message."""
    print(f"✓ {text}")


def print_warning(text: str):
    """Print warning message."""
    print(f"⚠ {text}")


def print_error(text: str):
    """Print error message."""
    print(f"✗ {text}")


def create_directory(path: Path, description: str):
    """Create directory if it doesn't exist."""
    if not path.exists():
        path.mkdir(parents=True, exist_ok=True)
        print_success(f"Created: {description} ({path})")
    else:
        print_success(f"Exists: {description} ({path})")


def create_template_file(path: Path, content: str, overwrite: bool = False):
    """Create template file if it doesn't exist."""
    if path.exists() and not overwrite:
        print_success(f"Exists: {path.name}")
        return
    
    path.write_text(content, encoding="utf-8")
    print_success(f"Created: {path.name}")


def setup_vault_structure(vault_path: Path):
    """Create the vault folder structure."""
    print_header("Setting Up Vault Structure")
    
    directories = {
        "Inbox": "Raw incoming items",
        "Needs_Action": "Items requiring processing",
        "In_Progress": "Items being worked on",
        "Plans": "Generated action plans",
        "Pending_Approval": "Awaiting human approval",
        "Approved": "Approved actions ready to execute",
        "Rejected": "Rejected actions",
        "Done": "Completed items",
        "Logs": "Audit logs",
        "Accounting": "Bank transactions, invoices",
        "Briefings": "CEO briefings",
        "Skills": "Custom Agent Skills (SKILL.md files)",
        "_Processing": "Temporary processing folder",
    }
    
    for name, description in directories.items():
        create_directory(vault_path / name, description)


def setup_source_structure(src_path: Path):
    """Create source code folder structure."""
    print_header("Setting Up Source Structure")
    
    directories = {
        "watchers": "Watcher scripts (Gmail, WhatsApp, File System)",
        "mcp_servers": "MCP servers for external actions",
        "orchestration": "Orchestrator and process management",
        "utils": "Utility modules",
    }
    
    for name, description in directories.items():
        create_directory(src_path / name, description)


def check_environment():
    """Check environment configuration."""
    print_header("Checking Environment Configuration")
    
    issues = []
    
    # Check .env file
    env_file = Path(".env")
    if not env_file.exists():
        env_example = Path(".env.example")
        if env_example.exists():
            print_warning(".env file not found")
            print("  Copy .env.example to .env and configure:")
            print("  cp .env.example .env")
            issues.append("Missing .env file")
        else:
            print_error("Neither .env nor .env.example found")
            issues.append("Missing environment configuration")
    else:
        print_success(".env file found")
        
        # Check for required variables
        load_dotenv()
        required_vars = [
            ("VAULT_PATH", "Vault path"),
            ("CLAUDE_API_KEY", "Claude API key"),
        ]
        
        for var, description in required_vars:
            if not os.getenv(var):
                print_warning(f"{description} not set ({var})")
                issues.append(f"Missing {var}")
            else:
                print_success(f"{description} configured")
    
    return len(issues) == 0


def check_dependencies():
    """Check if required dependencies are installed."""
    print_header("Checking Dependencies")
    
    missing = []
    
    # Core dependencies
    try:
        import dotenv
        print_success("python-dotenv installed")
    except ImportError:
        missing.append("python-dotenv")
        print_error("python-dotenv not installed")
    
    try:
        import pyyaml
        print_success("pyyaml installed")
    except ImportError:
        missing.append("pyyaml")
        print_error("pyyaml not installed")
    
    # Watcher dependencies
    try:
        from googleapiclient.discovery import build
        print_success("google-api-python-client installed")
    except ImportError:
        print_warning("google-api-python-client not installed (required for Gmail)")
    
    try:
        import watchdog
        print_success("watchdog installed")
    except ImportError:
        print_warning("watchdog not installed (required for File System watcher)")
    
    # MCP dependencies
    try:
        import fastmcp
        print_success("fastmcp installed")
    except ImportError:
        print_warning("fastmcp not installed (required for MCP servers)")
    
    if missing:
        print(f"\nInstall missing dependencies with:")
        print(f"  pip install -r requirements/base.txt")
        print(f"  pip install -r requirements/watchers.txt")
        print(f"  pip install -r requirements/mcp.txt")
    
    return len(missing) == 0


def run_security_check():
    """Run basic security check."""
    print_header("Running Security Check")
    
    try:
        from utils.security import SecurityScanner
        
        scanner = SecurityScanner()
        issues = scanner.scan_vault()
        
        if not issues:
            print_success("No security issues found")
            return True
        else:
            critical = [i for i in issues if i["severity"] in ["CRITICAL", "HIGH"]]
            if critical:
                print_error(f"Found {len(critical)} critical/high severity issues")
                print("\nReview security_report.md for details")
                scanner.run_scan(output_file=Path("security_report.md"))
                return False
            else:
                print_warning(f"Found {len(issues)} medium/low severity issues")
                return True
    
    except ImportError:
        print_warning("Security module not available, skipping scan")
        return True


def display_next_steps():
    """Display next steps for the user."""
    print_header("Next Steps")
    
    print("""
📋 BRONZE TIER CHECKLIST:

1. Configure Environment
   □ Copy .env.example to .env
   □ Set VAULT_PATH to your vault location
   □ Set CLAUDE_API_KEY (or use free tier)

2. Install Dependencies
   □ pip install -r requirements/base.txt
   □ pip install -r requirements/watchers.txt

3. Set Up Gmail API (for Gmail Watcher)
   □ Go to https://console.cloud.google.com/
   □ Create new project or select existing
   □ Enable Gmail API
   □ Create OAuth 2.0 credentials
   □ Download credentials.json
   □ Set GMAIL_CREDENTIALS_PATH in .env
   □ Run: python src/watchers/gmail_watcher.py --auth

4. Test Watchers
   □ python src/watchers/gmail_watcher.py
   □ python src/watchers/filesystem_watcher.py
   □ Drop a test file in vault/Inbox/

5. Start Claude Code
   □ cd vault
   □ claude
   □ Ask Claude to process files in /Needs_Action

6. Set Up Process Management (Optional, for 24/7)
   □ Install PM2: npm install -g pm2
   □ pm2 start src/watchers/gmail_watcher.py --interpreter python
   □ pm2 start src/watchers/filesystem_watcher.py --interpreter python
   □ pm2 save
   □ pm2 startup

📚 DOCUMENTATION:
   - QWEN.md: Project configuration
   - AGENTS.md: Agent skills documentation
   - README.md: Setup instructions
   - docs/: Detailed guides

🎯 TIER PROGRESSION:
   Bronze → Silver: Add WhatsApp watcher + Email MCP
   Silver → Gold: Add Odoo + Social Media MCP
   Gold → Platinum: Cloud deployment + multi-agent
""")


def main():
    """Main setup function."""
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║     Personal AI Employee - Vault Setup                    ║
║     Building Autonomous FTEs in 2026                      ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """)
    
    # Get paths
    base_path = Path(__file__).parent.parent
    vault_path = base_path / "vault"
    src_path = base_path / "src"
    
    # Check if already set up
    if (vault_path / "Dashboard.md").exists():
        print_warning("Vault appears to be already set up")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != "y":
            print("Setup cancelled")
            return
    
    # Setup
    setup_vault_structure(vault_path)
    setup_source_structure(src_path)
    
    # Configuration checks
    env_ok = check_environment()
    deps_ok = check_dependencies()
    
    # Security check
    security_ok = run_security_check()
    
    # Summary
    print_header("Setup Summary")
    
    if env_ok and deps_ok:
        print_success("Setup completed successfully!")
        display_next_steps()
    else:
        print_warning("Setup completed with issues")
        print("Please address the issues above before proceeding")
    
    # Create setup completion marker
    completion_file = vault_path / ".setup_complete"
    completion_file.write_text(
        f"Setup completed: {datetime.now().isoformat()}\n"
        f"Version: 0.1.0\n"
        f"Tier: Bronze\n"
    )
    
    print(f"\n✓ Setup complete! Marker file: {completion_file}")


if __name__ == "__main__":
    main()
