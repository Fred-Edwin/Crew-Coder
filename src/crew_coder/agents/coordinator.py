"""Coordinator agent using GPT-4o for planning and review."""

import json
import uuid
from typing import List, Dict, Optional
from crew_coder.models.task import Task, TaskType
from crew_coder.utils.llm import call_llm
from crew_coder.utils.config import Config
from crew_coder.core.complexity import estimate_task_complexity, get_recommended_agent


class Coordinator:
    """Coordinator agent for planning and reviewing tasks."""

    def __init__(self, config: Optional[Config] = None):
        """
        Initialize Coordinator agent.

        Args:
            config: Configuration object
        """
        if config is None:
            config = Config()
            config.load()

        self.config = config
        self.model = config.get("agents.coordinator.model", "gpt-4o")

    def plan_phase(self, phase_description: str, phase_name: str) -> tuple[List[Task], float]:
        """
        Create a detailed task list from phase description.

        Args:
            phase_description: Formatted phase description
            phase_name: Name of the phase

        Returns:
            Tuple of (task_list, cost)
        """
        prompt = self._build_planning_prompt(phase_description)

        # Call GPT-4o
        response, input_tokens, output_tokens, cost = call_llm(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            provider="openai",
            config=self.config,
        )

        # Parse JSON response
        tasks = self._parse_task_response(response, phase_name)

        return tasks, cost

    def review_execution(self, tasks: List[Task], phase_name: str) -> tuple[str, float]:
        """
        Review completed tasks and provide feedback.

        Args:
            tasks: List of completed tasks
            phase_name: Name of the phase

        Returns:
            Tuple of (review_text, cost)
        """
        prompt = self._build_review_prompt(tasks, phase_name)

        # Call GPT-4o
        response, input_tokens, output_tokens, cost = call_llm(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            provider="openai",
            config=self.config,
        )

        return response.strip(), cost

    def _build_planning_prompt(self, phase_description: str) -> str:
        """
        Build prompt for planning phase.

        Args:
            phase_description: Phase description from documentation

        Returns:
            Prompt string
        """
        prompt = f"""You are a software project coordinator. Read the following phase description and break it into specific, actionable tasks.

Phase Description:
{phase_description}

For each task, specify:
1. A clear, specific description of what needs to be done
2. Task type: one of CREATE_FILE, MODIFY_FILE, CREATE_MODEL, or CREATE_API
3. Which files are involved (exact paths from the documentation)
4. Brief notes about implementation approach (optional)

Return ONLY a JSON array with no additional text, following this exact format:
[
  {{
    "description": "Create User model with id, email, and name fields",
    "type": "CREATE_MODEL",
    "files": ["src/models/User.ts"],
    "notes": "Use TypeScript interface with required fields"
  }},
  {{
    "description": "Create POST /api/users endpoint for user creation",
    "type": "CREATE_API",
    "files": ["src/routes/users.ts", "src/controllers/userController.ts"],
    "notes": "Validate email format and required fields"
  }}
]

Guidelines:
- Keep tasks small and focused (each task should do ONE thing)
- Be specific about file paths
- Use clear, actionable descriptions
- Group related files together in one task when they're created together
- For API tasks, specify the HTTP method and endpoint path
- Ensure task types match the work: CREATE_MODEL for data models, CREATE_API for endpoints, CREATE_FILE for other new files, MODIFY_FILE for changes

Return only the JSON array, no other text.
"""
        return prompt

    def _build_review_prompt(self, tasks: List[Task], phase_name: str) -> str:
        """
        Build prompt for reviewing completed tasks.

        Args:
            tasks: List of completed tasks
            phase_name: Name of the phase

        Returns:
            Prompt string
        """
        task_summary = []
        for i, task in enumerate(tasks, 1):
            status = "✓ Completed" if task.is_completed() else "✗ Failed"
            task_summary.append(
                f"{i}. {status}: {task.description}\n   Files: {', '.join(task.files)}"
            )

        tasks_text = "\n".join(task_summary)

        prompt = f"""You are a software project coordinator reviewing completed work for {phase_name}.

Tasks Completed:
{tasks_text}

Please provide a brief review (2-3 sentences) covering:
1. Whether all tasks were completed successfully
2. Any notable observations about the implementation
3. Whether the phase objectives appear to be met

Keep your review concise and constructive. Focus on what was accomplished.
"""
        return prompt

    def _parse_task_response(self, response: str, phase_name: str) -> List[Task]:
        """
        Parse JSON response from LLM into Task objects.

        Args:
            response: JSON response from LLM
            phase_name: Name of the phase

        Returns:
            List of Task objects

        Raises:
            ValueError: If JSON is invalid
        """
        # Try to extract JSON from response (in case LLM adds extra text)
        response = response.strip()

        # Remove markdown code blocks if present
        if response.startswith("```"):
            lines = response.split("\n")
            response = "\n".join(lines[1:-1]) if len(lines) > 2 else response
            response = response.replace("```json", "").replace("```", "").strip()

        # Parse JSON
        try:
            task_data = json.loads(response)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse LLM response as JSON: {e}\nResponse: {response}")

        if not isinstance(task_data, list):
            raise ValueError(f"Expected JSON array, got: {type(task_data)}")

        # Create Task objects
        tasks = []
        for i, data in enumerate(task_data):
            # Validate required fields
            if "description" not in data:
                raise ValueError(f"Task {i+1} missing 'description' field")
            if "type" not in data:
                raise ValueError(f"Task {i+1} missing 'type' field")
            if "files" not in data:
                raise ValueError(f"Task {i+1} missing 'files' field")

            # Validate task type
            try:
                task_type = TaskType(data["type"])
            except ValueError:
                raise ValueError(
                    f"Task {i+1} has invalid type '{data['type']}'. "
                    f"Must be one of: {', '.join([t.value for t in TaskType])}"
                )

            # Estimate complexity
            complexity = estimate_task_complexity(data["description"], data["type"])

            # Get recommended agent
            agent = get_recommended_agent(None)  # Will be set after Task creation

            # Create Task object
            task = Task(
                id=str(uuid.uuid4()),
                description=data["description"],
                type=task_type,
                files=data["files"] if isinstance(data["files"], list) else [data["files"]],
                complexity=complexity,
                agent=agent,
            )

            tasks.append(task)

        return tasks
