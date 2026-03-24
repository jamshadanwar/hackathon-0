"""
Qwen CLI Orchestrator - Personal AI Employee (Local/Offline Mode).

This script uses Qwen Code CLI (locally installed) instead of API.
It automatically:
1. Collects files from Needs_Action/
2. Sends to Qwen CLI for analysis
3. Saves the analysis to Plans/
4. Updates Dashboard

Requirements:
    - Qwen Code CLI installed locally
    - OR any local LLM CLI (ollama, llama.cpp, etc.)

Usage:
    python src/orchestration/qwen_cli_orchestrator.py

Setup Qwen CLI (if not installed):
    # Option 1: Using ollama (recommended for local)
    curl -fsSL https://ollama.com/install.sh | sh
    ollama pull qwen2.5-coder:7b
    
    # Option 2: Using qwen-coder package
    pip install qwen-coder
"""

import os
import sys
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

# Import utilities
from utils.logger import get_logger, AuditLogger


class QwenCLIOrchestrator:
    """
    Orchestrator using Qwen Code CLI (local/offline mode).
    """

    def __init__(
        self,
        vault_path: Optional[Path] = None,
        qwen_command: str = "ollama",
        qwen_model: str = "qwen2.5-coder:7b",
        check_interval: int = 30,
    ):
        """
        Initialize Qwen CLI Orchestrator.

        Args:
            vault_path: Path to Obsidian vault
            qwen_command: CLI command (ollama, qwen, python, etc.)
            qwen_model: Model name to use
            check_interval: Seconds between checks
        """
        # Vault path
        if vault_path:
            self.vault_path = Path(vault_path)
        else:
            self.vault_path = Path(
                os.getenv("VAULT_PATH", "D:/Agentic AI/AI Employee FTE/vault")
            )

        self.qwen_command = qwen_command
        self.qwen_model = qwen_model
        self.check_interval = check_interval

        # Set up logging
        self.logger = get_logger(
            "QwenCLIOrchestrator",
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
        self.done_path = self.vault_path / "Done"

        # Ensure folders exist
        for path in [
            self.needs_action_path,
            self.in_progress_path,
            self.plans_path,
            self.pending_approval_path,
            self.approved_path,
            self.done_path,
        ]:
            path.mkdir(parents=True, exist_ok=True)

        # Detect Qwen CLI
        self.qwen_available = self._check_qwen_cli()

        self.logger.info(f"Qwen CLI Orchestrator initialized")
        self.logger.info(f"Vault: {self.vault_path}")
        self.logger.info(f"Qwen command: {qwen_command} {qwen_model}")
        self.logger.info(f"Qwen CLI available: {self.qwen_available}")

    def _check_qwen_cli(self) -> bool:
        """Check if Qwen CLI is available."""
        try:
            # Try ollama first
            result = subprocess.run(
                ["ollama", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                self.logger.info("Ollama detected")
                return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        try:
            # Try qwen-coder
            result = subprocess.run(
                ["qwen", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                self.logger.info("Qwen-coder detected")
                return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        try:
            # Try python-based qwen
            result = subprocess.run(
                [sys.executable, "-m", "qwen", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                self.logger.info("Qwen Python module detected")
                return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        self.logger.warning("No Qwen CLI found. Will use simple rule-based analysis.")
        return False

    def check_needs_action(self) -> List[Path]:
        """Check for new items in Needs_Action folder."""
        try:
            action_files = list(self.needs_action_path.glob("*.md"))
            
            if action_files:
                self.logger.info(f"Found {len(action_files)} items in Needs_Action")
            
            return action_files

        except Exception as e:
            self.logger.error(f"Error checking Needs_Action: {e}")
            return []

    def read_action_file(self, file_path: Path) -> Dict[str, Any]:
        """Read and parse an action file."""
        try:
            content = file_path.read_text(encoding="utf-8")
            
            # Simple YAML parsing (without external library)
            frontmatter = {}
            body = content
            
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    # Parse simple YAML lines
                    for line in parts[1].strip().split("\n"):
                        if ":" in line:
                            key, value = line.split(":", 1)
                            frontmatter[key.strip()] = value.strip()
                    body = parts[2].strip()
            
            return {
                "file_path": str(file_path),
                "file_name": file_path.name,
                "frontmatter": frontmatter,
                "content": body,
                "full_content": content,
            }

        except Exception as e:
            self.logger.error(f"Error reading action file: {e}")
            return {}

    def analyze_with_qwen_cli(self, action_data: Dict[str, Any]) -> str:
        """
        Use Qwen CLI to analyze an action item.

        Args:
            action_data: Parsed action file data

        Returns:
            Qwen's analysis and recommended actions
        """
        prompt = self._build_prompt(action_data)

        if not self.qwen_available:
            self.logger.info("Using rule-based analysis (Qwen CLI not available)")
            return self._rule_based_analysis(action_data)

        try:
            # Try ollama
            if self.qwen_command == "ollama":
                result = subprocess.run(
                    ["ollama", "run", self.qwen_model],
                    input=prompt,
                    capture_output=True,
                    text=True,
                    timeout=60,
                    encoding='utf-8',
                    errors='replace'
                )
                
                if result.returncode == 0:
                    return result.stdout
                else:
                    self.logger.error(f"Ollama error: {result.stderr}")
                    return self._rule_based_analysis(action_data)

            # Try qwen-coder
            elif self.qwen_command == "qwen":
                result = subprocess.run(
                    ["qwen", prompt],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                if result.returncode == 0:
                    return result.stdout
                else:
                    self.logger.error(f"Qwen error: {result.stderr}")
                    return self._rule_based_analysis(action_data)

            # Try python module
            elif self.qwen_command == "python":
                result = subprocess.run(
                    [sys.executable, "-m", "qwen", prompt],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                if result.returncode == 0:
                    return result.stdout
                else:
                    self.logger.error(f"Python Qwen error: {result.stderr}")
                    return self._rule_based_analysis(action_data)

        except subprocess.TimeoutExpired:
            self.logger.error("Qwen CLI timed out")
            return self._rule_based_analysis(action_data)
        except Exception as e:
            self.logger.error(f"Error calling Qwen CLI: {e}")
            return self._rule_based_analysis(action_data)

        return self._rule_based_analysis(action_data)

    def _build_prompt(self, action_data: Dict[str, Any]) -> str:
        """Build prompt for Qwen."""
        return f"""You are an AI Employee assistant. Analyze this task and create an action plan.

## Task Details
File: {action_data.get('file_name', 'Unknown')}
Type: {action_data.get('frontmatter', {}).get('type', 'Unknown')}
Priority: {action_data.get('frontmatter', {}).get('priority', 'Normal')}

## Content
{action_data.get('content', '')}

## Your Task
1. Analyze what needs to be done
2. Create a step-by-step action plan
3. Identify if human approval is needed
4. Suggest which tools to use

## Output Format
Provide your response in this format:

### Analysis
[Your understanding of the task]

### Action Plan
- [ ] Step 1
- [ ] Step 2
- [ ] Step 3

### Approval Required
[Yes/No and why]

### Recommended Tools
[Which tools or MCP servers to use]

Keep your response concise and actionable."""

    def _rule_based_analysis(self, action_data: Dict[str, Any]) -> str:
        """
        Simple rule-based analysis when Qwen CLI is not available.
        This provides basic automation without AI.
        """
        action_type = action_data.get('frontmatter', {}).get('type', 'unknown')
        file_name = action_data.get('file_name', 'unknown')
        content = action_data.get('content', '')
        
        # Build analysis based on rules
        analysis = "### Analysis\n\n"
        
        if action_type == "file_drop":
            analysis += f"File dropped for processing: {file_name}\n\n"
            
            # Check content for keywords
            content_lower = content.lower()
            
            if "invoice" in content_lower or "bill" in content_lower:
                analysis += "**Type:** Invoice/Billing document detected\n"
                analysis += "**Action:** Review and process for accounting\n\n"
            elif "email" in content_lower:
                analysis += "**Type:** Email-related file\n"
                analysis += "**Action:** Review for communication needs\n\n"
            elif "test" in content_lower:
                analysis += "**Type:** Test file\n"
                analysis += "**Action:** Verify system is working, then archive\n\n"
            else:
                analysis += "**Type:** General document\n"
                analysis += "**Action:** Review and categorize\n\n"
        
        elif action_type == "email":
            analysis += "### Analysis\n\n"
            analysis += f"**Type:** Email task\n"
            from_addr = action_data.get('frontmatter', {}).get('from', 'Unknown')
            subject = action_data.get('frontmatter', {}).get('subject', 'No Subject')
            analysis += f"**From:** {from_addr}\n"
            analysis += f"**Subject:** {subject}\n\n"
            
            if "urgent" in content.lower() or "asap" in content.lower():
                analysis += "**Priority:** High (urgent keywords detected)\n\n"
        
        else:
            analysis += f"### Analysis\n\nTask type: {action_type}\n"
            analysis += "Requires manual review and categorization.\n\n"
        
        # Add action plan
        analysis += """### Action Plan

- [ ] Review file content
- [ ] Categorize document type
- [ ] Determine required action
- [ ] Execute or request approval
- [ ] Move to appropriate folder

### Approval Required

Yes - Manual review recommended for initial setup

### Recommended Tools

- File system operations
- Manual review (human-in-the-loop)
- [Future] Email MCP for responses
- [Future] Odoo MCP for accounting

---

*Note: This is a rule-based analysis. Install Qwen CLI (ollama) for AI-powered analysis.*
"""
        
        return analysis

    def create_plan_file(self, action_data: Dict[str, Any], analysis: str) -> Path:
        """Create a plan file based on analysis."""
        plan_name = f"PLAN_{action_data['file_name'].replace('.md', '')}"
        plan_path = self.plans_path / f"{plan_name}.md"
        
        content = f"""---
created: {datetime.now().isoformat()}
status: pending
source_file: {action_data['file_name']}
type: {action_data.get('frontmatter', {}).get('type', 'unknown')}
analysis_method: {"qwen_cli" if self.qwen_available else "rule_based"}
---

# Action Plan: {action_data['file_name']}

## Original Task
{action_data.get('content', '')}

---

## AI Analysis

{analysis}

---

## Execution Status

- [ ] Plan created
- [ ] Awaiting approval (if required)
- [ ] Ready to execute
- [ ] Completed

---

*Generated by Qwen CLI Orchestrator*
"""
        
        plan_path.write_text(content, encoding="utf-8")
        self.logger.info(f"Created plan file: {plan_path}")
        
        # Log to audit
        self.audit.log_action(
            "plan_created",
            {
                "source": action_data['file_name'],
                "plan": plan_path.name,
                "analysis_method": "qwen_cli" if self.qwen_available else "rule_based",
            },
        )
        
        return plan_path

    def move_to_in_progress(self, file_path: Path) -> None:
        """Move file from Needs_Action to In_Progress."""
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
                return
            
            # Count items
            counts = {
                "needs_action": len(list(self.needs_action_path.glob("*.md"))),
                "in_progress": len(list(self.in_progress_path.glob("*.md"))),
                "plans": len(list(self.plans_path.glob("*.md"))),
                "done": len(list(self.done_path.glob("*.md"))),
            }
            
            # Read and update
            content = dashboard_path.read_text(encoding="utf-8")
            
            # Add status update
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            status_update = f"""

---

## 🤖 Qwen CLI Orchestrator Status
*Last updated: {timestamp}*
*Mode: {"Qwen CLI (" + self.qwen_model + ")" if self.qwen_available else "Rule-Based (Install ollama for AI)"}*

### Current Queue
- Needs Action: {counts['needs_action']}
- In Progress: {counts['in_progress']}
- Plans: {counts['plans']}
- Done: {counts['done']}

"""
            
            if "🤖 Qwen CLI Orchestrator Status" not in content:
                content += status_update
                dashboard_path.write_text(content, encoding="utf-8")
            
            self.logger.debug("Dashboard updated")
            
        except Exception as e:
            self.logger.error(f"Error updating dashboard: {e}")

    def run(self) -> None:
        """Main orchestrator loop."""
        self.logger.info("Starting Qwen CLI Orchestrator main loop")
        self.logger.info(f"Check interval: {self.check_interval} seconds")
        self.logger.info(f"Qwen CLI available: {self.qwen_available}")

        if not self.qwen_available:
            self.logger.warning("=" * 60)
            self.logger.warning("Running in RULE-BASED mode (Qwen CLI not detected)")
            self.logger.warning("For AI analysis, install ollama:")
            self.logger.warning("  1. Download: https://ollama.com/")
            self.logger.warning("  2. Run: ollama pull qwen2.5-coder:7b")
            self.logger.warning("=" * 60)

        try:
            while True:
                try:
                    # Check for new items
                    action_files = self.check_needs_action()
                    
                    for file_path in action_files:
                        self.logger.info(f"Processing: {file_path.name}")
                        
                        # Read the file
                        action_data = self.read_action_file(file_path)
                        if not action_data:
                            continue
                        
                        # Move to In_Progress
                        self.move_to_in_progress(file_path)
                        
                        # Analyze (Qwen CLI or rule-based)
                        analysis = self.analyze_with_qwen_cli(action_data)
                        
                        # Create plan
                        self.create_plan_file(action_data, analysis)
                    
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


def main():
    """Main entry point."""
    print("=" * 60)
    print("Personal AI Employee - Qwen CLI Orchestrator")
    print("=" * 60)
    
    # Get configuration from environment
    qwen_command = os.getenv("QWEN_COMMAND", "ollama")
    qwen_model = os.getenv("QWEN_MODEL", "qwen2.5-coder:7b")
    check_interval = int(os.getenv("ORCHESTRATOR_CHECK_INTERVAL", "30"))
    
    print(f"\nStarting Qwen CLI Orchestrator...")
    print(f"Vault: {os.getenv('VAULT_PATH', 'default')}")
    print(f"Qwen command: {qwen_command} {qwen_model}")
    print(f"Check interval: {check_interval}s")
    print("Press Ctrl+C to stop\n")
    
    orchestrator = QwenCLIOrchestrator(
        qwen_command=qwen_command,
        qwen_model=qwen_model,
        check_interval=check_interval,
    )
    orchestrator.run()


if __name__ == "__main__":
    main()
