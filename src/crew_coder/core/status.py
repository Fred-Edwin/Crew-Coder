"""Status display for Crew Coder."""

from pathlib import Path
from typing import Optional
from datetime import datetime
from crew_coder.tracking.state_manager import StateManager
from crew_coder.tracking.cost_tracker import CostTracker
from crew_coder.utils.config import Config
from crew_coder.utils.display import (
    console,
    print_error,
    print_section_header,
)
from rich.table import Table
from rich import box


def show_status(project_path: Optional[Path] = None):
    """
    Display current execution status.

    Args:
        project_path: Path to project directory
    """
    project_path = project_path or Path.cwd()

    # Load configuration
    config = Config(project_path)
    try:
        config.load()
    except FileNotFoundError:
        print_error("Project not initialized. Run 'crew-coder init' first.")
        return

    # Load state and costs
    state_manager = StateManager(config)
    cost_tracker = CostTracker(config)

    state = state_manager.load_state()
    total_cost = cost_tracker.get_total_cost()
    recent_executions = cost_tracker.get_recent_executions(limit=5)

    print_section_header("Crew Coder Status")

    # Current Phase
    if state.current_phase:
        console.print(f"[bold cyan]Current Phase:[/bold cyan] {state.current_phase}")
        console.print(f"[bold cyan]Status:[/bold cyan] In Progress (Task {state.current_task_index})")

        if state.last_activity:
            try:
                last_time = datetime.fromisoformat(state.last_activity)
                time_ago = _format_time_ago(last_time)
                console.print(f"[bold cyan]Last Activity:[/bold cyan] {time_ago}")
            except:
                pass
    else:
        console.print("[dim]No phase currently in progress[/dim]")

    console.print()

    # Recent Executions
    if recent_executions:
        console.print("[bold]Recent Executions:[/bold]\n")

        table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
        table.add_column("Phase", style="white")
        table.add_column("Status", style="yellow")
        table.add_column("Cost", justify="right", style="green")
        table.add_column("When", style="dim")

        for execution in recent_executions:
            status_icon = "[green]OK[/green]" if execution["status"] == "completed" else "[red]FAILED[/red]"

            # Format timestamp
            try:
                exec_time = datetime.fromisoformat(execution["started_at"])
                time_str = _format_time_ago(exec_time)
            except:
                time_str = "Unknown"

            table.add_row(
                execution["phase_name"],
                status_icon,
                f"${execution['total_cost']:.4f}",
                time_str,
            )

        console.print(table)
    else:
        console.print("[dim]No executions yet[/dim]")

    console.print()

    # Summary Stats
    console.print("[bold]Summary:[/bold]")
    console.print(f"  Total cost (all time): [green]${total_cost:.4f}[/green]")
    console.print(f"  Tasks completed: [cyan]{state.tasks_completed}[/cyan]")
    console.print(f"  Total executions: [cyan]{len(recent_executions)}[/cyan]")

    console.print()


def _format_time_ago(dt: datetime) -> str:
    """
    Format datetime as relative time.

    Args:
        dt: Datetime to format

    Returns:
        Formatted string like "2 minutes ago"
    """
    now = datetime.now()
    diff = now - dt

    seconds = diff.total_seconds()

    if seconds < 60:
        return f"{int(seconds)}s ago"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes}m ago"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours}h ago"
    else:
        days = int(seconds / 86400)
        return f"{days}d ago"
