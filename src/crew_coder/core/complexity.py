"""Task complexity estimation for Crew Coder."""

from typing import Dict
from crew_coder.models.task import Task, TaskType

# Security-sensitive keywords that indicate complex tasks
SECURITY_KEYWORDS = [
    "auth", "authentication", "authorization",
    "payment", "crypto", "encryption", "decrypt",
    "security", "oauth", "jwt", "token",
    "password", "hash", "bcrypt",
    "permission", "role", "access control",
]

# Complex task indicators
COMPLEX_KEYWORDS = [
    "algorithm", "optimization", "performance",
    "concurrent", "parallel", "async",
    "migration", "refactor", "restructure",
    "integration", "third-party",
]


def estimate_task_complexity(task_description: str, task_type: str) -> str:
    """
    Estimate task complexity based on description and type.

    Args:
        task_description: Description of the task
        task_type: Type of task (CREATE_FILE, MODIFY_FILE, etc.)

    Returns:
        Complexity level: "simple", "medium", or "complex"
    """
    description_lower = task_description.lower()

    # Check for security-sensitive keywords
    if any(keyword in description_lower for keyword in SECURITY_KEYWORDS):
        return "complex"

    # Check for complex keywords
    if any(keyword in description_lower for keyword in COMPLEX_KEYWORDS):
        return "medium"

    # Task type based complexity
    if task_type == TaskType.CREATE_MODEL.value:
        # Models are usually simple
        return "simple"
    elif task_type == TaskType.CREATE_API.value:
        # APIs can be medium unless very basic CRUD
        if "crud" in description_lower or "basic" in description_lower:
            return "simple"
        return "medium"
    elif task_type == TaskType.MODIFY_FILE.value:
        # Modifications are usually medium
        return "medium"
    elif task_type == TaskType.CREATE_FILE.value:
        # New files are usually simple
        return "simple"

    # Default to simple
    return "simple"


def should_warn_about_complexity(task: Task) -> bool:
    """
    Check if we should warn user about task complexity.

    Args:
        task: Task to check

    Returns:
        True if should warn
    """
    if task.complexity == "complex":
        return True

    description_lower = task.description.lower()
    if any(keyword in description_lower for keyword in SECURITY_KEYWORDS):
        return True

    return False


def estimate_token_usage(task: Task) -> Dict[str, int]:
    """
    Estimate token usage for a task.

    Args:
        task: Task to estimate

    Returns:
        Dictionary with estimated input_tokens and output_tokens
    """
    # Base estimates by complexity
    complexity_estimates = {
        "simple": {"input": 500, "output": 300},
        "medium": {"input": 1000, "output": 600},
        "complex": {"input": 2000, "output": 1200},
    }

    estimates = complexity_estimates.get(task.complexity, complexity_estimates["simple"])

    # Adjust based on number of files
    file_count = len(task.files)
    if file_count > 1:
        estimates["input"] += (file_count - 1) * 200

    return {
        "input_tokens": estimates["input"],
        "output_tokens": estimates["output"],
    }


def estimate_task_cost(task: Task, model: str = "deepseek/deepseek-coder") -> float:
    """
    Estimate cost for a task.

    Args:
        task: Task to estimate
        model: Model to use for estimation

    Returns:
        Estimated cost in dollars
    """
    from crew_coder.utils.llm import calculate_cost

    token_estimates = estimate_token_usage(task)

    cost = calculate_cost(
        model,
        token_estimates["input_tokens"],
        token_estimates["output_tokens"],
    )

    return cost


def get_recommended_agent(task: Task) -> str:
    """
    Get recommended agent for a task (MVP: always Junior Developer for now).

    Args:
        task: Task to check

    Returns:
        Agent name
    """
    # In MVP, all tasks go to Junior Developer
    # In future, complex tasks might go to Senior Developer
    return "Junior Developer"


def analyze_phase_complexity(tasks: list) -> Dict[str, any]:
    """
    Analyze overall complexity of a phase.

    Args:
        tasks: List of Task objects

    Returns:
        Dictionary with complexity analysis
    """
    total_tasks = len(tasks)
    simple_count = sum(1 for t in tasks if t.complexity == "simple")
    medium_count = sum(1 for t in tasks if t.complexity == "medium")
    complex_count = sum(1 for t in tasks if t.complexity == "complex")

    warnings = []
    for task in tasks:
        if should_warn_about_complexity(task):
            warnings.append(f"{task.description} - This task may require manual implementation")

    return {
        "total_tasks": total_tasks,
        "simple_count": simple_count,
        "medium_count": medium_count,
        "complex_count": complex_count,
        "warnings": warnings,
        "overall_complexity": _get_overall_complexity(simple_count, medium_count, complex_count),
    }


def _get_overall_complexity(simple: int, medium: int, complex: int) -> str:
    """
    Determine overall phase complexity.

    Args:
        simple: Number of simple tasks
        medium: Number of medium tasks
        complex: Number of complex tasks

    Returns:
        Overall complexity level
    """
    total = simple + medium + complex
    if total == 0:
        return "simple"

    # If more than 50% complex, phase is complex
    if complex / total > 0.5:
        return "complex"

    # If more than 50% simple, phase is simple
    if simple / total > 0.5:
        return "simple"

    return "medium"
