"""Cost reporting for Crew Coder."""

import csv
from pathlib import Path
from typing import Optional
from crew_coder.tracking.cost_tracker import CostTracker
from crew_coder.utils.config import Config
from crew_coder.utils.display import (
    console,
    print_error,
    print_success,
    print_section_header,
)
from rich.table import Table
from rich import box


def show_costs(project_path: Optional[Path] = None, export_file: Optional[str] = None):
    """
    Display detailed cost breakdown.

    Args:
        project_path: Path to project directory
        export_file: Optional CSV file to export costs to
    """
    project_path = project_path or Path.cwd()

    # Load configuration
    config = Config(project_path)
    try:
        config.load()
    except FileNotFoundError:
        print_error("Project not initialized. Run 'crew-coder init' first.")
        return

    # Load costs
    cost_tracker = CostTracker(config)

    total_cost = cost_tracker.get_total_cost()
    costs_by_agent = cost_tracker.get_costs_by_agent()
    costs_by_phase = cost_tracker.get_costs_by_phase()

    print_section_header("Cost Breakdown")

    # Total Cost
    console.print(f"[bold]Total spent:[/bold] [green]${total_cost:.4f}[/green]\n")

    # By Agent
    if costs_by_agent:
        console.print("[bold]By Agent:[/bold]\n")

        table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
        table.add_column("Agent", style="white")
        table.add_column("Cost", justify="right", style="green")
        table.add_column("Percentage", justify="right", style="yellow")

        for agent, cost in costs_by_agent.items():
            percentage = (cost / total_cost * 100) if total_cost > 0 else 0
            table.add_row(agent, f"${cost:.4f}", f"{percentage:.1f}%")

        console.print(table)
        console.print()

    # By Phase
    if costs_by_phase:
        console.print("[bold]By Phase:[/bold]\n")

        table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
        table.add_column("Phase", style="white")
        table.add_column("Cost", justify="right", style="green")
        table.add_column("Percentage", justify="right", style="yellow")

        for phase, cost in costs_by_phase.items():
            percentage = (cost / total_cost * 100) if total_cost > 0 else 0
            table.add_row(phase, f"${cost:.4f}", f"{percentage:.1f}%")

        console.print(table)
        console.print()

    # Export to CSV if requested
    if export_file:
        _export_costs_to_csv(
            export_file,
            total_cost,
            costs_by_agent,
            costs_by_phase,
            cost_tracker,
        )

    # Show export option
    if not export_file:
        console.print("[dim]To export: crew-coder costs --export costs.csv[/dim]")
        console.print()


def _export_costs_to_csv(
    file_path: str,
    total_cost: float,
    costs_by_agent: dict,
    costs_by_phase: dict,
    cost_tracker: CostTracker,
):
    """
    Export costs to CSV file.

    Args:
        file_path: Path to CSV file
        total_cost: Total cost
        costs_by_agent: Cost breakdown by agent
        costs_by_phase: Cost breakdown by phase
        cost_tracker: CostTracker instance
    """
    try:
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Header
            writer.writerow(["Crew Coder Cost Report"])
            writer.writerow([])
            writer.writerow(["Total Cost", f"${total_cost:.4f}"])
            writer.writerow([])

            # By Agent
            writer.writerow(["Costs by Agent"])
            writer.writerow(["Agent", "Cost", "Percentage"])
            for agent, cost in costs_by_agent.items():
                percentage = (cost / total_cost * 100) if total_cost > 0 else 0
                writer.writerow([agent, f"${cost:.4f}", f"{percentage:.1f}%"])
            writer.writerow([])

            # By Phase
            writer.writerow(["Costs by Phase"])
            writer.writerow(["Phase", "Cost", "Percentage"])
            for phase, cost in costs_by_phase.items():
                percentage = (cost / total_cost * 100) if total_cost > 0 else 0
                writer.writerow([phase, f"${cost:.4f}", f"{percentage:.1f}%"])
            writer.writerow([])

            # Recent executions detail
            writer.writerow(["Recent Executions"])
            writer.writerow(["Phase", "Status", "Cost", "Started At", "Completed At"])

            executions = cost_tracker.get_recent_executions(limit=20)
            for execution in executions:
                writer.writerow([
                    execution["phase_name"],
                    execution["status"],
                    f"${execution['total_cost']:.4f}",
                    execution["started_at"],
                    execution.get("completed_at", "N/A"),
                ])

        print_success(f"Costs exported to: {file_path}")

    except Exception as e:
        print_error(f"Failed to export costs: {e}")
