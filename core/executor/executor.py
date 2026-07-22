from planner.schema import CommandResult, PhaseStep
from executor.execution_session import ExecutionSession
from utils.logger import get_logger

logger = get_logger(__name__)


class ExecutionEngine:

    def __init__(self):
        self.session = ExecutionSession()

    def execute_step(self, step: PhaseStep) -> CommandResult:

        # Skip steps without commands
        if not step.command:
            return CommandResult(
                tool=step.tool,
                command="",
                stdout="No command",
                stderr="",
                success=True,
            )

        logger.info("Executing: %s", step.command)

        # Execute using the execution session
        success, output = self.session.execute(
            step.tool,
            step.command
        )
        return CommandResult(
            tool=step.tool,
            command=step.command,
            stdout=output,
            stderr="",
            success=success,
        )

    def close(self):
        self.session.close()