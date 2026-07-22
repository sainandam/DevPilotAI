import subprocess
import sys
from config import COMMAND_TIMEOUT
from utils.logger import get_logger

logger = get_logger(__name__)


class BackgroundExecutor:

    def execute(self, command: str, tool: str = "cmd"):
        logger.info("Executing command: %s using tool: %s", command[:100], tool)
        
        try:
            if tool.lower() in ("powershell", "winget", "chocolatey", "verify"):
                cmd_args = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command]
                shell_val = False
            else:
                cmd_args = command
                shell_val = True

            process = subprocess.run(
                cmd_args,
                shell=shell_val,
                capture_output=True,
                text=True,
                timeout=COMMAND_TIMEOUT,
                encoding='utf-8',
                errors='replace'
            )
            
            stdout = process.stdout if process.stdout else ""
            stderr = process.stderr if process.stderr else ""
            returncode = process.returncode
            
            if returncode != 0:
                logger.warning("Command failed with exit code %d: %s", returncode, stderr[:200])
            else:
                logger.info("Command executed successfully")
                
            return (stdout, stderr, returncode)
            
        except subprocess.TimeoutExpired:
            logger.error("Command timed out after %d seconds", COMMAND_TIMEOUT)
            return ("", f"Command timed out after {COMMAND_TIMEOUT} seconds", -1)
            
        except Exception as e:
            logger.error("Command execution failed: %s", str(e))
            return ("", f"Execution error: {str(e)}", -1)