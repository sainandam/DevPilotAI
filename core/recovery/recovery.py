from config import MAX_RECOVERY_ATTEMPTS
from planner.schema import CommandResult, PhaseStep, RecoveryAction
from agent.desktop_agent import DesktopAgent
from recovery.ai_solver import AISolver
from recovery.fallback import get_fallback_command
from recovery.retry import should_retry, with_retry
from utils.logger import get_logger

logger = get_logger(__name__)


class RecoveryEngine:
    def __init__(self):
        self.ai_solver = AISolver()
        self.agent = DesktopAgent()
        self.attempts = 0

    def reset(self) -> None:
        self.attempts = 0

    def recover(
        self,
        step: PhaseStep,
        failed_result: CommandResult,
    ) -> tuple[RecoveryAction, CommandResult | None]:
        self.attempts += 1
        if self.attempts > MAX_RECOVERY_ATTEMPTS:
            return (
                RecoveryAction(
                    strategy="ask_user",
                    reason="Max recovery attempts reached — manual intervention needed",
                    success=False,
                ),
                None,
            )

        logger.info("Attempting recovery for step: %s", step.name)

        if should_retry(failed_result):
            retry_result = with_retry(step)
            if retry_result.success:
                return (
                    RecoveryAction(strategy="retry", command=step.command, reason="Retry succeeded", success=True),
                    retry_result,
                )

        fallback_cmd = get_fallback_command(step, failed_result)
        if fallback_cmd:
            logger.info("Trying fallback: %s", fallback_cmd)
            step.command = fallback_cmd
            fallback_result = self.agent.execute(step)
            if fallback_result.success:
                return (
                    RecoveryAction(strategy="fallback", command=fallback_cmd, reason="Fallback installer succeeded", success=True),
                    fallback_result,
                )

        ai_action = self.ai_solver.suggest_recovery(step, failed_result)
        if ai_action.command:
            step.command = ai_action.command
            ai_result = self.agent.execute(step)
            ai_action.success = ai_result.success
            if ai_result.success:
                return ai_action, ai_result

        return (
            RecoveryAction(
                strategy="ask_user",
                reason=f"Automatic recovery failed: {failed_result.stderr[:200]}",
                success=False,
            ),
            None,
        )
