from agent.tool_manager import ToolManager
from planner.schema import CommandResult


class DesktopAgent:

    def __init__(self, mode="background"):

        self.tools = ToolManager(mode)

    def execute(self, step):

        stdout, stderr, code = self.tools.execute(
            step.tool,
            step.command,
        )

        return CommandResult(
            tool=step.tool,
            command=step.command,
            stdout=stdout,
            stderr=stderr,
            exit_code=code,
            success=(code == 0),
        )
    def close(self):

     self.tools.close()