from executor.execution_router import ExecutionRouter


class ExecutionSession:

    def __init__(self, mode="background"):

        self.router = ExecutionRouter(mode)

    def execute(self, tool: str, command: str):

        return self.router.execute(
            tool,
            command,
        )
    def close(self):

        self.router.close()