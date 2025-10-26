"""File operations handler for Crew Coder."""

import os
import shutil
from pathlib import Path
from typing import List, Optional, Tuple
from datetime import datetime


class FileHandler:
    """Handle safe file operations for Crew Coder."""

    def __init__(self, project_path: Optional[Path] = None):
        """
        Initialize file handler.

        Args:
            project_path: Path to project directory (defaults to current directory)
        """
        self.project_path = project_path or Path.cwd()

    def read_file(self, file_path: Path) -> str:
        """
        Read file contents.

        Args:
            file_path: Path to file

        Returns:
            File contents as string

        Raises:
            FileNotFoundError: If file doesn't exist
        """
        full_path = self._resolve_path(file_path)

        if not full_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()

    def write_file(self, file_path: Path, content: str, create_backup: bool = True) -> Tuple[str, int]:
        """
        Write content to file with optional backup.

        Args:
            file_path: Path to file
            content: Content to write
            create_backup: Whether to create backup of existing file

        Returns:
            Tuple of (operation_type, line_count)
            operation_type is "Created" or "Modified"
        """
        full_path = self._resolve_path(file_path)
        operation = "Created"

        # Check if file exists
        if full_path.exists():
            operation = "Modified"
            if create_backup:
                self._create_backup(full_path)

        # Create parent directories if needed
        full_path.parent.mkdir(parents=True, exist_ok=True)

        # Write file
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)

        # Count lines
        line_count = len(content.splitlines())

        return operation, line_count

    def file_exists(self, file_path: Path) -> bool:
        """
        Check if file exists.

        Args:
            file_path: Path to file

        Returns:
            True if file exists
        """
        full_path = self._resolve_path(file_path)
        return full_path.exists()

    def create_directory(self, dir_path: Path):
        """
        Create directory and parent directories.

        Args:
            dir_path: Path to directory
        """
        full_path = self._resolve_path(dir_path)
        full_path.mkdir(parents=True, exist_ok=True)

    def list_files(self, directory: Path, pattern: str = "*") -> List[Path]:
        """
        List files in directory matching pattern.

        Args:
            directory: Directory to search
            pattern: Glob pattern (e.g., "*.md", "**/*.py")

        Returns:
            List of file paths
        """
        full_path = self._resolve_path(directory)

        if not full_path.exists() or not full_path.is_dir():
            return []

        return list(full_path.glob(pattern))

    def find_documentation_files(self) -> List[Path]:
        """
        Find documentation files in project directory.

        Returns:
            List of found documentation files (PRD.md, development-phases.md, etc.)
        """
        doc_files = ["PRD.md", "development-phases.md", "design.md"]
        found_files = []

        for doc_file in doc_files:
            file_path = self.project_path / doc_file
            if file_path.exists():
                found_files.append(file_path)

        return found_files

    def detect_project_type(self) -> str:
        """
        Detect project type based on files in directory.

        Returns:
            Project type string ("nodejs", "python", "go", "rust", or "unknown")
        """
        # Check for Node.js
        if (self.project_path / "package.json").exists():
            return "nodejs"

        # Check for Python
        if (self.project_path / "setup.py").exists() or (
            self.project_path / "pyproject.toml"
        ).exists():
            return "python"

        # Check for Go
        if (self.project_path / "go.mod").exists():
            return "go"

        # Check for Rust
        if (self.project_path / "Cargo.toml").exists():
            return "rust"

        # Check for Ruby
        if (self.project_path / "Gemfile").exists():
            return "ruby"

        # Check for Java
        if (self.project_path / "pom.xml").exists() or (self.project_path / "build.gradle").exists():
            return "java"

        return "unknown"

    def has_write_permission(self, path: Path) -> bool:
        """
        Check if we have write permission for a path.

        Args:
            path: Path to check

        Returns:
            True if writable
        """
        full_path = self._resolve_path(path)

        # If path doesn't exist, check parent directory
        if not full_path.exists():
            full_path = full_path.parent

        return os.access(full_path, os.W_OK)

    def _resolve_path(self, path: Path) -> Path:
        """
        Resolve path relative to project directory.

        Args:
            path: Path to resolve

        Returns:
            Absolute path
        """
        if path.is_absolute():
            return path
        return self.project_path / path

    def _create_backup(self, file_path: Path):
        """
        Create backup of file with timestamp.

        Args:
            file_path: Path to file to backup
        """
        if not file_path.exists():
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = file_path.parent / f"{file_path.name}.backup_{timestamp}"

        shutil.copy2(file_path, backup_path)

    def read_markdown_section(self, file_path: Path, section_name: str) -> Optional[str]:
        """
        Read a specific section from a markdown file.

        Args:
            file_path: Path to markdown file
            section_name: Name of section (e.g., "Phase 1")

        Returns:
            Section content or None if not found
        """
        content = self.read_file(file_path)
        lines = content.split("\n")

        # Find section start
        section_start = None
        section_level = None

        for i, line in enumerate(lines):
            if line.strip().startswith("#"):
                # Count heading level
                level = len(line) - len(line.lstrip("#"))
                heading_text = line.lstrip("#").strip()

                if section_name.lower() in heading_text.lower():
                    section_start = i
                    section_level = level
                    break

        if section_start is None:
            return None

        # Find section end (next heading of same or higher level)
        section_end = len(lines)
        for i in range(section_start + 1, len(lines)):
            line = lines[i].strip()
            if line.startswith("#"):
                level = len(line) - len(line.lstrip("#"))
                if level <= section_level:
                    section_end = i
                    break

        # Extract section content
        section_lines = lines[section_start:section_end]
        return "\n".join(section_lines)
