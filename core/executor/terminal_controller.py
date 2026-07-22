import subprocess


class TerminalController:

    def __init__(self):

        self.process = None

    def start(self):

        if self.process is None:

            self.process = subprocess.Popen(
                [
                    "powershell",
                    "-NoExit",
                    "-Command",
                    "-"
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
            )

    def execute(self, command: str):

        self.start()

        try:

            self.process.stdin.write(command + "\n")
            self.process.stdin.flush()

            return (
                f"Executed: {command}",
                "",
                0,
            )

        except Exception as e:

            return (
                "",
                str(e),
                -1,
            )

    def close(self):

        if self.process:

            try:
                self.process.stdin.write("exit\n")
                self.process.stdin.flush()
                self.process.wait(timeout=5)

            except Exception:
                pass

            self.process = None