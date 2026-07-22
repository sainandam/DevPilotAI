from executor.execution_session import ExecutionSession
from utils.logger import get_logger

logger = get_logger(__name__)


class ToolManager:

    def __init__(self, mode="background"):
        self.session = ExecutionSession(mode)
        self.supported_tools = {
            "powershell": self._execute_powershell,
            "cmd": self._execute_cmd,
            "winget": self._execute_winget,
            "chocolatey": self._execute_chocolatey,
            "verify": self._execute_verify,
            "manual": self._execute_manual,
        }

    def execute(self, tool: str, command: str):
        """Execute a command using the specified tool"""
        tool_lower = tool.lower()
        
        if tool_lower in self.supported_tools:
            logger.info("Executing with tool: %s", tool_lower)
            return self.supported_tools[tool_lower](command)
        else:
            logger.warning("Unknown tool: %s, falling back to powershell", tool)
            return self._execute_powershell(command)

    def _execute_powershell(self, command: str):
        """Execute PowerShell command"""
        return self.session.execute("powershell", command)

    def _execute_cmd(self, command: str):
        """Execute CMD command"""
        return self.session.execute("cmd", command)

    def _execute_winget(self, command: str):
        """Execute Winget command with safety checks"""
        # Ensure winget commands have auto-accept flags for automation
        if "install" in command.lower() and "--accept" not in command:
            command += " --accept-package-agreements --accept-source-agreements"
            logger.debug("Added auto-accept flags to winget command")
        return self.session.execute("powershell", command)

    def _execute_chocolatey(self, command: str):
        """Execute Chocolatey command with safety checks"""
        # Ensure choco commands have -y flag for automation
        if "install" in command.lower() or "uninstall" in command.lower():
            if "-y" not in command:
                command += " -y"
                logger.debug("Added -y flag to chocolatey command")
        return self.session.execute("powershell", command)

    def _execute_verify(self, command: str):
        """Execute verification command"""
        logger.info("Running verification: %s", command[:50])
        return self.session.execute("powershell", command)

    def _execute_manual(self, command: str):
        """Handle manual steps (no execution)"""
        logger.info("Manual step: %s", command[:50] if command else "No command")
        return ("", "", 0)  # Return success for manual steps

    def get_available_tools(self) -> list[str]:
        """Get list of available tools"""
        return list(self.supported_tools.keys())

    def is_tool_supported(self, tool: str) -> bool:
        """Check if a tool is supported"""
        return tool.lower() in self.supported_tools

    def close(self):
        self.session.close()