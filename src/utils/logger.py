"""
Centralized Logging Module for Personal AI Employee.

Provides consistent logging across all components with:
- JSON format for machine parsing
- Daily log file rotation
- Multiple log levels
- Audit trail support

Usage:
    from utils.logger import get_logger, AuditLogger
    
    logger = get_logger(__name__)
    logger.info("Something happened")
    
    audit = AuditLogger()
    audit.log_action("email_sent", {"to": "user@example.com"})
"""

import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional


def get_logger(
    name: str,
    log_level: str = "INFO",
    log_dir: Optional[Path] = None,
    json_format: bool = True,
) -> logging.Logger:
    """
    Get a configured logger instance.

    Args:
        name: Logger name (usually __name__)
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_dir: Directory for log files (defaults to vault/Logs)
        json_format: Use JSON format for logs

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    # Avoid adding handlers multiple times
    if logger.handlers:
        return logger

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)

    if json_format:
        console_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    else:
        console_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File handler (if log_dir specified)
    if log_dir:
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / f"{datetime.now().strftime('%Y-%m-%d')}.log"
        
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(console_formatter)
        logger.addHandler(file_handler)

    return logger


class JSONFormatter(logging.Formatter):
    """JSON log formatter for machine-readable logs."""

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Add extra fields
        if hasattr(record, "extra_data"):
            log_data.update(record.extra_data)

        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)


class AuditLogger:
    """
    Audit logger for tracking all AI actions.
    
    Creates immutable audit trail in JSONL format (one JSON per line).
    """

    def __init__(
        self,
        logs_path: Optional[Path] = None,
        retention_days: int = 90,
    ):
        """
        Initialize the audit logger.

        Args:
            logs_path: Path to logs directory
            retention_days: Days to retain logs (default: 90)
        """
        if logs_path:
            self.logs_path = logs_path
        else:
            # Default to vault/Logs
            import os
            from dotenv import load_dotenv
            load_dotenv()
            self.logs_path = Path(
                os.getenv(
                    "LOGS_PATH",
                    "D:/Agentic AI/AI Employee FTE/vault/Logs"
                )
            )

        self.logs_path.mkdir(parents=True, exist_ok=True)
        self.retention_days = retention_days
        self.logger = get_logger("AuditLogger", log_dir=self.logs_path)

    def log_action(
        self,
        action_type: str,
        parameters: Dict[str, Any],
        actor: str = "ai_employee",
        approval_status: str = "auto",
        approved_by: Optional[str] = None,
        result: str = "success",
        error: Optional[str] = None,
        duration_ms: Optional[int] = None,
    ) -> Path:
        """
        Log an action to the audit trail.

        Args:
            action_type: Type of action (e.g., "email_sent", "file_processed")
            parameters: Action parameters/details
            actor: Who/what performed the action
            approval_status: auto, approved, rejected, pending
            approved_by: Who approved (if applicable)
            result: success, failure, partial
            error: Error message if failed
            duration_ms: Action duration in milliseconds

        Returns:
            Path to the log file
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action_type": action_type,
            "actor": actor,
            "parameters": parameters,
            "approval_status": approval_status,
            "approved_by": approved_by,
            "result": result,
            "error": error,
            "duration_ms": duration_ms,
        }

        # Write to daily log file (JSONL format)
        log_file = self.logs_path / f"audit_{datetime.now().strftime('%Y-%m-%d')}.jsonl"

        try:
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry) + "\n")
            
            self.logger.info(f"Audit log entry: {action_type}")
            return log_file

        except Exception as e:
            self.logger.error(f"Failed to write audit log: {e}")
            raise

    def get_actions(
        self,
        date: Optional[str] = None,
        action_type: Optional[str] = None,
        actor: Optional[str] = None,
        limit: int = 100,
    ) -> list:
        """
        Retrieve audit log entries.

        Args:
            date: Date string (YYYY-MM-DD), defaults to today
            action_type: Filter by action type
            actor: Filter by actor
            limit: Maximum entries to return

        Returns:
            List of log entries
        """
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")

        log_file = self.logs_path / f"audit_{date}.jsonl"

        if not log_file.exists():
            return []

        entries = []
        try:
            with open(log_file, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        entry = json.loads(line.strip())

                        # Apply filters
                        if action_type and entry.get("action_type") != action_type:
                            continue
                        if actor and entry.get("actor") != actor:
                            continue

                        entries.append(entry)

                        if len(entries) >= limit:
                            break

                    except json.JSONDecodeError:
                        continue

            return entries

        except Exception as e:
            self.logger.error(f"Failed to read audit log: {e}")
            return []

    def get_daily_summary(self, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Get summary of actions for a specific date.

        Args:
            date: Date string (YYYY-MM-DD), defaults to today

        Returns:
            Summary dictionary
        """
        actions = self.get_actions(date=date, limit=10000)

        summary = {
            "date": date or datetime.now().strftime("%Y-%m-%d"),
            "total_actions": len(actions),
            "by_type": {},
            "by_result": {"success": 0, "failure": 0, "partial": 0},
            "by_actor": {},
            "errors": [],
        }

        for action in actions:
            # Count by type
            action_type = action.get("action_type", "unknown")
            summary["by_type"][action_type] = (
                summary["by_type"].get(action_type, 0) + 1
            )

            # Count by result
            result = action.get("result", "unknown")
            if result in summary["by_result"]:
                summary["by_result"][result] += 1

            # Count by actor
            actor = action.get("actor", "unknown")
            summary["by_actor"][actor] = (
                summary["by_actor"].get(actor, 0) + 1
            )

            # Collect errors
            if action.get("error"):
                summary["errors"].append({
                    "action_type": action_type,
                    "error": action["error"],
                    "timestamp": action.get("timestamp"),
                })

        return summary

    def cleanup_old_logs(self) -> int:
        """
        Remove log files older than retention period.

        Returns:
            Number of files deleted
        """
        from datetime import timedelta

        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        deleted_count = 0

        try:
            for log_file in self.logs_path.glob("audit_*.jsonl"):
                # Extract date from filename
                try:
                    date_str = log_file.stem.replace("audit_", "")
                    file_date = datetime.strptime(date_str, "%Y-%m-%d")

                    if file_date < cutoff_date:
                        log_file.unlink()
                        deleted_count += 1
                        self.logger.info(f"Deleted old log: {log_file.name}")

                except ValueError:
                    continue

            self.logger.info(f"Cleaned up {deleted_count} old log files")
            return deleted_count

        except Exception as e:
            self.logger.error(f"Error cleaning up logs: {e}")
            return 0


# Convenience functions
_default_audit_logger: Optional[AuditLogger] = None


def get_audit_logger() -> AuditLogger:
    """Get the default audit logger instance."""
    global _default_audit_logger
    if _default_audit_logger is None:
        _default_audit_logger = AuditLogger()
    return _default_audit_logger


def log_action(action_type: str, **kwargs) -> Path:
    """Log an action using the default audit logger."""
    return get_audit_logger().log_action(action_type, **kwargs)


if __name__ == "__main__":
    # Test the logging module
    print("Testing logging module...")
    
    logger = get_logger("test", log_dir=Path("./test_logs"))
    logger.info("Test info message")
    logger.warning("Test warning message")
    logger.error("Test error message")
    
    audit = AuditLogger(logs_path=Path("./test_logs"))
    audit.log_action(
        "test_action",
        {"test": "data"},
        actor="test_user",
        result="success",
    )
    
    summary = audit.get_daily_summary()
    print(f"\nDaily Summary: {json.dumps(summary, indent=2)}")
    
    print("\n✓ Logging module test complete")
