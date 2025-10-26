"""Rich console display utilities for Crew Coder."""

from typing import List, Dict, Any, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.markdown import Markdown
from rich import box

console = Console()


def print_success(message: str):
    """Print a success message with checkmark."""
    console.print(f"[green][OK] {message}[/green]")


def print_error(message: str):
    """Print an error message with X mark."""
    console.print(f"[red][ERROR] {message}[/red]")


def print_warning(message: str):
    """Print a warning message."""
    console.print(f"[yellow][WARNING] {message}[/yellow]")


def print_info(message: str):
    """Print an info message."""
    console.print(f"[cyan][INFO] {message}[/cyan]")


def print_section_header(title: str):
    """Print a section header with separator."""
    console.print()
    console.rule(f"[bold cyan]{title}[/bold cyan]")
    console.print()


def print_panel(content: str, title: str = "", border_style: str = "blue"):
    """Print content in a panel box."""
    panel = Panel(content, title=title, border_style=border_style, box=box.ROUNDED)
    console.print(panel)


def print_task_table(tasks: List[Dict[str, Any]]):
    """
    Display tasks in a formatted table.

    Args:
        tasks: List of task dictionaries with keys: description, type, files, complexity, agent, cost
    """
    table = Table(title="Task List", box=box.ROUNDED, show_header=True, header_style="bold cyan")

    table.add_column("#", style="dim", width=4)
    table.add_column("Description", style="white")
    table.add_column("Type", style="yellow")
    table.add_column("Agent", style="green")
    table.add_column("Complexity", style="magenta")
    table.add_column("Est. Cost", style="cyan", justify="right")

    for i, task in enumerate(tasks, 1):
        table.add_row(
            str(i),
            task.get("description", ""),
            task.get("type", ""),
            task.get("agent", ""),
            task.get("complexity", ""),
            f"${task.get('cost', 0):.4f}",
        )

    console.print(table)


def print_cost_summary(costs: Dict[str, Any]):
    """
    Display cost summary in a formatted table.

    Args:
        costs: Dictionary with cost breakdown data
    """
    table = Table(title="Cost Summary", box=box.ROUNDED)

    table.add_column("Category", style="cyan")
    table.add_column("Amount", justify="right", style="green")
    table.add_column("Percentage", justify="right", style="yellow")

    total = costs.get("total", 0)

    for category, amount in costs.get("breakdown", {}).items():
        percentage = (amount / total * 100) if total > 0 else 0
        table.add_row(category, f"${amount:.4f}", f"{percentage:.1f}%")

    console.print(table)
    console.print(f"\n[bold]Total: [green]${total:.4f}[/green][/bold]")


def create_progress() -> Progress:
    """Create a Rich progress bar for task execution."""
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    )


def print_execution_summary(
    phase_name: str,
    tasks_completed: int,
    total_tasks: int,
    files_created: int,
    files_modified: int,
    total_cost: float,
    total_time: float,
    review: str = "",
):
    """
    Print execution summary after phase completion.

    Args:
        phase_name: Name of the phase
        tasks_completed: Number of completed tasks
        total_tasks: Total number of tasks
        files_created: Number of files created
        files_modified: Number of files modified
        total_cost: Total cost in dollars
        total_time: Total execution time in seconds
        review: Optional review text from Coordinator
    """
    console.print()
    console.rule("[bold green]Phase Complete[/bold green]", style="green")
    console.print()

    summary = f"""
[bold cyan]Phase:[/bold cyan] {phase_name}
[bold cyan]Tasks completed:[/bold cyan] {tasks_completed}/{total_tasks}
[bold cyan]Files created:[/bold cyan] {files_created}
[bold cyan]Files modified:[/bold cyan] {files_modified}
[bold cyan]Total cost:[/bold cyan] [green]${total_cost:.4f}[/green]
[bold cyan]Total time:[/bold cyan] {total_time:.1f}s
"""

    console.print(Panel(summary.strip(), title="Summary", border_style="green"))

    if review:
        console.print()
        console.print("[bold cyan]Coordinator Review:[/bold cyan]")
        console.print(Panel(review, border_style="blue"))


def confirm_execution(task_count: int, estimated_cost: float) -> bool:
    """
    Ask user to confirm execution.

    Args:
        task_count: Number of tasks to execute
        estimated_cost: Estimated cost in dollars

    Returns:
        True if user confirms, False otherwise
    """
    console.print()
    console.print(f"[yellow]Ready to execute {task_count} tasks[/yellow]")
    console.print(f"[yellow]Estimated cost: ${estimated_cost:.4f}[/yellow]")
    console.print()

    response = console.input("[bold]Execute? [y/N]: [/bold]")
    return response.lower() in ["y", "yes"]


def print_file_operation(operation: str, file_path: str, line_count: int = 0):
    """
    Print file operation result.

    Args:
        operation: Type of operation (Created, Modified, etc.)
        file_path: Path to the file
        line_count: Number of lines (optional)
    """
    icon = "[+]"
    if operation == "Created":
        icon = "[green][+][/green]"
    elif operation == "Modified":
        icon = "[yellow][*][/yellow]"
    elif operation == "Deleted":
        icon = "[red][-][/red]"

    lines_text = f" ({line_count} lines)" if line_count > 0 else ""
    console.print(f"   {icon} {operation}: [cyan]{file_path}[/cyan]{lines_text}")
