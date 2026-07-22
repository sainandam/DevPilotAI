import time
from typing import Callable

from agent.desktop_agent import DesktopAgent
from analyzer.requirement_analyzer import RequirementAnalyzer
from memory.memory import get_memory
from planner.planner import generate_workflow
from recovery.recovery import RecoveryEngine
from reporter.report_generator import ReportGenerator
from research.researcher import ResearchAgent
from verifier.verifier import VerificationEngine
from workflows.workflow_state import PhaseStatus, WorkflowState
from utils.logger import get_logger

logger = get_logger(__name__)


class WorkflowRunner:

    def __init__(self, execution_mode="background"):
        self.state = WorkflowState()
        self.memory = get_memory()

        # NEW Desktop Agent
        self.agent = DesktopAgent(execution_mode)

        self.verifier = VerificationEngine()
        self.recovery = RecoveryEngine()
        self.reporter = ReportGenerator()

    def plan(
        self,
        user_request: str,
        on_thought: Callable[[str, str], None] | None = None,
    ) -> WorkflowState:

        self.state.reset()
        self.memory.reset_session()
        self.recovery.reset()

        self.state.request = user_request
        self.state.is_running = True

        def think(msg: str, status: str = "done"):
            self.memory.session.add_thought(msg, status)
            if on_thought:
                on_thought(msg, status)

        think("Understanding request...", "running")
        think("Planning workflow phases...", "running")

        try:
            self.state.workflow = generate_workflow(user_request)
        except Exception as e:
            logger.error(f"Error in planning: {e}")
            raise e

        for phase in self.state.workflow.phases:
            self.state.phase_statuses[phase.name] = PhaseStatus.PENDING

        think(
            f"Workflow ready — {len(self.state.workflow.phases)} phases",
            "done",
        )

        self.state.is_running = False
        return self.state

    def execute(
        self,
        on_thought: Callable[[str, str], None] | None = None,
    ) -> WorkflowState:

        if not self.state.workflow:
            raise ValueError(
                "No workflow to execute. Run plan() first."
            )

        self.state.is_running = True
        self.recovery.reset()

        recovered = False
        start_time = time.time()

        def think(msg: str, status: str = "done"):
            self.memory.session.add_thought(msg, status)
            if on_thought:
                on_thought(msg, status)

        think("Starting execution...", "running")

        completed_steps = []
        recovery_loops = 0
        max_recovery_loops = 5

        while recovery_loops < max_recovery_loops:
            execution_failed = False
            failed_step = None
            failed_phase_name = ""
            failed_result = None
            failed_error = ""

            for phase in self.state.workflow.phases:
                # If phase status is already DONE, skip it
                if self.state.phase_statuses.get(phase.name) == PhaseStatus.DONE:
                    continue

                self.state.phase_statuses[phase.name] = PhaseStatus.RUNNING
                self.memory.session.set_phase_status(
                    phase.name,
                    "running",
                )

                think(f"Phase: {phase.name}", "running")

                skip_execution = (
                    phase.name.lower() in ("research", "report")
                    or all(
                        s.tool == "manual" and not s.command
                        for s in phase.steps
                    )
                )

                if skip_execution:
                    self.state.phase_statuses[phase.name] = PhaseStatus.DONE
                    self.memory.session.set_phase_status(
                        phase.name,
                        "done",
                    )
                    think(
                        f"Phase {phase.name} completed.",
                        "done",
                    )
                    continue

                for step in phase.steps:
                    if step.tool == "manual" and not step.command:
                        think(
                            f"Manual Step: {step.action}",
                            "done",
                        )
                        completed_steps.append({
                            "phase": phase.name,
                            "step": step.name,
                            "command": "Manual step: " + step.action
                        })
                        continue

                    # Execute using Desktop Agent
                    think(f"Running step: {step.name}", "running")
                    result = self.agent.execute(step)
                    self.state.command_results.append(result)

                    if result.success:
                        # Verify the step
                        verification = self.verifier.verify_step(step, result)
                        self.state.verifications.append(verification)

                        if verification.passed:
                            think(
                                f"Executed & Verified: {step.name}",
                                "done",
                            )
                            completed_steps.append({
                                "phase": phase.name,
                                "step": step.name,
                                "command": step.command
                            })
                        else:
                            think(
                                f"Verification Failed: {step.name} - {verification.message}",
                                "error",
                            )
                            execution_failed = True
                            failed_step = step
                            failed_phase_name = phase.name
                            failed_result = result
                            failed_error = verification.message
                            break
                    else:
                        think(
                            f"Failed: {step.name}",
                            "error",
                        )
                        execution_failed = True
                        failed_step = step
                        failed_phase_name = phase.name
                        failed_result = result
                        failed_error = result.stderr or "Command execution returned non-zero exit code"
                        break

                if execution_failed:
                    self.state.phase_statuses[phase.name] = PhaseStatus.FAILED
                    break
                else:
                    self.state.phase_statuses[phase.name] = PhaseStatus.DONE
                    self.memory.session.set_phase_status(
                        phase.name,
                        "done",
                    )

            if not execution_failed:
                # All steps/phases completed successfully!
                break

            # Execute LLM-first recovery
            recovery_loops += 1
            think(
                f"Step '{failed_step.name}' failed. Initiating AI recovery (attempt {recovery_loops}/{max_recovery_loops})...",
                "running",
            )

            completed_steps_str = "\n".join([
                f"- Phase '{c['phase']}', Step '{c['step']}': {c['command']} (PASSED)"
                for c in completed_steps
            ])

            recovery_context = (
                f"Successfully Completed Steps:\n{completed_steps_str or 'None'}\n\n"
                f"Failed Step Details:\n"
                f"- Phase Name: {failed_phase_name}\n"
                f"- Step Name: {failed_step.name}\n"
                f"- Command: {failed_step.command}\n"
                f"- Exit Code: {failed_result.exit_code if failed_result else 'N/A'}\n"
                f"- Error/Stderr: {failed_error}\n"
                f"- Output/Stdout: {failed_result.stdout if failed_result else 'N/A'}\n"
            )

            try:
                from utils.llm_client import generate_workflow_from_llm
                new_workflow = generate_workflow_from_llm(
                    self.state.request,
                    is_recovery=True,
                    recovery_context=recovery_context
                )

                # Dynamically update the workflow state
                self.state.workflow = new_workflow
                
                # Reset phase statuses for new workflow
                self.state.phase_statuses = {}
                for phase in self.state.workflow.phases:
                    self.state.phase_statuses[phase.name] = PhaseStatus.PENDING

                think("Workflow planner updated dynamically. Retrying execution with new steps...", "done")
                recovered = True

            except Exception as e:
                logger.error(f"Failed to generate recovery workflow: {e}")
                think(f"AI recovery plan generation failed: {e}", "error")
                break
        else:
            think("Max recovery attempts reached. Goal could not be completed.", "error")

        self.state.recovered = recovered

        self.state.report = self.reporter.generate(
            request=self.state.request,
            workflow=self.state.workflow,
            command_results=self.state.command_results,
            verifications=self.state.verifications,
            start_time=start_time,
            recovered=recovered,
        )

        self.memory.history.add(
            {
                "request": self.state.request,
                "status": self.state.report.status,
                "duration": self.state.report.duration,
            }
        )

        think(
            f"Mission Complete — {self.state.report.status}",
            "done",
        )

        self.state.is_running = False
        self.state.is_complete = True
        self.agent.close()
        return self.state