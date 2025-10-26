"""Context builder for gathering relevant project files."""

from pathlib import Path
from typing import Dict, List, Optional
from crew_coder.models.task import Task
from crew_coder.core.file_handler import FileHandler


class ContextBuilder:
    """Build context for LLM by gathering relevant project files."""

    def __init__(self, project_path: Optional[Path] = None):
        """
        Initialize context builder.

        Args:
            project_path: Path to project directory
        """
        self.file_handler = FileHandler(project_path)
        self.max_context_size = 10000  # Max characters to include

    def build_context(self, task: Task, include_related: bool = True) -> Dict[str, str]:
        """
        Build context for a task by gathering relevant files.

        Args:
            task: Task to build context for
            include_related: Whether to include related files (e.g., same directory)

        Returns:
            Dictionary mapping file paths to their content
        """
        context = {}
        total_size = 0

        # First, add files mentioned in the task
        for file_path in task.files:
            path = Path(file_path)

            # Only read existing files (for MODIFY_FILE tasks)
            if self.file_handler.file_exists(path):
                try:
                    content = self.file_handler.read_file(path)

                    # Check if adding this would exceed max size
                    if total_size + len(content) > self.max_context_size:
                        # Truncate content to fit
                        remaining = self.max_context_size - total_size
                        content = content[:remaining] + "\n\n... (truncated)"

                    context[str(path)] = content
                    total_size += len(content)

                    if total_size >= self.max_context_size:
                        break
                except Exception:
                    # Skip files that can't be read
                    pass

        # Optionally include related files
        if include_related and total_size < self.max_context_size:
            related_files = self._find_related_files(task)

            for file_path in related_files:
                if str(file_path) in context:
                    continue  # Already included

                if total_size >= self.max_context_size:
                    break

                try:
                    content = self.file_handler.read_file(file_path)

                    # Check size
                    if total_size + len(content) > self.max_context_size:
                        remaining = self.max_context_size - total_size
                        content = content[:remaining] + "\n\n... (truncated)"

                    context[str(file_path)] = content
                    total_size += len(content)
                except Exception:
                    pass

        return context

    def _find_related_files(self, task: Task) -> List[Path]:
        """
        Find files related to the task.

        Args:
            task: Task to find related files for

        Returns:
            List of related file paths
        """
        related = []

        # Get parent directories of task files
        directories = set()
        for file_path in task.files:
            path = Path(file_path)
            if path.parent != Path("."):
                directories.add(path.parent)

        # Look for common files in these directories
        common_patterns = [
            "index.*",
            "__init__.py",
            "types.*",
            "interfaces.*",
            "constants.*",
            "config.*",
        ]

        for directory in directories:
            for pattern in common_patterns:
                matches = self.file_handler.list_files(directory, pattern)
                for match in matches:
                    if match not in related:
                        related.append(match)

        return related[:3]  # Limit to 3 related files

    def get_project_structure(self, max_depth: int = 2) -> str:
        """
        Get a text representation of project structure.

        Args:
            max_depth: Maximum depth to traverse

        Returns:
            Text representation of directory tree
        """
        def build_tree(path: Path, prefix: str = "", depth: int = 0) -> List[str]:
            if depth > max_depth:
                return []

            lines = []

            try:
                items = sorted(path.iterdir(), key=lambda x: (not x.is_dir(), x.name))

                # Filter out common ignore patterns
                ignore_patterns = [
                    "__pycache__", ".git", "node_modules", ".crew-coder",
                    ".pytest_cache", "dist", "build", ".venv", "venv"
                ]

                items = [
                    item for item in items
                    if item.name not in ignore_patterns and not item.name.startswith(".")
                ]

                for i, item in enumerate(items):
                    is_last = i == len(items) - 1
                    current_prefix = "└── " if is_last else "├── "
                    next_prefix = "    " if is_last else "│   "

                    if item.is_dir():
                        lines.append(f"{prefix}{current_prefix}{item.name}/")
                        lines.extend(build_tree(item, prefix + next_prefix, depth + 1))
                    else:
                        lines.append(f"{prefix}{current_prefix}{item.name}")

            except PermissionError:
                pass

            return lines

        tree_lines = [str(self.file_handler.project_path) + "/"]
        tree_lines.extend(build_tree(self.file_handler.project_path))

        return "\n".join(tree_lines)

    def estimate_context_tokens(self, context: Dict[str, str]) -> int:
        """
        Estimate token count for context.

        Args:
            context: Context dictionary

        Returns:
            Estimated token count
        """
        from crew_coder.utils.llm import estimate_tokens

        total = 0
        for content in context.values():
            total += estimate_tokens(content)

        return total
