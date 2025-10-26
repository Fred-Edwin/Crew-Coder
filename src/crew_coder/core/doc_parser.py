"""Documentation parser for Crew Coder."""

import re
from pathlib import Path
from typing import Dict, List, Optional
from crew_coder.core.file_handler import FileHandler


class DocumentationParser:
    """Parse markdown documentation files."""

    def __init__(self, project_path: Optional[Path] = None):
        """
        Initialize documentation parser.

        Args:
            project_path: Path to project directory
        """
        self.file_handler = FileHandler(project_path)

    def parse_phases(self, phases_file: Path = None) -> Dict[str, Dict]:
        """
        Parse development-phases.md and extract all phases.

        Args:
            phases_file: Path to development-phases.md (defaults to project root)

        Returns:
            Dictionary mapping phase names to phase data
        """
        if phases_file is None:
            phases_file = self.file_handler.project_path / "development-phases.md"

        content = self.file_handler.read_file(phases_file)
        phases = {}

        # Split content into sections by ## headers
        sections = re.split(r'\n##\s+', content)

        for section in sections[1:]:  # Skip first section (before first ##)
            phase_data = self._parse_phase_section(section)
            if phase_data:
                phases[phase_data["name"]] = phase_data

        return phases

    def get_phase(self, phase_name: str) -> Optional[Dict]:
        """
        Get a specific phase by name.

        Args:
            phase_name: Name of the phase (e.g., "phase1", "Phase 1")

        Returns:
            Phase data dictionary or None if not found
        """
        phases = self.parse_phases()

        # Try exact match first
        if phase_name in phases:
            return phases[phase_name]

        # Try case-insensitive match
        phase_name_lower = phase_name.lower()
        for name, data in phases.items():
            if name.lower() == phase_name_lower:
                return data

        # Try partial match (e.g., "phase1" matches "Phase 1: User Authentication")
        for name, data in phases.items():
            name_normalized = re.sub(r'[^a-z0-9]', '', name.lower())
            phase_normalized = re.sub(r'[^a-z0-9]', '', phase_name_lower)
            if phase_normalized in name_normalized:
                return data

        return None

    def _parse_phase_section(self, section: str) -> Optional[Dict]:
        """
        Parse a single phase section.

        Args:
            section: Section content

        Returns:
            Phase data dictionary
        """
        lines = section.split('\n')
        if not lines:
            return None

        # Extract phase name from first line (header)
        phase_name = lines[0].strip()

        phase_data = {
            "name": phase_name,
            "raw_content": section,
            "overview": "",
            "tasks": [],
            "files": [],
            "success_criteria": [],
        }

        # Parse subsections
        current_section = None
        current_content = []

        for line in lines[1:]:
            # Check for subsection headers (###)
            if line.strip().startswith("###"):
                # Save previous section
                if current_section:
                    self._save_section_content(
                        phase_data, current_section, current_content
                    )

                # Start new section
                current_section = line.strip().lstrip("#").strip().lower()
                current_content = []
            else:
                current_content.append(line)

        # Save last section
        if current_section:
            self._save_section_content(phase_data, current_section, current_content)

        return phase_data

    def _save_section_content(
        self, phase_data: Dict, section_name: str, content: List[str]
    ):
        """
        Save parsed section content to phase data.

        Args:
            phase_data: Phase data dictionary to update
            section_name: Name of the section
            content: Section content lines
        """
        content_text = '\n'.join(content).strip()

        if "overview" in section_name:
            phase_data["overview"] = content_text

        elif "task" in section_name:
            # Extract tasks (lines starting with - or *)
            tasks = []
            for line in content:
                line = line.strip()
                if line.startswith('-') or line.startswith('*'):
                    task = line.lstrip('-*').strip()
                    if task:
                        tasks.append(task)
            phase_data["tasks"] = tasks

        elif "file" in section_name:
            # Extract file paths (lines starting with - or *)
            files = []
            for line in content:
                line = line.strip()
                if line.startswith('-') or line.startswith('*'):
                    file_path = line.lstrip('-*').strip()
                    if file_path:
                        files.append(file_path)
            phase_data["files"] = files

        elif "success" in section_name or "criteria" in section_name:
            # Extract success criteria (lines starting with - or *)
            criteria = []
            for line in content:
                line = line.strip()
                if line.startswith('-') or line.startswith('*'):
                    criterion = line.lstrip('-*').strip()
                    if criterion:
                        criteria.append(criterion)
            phase_data["success_criteria"] = criteria

    def list_phase_names(self) -> List[str]:
        """
        Get list of all phase names in development-phases.md.

        Returns:
            List of phase names
        """
        phases = self.parse_phases()
        return list(phases.keys())

    def format_phase_for_llm(self, phase_name: str) -> Optional[str]:
        """
        Format phase data for LLM prompt.

        Args:
            phase_name: Name of the phase

        Returns:
            Formatted phase description for LLM or None if not found
        """
        phase = self.get_phase(phase_name)
        if not phase:
            return None

        # Build formatted output
        output = f"# {phase['name']}\n\n"

        if phase.get('overview'):
            output += f"## Overview\n{phase['overview']}\n\n"

        if phase.get('tasks'):
            output += "## Tasks\n"
            for task in phase['tasks']:
                output += f"- {task}\n"
            output += "\n"

        if phase.get('files'):
            output += "## Files to Create/Modify\n"
            for file in phase['files']:
                output += f"- {file}\n"
            output += "\n"

        if phase.get('success_criteria'):
            output += "## Success Criteria\n"
            for criterion in phase['success_criteria']:
                output += f"- {criterion}\n"
            output += "\n"

        return output.strip()
