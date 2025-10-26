"""Configuration management for Crew Coder."""

import os
import json
from typing import Optional, Dict, Any
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration manager for Crew Coder."""

    DEFAULT_CONFIG = {
        "version": "1.0",
        "project_name": "",
        "project_type": "unknown",
        "agents": {
            "coordinator": {
                "model": "gpt-4o",
                "provider": "openai",
                "temperature": 0.3,
                "max_tokens": 4000,
            },
            "junior_developer": {
                "model": "deepseek/deepseek-coder",
                "provider": "openrouter",
                "temperature": 0.2,
                "max_tokens": 8000,
            },
        },
        "api_keys": {
            "openai_key_env": "OPENAI_API_KEY",
            "openrouter_key_env": "OPENROUTER_API_KEY",
        },
        "execution": {
            "auto_approve": False,
            "save_checkpoints": True,
            "retry_on_failure": True,
            "max_retries": 2,
        },
        "costs": {
            "warn_threshold": 1.0,
            "max_budget_per_phase": 5.0,
        },
    }

    def __init__(self, project_path: Optional[Path] = None):
        """
        Initialize configuration manager.

        Args:
            project_path: Path to project directory (defaults to current directory)
        """
        self.project_path = project_path or Path.cwd()
        self.config_dir = self.project_path / ".crew-coder"
        self.config_file = self.config_dir / "config.json"
        self._config: Dict[str, Any] = {}

    def load(self) -> Dict[str, Any]:
        """
        Load configuration from file.

        Returns:
            Configuration dictionary

        Raises:
            FileNotFoundError: If config file doesn't exist
        """
        if not self.config_file.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_file}\n"
                "Run 'crew-coder init' to initialize the project."
            )

        with open(self.config_file, "r", encoding="utf-8") as f:
            self._config = json.load(f)

        return self._config

    def save(self, config: Optional[Dict[str, Any]] = None):
        """
        Save configuration to file.

        Args:
            config: Configuration dictionary (uses current config if None)
        """
        if config is not None:
            self._config = config

        # Create config directory if it doesn't exist
        self.config_dir.mkdir(parents=True, exist_ok=True)

        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(self._config, f, indent=2)

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key (supports dot notation).

        Args:
            key: Configuration key (e.g., "agents.coordinator.model")
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split(".")
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any):
        """
        Set configuration value by key (supports dot notation).

        Args:
            key: Configuration key (e.g., "agents.coordinator.model")
            value: Value to set
        """
        keys = key.split(".")
        config = self._config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    def get_api_key(self, provider: str) -> str:
        """
        Get API key for a provider from environment variables.

        Args:
            provider: Provider name ("openai" or "openrouter")

        Returns:
            API key

        Raises:
            ValueError: If API key not found
        """
        if provider == "openai":
            env_var = self.get("api_keys.openai_key_env", "OPENAI_API_KEY")
        elif provider == "openrouter":
            env_var = self.get("api_keys.openrouter_key_env", "OPENROUTER_API_KEY")
        else:
            raise ValueError(f"Unknown provider: {provider}")

        api_key = os.getenv(env_var)
        if not api_key:
            raise ValueError(
                f"API key not found in environment variable: {env_var}\n"
                f"Please set it in your .env file or environment."
            )

        return api_key

    def validate(self) -> bool:
        """
        Validate configuration.

        Returns:
            True if valid

        Raises:
            ValueError: If configuration is invalid
        """
        # Check API keys
        try:
            self.get_api_key("openai")
            self.get_api_key("openrouter")
        except ValueError as e:
            raise ValueError(f"Configuration validation failed: {e}")

        # Check required fields
        if not self.get("version"):
            raise ValueError("Configuration missing required field: version")

        return True

    @staticmethod
    def create_default_config(project_name: str = "", project_type: str = "unknown") -> Dict[str, Any]:
        """
        Create default configuration with project details.

        Args:
            project_name: Name of the project
            project_type: Type of project (nodejs, python, etc.)

        Returns:
            Default configuration dictionary
        """
        config = Config.DEFAULT_CONFIG.copy()
        config["project_name"] = project_name or Path.cwd().name
        config["project_type"] = project_type
        return config

    def exists(self) -> bool:
        """
        Check if configuration file exists.

        Returns:
            True if config file exists
        """
        return self.config_file.exists()

    def get_config_path(self) -> Path:
        """
        Get path to config directory.

        Returns:
            Path to .crew-coder directory
        """
        return self.config_dir
