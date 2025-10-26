"""Cost tracking with SQLite for Crew Coder."""

import sqlite3
import uuid
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from crew_coder.utils.config import Config


class CostTracker:
    """Track LLM costs in SQLite database."""

    def __init__(self, config: Optional[Config] = None):
        """
        Initialize cost tracker.

        Args:
            config: Configuration object (optional)
        """
        if config is None:
            config = Config()
            config.load()

        self.db_path = config.get_config_path() / "costs.db"
        self._ensure_connection()

    def _ensure_connection(self):
        """Ensure database exists and tables are created."""
        if not self.db_path.exists():
            # Database will be created by init command
            pass

    def start_execution(self, phase_name: str) -> str:
        """
        Start tracking a new phase execution.

        Args:
            phase_name: Name of the phase

        Returns:
            Execution ID
        """
        execution_id = str(uuid.uuid4())

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO executions (id, phase_name, started_at, status, total_cost)
            VALUES (?, ?, ?, ?, ?)
        """,
            (execution_id, phase_name, datetime.now().isoformat(), "in_progress", 0.0),
        )

        conn.commit()
        conn.close()

        return execution_id

    def record_task_cost(
        self,
        execution_id: str,
        task_description: str,
        agent: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        cost: float,
        execution_time: float,
        status: str = "completed",
    ) -> str:
        """
        Record cost for a task.

        Args:
            execution_id: ID of the execution
            task_description: Description of the task
            agent: Agent name
            model: Model used
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            cost: Cost in dollars
            execution_time: Execution time in seconds
            status: Task status

        Returns:
            Task ID
        """
        task_id = str(uuid.uuid4())

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO tasks (
                id, execution_id, task_description, agent, model,
                input_tokens, output_tokens, cost, execution_time,
                status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                task_id,
                execution_id,
                task_description,
                agent,
                model,
                input_tokens,
                output_tokens,
                cost,
                execution_time,
                status,
                datetime.now().isoformat(),
            ),
        )

        # Update total cost in execution
        cursor.execute(
            """
            UPDATE executions
            SET total_cost = total_cost + ?
            WHERE id = ?
        """,
            (cost, execution_id),
        )

        conn.commit()
        conn.close()

        return task_id

    def record_api_call(
        self,
        task_id: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        cost: float,
    ):
        """
        Record an individual API call.

        Args:
            task_id: ID of the task (optional)
            model: Model used
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            cost: Cost in dollars
        """
        api_call_id = str(uuid.uuid4())

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO api_calls (id, task_id, model, input_tokens, output_tokens, cost, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (
                api_call_id,
                task_id,
                model,
                input_tokens,
                output_tokens,
                cost,
                datetime.now().isoformat(),
            ),
        )

        conn.commit()
        conn.close()

    def complete_execution(self, execution_id: str, status: str = "completed"):
        """
        Mark execution as complete.

        Args:
            execution_id: ID of the execution
            status: Final status ("completed" or "failed")
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE executions
            SET completed_at = ?, status = ?
            WHERE id = ?
        """,
            (datetime.now().isoformat(), status, execution_id),
        )

        conn.commit()
        conn.close()

    def get_total_cost(self) -> float:
        """
        Get total cost across all executions.

        Returns:
            Total cost in dollars
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT SUM(total_cost) FROM executions")
        result = cursor.fetchone()

        conn.close()

        return result[0] if result[0] else 0.0

    def get_costs_by_agent(self) -> Dict[str, float]:
        """
        Get cost breakdown by agent.

        Returns:
            Dictionary mapping agent name to cost
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT agent, SUM(cost)
            FROM tasks
            GROUP BY agent
        """
        )

        results = cursor.fetchall()
        conn.close()

        return {agent: cost for agent, cost in results}

    def get_costs_by_phase(self) -> Dict[str, float]:
        """
        Get cost breakdown by phase.

        Returns:
            Dictionary mapping phase name to cost
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT phase_name, total_cost
            FROM executions
            ORDER BY started_at DESC
        """
        )

        results = cursor.fetchall()
        conn.close()

        return {phase: cost for phase, cost in results}

    def get_recent_executions(self, limit: int = 10) -> List[Dict]:
        """
        Get recent executions.

        Args:
            limit: Maximum number of executions to return

        Returns:
            List of execution dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, phase_name, started_at, completed_at, status, total_cost
            FROM executions
            ORDER BY started_at DESC
            LIMIT ?
        """,
            (limit,),
        )

        columns = ["id", "phase_name", "started_at", "completed_at", "status", "total_cost"]
        results = [dict(zip(columns, row)) for row in cursor.fetchall()]

        conn.close()

        return results

    def get_execution_details(self, execution_id: str) -> Optional[Dict]:
        """
        Get details for a specific execution.

        Args:
            execution_id: ID of the execution

        Returns:
            Execution dictionary or None if not found
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get execution info
        cursor.execute(
            """
            SELECT id, phase_name, started_at, completed_at, status, total_cost
            FROM executions
            WHERE id = ?
        """,
            (execution_id,),
        )

        row = cursor.fetchone()
        if not row:
            conn.close()
            return None

        columns = ["id", "phase_name", "started_at", "completed_at", "status", "total_cost"]
        execution = dict(zip(columns, row))

        # Get tasks for this execution
        cursor.execute(
            """
            SELECT id, task_description, agent, model, input_tokens, output_tokens,
                   cost, execution_time, status, created_at
            FROM tasks
            WHERE execution_id = ?
            ORDER BY created_at
        """,
            (execution_id,),
        )

        task_columns = [
            "id",
            "task_description",
            "agent",
            "model",
            "input_tokens",
            "output_tokens",
            "cost",
            "execution_time",
            "status",
            "created_at",
        ]
        execution["tasks"] = [dict(zip(task_columns, row)) for row in cursor.fetchall()]

        conn.close()

        return execution
