import os
import subprocess
import re
from planner.schema import VerificationResult
from utils.logger import get_logger

logger = get_logger(__name__)


class SoftwareVerifier:
    def verify_command(self, command: str, expected_contains: str = "") -> VerificationResult:
        logger.info("Verifying command: %s", command[:50])
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
                encoding='utf-8',
                errors='replace'
            )
            output = (result.stdout + result.stderr).strip()
            passed = result.returncode == 0
            if expected_contains:
                passed = expected_contains.lower() in output.lower()

            message = "PASS" if passed else f"FAIL - Exit code: {result.returncode}"
            if not passed and output:
                message += f" | Output: {output[:200]}"

            logger.info("Verification %s for command: %s", "passed" if passed else "failed", command[:50])

            return VerificationResult(
                check_name=command,
                command=command,
                expected=expected_contains or "exit code 0",
                actual=output[:500],
                passed=passed,
                message=message,
            )
        except subprocess.TimeoutExpired:
            logger.error("Verification command timed out: %s", command[:50])
            return VerificationResult(
                check_name=command,
                command=command,
                expected=expected_contains or "exit code 0",
                actual="Command timed out",
                passed=False,
                message="FAIL - Command timed out",
            )
        except Exception as exc:
            logger.error("Verification command failed: %s - %s", command[:50], str(exc))
            return VerificationResult(
                check_name=command,
                command=command,
                expected=expected_contains or "exit code 0",
                actual=str(exc),
                passed=False,
                message=f"FAIL: {exc}",
            )

    def verify_version(self, software_name: str) -> VerificationResult:
        """Verify software installation with version-specific commands"""
        version_commands = {
            "git": "git --version",
            "java": "java -version",
            "node": "node --version",
            "npm": "npm --version",
            "python": "python --version",
            "python3": "python3 --version",
            "docker": "docker --version",
            "mvn": "mvn --version",
            "gradle": "gradle --version",
            "go": "go version",
            "rust": "rustc --version",
            "cargo": "cargo --version",
            "dotnet": "dotnet --version",
            "az": "az --version",
            "aws": "aws --version",
            "kubectl": "kubectl version --client",
            "terraform": "terraform --version",
            "ansible": "ansible --version",
            "vim": "vim --version",
            "code": "code --version",
        }

        software_lower = software_name.lower()
        for key, cmd in version_commands.items():
            if key in software_lower:
                return self.verify_command(cmd)

        # Fallback to winget list
        return self.verify_command(f"winget list --query {software_name}")

    def verify_service(self, service_name: str) -> VerificationResult:
        """Verify Windows service status"""
        try:
            result = subprocess.run(
                f"sc query {service_name}",
                shell=True,
                capture_output=True,
                text=True,
                timeout=10,
            )
            output = result.stdout
            passed = "RUNNING" in output

            return VerificationResult(
                check_name=f"Service {service_name}",
                command=f"sc query {service_name}",
                expected="RUNNING",
                actual="RUNNING" if passed else "Not running or not found",
                passed=passed,
                message="PASS" if passed else "FAIL - Service not running",
            )
        except Exception as exc:
            return VerificationResult(
                check_name=f"Service {service_name}",
                command=f"sc query {service_name}",
                expected="RUNNING",
                actual=str(exc),
                passed=False,
                message=f"FAIL: {exc}",
            )

    def verify_port(self, port: int) -> VerificationResult:
        """Verify if a port is in use"""
        try:
            result = subprocess.run(
                f"netstat -ano | findstr :{port}",
                shell=True,
                capture_output=True,
                text=True,
                timeout=10,
            )
            output = result.stdout.strip()
            passed = bool(output)

            return VerificationResult(
                check_name=f"Port {port}",
                command=f"netstat -ano | findstr :{port}",
                expected="Port in use",
                actual="Listening" if passed else "Port not in use",
                passed=passed,
                message="PASS" if passed else "FAIL - Port not in use",
            )
        except Exception as exc:
            return VerificationResult(
                check_name=f"Port {port}",
                command=f"netstat -ano | findstr :{port}",
                expected="Port in use",
                actual=str(exc),
                passed=False,
                message=f"FAIL: {exc}",
            )
