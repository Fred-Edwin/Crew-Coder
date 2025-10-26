"""Plan data model for Crew Coder."""

from dataclasses import dataclass, asdict
from typing import List, Dict
from datetime import datetime
import json
from crew_coder.models.task import Task


@dataclass
class Plan:
    """Represents an execution plan for a phase."""

    phase_name: str
    tasks: List[Task]
    estimated_cost: float
    created_at: str
    executed: bool = False

    def __post_init__(self):
        """Initialize created_at if not provided."""
        if not self.created_at:
            self.created_at = datetime.now().isoformat()

        # Convert task dictionaries to Task objects if needed
        if self.tasks and isinstance(self.tasks[0], dict):
            self.tasks = [Task.from_dict(t) for t in self.tasks]

    def to_dict(self) -> Dict:
        """Convert plan to dictionary."""
        return {
            "phase_name": self.phase_name,
            "tasks": [task.to_dict() for task in self.tasks],
            "estimated_cost": self.estimated_cost,
            "created_at": self.created_at,
            "executed": self.executed,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "Plan":
        """Create plan from dictionary."""
        return cls(**data)

    def to_json(self) -> str:
        """Convert plan to JSON string."""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> "Plan":
        """Create plan from JSON string."""
        data = json.loads(json_str)
        return cls.from_dict(data)

    def get_task_count(self) -> int:
        """Get total number of tasks."""
        return len(self.tasks)

    def get_completed_count(self) -> int:
        """Get number of completed tasks."""
        return sum(1 for task in self.tasks if task.is_completed())

    def get_failed_count(self) -> int:
        """Get number of failed tasks."""
        return sum(1 for task in self.tasks if task.is_failed())

    def get_total_cost(self) -> float:
        """Get total actual cost of executed tasks."""
        return sum(task.cost for task in self.tasks)

    def is_complete(self) -> bool:
        """Check if all tasks are completed."""
        return all(task.is_completed() for task in self.tasks)

    def has_failures(self) -> bool:
        """Check if any tasks failed."""
        return any(task.is_failed() for task in self.tasks)

    def get_next_pending_task(self) -> Task:
        """Get next pending task or None."""
        for task in self.tasks:
            if task.is_pending():
                return task
        return None
