"""Initialization logic for Crew Coder."""

import sqlite3
from pathlib import Path
from typing import List
from crew_coder.utils.config import Config
from crew_coder.utils.display import (
    console,
    print_success,
    print_error,
    print_warning,
    print_info,
    print_panel,
)
from crew_coder.core.file_handler import FileHandler


def initialize_project(project_path: Path = None) -> bool:
    """
    Initialize Crew Coder in the project directory.

    Args:
        project_path: Path to project directory (defaults to current directory)

    Returns:
        True if initialization successful, False otherwise
    """
    project_path = project_path or Path.cwd()
    file_handler = FileHandler(project_path)
    config = Config(project_path)

    # Check if already initialized
    if config.exists():
        print_warning("Crew Coder already initialized in this directory.")
        response = console.input("[bold]Re-initialize? This will reset configuration. [y/N]: [/bold]")
        if response.lower() not in ["y", "yes"]:
            print_info("Initialization cancelled.")
            return False

    # Find documentation files
    console.print("[cyan]Scanning for documentation files...[/cyan]")
    doc_files = file_handler.find_documentation_files()

    if not doc_files:
        print_error("No documentation files found!")
        print_panel(
            """Required documentation files:
  • [bold]PRD.md[/bold] (required) - Product Requirements Document
  • [bold]development-phases.md[/bold] (required) - Development phases breakdown
  • [bold]design.md[/bold] (optional) - Design specifications

Please create these files in your project directory before initializing.

Example development-phases.md:
```markdown
# Development Phases

## Phase 1: Basic Setup

### Overview
Set up project foundation

### Tasks
- Create basic project structure
- Set up configuration

### Files to Create/Modify
- src/index.js
- package.json
```
""",
            title="Missing Documentation",
            border_style="red",
        )
        return False

    # Check for required files
    has_prd = any(f.name == "PRD.md" for f in doc_files)
    has_phases = any(f.name == "development-phases.md" for f in doc_files)

    if not has_prd:
        print_error("PRD.md not found (required)")
        return False

    if not has_phases:
        print_error("development-phases.md not found (required)")
        return False

    # Display found documentation
    console.print("\n[green]Found documentation:[/green]")
    for doc_file in doc_files:
        if doc_file.name == "PRD.md":
            icon = "[yellow]*[/yellow]"
        elif doc_file.name == "development-phases.md":
            icon = "[cyan]*[/cyan]"
        else:
            icon = "[blue]*[/blue]"
        console.print(f"  {icon} {doc_file.name}")

    # Detect project type
    console.print("\n[cyan]Detecting project type...[/cyan]")
    project_type = file_handler.detect_project_type()
    project_name = project_path.name

    if project_type != "unknown":
        print_success(f"Detected project type: {project_type}")
    else:
        print_warning("Could not detect project type")

    # Create .crew-coder directory structure
    console.print("\n[cyan]Creating directory structure...[/cyan]")
    config_dir = config.get_config_path()

    try:
        # Create directories
        (config_dir / "plans").mkdir(parents=True, exist_ok=True)
        (config_dir / "logs").mkdir(parents=True, exist_ok=True)
        print_success(f"Created directory: {config_dir}")

        # Create default configuration
        default_config = Config.create_default_config(project_name, project_type)
        config.save(default_config)
        print_success(f"Created configuration: {config_dir / 'config.json'}")

        # Create state.json
        initial_state = {
            "current_phase": None,
            "current_task_index": 0,
            "total_cost": 0.0,
            "tasks_completed": 0,
            "last_activity": None,
        }
        state_file = config_dir / "state.json"
        import json
        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(initial_state, f, indent=2)
        print_success(f"Created state file: {state_file}")

        # Initialize SQLite database
        _initialize_database(config_dir / "costs.db")
        print_success(f"Created database: {config_dir / 'costs.db'}")

    except Exception as e:
        print_error(f"Failed to create directory structure: {e}")
        return False

    # Check for API keys
    console.print("\n[cyan]Checking API keys...[/cyan]")
    _check_api_keys(config)

    # Print success message
    console.print()
    print_success("Crew Coder initialized successfully!")

    # Print next steps
    next_steps = f"""
[bold cyan]Project:[/bold cyan] {project_name}
[bold cyan]Type:[/bold cyan] {project_type}
[bold cyan]Configuration:[/bold cyan] {config_dir}

[bold yellow]Next steps:[/bold yellow]
  1. Review your development-phases.md
  2. Set up API keys in .env file (if not already set)
  3. Run: [bold cyan]crew-coder plan <phase-name>[/bold cyan]

[bold yellow]Example:[/bold yellow]
  crew-coder plan phase1
"""
    print_panel(next_steps.strip(), title="Getting Started", border_style="green")

    return True


def _initialize_database(db_path: Path):
    """
    Initialize SQLite database for cost tracking.

    Args:
        db_path: Path to database file
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create tables
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS executions (
            id TEXT PRIMARY KEY,
            phase_name TEXT NOT NULL,
            started_at TIMESTAMP NOT NULL,
            completed_at TIMESTAMP,
            status TEXT NOT NULL,
            total_cost REAL NOT NULL DEFAULT 0.0
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            execution_id TEXT NOT NULL,
            task_description TEXT NOT NULL,
            agent TEXT NOT NULL,
            model TEXT NOT NULL,
            input_tokens INTEGER NOT NULL,
            output_tokens INTEGER NOT NULL,
            cost REAL NOT NULL,
            execution_time REAL NOT NULL,
            status TEXT NOT NULL,
            created_at TIMESTAMP NOT NULL,
            FOREIGN KEY (execution_id) REFERENCES executions(id)
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS api_calls (
            id TEXT PRIMARY KEY,
            task_id TEXT,
            model TEXT NOT NULL,
            input_tokens INTEGER NOT NULL,
            output_tokens INTEGER NOT NULL,
            cost REAL NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            FOREIGN KEY (task_id) REFERENCES tasks(id)
        )
    """
    )

    conn.commit()
    conn.close()


def _check_api_keys(config: Config):
    """
    Check if API keys are configured.

    Args:
        config: Configuration object
    """
    missing_keys = []

    try:
        config.get_api_key("openai")
        print_success("OpenAI API key found")
    except ValueError:
        missing_keys.append("OPENAI_API_KEY")
        print_warning("OpenAI API key not found")

    try:
        config.get_api_key("openrouter")
        print_success("OpenRouter API key found")
    except ValueError:
        missing_keys.append("OPENROUTER_API_KEY")
        print_warning("OpenRouter API key not found")

    if missing_keys:
        console.print()
        print_warning("Missing API keys. Please set them in your .env file:")
        for key in missing_keys:
            console.print(f"  • {key}=your-key-here")
        console.print("\nSee .env.example for reference.")
