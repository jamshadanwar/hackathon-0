"""
Ralph Wiggum Persistence Loop - Gold Tier

Keeps Claude Code working autonomously until task completion.

How it works:
1. Orchestrator creates state file in /In_Progress/ralph/
2. Claude processes the task
3. Stop hook intercepts exit
4. If task not complete, re-inject prompt and continue
5. Loop until task marked complete or max iterations reached

Reference: https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum

Usage:
    python src/orchestration/ralph_wiggum.py --task "Process all emails"
    
Or integrate with orchestrator:
    from ralph_wiggum import RalphWiggumLoop
    loop = RalphWiggumLoop()
    await loop.run(objective="Process inbox", max_iterations=10)
"""

import os
import sys
import json
import time
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()


class RalphWiggumLoop:
    """
    Persistence loop for autonomous task completion.
    
    Named after Ralph Wiggum's persistence in The Simpsons.
    """

    def __init__(
        self,
        vault_path: Optional[str] = None,
        max_iterations: int = 10,
        check_interval: int = 30,
    ):
        """
        Initialize Ralph Wiggum Loop.
        
        Args:
            vault_path: Path to Obsidian vault
            max_iterations: Maximum loop iterations before giving up
            check_interval: Seconds between iteration checks
        """
        self.vault_path = Path(vault_path) if vault_path else Path(__file__).parent.parent / "vault"
        self.max_iterations = max_iterations
        self.check_interval = check_interval
        
        # Ralph state directory
        self.ralph_path = self.vault_path / "In_Progress" / "ralph"
        self.ralph_path.mkdir(parents=True, exist_ok=True)
        
        # State tracking
        self.current_task = None
        self.iteration = 0
        self.start_time = None

    def create_task_file(
        self,
        objective: str,
        context: Optional[str] = None,
        constraints: Optional[List[str]] = None,
    ) -> Path:
        """
        Create a task file for Ralph to work on.
        
        Args:
            objective: Clear objective statement
            context: Additional context
            constraints: List of constraints or rules
        
        Returns:
            Path to created task file
        """
        task_id = f"TASK_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        task_file = self.ralph_path / f"{task_id}.md"
        
        content = f"""---
task_id: {task_id}
objective: {objective}
created: {datetime.now().isoformat()}
status: in_progress
iteration: 0
max_iterations: {self.max_iterations}
---

# Ralph Wiggum Task

## Objective
{objective}

## Context
{context or "No additional context provided."}

## Constraints
"""
        if constraints:
            for constraint in constraints:
                content += f"- {constraint}\n"
        else:
            content += "- None specified\n"
        
        content += f"""
## Progress Log
- [ ] Task started

## Next Action
Awaiting Claude to begin work...

---
*Managed by Ralph Wiggum Persistence Loop*
"""
        
        task_file.write_text(content, encoding="utf-8")
        print(f"✓ Created task file: {task_file}")
        
        return task_file

    def read_task_file(self, task_file: Path) -> Dict[str, Any]:
        """Read and parse task file."""
        content = task_file.read_text(encoding="utf-8")
        
        # Extract YAML frontmatter
        metadata = {}
        body = content
        
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                yaml_content = parts[1]
                body = parts[2]
                
                # Simple YAML parsing
                for line in yaml_content.strip().split("\n"):
                    if ":" in line:
                        key, value = line.split(":", 1)
                        metadata[key.strip()] = value.strip()
        
        return {
            "metadata": metadata,
            "body": body,
            "content": content,
        }

    def update_task_file(
        self,
        task_file: Path,
        iteration: int,
        last_action: str,
        next_action: str,
        progress_log: Optional[List[str]] = None,
    ) -> None:
        """Update task file with progress."""
        task_data = self.read_task_file(task_file)
        metadata = task_data["metadata"]
        
        # Update metadata
        metadata["iteration"] = str(iteration)
        metadata["last_action"] = last_action
        metadata["next_action"] = next_action
        
        # Build new content
        content = f"""---
task_id: {metadata.get('task_id', 'unknown')}
objective: {metadata.get('objective', 'Unknown')}
created: {metadata.get('created', datetime.now().isoformat())}
status: in_progress
iteration: {iteration}
max_iterations: {self.max_iterations}
last_action: {last_action}
next_action: {next_action}
---

# Ralph Wiggum Task

## Objective
{metadata.get('objective', 'Unknown')}

## Context
{metadata.get('context', 'No additional context.')}

## Progress Log
"""
        if progress_log:
            for entry in progress_log:
                content += f"- {entry}\n"
        else:
            content += f"- [x] Iteration {iteration}: {last_action}\n"
        
        content += f"""
## Current Status
**Last Action:** {last_action}
**Next Action:** {next_action}

---
*Managed by Ralph Wiggum Persistence Loop - Iteration {iteration}/{self.max_iterations}*
"""
        
        task_file.write_text(content, encoding="utf-8")

    def is_task_complete(self, task_file: Path) -> bool:
        """
        Check if task is marked complete.
        
        Completion strategies:
        1. File moved to /Done/
        2. Status changed to 'complete'
        3. Contains <promise>TASK_COMPLETE</promise>
        """
        if not task_file.exists():
            # File moved (possibly to Done)
            return True
        
        content = task_file.read_text(encoding="utf-8")
        
        # Check for completion markers
        if "<promise>TASK_COMPLETE</promise>" in content:
            return True
        
        if "status: complete" in content:
            return True
        
        if "status: done" in content:
            return True
        
        return False

    def get_completion_strategy(self, task_file: Path) -> str:
        """Determine which completion strategy to use."""
        content = task_file.read_text(encoding="utf-8")
        
        if "<promise>" in content:
            return "promise_based"
        
        return "file_movement"

    def should_continue(self, task_file: Path) -> bool:
        """Check if loop should continue."""
        # Check max iterations
        if self.iteration >= self.max_iterations:
            print(f"⚠ Max iterations ({self.max_iterations}) reached")
            return False
        
        # Check if task complete
        if self.is_task_complete(task_file):
            print("✓ Task marked complete")
            return False
        
        # Check if file still exists
        if not task_file.exists():
            print("✓ Task file no longer exists (moved to Done?)")
            return False
        
        return True

    def inject_prompt(self, task_file: Path) -> str:
        """
        Generate prompt injection for next iteration.
        
        Returns:
            Prompt to inject
        """
        task_data = self.read_task_file(task_file)
        metadata = task_data["metadata"]
        
        prompt = f"""
## Ralph Wiggum Persistence Loop - Iteration {self.iteration + 1}

**Objective:** {metadata.get('objective', 'Complete the task')}

**Previous Action:** {metadata.get('last_action', 'None')}

**Next Action:** {metadata.get('next_action', 'Continue working')}

Continue working on this task. Take the next logical step toward completion.

When you have completed the task, mark it as complete by either:
1. Moving the task file to the /Done/ folder, OR
2. Adding <promise>TASK_COMPLETE</promise> to the task file

Remember: Keep working until the task is fully complete. Don't stop prematurely.
"""
        return prompt

    def log_iteration(
        self,
        task_file: Path,
        action: str,
        result: str,
        duration: float,
    ) -> None:
        """Log iteration to daily log file."""
        log_file = self.vault_path / "Logs" / f"{datetime.now().strftime('%Y-%m-%d')}.json"
        
        # Load or create log
        if log_file.exists():
            try:
                log_data = json.loads(log_file.read_text(encoding="utf-8"))
            except:
                log_data = {"date": datetime.now().isoformat(), "iterations": []}
        else:
            log_data = {"date": datetime.now().isoformat(), "iterations": []}
        
        # Add iteration log
        log_data["iterations"].append({
            "timestamp": datetime.now().isoformat(),
            "task_file": str(task_file),
            "iteration": self.iteration,
            "action": action,
            "result": result,
            "duration_seconds": duration,
        })
        
        # Save log
        log_file.write_text(json.dumps(log_data, indent=2), encoding="utf-8")

    async def run(
        self,
        objective: str,
        context: Optional[str] = None,
        constraints: Optional[List[str]] = None,
        claude_command: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Run Ralph Wiggum persistence loop.
        
        Args:
            objective: Task objective
            context: Additional context
            constraints: Task constraints
            claude_command: Optional claude command to run
        
        Returns:
            Dictionary with task result
        """
        print(f"\n{'='*60}")
        print(" RALPH WIGGUM PERSISTENCE LOOP - Gold Tier")
        print('='*60)
        print(f"\n🎯 Objective: {objective}")
        print(f"📊 Max iterations: {self.max_iterations}")
        print(f"⏱ Check interval: {self.check_interval}s")
        print('='*60)
        
        # Create task file
        task_file = self.create_task_file(objective, context, constraints)
        self.current_task = task_file
        self.start_time = datetime.now()
        
        # Initial prompt
        print(f"\n📝 Initial task file created")
        print(f"   Location: {task_file}")
        
        # Loop until complete or max iterations
        while self.should_continue(task_file):
            self.iteration += 1
            iteration_start = time.time()
            
            print(f"\n{'='*60}")
            print(f" ITERATION {self.iteration}/{self.max_iterations}")
            print('='*60)
            
            # Update task file
            self.update_task_file(
                task_file,
                iteration=self.iteration,
                last_action=f"Starting iteration {self.iteration}",
                next_action="Processing...",
            )
            
            # Inject prompt (in real implementation, this would trigger Claude)
            prompt = self.inject_prompt(task_file)
            print(f"\n💬 Prompt injected ({len(prompt)} chars)")
            
            # In real implementation, Claude would process here
            # For now, simulate with delay
            print(f"⏳ Working... (simulated)")
            await asyncio.sleep(self.check_interval)
            
            # Log iteration
            duration = time.time() - iteration_start
            self.log_iteration(
                task_file,
                action=f"Iteration {self.iteration}",
                result="completed",
                duration=duration,
            )
            
            # Check completion
            if self.is_task_complete(task_file):
                print("\n✓ Task completed!")
                break
        
        # Final status
        elapsed = datetime.now() - self.start_time
        
        if self.is_task_complete(task_file):
            print(f"\n{'='*60}")
            print(" ✅ TASK COMPLETE")
            print('='*60)
            print(f"   Total iterations: {self.iteration}")
            print(f"   Total time: {elapsed}")
            
            # Move to Done
            done_path = self.vault_path / "Done" / task_file.name
            try:
                task_file.rename(done_path)
                print(f"   Moved to: {done_path}")
            except:
                pass
            
            return {
                "success": True,
                "completed": True,
                "iterations": self.iteration,
                "elapsed_seconds": elapsed.total_seconds(),
                "task_file": str(task_file),
            }
        else:
            print(f"\n{'='*60}")
            print(" ⚠ MAX ITERATIONS REACHED")
            print('='*60)
            print(f"   Iterations: {self.iteration}")
            print(f"   Time: {elapsed}")
            print(f"   Task NOT completed")
            
            # Move to Needs_Action for human review
            needs_action_path = self.vault_path / "Needs_Action" / f"INCOMPLETE_{task_file.name}"
            try:
                task_file.rename(needs_action_path)
                print(f"   Moved to: {needs_action_path}")
            except:
                pass
            
            return {
                "success": False,
                "completed": False,
                "iterations": self.iteration,
                "elapsed_seconds": elapsed.total_seconds(),
                "reason": "max_iterations_reached",
            }


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Ralph Wiggum Persistence Loop")
    parser.add_argument("--task", type=str, required=True, help="Task objective")
    parser.add_argument("--context", type=str, help="Additional context")
    parser.add_argument("--max-iterations", type=int, default=10, help="Max iterations")
    parser.add_argument("--check-interval", type=int, default=30, help="Check interval (seconds)")
    parser.add_argument("--vault", type=str, help="Path to vault")
    
    args = parser.parse_args()
    
    loop = RalphWiggumLoop(
        vault_path=args.vault,
        max_iterations=args.max_iterations,
        check_interval=args.check_interval,
    )
    
    asyncio.run(loop.run(
        objective=args.task,
        context=args.context,
    ))


if __name__ == "__main__":
    main()
