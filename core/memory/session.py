from datetime import datetime
from typing import Any
from utils.logger import get_logger

logger = get_logger(__name__)


class SessionMemory:
    def __init__(self):
        self._data: dict[str, Any] = {
            "thoughts": [],
            "phase_status": {},
            "command_results": [],
            "verifications": [],
            "installed_software": [],
            "environment_changes": [],
            "errors": [],
            "recovery_attempts": [],
        }

    def add_thought(self, message: str, status: str = "done") -> None:
        self._data["thoughts"].append(
            {"message": message, "status": status, "time": datetime.now().isoformat()}
        )
        logger.debug("Thought added: %s [%s]", message[:50], status)

    def set_phase_status(self, phase_name: str, status: str) -> None:
        self._data["phase_status"][phase_name] = status
        logger.debug("Phase status: %s -> %s", phase_name, status)

    def add_command_result(self, command: str, success: bool, output: str = "") -> None:
        self._data["command_results"].append({
            "command": command,
            "success": success,
            "output": output[:500],
            "time": datetime.now().isoformat()
        })
        logger.debug("Command result added: %s [%s]", command[:50], "success" if success else "failed")

    def add_verification(self, check_name: str, passed: bool, message: str = "") -> None:
        self._data["verifications"].append({
            "check_name": check_name,
            "passed": passed,
            "message": message,
            "time": datetime.now().isoformat()
        })

    def add_installed_software(self, software_name: str, version: str = "") -> None:
        self._data["installed_software"].append({
            "name": software_name,
            "version": version,
            "time": datetime.now().isoformat()
        })
        logger.info("Software installed: %s %s", software_name, version)

    def add_environment_change(self, var_name: str, value: str) -> None:
        self._data["environment_changes"].append({
            "variable": var_name,
            "value": value,
            "time": datetime.now().isoformat()
        })
        logger.info("Environment changed: %s = %s", var_name, value)

    def add_error(self, error_message: str, context: str = "") -> None:
        self._data["errors"].append({
            "error": error_message,
            "context": context,
            "time": datetime.now().isoformat()
        })
        logger.error("Error recorded: %s", error_message)

    def add_recovery_attempt(self, strategy: str, success: bool, details: str = "") -> None:
        self._data["recovery_attempts"].append({
            "strategy": strategy,
            "success": success,
            "details": details,
            "time": datetime.now().isoformat()
        })
        logger.info("Recovery attempt: %s [%s]", strategy, "success" if success else "failed")

    def get_thoughts(self) -> list[dict]:
        return self._data["thoughts"]

    def get_phase_status(self) -> dict[str, str]:
        return self._data["phase_status"]

    def get_command_results(self) -> list[dict]:
        return self._data["command_results"]

    def get_verifications(self) -> list[dict]:
        return self._data["verifications"]

    def get_installed_software(self) -> list[dict]:
        return self._data["installed_software"]

    def get_environment_changes(self) -> list[dict]:
        return self._data["environment_changes"]

    def get_errors(self) -> list[dict]:
        return self._data["errors"]

    def get_recovery_attempts(self) -> list[dict]:
        return self._data["recovery_attempts"]

    def get_summary(self) -> dict[str, Any]:
        """Get a summary of the current session"""
        return {
            "total_thoughts": len(self._data["thoughts"]),
            "total_commands": len(self._data["command_results"]),
            "successful_commands": sum(1 for c in self._data["command_results"] if c["success"]),
            "total_verifications": len(self._data["verifications"]),
            "passed_verifications": sum(1 for v in self._data["verifications"] if v["passed"]),
            "software_installed": len(self._data["installed_software"]),
            "environment_changes": len(self._data["environment_changes"]),
            "errors": len(self._data["errors"]),
            "recovery_attempts": len(self._data["recovery_attempts"]),
            "successful_recoveries": sum(1 for r in self._data["recovery_attempts"] if r["success"]),
        }

    def clear(self) -> None:
        self._data = {
            "thoughts": [],
            "phase_status": {},
            "command_results": [],
            "verifications": [],
            "installed_software": [],
            "environment_changes": [],
            "errors": [],
            "recovery_attempts": [],
        }
        logger.debug("Session memory cleared")


_session = SessionMemory()


def get_session() -> SessionMemory:
    return _session
