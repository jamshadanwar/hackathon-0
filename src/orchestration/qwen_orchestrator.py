"""
Qwen Code Orchestrator - Personal AI Employee.

This script replaces Claude Code with Qwen Code as the reasoning engine.
It processes files from Needs_Action folder and uses Qwen AI to analyze and create plans.

Usage:
    python src/orchestration/qwen_orchestrator.py

Requirements:
    - Qwen API access (DashScope) or local Qwen model
    - pip install dashscope (for API)
    - OR use qwen-coder CLI if available
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

# Import utilities
from utils.logger import get_logger, AuditLogger


class QwenOrchestrator:
    """
    Orchestrator using Qwen Code as the reasoning engine.
    """

    def __init__(
        self,
        vault_path: Optional[Path] = None,
        use_api: bool = True,
    ):
        """
        Initialize Qwen Orchestrator.

        Args:
            vault_path: Path to Obsidian vault
            use_api: If True, use DashScope API. If False, use CLI or manual mode.
        """
        # Vault path
        if vault_path:
            self.vault_path = Path(vault_path)
        else:
            self.vault_path = Path(
                os.getenv("VAULT_PATH", "D:/Agentic AI/AI Employee FTE/vault")
            )

        self.use_api = use_api
        self.check_interval = 30  # seconds

        # Set up logging
        self.logger = get_logger(
            "QwenOrchestrator",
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

        # Qwen API setup
        self.qwen_client = None
        if use_api:
            self._initialize_qwen_api()

        self.logger.info(f"Qwen Orchestrator initialized with vault: {self.vault_path}")
        self.logger.info(f"Using API mode: {use_api}")

    def _initialize_qwen_api(self) -> None:
        """Initialize Qwen API client (DashScope)."""
        try:
            import dashscope
            from dashscope import Generation
            
            api_key = os.getenv("DASHSCOPE_API_KEY", "")
            if not api_key:
                self.logger.warning("DASHSCOPE_API_KEY not set, using manual mode")
                self.use_api = False
                return
            
            dashscope.api_key = api_key
            self.qwen_client = Generation
            
            self.logger.info("Qwen DashScope API initialized")
            
        except ImportError:
            self.logger.warning("dashscope not installed. Install with: pip install dashscope")
            self.use_api = False
        except Exception as e:
            self.logger.error(f"Failed to initialize Qwen API: {e}")
            self.use_api = False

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
        """
        Read and parse an action file.

        Args:
            file_path: Path to action file

        Returns:
            Dictionary with frontmatter and content
        """
        try:
            content = file_path.read_text(encoding="utf-8")
            
            # Parse YAML frontmatter
            import yaml
            
            # Split frontmatter and content
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    frontmatter = yaml.safe_load(parts[1])
                    body = parts[2].strip()
                else:
                    frontmatter = {}
                    body = content
            else:
                frontmatter = {}
                body = content
            
            return {
                "file_path": str(file_path),
                "file_name": file_path.name,
                "frontmatter": frontmatter or {},
                "content": body,
                "full_content": content,
            }

        except Exception as e:
            self.logger.error(f"Error reading action file: {e}")
            return {}

    def analyze_with_qwen(self, action_data: Dict[str, Any]) -> str:
        """
        Use Qwen Code to analyze an action item.

        Args:
            action_data: Parsed action file data

        Returns:
            Qwen's analysis and recommended actions
        """
        prompt = f"""You are an AI Employee assistant. Analyze this task and create an action plan.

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
4. Suggest which MCP server to use (if applicable)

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
[Which MCP servers or tools to use]
"""

        if self.use_api and self.qwen_client:
            try:
                # Call Qwen API
                response = self.qwen_client.call(
                    model="qwen-max",
                    messages=[
                        {"role": "system", "content": "You are a helpful AI employee assistant."},
                        {"role": "user", "content": prompt}
                    ]
                )
                
                if response.status_code == 200:
                    return response.output.choices[0].message.content
                else:
                    self.logger.error(f"Qwen API error: {response.message}")
                    return self._fallback_analysis(action_data)
                    
            except Exception as e:
                self.logger.error(f"Error calling Qwen API: {e}")
                return self._fallback_analysis(action_data)
        else:
            # Manual mode - save prompt to file for manual Qwen interaction
            return self._manual_analysis(action_data, prompt)

    def _fallback_analysis(self, action_data: Dict[str, Any]) -> str:
        """Fallback analysis when Qwen is not available."""
        action_type = action_data.get('frontmatter', {}).get('type', 'unknown')
        
        return f"""### Analysis
File type: {action_type}
This task requires manual processing.

### Action Plan
- [ ] Review the file content
- [ ] Determine appropriate action
- [ ] Execute or request approval

### Approval Required
Yes - Manual review needed

### Recommended Tools
File system operations
"""

    def _manual_analysis(self, action_data: Dict[str, Any], prompt: str) -> str:
        """
        Manual mode - save prompt for user to use with Qwen manually.
        """
        # Save prompt to file
        prompt_file = self.plans_path / f"PROMPT_{action_data['file_name']}.txt"
        prompt_file.write_text(prompt, encoding="utf-8")
        
        self.logger.info(f"Saved Qwen prompt to: {prompt_file}")
        
        return f"""### Manual Analysis Mode

Qwen API not configured. A prompt has been saved for manual analysis:

**Prompt File:** {prompt_file}

### Instructions
1. Open the prompt file
2. Copy the content
3. Paste to Qwen Code (web or CLI)
4. Copy Qwen's response
5. Create a plan file in /Plans/ folder

### Action Plan (Template)
- [ ] Review file: {action_data['file_name']}
- [ ] Use Qwen to analyze the task
- [ ] Create action plan
- [ ] Execute or request approval
"""

    def create_plan_file(self, action_data: Dict[str, Any], analysis: str) -> Path:
        """
        Create a plan file based on Qwen's analysis.

        Args:
            action_data: Original action data
            analysis: Qwen's analysis

        Returns:
            Path to created plan file
        """
        plan_name = f"PLAN_{action_data['file_name']}"
        plan_path = self.plans_path / f"{plan_name}.md"
        
        content = f"""---
created: {datetime.now().isoformat()}
status: pending
source_file: {action_data['file_name']}
type: {action_data.get('frontmatter', {}).get('type', 'unknown')}
---

# Action Plan: {action_data['file_name']}

## Original Task
{action_data.get('content', '')}

---

## Qwen Analysis

{analysis}

---

## Execution Status

- [ ] Plan created
- [ ] Awaiting approval (if required)
- [ ] Ready to execute
- [ ] Completed

"""
        
        plan_path.write_text(content, encoding="utf-8")
        self.logger.info(f"Created plan file: {plan_path}")
        
        # Log to audit
        self.audit.log_action(
            "plan_created",
            {
                "source": action_data['file_name'],
                "plan": plan_path.name,
                "analysis_method": "qwen_api" if self.use_api else "manual",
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

## 🤖 Qwen Orchestrator Status
*Last updated: {timestamp}*

### Current Queue
- Needs Action: {counts['needs_action']}
- In Progress: {counts['in_progress']}
- Plans: {counts['plans']}
- Done: {counts['done']}

"""
            
            if "🤖 Qwen Orchestrator Status" not in content:
                content += status_update
                dashboard_path.write_text(content, encoding="utf-8")
            
            self.logger.debug("Dashboard updated")
            
        except Exception as e:
            self.logger.error(f"Error updating dashboard: {e}")

    def run(self) -> None:
        """Main orchestrator loop."""
        self.logger.info("Starting Qwen Orchestrator main loop")
        self.logger.info(f"Check interval: {self.check_interval} seconds")
        self.logger.info(f"API mode: {self.use_api}")

        if not self.use_api:
            self.logger.warning("Running in MANUAL mode - prompts will be saved to files")
            self.logger.info("To use API mode: Set DASHSCOPE_API_KEY in .env")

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
                        
                        # Analyze with Qwen
                        analysis = self.analyze_with_qwen(action_data)
                        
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
    print("Personal AI Employee - Qwen Code Orchestrator")
    print("=" * 60)
    
    check_interval = int(os.getenv("ORCHESTRATOR_CHECK_INTERVAL", "30"))
    
    print(f"\nStarting Qwen Orchestrator...")
    print(f"Vault: {os.getenv('VAULT_PATH', 'default')}")
    print(f"Check interval: {check_interval}s")
    print("Press Ctrl+C to stop\n")
    
    orchestrator = QwenOrchestrator(check_interval=check_interval)
    orchestrator.run()


if __name__ == "__main__":
    import time
    main()
