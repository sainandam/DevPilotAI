from executor.background_executor import BackgroundExecutor
from executor.visible_terminal_executor import VisibleTerminalExecutor


class ExecutionRouter:

    def __init__(self, mode="background"):

        self.mode = mode.lower()

        self.background = BackgroundExecutor()
        self.visible = VisibleTerminalExecutor()

    def execute(self, tool: str, command: str):

        if self.mode == "visible":
            return self.visible.execute(command)

        return self.background.execute(command, tool)

    def close(self):

        if self.mode == "visible":
            self.visible.close()