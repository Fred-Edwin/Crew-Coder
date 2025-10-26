"""Junior Developer agent using DeepSeek Coder for code generation."""

import time
from typing import Optional, Dict
from crew_coder.models.task import Task, TaskType
from crew_coder.utils.llm import call_llm
from crew_coder.utils.config import Config


class JuniorDeveloper:
    """Junior Developer agent for executing coding tasks."""

    def __init__(self, config: Optional[Config] = None):
        """
        Initialize Junior Developer agent.

        Args:
            config: Configuration object
        """
        if config is None:
            config = Config()
            config.load()

        self.config = config
        self.model = config.get("agents.junior_developer.model", "deepseek/deepseek-coder")

    def execute_task(self, task: Task, context: Dict[str, str]) -> tuple[str, int, int, float, float]:
        """
        Execute a single task and generate code.

        Args:
            task: Task to execute
            context: Dictionary of relevant files (file_path -> content)

        Returns:
            Tuple of (generated_code, input_tokens, output_tokens, cost, execution_time)
        """
        start_time = time.time()

        # Build prompt based on task type
        prompt = self._build_prompt(task, context)

        # Call DeepSeek Coder via OpenRouter
        response, input_tokens, output_tokens, cost = call_llm(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            provider="openrouter",
            config=self.config,
        )

        execution_time = time.time() - start_time

        # Clean up response (remove markdown code blocks if present)
        code = self._extract_code(response, task)

        return code, input_tokens, output_tokens, cost, execution_time

    def _build_prompt(self, task: Task, context: Dict[str, str]) -> str:
        """
        Build prompt for code generation.

        Args:
            task: Task to execute
            context: Relevant project files

        Returns:
            Prompt string
        """
        # Base prompt template
        prompt = f"""You are a junior developer working on a coding task.

Task: {task.description}
Task Type: {task.type.value}
Files to work on: {', '.join(task.files)}

"""

        # Add context if available
        if context:
            prompt += "Relevant project files for context:\n\n"
            for file_path, content in context.items():
                prompt += f"--- {file_path} ---\n{content}\n\n"

        # Add task-specific instructions
        if task.type == TaskType.CREATE_FILE:
            prompt += """Instructions:
- Write complete, production-ready code for the new file
- Include all necessary imports
- Add clear comments explaining the code
- Follow best practices for the language/framework
- Keep the code simple and straightforward

Output ONLY the code to be written to the file. Do NOT include:
- Explanations or descriptions
- Markdown code blocks (no ```language or ```)
- File paths or headers
- Just the raw code content
"""

        elif task.type == TaskType.MODIFY_FILE:
            prompt += """Instructions:
- Provide the COMPLETE file content with your modifications
- Maintain the existing code structure and style
- Add clear comments for new code
- Ensure all imports and dependencies are included
- Keep changes minimal and focused

Output ONLY the complete file content after modifications. Do NOT include:
- Explanations or descriptions
- Markdown code blocks (no ```language or ```)
- File paths or headers
- Diff or patch format
- Just the complete modified file content
"""

        elif task.type == TaskType.CREATE_MODEL:
            prompt += """Instructions:
- Create a clean, well-structured data model
- Include all necessary fields with appropriate types
- Add validation where appropriate
- Include comments documenting the model
- Follow the framework's conventions

Output ONLY the code for the model file. Do NOT include:
- Explanations or descriptions
- Markdown code blocks (no ```language or ```)
- File paths or headers
- Just the raw model code
"""

        elif task.type == TaskType.CREATE_API:
            prompt += """Instructions:
- Create a complete API endpoint implementation
- Include proper HTTP method handling
- Add input validation
- Include error handling
- Add comments explaining the endpoint
- Follow REST best practices

Output ONLY the code for the API endpoint file. Do NOT include:
- Explanations or descriptions
- Markdown code blocks (no ```language or ```)
- File paths or headers
- Just the raw API code
"""

        prompt += "\nCode:"

        return prompt

    def _extract_code(self, response: str, task: Task) -> str:
        """
        Extract clean code from LLM response.

        Args:
            response: Raw response from LLM
            task: Task being executed

        Returns:
            Clean code content
        """
        code = response.strip()

        # Remove markdown code blocks if present
        if code.startswith("```"):
            lines = code.split("\n")

            # Find start and end of code block
            start_idx = 0
            end_idx = len(lines)

            for i, line in enumerate(lines):
                if i == 0 and line.startswith("```"):
                    start_idx = 1
                elif i > 0 and line.strip() == "```":
                    end_idx = i
                    break

            code = "\n".join(lines[start_idx:end_idx])

        # Remove common unwanted prefixes
        unwanted_prefixes = [
            "Here's the code:",
            "Here is the code:",
            "Code:",
            "Output:",
        ]

        for prefix in unwanted_prefixes:
            if code.startswith(prefix):
                code = code[len(prefix):].strip()

        return code

    def validate_output(self, code: str, task: Task) -> bool:
        """
        Validate generated code output.

        Args:
            code: Generated code
            task: Task that was executed

        Returns:
            True if output appears valid
        """
        # Basic validation
        if not code or len(code.strip()) == 0:
            return False

        # Check if it looks like code (has some common code patterns)
        code_indicators = [
            "function", "class", "def ", "const ", "let ", "var ",
            "import ", "export ", "return", "{", "}", "(", ")",
            "interface", "type ", "async", "await"
        ]

        # At least one indicator should be present
        return any(indicator in code for indicator in code_indicators)
