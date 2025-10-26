"""Main CLI entry point for Crew Coder."""

import typer
from typing import Optional
from rich.console import Console

app = typer.Typer(
    name="crew-coder",
    help="AI-powered development automation CLI tool",
    add_completion=False,
)
console = Console()


@app.command()
def init():
    """
    Initialize Crew Coder in the current directory.

    Scans for documentation files (PRD.md, development-phases.md),
    creates .crew-coder/ directory structure, and sets up configuration.
    """
    from crew_coder.core.init import initialize_project

    try:
        success = initialize_project()
        if not success:
            raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"[red]Error during initialization: {e}[/red]")
        raise typer.Exit(code=1)


@app.command()
def plan(
    phase_name: str = typer.Argument(..., help="Name of the phase to plan (e.g., phase1)"),
):
    """
    Create an execution plan for a phase.

    Reads development-phases.md, sends phase description to Coordinator agent,
    and generates a detailed task list with cost estimates.
    Does NOT execute - just creates the plan.
    """
    from crew_coder.core.planner import plan_phase

    try:
        result = plan_phase(phase_name)
        if not result:
            raise typer.Exit(code=1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Planning cancelled by user[/yellow]")
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"[red]Error during planning: {e}[/red]")
        raise typer.Exit(code=1)


@app.command()
def execute(
    phase_name: str = typer.Argument(..., help="Name of the phase to execute"),
    auto_approve: bool = typer.Option(
        False, "--auto-approve", "-y", help="Skip confirmation prompt"
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Show what would happen without executing"
    ),
):
    """
    Execute a planned phase.

    Loads the plan, asks for confirmation (unless --auto-approve),
    executes tasks sequentially using Junior Developer agent,
    and tracks costs.
    """
    from crew_coder.core.planner import load_plan, plan_phase
    from crew_coder.core.executor import TaskExecutor

    try:
        # Try to load existing plan
        plan = load_plan(phase_name)

        # If no plan exists, create one first
        if not plan:
            console.print(f"[yellow]No plan found for '{phase_name}'[/yellow]")
            console.print("[cyan]Creating plan first...[/cyan]\n")

            plan = plan_phase(phase_name)
            if not plan:
                raise typer.Exit(code=1)

            console.print()

        # Execute the plan
        executor = TaskExecutor()
        success = executor.execute_plan(plan, auto_approve=auto_approve, dry_run=dry_run)

        if not success:
            raise typer.Exit(code=1)

    except KeyboardInterrupt:
        console.print("\n[yellow]Execution cancelled by user[/yellow]")
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"[red]Error during execution: {e}[/red]")
        raise typer.Exit(code=1)


@app.command()
def status():
    """
    Show current execution status.

    Displays current phase, progress, recent activity, and cost summary.
    """
    from crew_coder.core.status import show_status

    try:
        show_status()
    except Exception as e:
        console.print(f"[red]Error showing status: {e}[/red]")
        raise typer.Exit(code=1)


@app.command()
def costs(
    export: Optional[str] = typer.Option(
        None, "--export", help="Export costs to CSV file"
    ),
):
    """
    Show detailed cost breakdown.

    Displays costs by agent, phase, task type, and time period.
    Optionally exports to CSV with --export flag.
    """
    from crew_coder.core.costs import show_costs

    try:
        show_costs(export_file=export)
    except Exception as e:
        console.print(f"[red]Error showing costs: {e}[/red]")
        raise typer.Exit(code=1)


@app.callback()
def callback():
    """
    Crew Coder MVP - AI-powered development automation

    A CLI tool that uses AI agents to automate software development tasks.
    Uses a Coordinator (GPT-4o) for planning and Junior Developer (DeepSeek)
    for execution to optimize costs while maintaining quality.
    """
    pass


def main():
    """Entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
