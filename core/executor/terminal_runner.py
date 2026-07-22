import subprocess
from config import COMMAND_TIMEOUT
from utils.logger import get_logger

logger = get_logger(__name__)


class TerminalRunner:

    def run(self, command: str, shell: str = "powershell"):
        logger.info("Running terminal command: %s", command[:100])
        
        try:
            if shell == "powershell":
                process = subprocess.Popen(
                    ["powershell", "-Command", command],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding='utf-8',
                    errors='replace'
                )

            elif shell == "cmd":
                process = subprocess.Popen(
                    command,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding='utf-8',
                    errors='replace'
                )

            else:
                process = subprocess.Popen(
                    command,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding='utf-8',
                    errors='replace'
                )

            stdout_lines = []

            # Read output line by line
            for line in iter(process.stdout.readline, ""):
                if line == "" and process.poll() is not None:
                    break

                line = line.rstrip()

                if line:
                    print(line)      # Temporary (later this goes to Streamlit)
                    stdout_lines.append(line + "\n")

            try:
                stderr = process.stderr.read()
            except Exception as e:
                logger.warning("Error reading stderr: %s", str(e))
                stderr = ""

            try:
                process.wait(timeout=COMMAND_TIMEOUT)
            except subprocess.TimeoutExpired:
                process.kill()
                logger.error("Terminal command timed out after %d seconds", COMMAND_TIMEOUT)
                return (
                    "".join(stdout_lines),
                    "Command timed out",
                    -1,
                )

            logger.info("Terminal command completed with exit code %d", process.returncode)
            return (
                "".join(stdout_lines),
                stderr,
                process.returncode,
            )

        except Exception as e:
            logger.error("Terminal command execution failed: %s", str(e))
            return (
                "",
                str(e),
                -1,
            )