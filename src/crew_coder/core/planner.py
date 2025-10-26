"""Planning logic for Crew Coder."""

import json
from pathlib import Path
from typing import Optional
from datetime import datetime
from crew_coder.core.doc_parser import DocumentationParser
from crew_coder.agents.coordinator import Coordinator
from crew_coder.models.plan import Plan
from crew_coder.models.task import Task
from crew_coder.core.complexity import estimate_task_cost, analyze_phase_complexity
from crew_coder.utils.config import Config
from crew_coder.utils.display import (
    console,
    print_success,
    print_error,
    print_warning,
    print_info,
    print_task_table,
    print_panel,
)


def plan_phase(phase_name: str, project_path: Optional[Path] = None) -> Optional[Plan]:
    """
    Create execution plan for a phase.

    Args:
        phase_name: Name of the phase to plan
        project_path: Path to project directory (defaults to current directory)

    Returns:
        Plan object or None if planning failed
    """
    project_path = project_path or Path.cwd()

    # Load configuration
    console.print(f"[cyan]Planning phase: {phase_name}[/cyan]\n")

    config = Config(project_path)
    try:
        config.load()
    except FileNotFoundError:
        print_error(
            "Project not initialized. Run 'crew-coder init' first."
        )
        return None

    # Parse documentation
    console.print("[cyan]Reading documentation...[/cyan]")
    doc_parser = DocumentationParser(project_path)

    try:
        phase_data = doc_parser.get_phase(phase_name)
    except Exception as e:
        print_error(f"Failed to read documentation: {e}")
        return None

    if not phase_data:
        print_error(f"Phase '{phase_name}' not found in development-phases.md")

        # Show available phases
        try:
            available_phases = doc_parser.list_phase_names()
            if available_phases:
                console.print("\n[yellow]Available phases:[/yellow]")
                for phase in available_phases:
                    console.print(f"  • {phase}")
        except:
            pass

        return None

    # Format phase for LLM
    phase_description = doc_parser.format_phase_for_llm(phase_name)
    console.print(f"[green]Found phase: {phase_data['name']}[/green]\n")

    # Call Coordinator agent
    console.print("[cyan]Coordinator is analyzing the phase...[/cyan]")

    coordinator = Coordinator(config)

    try:
        tasks, planning_cost = coordinator.plan_phase(phase_description, phase_name)
    except Exception as e:
        print_error(f"Coordinator failed to generate plan: {e}")
        console.print(f"\n[dim]Error details: {str(e)}[/dim]")
        return None

    if not tasks:
        print_error("Coordinator did not generate any tasks")
        return None

    print_success(f"Generated {len(tasks)} tasks")
    console.print(f"[dim]Planning cost: ${planning_cost:.4f}[/dim]\n")

    # Estimate costs for each task
    total_estimated_cost = planning_cost  # Include planning cost

    for task in tasks:
        task_cost = estimate_task_cost(task)
        task.cost = task_cost  # Store estimate in task
        total_estimated_cost += task_cost

    # Analyze complexity
    complexity_analysis = analyze_phase_complexity(tasks)

    # Display task table
    task_data = []
    for i, task in enumerate(tasks, 1):
        task_data.append({
            "description": task.description,
            "type": task.type.value,
            "agent": task.agent,
            "complexity": task.complexity,
            "cost": task.cost,
        })

    print_task_table(task_data)

    # Show complexity analysis
    console.print()
    console.print(f"[bold]Complexity Analysis:[/bold]")
    console.print(f"  Simple tasks: {complexity_analysis['simple_count']}")
    console.print(f"  Medium tasks: {complexity_analysis['medium_count']}")
    console.print(f"  Complex tasks: {complexity_analysis['complex_count']}")
    console.print(f"  Overall: [yellow]{complexity_analysis['overall_complexity']}[/yellow]")

    # Show warnings if any
    if complexity_analysis['warnings']:
        console.print()
        print_warning(f"Found {len(complexity_analysis['warnings'])} complex task(s):")
        for warning in complexity_analysis['warnings']:
            console.print(f"  • {warning}")

    # Show cost summary
    console.print()
    console.print(f"[bold cyan]Total estimated cost:[/bold cyan] [green]${total_estimated_cost:.4f}[/green]")
    console.print(f"[dim]  Planning: ${planning_cost:.4f}[/dim]")
    console.print(f"[dim]  Execution: ${total_estimated_cost - planning_cost:.4f}[/dim]")

    # Create Plan object
    plan = Plan(
        phase_name=phase_data['name'],
        tasks=tasks,
        estimated_cost=total_estimated_cost,
        created_at=datetime.now().isoformat(),
        executed=False,
    )

    # Save plan
    plans_dir = config.get_config_path() / "plans"
    plans_dir.mkdir(exist_ok=True)

    # Normalize phase name for filename
    safe_phase_name = phase_name.lower().replace(" ", "_").replace(":", "")
    plan_file = plans_dir / f"{safe_phase_name}.json"

    try:
        with open(plan_file, "w", encoding="utf-8") as f:
            f.write(plan.to_json())
        console.print()
        print_success(f"Plan saved to: {plan_file}")
    except Exception as e:
        print_error(f"Failed to save plan: {e}")
        return None

    # Show next steps
    console.print()
    next_steps = f"""To execute this plan, run:
  [bold cyan]crew-coder execute {phase_name}[/bold cyan]

To see the plan without executing:
  [bold cyan]crew-coder execute {phase_name} --dry-run[/bold cyan]
"""
    print_panel(next_steps.strip(), title="Next Steps", border_style="green")

    return plan


def load_plan(phase_name: str, project_path: Optional[Path] = None) -> Optional[Plan]:
    """
    Load a saved plan from disk.

    Args:
        phase_name: Name of the phase
        project_path: Path to project directory

    Returns:
        Plan object or None if not found
    """
    project_path = project_path or Path.cwd()

    config = Config(project_path)
    try:
        config.load()
    except FileNotFoundError:
        return None

    # Normalize phase name for filename
    safe_phase_name = phase_name.lower().replace(" ", "_").replace(":", "")
    plan_file = config.get_config_path() / "plans" / f"{safe_phase_name}.json"

    if not plan_file.exists():
        return None

    try:
        with open(plan_file, "r", encoding="utf-8") as f:
            plan_data = json.load(f)
        return Plan.from_dict(plan_data)
    except Exception:
        return None
