"""
CEO Briefing Generator - Gold Tier

Generates comprehensive weekly/monthly CEO briefings including:
- Revenue summary
- Completed tasks
- Bottlenecks analysis
- Cash flow status
- Key metrics
- Proactive suggestions

Usage:
    python src/orchestration/ceo_briefing.py

Or schedule weekly:
    python src/orchestration/ceo_briefing.py --weekly
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()


class CEOBriefingGenerator:
    """Generate CEO briefings from vault data."""

    def __init__(self, vault_path: Optional[str] = None):
        """
        Initialize briefing generator.
        
        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path) if vault_path else Path(__file__).parent.parent / "vault"
        self.logs_path = self.vault_path / "Logs"
        self.briefings_path = self.vault_path / "Briefings"
        self.done_path = self.vault_path / "Done"
        self.accounting_path = self.vault_path / "Accounting"
        
        # Ensure directories exist
        self.briefings_path.mkdir(parents=True, exist_ok=True)
        self.logs_path.mkdir(parents=True, exist_ok=True)

    def get_week_date_range(self, weeks_ago: int = 0) -> tuple:
        """Get Monday-Sunday date range for specified week."""
        today = datetime.now()
        # Go to previous week if specified
        if weeks_ago > 0:
            today = today - timedelta(weeks=weeks_ago)
        
        # Find last Monday
        days_since_monday = today.weekday()
        last_monday = today - timedelta(days=days_since_monday)
        
        # Sunday of same week
        next_sunday = last_monday + timedelta(days=6)
        
        return last_monday, next_sunday

    def read_completed_tasks(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """Read completed tasks from /Done folder."""
        tasks = []
        
        if not self.done_path.exists():
            return tasks
        
        for file in self.done_path.glob("*.md"):
            try:
                content = file.read_text(encoding="utf-8")
                
                # Extract YAML frontmatter
                if content.startswith("---"):
                    parts = content.split("---", 2)
                    if len(parts) >= 3:
                        yaml_content = parts[1]
                        
                        # Simple YAML parsing
                        metadata = {}
                        for line in yaml_content.strip().split("\n"):
                            if ":" in line:
                                key, value = line.split(":", 1)
                                metadata[key.strip()] = value.strip()
                        
                        # Check if completed in date range
                        completed_str = metadata.get("completed", "")
                        if completed_str:
                            try:
                                completed_date = datetime.fromisoformat(completed_str.replace("Z", "+00:00"))
                                if start_date <= completed_date <= end_date:
                                    tasks.append({
                                        "file": file.name,
                                        "title": metadata.get("title", file.stem),
                                        "type": metadata.get("type", "task"),
                                        "completed": completed_str,
                                        "status": metadata.get("status", "done"),
                                    })
                            except:
                                pass
            except Exception as e:
                print(f"⚠ Error reading {file}: {e}")
        
        return tasks

    def read_daily_logs(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """Read daily activity logs."""
        logs = []
        
        if not self.logs_path.exists():
            return logs
        
        for file in self.logs_path.glob("*.json"):
            try:
                # Parse date from filename (YYYY-MM-DD.json)
                date_str = file.stem
                log_date = datetime.strptime(date_str, "%Y-%m-%d")
                
                if start_date <= log_date <= end_date:
                    content = file.read_text(encoding="utf-8")
                    log_data = json.loads(content)
                    logs.append({
                        "date": date_str,
                        "data": log_data,
                    })
            except Exception as e:
                print(f"⚠ Error reading {file}: {e}")
        
        return sorted(logs, key=lambda x: x["date"])

    def get_revenue_data(self) -> Dict[str, Any]:
        """Get revenue data from accounting folder or Odoo."""
        revenue = {
            "this_week": 0,
            "mtd": 0,
            "goal": 0,
            "outstanding": 0,
        }
        
        # Try to read from accounting folder
        current_month_file = self.accounting_path / f"{datetime.now().strftime('%Y_%m')}_transactions.md"
        
        if current_month_file.exists():
            try:
                content = current_month_file.read_text(encoding="utf-8")
                # Simple parsing - look for amount patterns
                import re
                amounts = re.findall(r'\$?(\d+(?:,\d{3})*(?:\.\d{2})?)', content)
                for amt in amounts:
                    try:
                        value = float(amt.replace(",", ""))
                        if value > 0:
                            revenue["mtd"] += value
                    except:
                        pass
            except:
                pass
        
        # Try Odoo if configured
        try:
            odoo_configured = os.getenv("ODOO_URL") and os.getenv("ODOO_API_KEY")
            if odoo_configured:
                # Import Odoo client
                sys.path.insert(0, str(Path(__file__).parent / "mcp_servers"))
                from odoo_mcp import odoo_get_revenue_summary, odoo_get_unpaid_invoices
                
                import asyncio
                
                async def get_odoo_data():
                    revenue_data = await odoo_get_revenue_summary(30)
                    unpaid_data = await odoo_get_unpaid_invoices()
                    return revenue_data, unpaid_data
                
                try:
                    revenue_30, unpaid = asyncio.run(get_odoo_data())
                    if revenue_30.get("success"):
                        revenue["mtd"] = revenue_30.get("net_revenue", 0)
                        revenue["outstanding"] = revenue_30.get("outstanding_receivables", 0)
                    if unpaid.get("success"):
                        revenue["outstanding"] = unpaid.get("total_amount", 0)
                except:
                    pass
        except:
            pass
        
        return revenue

    def identify_bottlenecks(self, tasks: List[Dict], logs: List[Dict]) -> List[Dict[str, Any]]:
        """Identify bottlenecks from tasks and logs."""
        bottlenecks = []
        
        # Analyze task completion times
        task_types = {}
        for task in tasks:
            task_type = task.get("type", "unknown")
            if task_type not in task_types:
                task_types[task_type] = []
            task_types[task_type].append(task)
        
        # Check for patterns
        for task_type, type_tasks in task_types.items():
            if len(type_tasks) < 3:
                continue
            
            # Check for repeated tasks (might indicate bottleneck)
            if len(type_tasks) > 5:
                bottlenecks.append({
                    "type": "high_volume",
                    "task_type": task_type,
                    "count": len(type_tasks),
                    "suggestion": f"Consider automating {task_type} tasks",
                })
        
        # Check logs for errors
        error_count = 0
        for log in logs:
            log_data = log.get("data", {})
            if isinstance(log_data, dict):
                actions = log_data.get("actions", [])
                for action in actions:
                    if action.get("result") == "error" or action.get("error"):
                        error_count += 1
        
        if error_count > 5:
            bottlenecks.append({
                "type": "high_errors",
                "error_count": error_count,
                "suggestion": "Review error logs and fix recurring issues",
            })
        
        return bottlenecks

    def get_key_metrics(self, tasks: List[Dict], revenue: Dict) -> Dict[str, Any]:
        """Calculate key performance metrics."""
        metrics = {
            "tasks_completed": len(tasks),
            "avg_tasks_per_day": len(tasks) / 7,  # Assuming weekly
            "revenue_this_week": revenue.get("this_week", 0),
            "revenue_mtd": revenue.get("mtd", 0),
            "outstanding_receivables": revenue.get("outstanding", 0),
        }
        
        # Calculate task completion rate
        if tasks:
            task_by_type = {}
            for task in tasks:
                task_type = task.get("type", "other")
                task_by_type[task_type] = task_by_type.get(task_type, 0) + 1
            metrics["tasks_by_type"] = task_by_type
        
        return metrics

    def generate_suggestions(self, revenue: Dict, bottlenecks: List, metrics: Dict) -> List[Dict[str, str]]:
        """Generate proactive suggestions."""
        suggestions = []
        
        # Revenue-based suggestions
        if revenue.get("outstanding", 0) > 1000:
            suggestions.append({
                "category": "Cash Flow",
                "priority": "high",
                "suggestion": f"${revenue['outstanding']:.2f} in outstanding receivables - consider follow-up on overdue invoices",
                "action": "Review unpaid invoices and send reminders",
            })
        
        # Bottleneck-based suggestions
        for bottleneck in bottlenecks:
            suggestions.append({
                "category": "Efficiency",
                "priority": "medium",
                "suggestion": bottleneck.get("suggestion", ""),
                "action": "Review and implement automation",
            })
        
        # Task volume suggestions
        if metrics.get("avg_tasks_per_day", 0) > 10:
            suggestions.append({
                "category": "Workload",
                "priority": "medium",
                "suggestion": "High task volume detected - consider prioritization",
                "action": "Review task priorities and delegate",
            })
        
        return suggestions

    def generate_briefing(
        self,
        weeks_ago: int = 0,
        include_metrics: bool = True,
        include_suggestions: bool = True,
    ) -> str:
        """
        Generate CEO briefing document.
        
        Args:
            weeks_ago: Which week to generate (0 = last week, 1 = week before, etc.)
            include_metrics: Include key metrics section
            include_suggestions: Include proactive suggestions
        
        Returns:
            Markdown briefing content
        """
        # Get date range
        start_date, end_date = self.get_week_date_range(weeks_ago)
        
        # Gather data
        tasks = self.read_completed_tasks(start_date, end_date)
        logs = self.read_daily_logs(start_date, end_date)
        revenue = self.get_revenue_data()
        bottlenecks = self.identify_bottlenecks(tasks, logs)
        metrics = self.get_key_metrics(tasks, revenue)
        suggestions = self.generate_suggestions(revenue, bottlenecks, metrics)
        
        # Generate briefing
        period_label = "Last Week" if weeks_ago == 0 else f"{weeks_ago} Weeks Ago"
        
        briefing = f"""# Monday Morning CEO Briefing

**Period:** {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}  
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}  
**Report Type:** {period_label}

---

## Executive Summary

This week, the AI Employee completed **{len(tasks)} tasks** with revenue of **${revenue.get('mtd', 0):,.2f}** MTD.

"""
        
        # Revenue Section
        briefing += f"""## Revenue

| Metric | Amount |
|--------|--------|
| **This Week** | ${revenue.get('this_week', 0):,.2f} |
| **Month-to-Date** | ${revenue.get('mtd', 0):,.2f} |
| **Outstanding Receivables** | ${revenue.get('outstanding', 0):,.2f} |

"""
        
        # Completed Tasks Section
        briefing += """## Completed Tasks

"""
        if tasks:
            briefing += "| Task | Type | Completed |\n"
            briefing += "|------|------|-----------|\n"
            for task in tasks[:20]:  # Limit to 20
                briefing += f"| {task['title']} | {task['type']} | {task['completed'][:10]} |\n"
            if len(tasks) > 20:
                briefing += f"\n*...and {len(tasks) - 20} more tasks*\n"
        else:
            briefing += "*No tasks completed this period*\n"
        
        briefing += "\n"
        
        # Bottlenecks Section
        briefing += """## Bottlenecks

"""
        if bottlenecks:
            for bn in bottlenecks:
                briefing += f"- **{bn['type']}**: {bn.get('suggestion', 'N/A')}\n"
        else:
            briefing += "*No significant bottlenecks identified*\n"
        
        briefing += "\n"
        
        # Key Metrics Section
        if include_metrics:
            briefing += """## Key Metrics

"""
            briefing += f"| Metric | Value |\n"
            briefing += "|--------|-------|\n"
            briefing += f"| Tasks Completed | {metrics['tasks_completed']} |\n"
            briefing += f"| Avg Tasks/Day | {metrics['avg_tasks_per_day']:.1f} |\n"
            briefing += f"| Revenue MTD | ${metrics['revenue_mtd']:,.2f} |\n"
            briefing += f"| Outstanding Receivables | ${metrics['outstanding_receivables']:,.2f} |\n"
            briefing += "\n"
        
        # Proactive Suggestions Section
        if include_suggestions and suggestions:
            briefing += """## Proactive Suggestions

"""
            for sug in suggestions:
                briefing += f"### {sug['category']} ({sug['priority'].upper()})\n"
                briefing += f"**Suggestion:** {sug['suggestion']}\n\n"
                briefing += f"**Action:** {sug['action']}\n\n"
                briefing += "---\n\n"
        
        # Upcoming Deadlines
        briefing += """## Upcoming Deadlines

*Check calendar for upcoming deadlines*

"""
        
        # Footer
        briefing += f"""---

*Generated automatically by AI Employee FTE - Gold Tier*
*Next briefing: {datetime.now() + timedelta(days=7):%Y-%m-%d}*
"""
        
        return briefing

    def save_briefing(self, content: str, filename: Optional[str] = None) -> Path:
        """Save briefing to file."""
        if filename is None:
            filename = f"Briefing_{datetime.now().strftime('%Y-%m-%d')}.md"
        
        filepath = self.briefings_path / filename
        filepath.write_text(content, encoding="utf-8")
        
        print(f"✓ Briefing saved: {filepath}")
        return filepath

    def run(self, weeks_ago: int = 0, save: bool = True) -> str:
        """
        Generate and optionally save briefing.
        
        Args:
            weeks_ago: Which week to generate
            save: Whether to save to file
        
        Returns:
            Briefing content
        """
        print(f"\n{'='*60}")
        print(" CEO BRIEFING GENERATOR - Gold Tier")
        print('='*60)
        print(f"\nGenerating briefing for week {weeks_ago + 1} weeks ago...")
        
        content = self.generate_briefing(weeks_ago=weeks_ago)
        
        if save:
            self.save_briefing(content)
        
        print("\n" + "="*60)
        print(" BRIEFING PREVIEW")
        print("="*60)
        print(content[:2000] + "..." if len(content) > 2000 else content)
        print("="*60)
        
        return content


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="CEO Briefing Generator")
    parser.add_argument("--weekly", action="store_true", help="Generate weekly briefing")
    parser.add_argument("--weeks-ago", type=int, default=0, help="Generate briefing for N weeks ago")
    parser.add_argument("--no-save", action="store_true", help="Don't save to file")
    parser.add_argument("--vault", type=str, help="Path to vault directory")
    
    args = parser.parse_args()
    
    generator = CEOBriefingGenerator(vault_path=args.vault)
    generator.run(weeks_ago=args.weeks_ago, save=not args.no_save)


if __name__ == "__main__":
    main()
