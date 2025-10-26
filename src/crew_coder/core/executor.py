"""Task execution logic for Crew Coder."""

import time
import uuid
from pathlib import Path
from typing import Optional, Dict
from datetime import datetime
from crew_coder.models.plan import Plan
from crew_coder.models.task import Task, TaskStatus
from crew_coder.agents.junior_dev import JuniorDeveloper
from crew_coder.agents.coordinator import Coordinator
from crew_coder.core.context_builder import ContextBuilder
from crew_coder.core.file_handler import FileHandler
from crew_coder.tracking.cost_tracker import CostTracker
from crew_coder.tracking.state_manager import StateManager
from crew_coder.tracking.logger import ExecutionLogger
from crew_coder.utils.config import Config
from crew_coder.utils.display import (
    console,
    print_success,
    print_error,
    print_warning,
    print_info,
    confirm_execution,
    print_file_operation,
    print_execution_summary,
)


class TaskExecutor:
    """Execute tasks from a plan."""

    def __init__(self, config: Optional[Config] = None):
        """
        Initialize task executor.

        Args:
            config: Configuration object
        """
        if config is None:
            config = Config()
            config.load()

        self.config = config
        self.junior_dev = JuniorDeveloper(config)
        self.coordinator = Coordinator(config)
        self.context_builder = ContextBuilder()
        self.file_handler = FileHandler()
        self.cost_tracker = CostTracker(config)
        self.state_manager = StateManager(config)
        self.logger = ExecutionLogger(config)

    def execute_plan(
        self,
        plan: Plan,
        auto_approve: bool = False,
        dry_run: bool = False,
    ) -> bool:
        """
        Execute all tasks in a plan.

        Args:
            plan: Plan to execute
            auto_approve: Skip confirmation prompt
            dry_run: Show what would happen without executing

        Returns:
            True if successful, False otherwise
        """
        console.print(f"[bold cyan]Plan: {plan.phase_name}[/bold cyan]\n")

        # Show plan summary
        console.print(f"[yellow]Tasks to execute:[/yellow] {plan.get_task_count()}")
        console.print(f"[yellow]Estimated cost:[/yellow] ${plan.estimated_cost:.4f}")
        console.print()

        if dry_run:
            console.print("[cyan]DRY RUN MODE - No changes will be made[/cyan]\n")
            return self._dry_run_plan(plan)

        # Ask for confirmation
        if not auto_approve:
            if not confirm_execution(plan.get_task_count(), plan.estimated_cost):
                print_info("Execution cancelled by user")
                return False

        console.print()

        # Start execution tracking
        execution_id = self.cost_tracker.start_execution(plan.phase_name)
        self.state_manager.start_phase(plan.phase_name)

        start_time = time.time()
        files_created = 0
        files_modified = 0
        total_cost = 0.0

        # Execute tasks sequentially
        for i, task in enumerate(plan.tasks, 1):
            console.print(f"\n[bold]Task {i}/{plan.get_task_count()}:[/bold] {task.description}")
            console.print(f"[dim]Files: {', '.join(task.files)}[/dim]\n")

            try:
                success, cost, operation = self._execute_single_task(task, execution_id)

                if success:
                    total_cost += cost

                    # Track file operations
                    if operation == "Created":
                        files_created += len(task.files)
                    elif operation == "Modified":
                        files_modified += len(task.files)

                    # Update state
                    self.state_manager.complete_task(cost)

                    print_success(f"Completed in {task.execution_time:.1f}s - Cost: ${cost:.4f}")
                else:
                    print_error(f"Task failed: {task.error}")
                    console.print("\n[yellow]Continuing with remaining tasks...[/yellow]")

            except KeyboardInterrupt:
                print_warning("\nExecution interrupted by user")
                self.cost_tracker.complete_execution(execution_id, "failed")
                self.state_manager.complete_phase()
                return False

            except Exception as e:
                print_error(f"Unexpected error: {e}")
                task.mark_failed(str(e))
                console.print("\n[yellow]Continuing with remaining tasks...[/yellow]")

        # Get Coordinator review
        console.print("\n[cyan]Requesting Coordinator review...[/cyan]")
        try:
            review, review_cost = self.coordinator.review_execution(plan.tasks, plan.phase_name)
            total_cost += review_cost
        except Exception as e:
            review = f"Review unavailable: {e}"
            review_cost = 0.0

        # Complete execution
        total_time = time.time() - start_time
        self.cost_tracker.complete_execution(execution_id, "completed")
        self.state_manager.complete_phase()

        # Mark plan as executed
        plan.executed = True

        # Save updated plan
        self._save_plan(plan)

        # Log execution
        self.logger.log_execution(plan.phase_name, {
            "phase_name": plan.phase_name,
            "tasks_completed": plan.get_completed_count(),
            "tasks_failed": plan.get_failed_count(),
            "total_tasks": plan.get_task_count(),
            "total_cost": total_cost,
            "execution_time": total_time,
            "files_created": files_created,
            "files_modified": files_modified,
        })

        # Show summary
        print_execution_summary(
            phase_name=plan.phase_name,
            tasks_completed=plan.get_completed_count(),
            total_tasks=plan.get_task_count(),
            files_created=files_created,
            files_modified=files_modified,
            total_cost=total_cost,
            total_time=total_time,
            review=review,
        )

        return True

    def _execute_single_task(
        self, task: Task, execution_id: str
    ) -> tuple[bool, float, str]:
        """
        Execute a single task.

        Args:
            task: Task to execute
            execution_id: Execution ID for tracking

        Returns:
            Tuple of (success, cost, operation_type)
        """
        # Mark as in progress
        task.mark_started()

        # Build context
        console.print("[dim]Building context...[/dim]")
        context = self.context_builder.build_context(task)

        # Execute with Junior Developer
        console.print("[dim]Junior Developer is working...[/dim]")

        try:
            code, input_tokens, output_tokens, cost, exec_time = self.junior_dev.execute_task(
                task, context
            )
        except Exception as e:
            task.mark_failed(f"Code generation failed: {e}")
            return False, 0.0, "Failed"

        # Validate output
        if not self.junior_dev.validate_output(code, task):
            task.mark_failed("Generated code appears invalid")
            return False, cost, "Failed"

        # Write to file(s)
        operation_type = "Created"
        for file_path in task.files:
            path = Path(file_path)

            try:
                operation, line_count = self.file_handler.write_file(path, code)
                operation_type = operation

                print_file_operation(operation, str(path), line_count)

            except Exception as e:
                task.mark_failed(f"Failed to write file {file_path}: {e}")
                return False, cost, "Failed"

        # Mark task as completed
        tokens_used = {"input_tokens": input_tokens, "output_tokens": output_tokens}
        task.mark_completed(code, cost, exec_time, tokens_used)

        # Record in database
        self.cost_tracker.record_task_cost(
            execution_id=execution_id,
            task_description=task.description,
            agent=task.agent,
            model=self.junior_dev.model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost,
            execution_time=exec_time,
            status="completed",
        )

        return True, cost, operation_type

    def _dry_run_plan(self, plan: Plan) -> bool:
        """
        Show what would happen without executing.

        Args:
            plan: Plan to dry-run

        Returns:
            True (always succeeds in dry-run)
        """
        for i, task in enumerate(plan.tasks, 1):
            console.print(f"\n[bold]{i}. {task.description}[/bold]")
            console.print(f"   Type: {task.type.value}")
            console.print(f"   Agent: {task.agent}")
            console.print(f"   Files: {', '.join(task.files)}")
            console.print(f"   Complexity: {task.complexity}")
            console.print(f"   Estimated cost: ${task.cost:.4f}")

        console.print(f"\n[bold]Total estimated cost:[/bold] ${plan.estimated_cost:.4f}")
        console.print("\n[green]Dry run complete. No changes were made.[/green]")

        return True

    def _save_plan(self, plan: Plan):
        """
        Save plan to disk.

        Args:
            plan: Plan to save
        """
        plans_dir = self.config.get_config_path() / "plans"
        plans_dir.mkdir(exist_ok=True)

        safe_phase_name = plan.phase_name.lower().replace(" ", "_").replace(":", "")
        plan_file = plans_dir / f"{safe_phase_name}.json"

        try:
            with open(plan_file, "w", encoding="utf-8") as f:
                f.write(plan.to_json())
        except Exception:
            pass  # Not critical if save fails
