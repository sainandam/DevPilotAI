from planner.schema import CommandResult, PhaseStep, VerificationResult
from verifier.env_verifier import EnvVerifier
from verifier.internet_verifier import InternetVerifier
from verifier.software_verifier import SoftwareVerifier
from utils.logger import get_logger

logger = get_logger(__name__)


class VerificationEngine:
    def __init__(self):
        self.software = SoftwareVerifier()
        self.env = EnvVerifier()
        self.internet = InternetVerifier()

    def verify_step(self, step: PhaseStep, command_result: CommandResult | None = None) -> VerificationResult:
        if step.tool == "verify" and step.command:
            return self.software.verify_command(step.command)

        if command_result and not command_result.success:
            return VerificationResult(
                check_name=step.name,
                command=step.command or step.action,
                expected="Success",
                actual=command_result.stderr or command_result.stdout,
                passed=False,
                message="FAIL — command returned non-zero exit code",
            )

        if "internet" in step.name.lower() or "connection" in step.action.lower():
            return self.internet.check_connection()

        return VerificationResult(
            check_name=step.name,
            command=step.command or "N/A",
            expected="Step completed",
            actual="Completed",
            passed=True,
            message="PASS",
        )

    def verify_java_home(self) -> VerificationResult:
        return self.env.check_env_var("JAVA_HOME")
