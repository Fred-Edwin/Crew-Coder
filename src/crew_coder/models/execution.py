"""Execution state data model for Crew Coder."""

from dataclasses import dataclass, asdict
from typing import Optional, Dict
from datetime import datetime
import json


@dataclass
class ExecutionState:
    """Represents the current execution state."""

    current_phase: Optional[str] = None
    current_task_index: int = 0
    total_cost: float = 0.0
    tasks_completed: int = 0
    last_activity: Optional[str] = None

    def to_dict(self) -> Dict:
        """Convert state to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> "ExecutionState":
        """Create state from dictionary."""
        return cls(**data)

    def to_json(self) -> str:
        """Convert state to JSON string."""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> "ExecutionState":
        """Create state from JSON string."""
        data = json.loads(json_str)
        return cls.from_dict(data)

    def update_activity(self):
        """Update last activity timestamp."""
        self.last_activity = datetime.now().isoformat()

    def start_phase(self, phase_name: str):
        """
        Start a new phase.

        Args:
            phase_name: Name of the phase
        """
        self.current_phase = phase_name
        self.current_task_index = 0
        self.update_activity()

    def complete_task(self, cost: float):
        """
        Mark a task as completed.

        Args:
            cost: Cost of the task
        """
        self.current_task_index += 1
        self.tasks_completed += 1
        self.total_cost += cost
        self.update_activity()

    def complete_phase(self):
        """Mark current phase as complete."""
        self.current_phase = None
        self.current_task_index = 0
        self.update_activity()

    def is_phase_in_progress(self) -> bool:
        """Check if a phase is currently in progress."""
        return self.current_phase is not None
