from planner.schema import PhaseStep, CommandResult
from utils.logger import get_logger

logger = get_logger(__name__)


def get_fallback_command(step: PhaseStep, failed_result: CommandResult) -> str | None:
    """Generate intelligent fallback commands based on error patterns"""
    cmd = step.command or ""
    stderr = failed_result.stderr.lower()
    stdout = failed_result.stdout.lower()
    combined = (stderr + stdout).lower()
    
    logger.info("Analyzing fallback for failed command: %s", cmd[:50])

    # Pattern 1: Already installed - try upgrade or skip
    if "already installed" in combined or "is already installed" in combined:
        if "install" in cmd.lower():
            logger.info("Package already installed, suggesting upgrade")
            return cmd.replace("install", "upgrade") if "install" in cmd else None
        return None  # Already installed is actually success

    # Pattern 2: Winget-specific fallbacks
    if step.tool == "winget" or "winget" in cmd.lower():
        return _get_winget_fallback(cmd, combined)

    # Pattern 3: Chocolatey-specific fallbacks
    if step.tool == "chocolatey" or "choco" in cmd.lower():
        return _get_chocolatey_fallback(cmd, combined)

    # Pattern 4: Network/timeout issues - retry with different approach
    if any(signal in combined for signal in ["timeout", "network", "connection", "unreachable"]):
        logger.info("Network/timeout error detected, suggesting retry")
        return cmd  # Return same command for retry

    # Pattern 5: Permission issues - suggest admin
    if any(signal in combined for signal in ["access denied", "permission", "administrator", "elevation required"]):
        logger.info("Permission error detected")
        return None  # Cannot auto-fix permission issues

    # Pattern 6: Package not found - try alternative search
    if any(signal in combined for signal in ["not found", "no package", "no such package"]):
        logger.info("Package not found, may need alternative source")
        return None

    # Pattern 7: Dependency issues - try force install
    if any(signal in combined for signal in ["dependency", "conflict", "blocked"]):
        logger.info("Dependency conflict detected, trying force install")
        if "winget" in cmd.lower():
            return cmd + " --force" if "--force" not in cmd else None
        if "choco" in cmd.lower():
            return cmd + " --force" if "--force" not in cmd else None

    logger.debug("No specific fallback pattern matched")
    return None


def _get_winget_fallback(cmd: str, error_output: str) -> str | None:
    """Winget-specific fallback strategies"""
    cmd_lower = cmd.lower()
    
    # Try with different package ID format
    if "install" in cmd_lower:
        parts = cmd.split()
        for i, part in enumerate(parts):
            if part == "install" and i + 1 < len(parts):
                package = parts[i + 1]
                
                # Try with force flag
                if "--force" not in cmd_lower:
                    return f"winget install {package} --force --accept-package-agreements --accept-source-agreements"
                
                # Try with exact version override
                if "--override" not in cmd_lower:
                    return f"winget install {package} --override /string --accept-package-agreements --accept-source-agreements"
                
                # Try with silent install
                if "--silent" not in cmd_lower and "-h" not in cmd_lower:
                    return f"winget install {package} --silent --accept-package-agreements --accept-source-agreements"

    return None


def _get_chocolatey_fallback(cmd: str, error_output: str) -> str | None:
    """Chocolatey-specific fallback strategies"""
    cmd_lower = cmd.lower()
    
    if "install" in cmd_lower or "uninstall" in cmd_lower:
        # Try with force dependencies
        if "--force-dependencies" not in cmd_lower:
            return cmd + " --force-dependencies"
        
        # Try with ignore dependencies
        if "--ignore-dependencies" not in cmd_lower:
            return cmd + " --ignore-dependencies"
        
        # Try with override
        if "--override" not in cmd_lower:
            return cmd + " --override"

    return None


def get_alternative_method(original_tool: str, command: str) -> tuple[str, str] | None:
    """Suggest alternative installation method"""
    cmd_lower = command.lower()
    
    # If winget failed, try chocolatey
    if original_tool == "winget" or "winget" in cmd_lower:
        if "install" in cmd_lower:
            parts = command.split()
            for i, part in enumerate(parts):
                if part == "install" and i + 1 < len(parts):
                    package = parts[i + 1]
                    # Simple package name mapping
                    choco_package = package.split(".")[-1].lower()
                    return ("chocolatey", f"choco install {choco_package} -y")
    
    # If chocolatey failed, try winget
    if original_tool == "chocolatey" or "choco" in cmd_lower:
        if "install" in cmd_lower:
            parts = command.split()
            for i, part in enumerate(parts):
                if part == "install" and i + 1 < len(parts):
                    package = parts[i + 1]
                    return ("winget", f"winget install {package} --accept-package-agreements --accept-source-agreements")
    
    return None
