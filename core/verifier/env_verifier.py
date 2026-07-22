import os
import subprocess
from planner.schema import VerificationResult
from utils.logger import get_logger

logger = get_logger(__name__)


class EnvVerifier:
    def check_env_var(self, var_name: str) -> VerificationResult:
        """Check if environment variable is set (both current and machine level)"""
        logger.info("Checking environment variable: %s", var_name)
        
        # Check current process environment
        value = os.environ.get(var_name, "")
        passed = bool(value)
        
        # Also check machine-level environment variable on Windows
        if not passed and os.name == 'nt':
            try:
                result = subprocess.run(
                    f"reg query \"HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Environment\" /v {var_name}",
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    passed = True
                    value = "Set at machine level"
            except Exception as e:
                logger.warning("Failed to check machine-level env var: %s", str(e))

        message = "PASS" if passed else "FAIL"
        if not passed:
            message += f" - {var_name} not found in environment"

        return VerificationResult(
            check_name=f"Environment variable {var_name}",
            command=f"echo ${var_name}",
            expected=f"{var_name} is set",
            actual=value or "Not Found",
            passed=passed,
            message=message,
        )

    def check_path_contains(self, path_fragment: str) -> VerificationResult:
        """Check if PATH contains specific path fragment"""
        logger.info("Checking PATH for: %s", path_fragment)
        
        path_value = os.environ.get("PATH", "")
        passed = path_fragment.lower() in path_value.lower()
        
        message = "PASS" if passed else "FAIL"
        if not passed:
            message += f" - {path_fragment} not found in PATH"

        return VerificationResult(
            check_name=f"PATH contains {path_fragment}",
            command="echo $PATH",
            expected=f"PATH contains {path_fragment}",
            actual="Found" if passed else "Not Found",
            passed=passed,
            message=message,
        )

    def check_java_home(self) -> VerificationResult:
        """Specific check for JAVA_HOME with validation"""
        java_home = os.environ.get("JAVA_HOME", "")
        
        if not java_home:
            return VerificationResult(
                check_name="JAVA_HOME environment variable",
                command="echo $JAVA_HOME",
                expected="JAVA_HOME is set",
                actual="Not Found",
                passed=False,
                message="FAIL - JAVA_HOME not set",
            )
        
        # Check if JAVA_HOME path exists
        passed = os.path.exists(java_home)
        message = "PASS" if passed else "FAIL - JAVA_HOME path does not exist"
        
        return VerificationResult(
            check_name="JAVA_HOME environment variable",
            command="echo $JAVA_HOME",
            expected="JAVA_HOME is set and path exists",
            actual=java_home,
            passed=passed,
            message=message,
        )

    def check_node_path(self) -> VerificationResult:
        """Specific check for Node.js in PATH"""
        return self.check_path_contains("node")

    def check_git_path(self) -> VerificationResult:
        """Specific check for Git in PATH"""
        return self.check_path_contains("git")
