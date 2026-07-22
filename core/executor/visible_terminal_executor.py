from executor.terminal_controller import TerminalController


class VisibleTerminalExecutor:

    def __init__(self):

        self.terminal = TerminalController()

    def execute(self, command: str):

        return self.terminal.execute(command)

    def close(self):

        self.terminal.close()