import subprocess

from planner.schema import VerificationResult


class ServiceVerifier:
    def check_service(self, service_name: str) -> VerificationResult:
        try:
            result = subprocess.run(
                ["sc", "query", service_name],
                capture_output=True,
                text=True,
                timeout=15,
            )
            running = "RUNNING" in result.stdout
            return VerificationResult(
                check_name=f"Service {service_name}",
                command=f"sc query {service_name}",
                expected="RUNNING",
                actual="RUNNING" if running else result.stdout[:200],
                passed=running,
                message="PASS" if running else "FAIL",
            )
        except Exception as exc:
            return VerificationResult(
                check_name=f"Service {service_name}",
                command=f"sc query {service_name}",
                expected="RUNNING",
                actual=str(exc),
                passed=False,
                message="FAIL",
            )
