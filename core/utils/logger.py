import logging
import sys
from pathlib import Path
from datetime import datetime
from config import LOGS_DIR


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)
    
    # Enhanced formatter with more context
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)-30s | %(funcName)-20s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console handler with INFO level
    console = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.INFO)
    console.setFormatter(formatter)
    logger.addHandler(console)

    # Separate log files for different purposes
    log_files = {
        "app.log": logging.DEBUG,      # General application logs
        "execution.log": logging.INFO,  # Command execution logs
        "errors.log": logging.ERROR,    # Error-only logs
        "debug.log": logging.DEBUG,    # Detailed debugging logs
    }

    for log_file, level in log_files.items():
        try:
            handler = logging.FileHandler(LOGS_DIR / log_file, encoding="utf-8")
            handler.setLevel(level)
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        except Exception as e:
            # If file logging fails, at least we have console logging
            print(f"Warning: Could not create log file {log_file}: {e}")

    return logger


class ExecutionLogger:
    """Specialized logger for tracking execution details"""
    
    def __init__(self):
        self.logger = get_logger("execution")
        self.execution_log = []
    
    def log_command(self, command: str, tool: str, duration: float = 0.0):
        """Log a command execution"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "command": command[:200],
            "tool": tool,
            "duration_seconds": duration
        }
        self.execution_log.append(entry)
        self.logger.info(f"CMD [{tool}] {command[:100]}... ({duration:.2f}s)")
    
    def log_success(self, command: str, output: str = ""):
        """Log successful command execution"""
        self.logger.info(f"SUCCESS: {command[:100]}")
        if output:
            self.logger.debug(f"Output: {output[:500]}")
    
    def log_failure(self, command: str, error: str):
        """Log failed command execution"""
        self.logger.error(f"FAILED: {command[:100]} | Error: {error[:200]}")
    
    def log_recovery(self, strategy: str, success: bool, details: str = ""):
        """Log recovery attempt"""
        status = "SUCCESS" if success else "FAILED"
        self.logger.info(f"RECOVERY [{status}] {strategy}: {details[:100]}")
    
    def log_verification(self, check_name: str, passed: bool, message: str = ""):
        """Log verification result"""
        status = "PASS" if passed else "FAIL"
        self.logger.info(f"VERIFY [{status}] {check_name}: {message[:100]}")
    
    def get_execution_summary(self) -> dict:
        """Get summary of execution log"""
        total = len(self.execution_log)
        if total == 0:
            return {"total_commands": 0}
        
        total_duration = sum(entry.get("duration_seconds", 0) for entry in self.execution_log)
        tools_used = set(entry.get("tool", "unknown") for entry in self.execution_log)
        
        return {
            "total_commands": total,
            "total_duration_seconds": total_duration,
            "average_duration_seconds": total_duration / total if total > 0 else 0,
            "tools_used": list(tools_used),
            "first_command": self.execution_log[0].get("command", "") if self.execution_log else "",
            "last_command": self.execution_log[-1].get("command", "") if self.execution_log else "",
        }


class DebugLogger:
    """Specialized logger for debugging and troubleshooting"""
    
    def __init__(self):
        self.logger = get_logger("debug")
        self.debug_points = []
    
    def log_state(self, component: str, state: dict):
        """Log component state for debugging"""
        self.logger.debug(f"STATE [{component}]: {str(state)[:200]}")
        self.debug_points.append({
            "timestamp": datetime.now().isoformat(),
            "component": component,
            "state": state
        })
    
    def log_variable(self, name: str, value: any):
        """Log variable value for debugging"""
        self.logger.debug(f"VAR [{name}] = {str(value)[:200]}")
    
    def log_trace(self, message: str):
        """Log detailed trace information"""
        self.logger.debug(f"TRACE: {message}")
    
    def log_performance(self, operation: str, duration: float):
        """Log performance metrics"""
        self.logger.debug(f"PERF [{operation}] took {duration:.4f}s")
    
    def get_debug_history(self) -> list:
        """Get debug point history"""
        return self.debug_points


# Global instances
_execution_logger = None
_debug_logger = None


def get_execution_logger() -> ExecutionLogger:
    global _execution_logger
    if _execution_logger is None:
        _execution_logger = ExecutionLogger()
    return _execution_logger


def get_debug_logger() -> DebugLogger:
    global _debug_logger
    if _debug_logger is None:
        _debug_logger = DebugLogger()
    return _debug_logger
