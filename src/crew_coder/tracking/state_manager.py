"""Execution state management for Crew Coder."""

import json
from pathlib import Path
from typing import Optional
from crew_coder.models.execution import ExecutionState
from crew_coder.utils.config import Config


class StateManager:
    """Manage execution state persistence."""

    def __init__(self, config: Optional[Config] = None):
        """
        Initialize state manager.

        Args:
            config: Configuration object
        """
        if config is None:
            config = Config()
            config.load()

        self.config = config
        self.state_file = config.get_config_path() / "state.json"

    def load_state(self) -> ExecutionState:
        """
        Load execution state from disk.

        Returns:
            ExecutionState object
        """
        if not self.state_file.exists():
            return ExecutionState()

        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return ExecutionState.from_dict(data)
        except Exception:
            # Return default state if file is corrupted
            return ExecutionState()

    def save_state(self, state: ExecutionState):
        """
        Save execution state to disk.

        Args:
            state: ExecutionState object to save
        """
        # Ensure directory exists
        self.state_file.parent.mkdir(parents=True, exist_ok=True)

        with open(self.state_file, "w", encoding="utf-8") as f:
            f.write(state.to_json())

    def update_state(self, **kwargs):
        """
        Update and save state with new values.

        Args:
            **kwargs: State fields to update
        """
        state = self.load_state()

        for key, value in kwargs.items():
            if hasattr(state, key):
                setattr(state, key, value)

        state.update_activity()
        self.save_state(state)

    def start_phase(self, phase_name: str):
        """
        Mark phase as started.

        Args:
            phase_name: Name of the phase
        """
        state = self.load_state()
        state.start_phase(phase_name)
        self.save_state(state)

    def complete_task(self, cost: float):
        """
        Mark task as completed and update costs.

        Args:
            cost: Cost of the task
        """
        state = self.load_state()
        state.complete_task(cost)
        self.save_state(state)

    def complete_phase(self):
        """Mark current phase as complete."""
        state = self.load_state()
        state.complete_phase()
        self.save_state(state)

    def get_current_phase(self) -> Optional[str]:
        """
        Get current phase name.

        Returns:
            Phase name or None
        """
        state = self.load_state()
        return state.current_phase

    def is_phase_in_progress(self) -> bool:
        """
        Check if a phase is in progress.

        Returns:
            True if phase in progress
        """
        state = self.load_state()
        return state.is_phase_in_progress()

    def reset_state(self):
        """Reset state to initial values."""
        state = ExecutionState()
        self.save_state(state)
