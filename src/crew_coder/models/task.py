"""Task data model for Crew Coder."""

from dataclasses import dataclass, asdict, field
from typing import Optional, Dict, List
from enum import Enum
from datetime import datetime
import json


class TaskType(str, Enum):
    """Types of tasks that can be executed."""

    CREATE_FILE = "CREATE_FILE"
    MODIFY_FILE = "MODIFY_FILE"
    CREATE_MODEL = "CREATE_MODEL"
    CREATE_API = "CREATE_API"


class TaskStatus(str, Enum):
    """Status of task execution."""

    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass
class Task:
    """Represents a single development task."""

    id: str
    description: str
    type: TaskType
    files: List[str]
    complexity: str  # "simple", "medium", "complex"
    agent: str  # "Coordinator" or "Junior Developer"
    status: TaskStatus = TaskStatus.PENDING

    # Execution details (populated after execution)
    output: Optional[str] = None
    cost: float = 0.0
    execution_time: float = 0.0
    tokens_used: Optional[Dict[str, int]] = None
    error: Optional[str] = None
    created_at: Optional[str] = None
    completed_at: Optional[str] = None

    def __post_init__(self):
        """Initialize timestamps and convert enum strings."""
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

        # Convert string to enum if needed
        if isinstance(self.type, str):
            self.type = TaskType(self.type)
        if isinstance(self.status, str):
            self.status = TaskStatus(self.status)

    def to_dict(self) -> Dict:
        """Convert task to dictionary."""
        data = asdict(self)
        # Convert enums to strings for JSON serialization
        data["type"] = self.type.value
        data["status"] = self.status.value
        return data

    @classmethod
    def from_dict(cls, data: Dict) -> "Task":
        """Create task from dictionary."""
        # Create a copy to avoid modifying the original
        data = data.copy()

        # Convert string values to enums
        if "type" in data and isinstance(data["type"], str):
            data["type"] = TaskType(data["type"])
        if "status" in data and isinstance(data["status"], str):
            data["status"] = TaskStatus(data["status"])

        return cls(**data)

    def to_json(self) -> str:
        """Convert task to JSON string."""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> "Task":
        """Create task from JSON string."""
        data = json.loads(json_str)
        return cls.from_dict(data)

    def mark_started(self):
        """Mark task as in progress."""
        self.status = TaskStatus.IN_PROGRESS

    def mark_completed(self, output: str, cost: float, execution_time: float, tokens: Dict[str, int]):
        """
        Mark task as completed.

        Args:
            output: Generated code/content
            cost: Cost in dollars
            execution_time: Execution time in seconds
            tokens: Token usage dictionary
        """
        self.status = TaskStatus.COMPLETED
        self.output = output
        self.cost = cost
        self.execution_time = execution_time
        self.tokens_used = tokens
        self.completed_at = datetime.now().isoformat()

    def mark_failed(self, error: str):
        """
        Mark task as failed.

        Args:
            error: Error message
        """
        self.status = TaskStatus.FAILED
        self.error = error
        self.completed_at = datetime.now().isoformat()

    def is_completed(self) -> bool:
        """Check if task is completed."""
        return self.status == TaskStatus.COMPLETED

    def is_failed(self) -> bool:
        """Check if task failed."""
        return self.status == TaskStatus.FAILED

    def is_pending(self) -> bool:
        """Check if task is pending."""
        return self.status == TaskStatus.PENDING
