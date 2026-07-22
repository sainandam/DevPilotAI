from agent.desktop_agent import DesktopAgent
from planner.schema import CommandResult, PhaseStep
from utils.logger import get_logger

logger = get_logger(__name__)


def should_retry(result: CommandResult) -> bool:
    """Determine if a command should be retried based on error patterns"""
    retry_signals = [
        "timeout",
        "temporarily",
        "network",
        "connection",
        "unreachable",
        "timed out",
        "rate limit",
        "too many requests",
        "service unavailable",
        "try again",
    ]

    # Don't retry on permanent errors
    no_retry_signals = [
        "access denied",
        "permission",
        "not found",
        "no such",
        "invalid",
        "authentication",
        "authorization",
    ]

    combined = (result.stderr + result.stdout).lower()
    
    # Check for no-retry signals first
    if any(signal in combined for signal in no_retry_signals):
        logger.debug("No-retry signal detected, skipping retry")
        return False
    
    # Check for retry signals
    should = any(signal in combined for signal in retry_signals)
    if should:
        logger.info("Retry signal detected in error output")
    
    return should


def with_retry(
    step: PhaseStep,
    max_attempts: int = 3,
    delay_seconds: int = 2,
) -> CommandResult:
    """Execute a step with retry logic and exponential backoff"""
    agent = DesktopAgent()
    last_result = None
    
    for attempt in range(max_attempts):
        logger.info("Attempt %d/%d for step: %s", attempt + 1, max_attempts, step.name)
        
        last_result = agent.execute(step)
        
        if last_result.success:
            logger.info("Step succeeded on attempt %d", attempt + 1)
            return last_result
        
        # If this is not the last attempt, wait before retrying
        if attempt < max_attempts - 1:
            import time
            wait_time = delay_seconds * (2 ** attempt)  # Exponential backoff
            logger.info("Waiting %d seconds before retry...", wait_time)
            time.sleep(wait_time)
    
    logger.warning("Step failed after %d attempts", max_attempts)
    return last_result


def get_retry_strategy(result: CommandResult) -> str:
    """Determine the best retry strategy based on error type"""
    combined = (result.stderr + result.stdout).lower()
    
    if "timeout" in combined or "timed out" in combined:
        return "exponential_backoff"
    elif "network" in combined or "connection" in combined:
        return "immediate_retry"
    elif "rate limit" in combined:
        return "long_delay"
    elif "temporarily" in combined:
        return "short_delay"
    else:
        return "no_retry"