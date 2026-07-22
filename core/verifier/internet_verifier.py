import socket

from planner.schema import VerificationResult


class InternetVerifier:
    def check_connection(self, host: str = "8.8.8.8", port: int = 53) -> VerificationResult:
        try:
            socket.create_connection((host, port), timeout=3)
            return VerificationResult(
                check_name="Internet connectivity",
                command=f"Test-Connection {host}",
                expected="Connected",
                actual="Connected",
                passed=True,
                message="PASS",
            )
        except OSError as exc:
            return VerificationResult(
                check_name="Internet connectivity",
                command=f"Test-Connection {host}",
                expected="Connected",
                actual=str(exc),
                passed=False,
                message="FAIL",
            )
