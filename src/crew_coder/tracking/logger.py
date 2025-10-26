"""Execution logging for Crew Coder."""

import json
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
from crew_coder.utils.config import Config


class ExecutionLogger:
    """Log execution details to files."""

    def __init__(self, config: Optional[Config] = None):
        """
        Initialize execution logger.

        Args:
            config: Configuration object
        """
        if config is None:
            config = Config()
            config.load()

        self.config = config
        self.logs_dir = config.get_config_path() / "logs"
        self.logs_dir.mkdir(exist_ok=True)

    def log_execution(
        self,
        phase_name: str,
        execution_data: Dict[str, Any],
    ):
        """
        Log execution details to file.

        Args:
            phase_name: Name of the phase
            execution_data: Execution details dictionary
        """
        # Create log filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_phase_name = phase_name.lower().replace(" ", "_").replace(":", "")
        log_file = self.logs_dir / f"{safe_phase_name}_{timestamp}.json"

        # Add timestamp to data
        execution_data["logged_at"] = datetime.now().isoformat()

        # Write log
        try:
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(execution_data, f, indent=2)
        except Exception:
            pass  # Logging is not critical

    def log_error(self, phase_name: str, error: str, context: Optional[Dict] = None):
        """
        Log error to file.

        Args:
            phase_name: Name of the phase
            error: Error message
            context: Optional context data
        """
        error_data = {
            "phase": phase_name,
            "error": error,
            "context": context or {},
            "timestamp": datetime.now().isoformat(),
        }

        self.log_execution(f"{phase_name}_error", error_data)

    def get_recent_logs(self, limit: int = 10) -> list:
        """
        Get recent log files.

        Args:
            limit: Maximum number of logs to return

        Returns:
            List of log file paths
        """
        log_files = sorted(
            self.logs_dir.glob("*.json"),
            key=lambda x: x.stat().st_mtime,
            reverse=True,
        )

        return log_files[:limit]
