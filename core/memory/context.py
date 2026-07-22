from typing import Any
from utils.logger import get_logger

logger = get_logger(__name__)


class ContextMemory:
    def __init__(self):
        self._context: dict[str, Any] = {
            "system_info": {},
            "installed_packages": {},
            "failed_commands": [],
            "successful_patterns": {},
            "user_preferences": {},
        }

    def set(self, key: str, value: Any) -> None:
        self._context[key] = value
        logger.debug("Context set: %s", key)

    def get(self, key: str, default=None) -> Any:
        return self._context.get(key, default)

    def set_system_info(self, info: dict[str, Any]) -> None:
        self._context["system_info"] = info
        logger.debug("System info updated")

    def get_system_info(self) -> dict[str, Any]:
        return self._context.get("system_info", {})

    def add_installed_package(self, package_name: str, version: str = "", method: str = "") -> None:
        self._context["installed_packages"][package_name] = {
            "version": version,
            "method": method,
            "timestamp": self._get_timestamp()
        }
        logger.info("Package added to context: %s", package_name)

    def get_installed_packages(self) -> dict[str, Any]:
        return self._context.get("installed_packages", {})

    def is_package_installed(self, package_name: str) -> bool:
        return package_name.lower() in self._context.get("installed_packages", {})

    def add_failed_command(self, command: str, error: str) -> None:
        self._context["failed_commands"].append({
            "command": command,
            "error": error,
            "timestamp": self._get_timestamp()
        })
        # Keep only last 50 failed commands
        self._context["failed_commands"] = self._context["failed_commands"][-50:]
        logger.warning("Failed command recorded: %s", command[:50])

    def get_failed_commands(self) -> list[dict]:
        return self._context.get("failed_commands", [])

    def add_successful_pattern(self, pattern: str, context: str) -> None:
        if pattern not in self._context["successful_patterns"]:
            self._context["successful_patterns"][pattern] = {
                "context": context,
                "usage_count": 0,
                "timestamp": self._get_timestamp()
            }
        self._context["successful_patterns"][pattern]["usage_count"] += 1
        logger.debug("Successful pattern recorded: %s", pattern)

    def get_successful_patterns(self) -> dict[str, Any]:
        return self._context.get("successful_patterns", {})

    def set_user_preference(self, key: str, value: Any) -> None:
        self._context["user_preferences"][key] = value
        logger.debug("User preference set: %s = %s", key, value)

    def get_user_preference(self, key: str, default=None) -> Any:
        return self._context.get("user_preferences", {}).get(key, default)

    def get_all_context(self) -> dict[str, Any]:
        return self._context.copy()

    def clear(self) -> None:
        self._context = {
            "system_info": {},
            "installed_packages": {},
            "failed_commands": [],
            "successful_patterns": {},
            "user_preferences": {},
        }
        logger.debug("Context memory cleared")

    def _get_timestamp(self) -> str:
        from datetime import datetime
        return datetime.now().isoformat()
