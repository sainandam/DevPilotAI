from planner.schema import ResearchResult
from utils.logger import get_logger

logger = get_logger(__name__)


def select_installer(research: ResearchResult) -> tuple[str, str]:
    """Select the best installation method based on research results"""
    
    # Priority 1: Winget (Microsoft's official package manager)
    if research.winget.available and research.winget.package_id:
        logger.info("Selected Winget for installation")
        return (
            "winget",
            "Official Microsoft repository, auto-updates, safe and fast, native Windows integration",
        )
    
    # Priority 2: Chocolatey (community package manager)
    if research.chocolatey.available and research.chocolatey.package_id:
        logger.info("Selected Chocolatey for installation")
        return (
            "chocolatey",
            "Winget unavailable; Chocolatey is a reliable community package manager with good package coverage",
        )
    
    # Priority 3: Official website (manual download)
    if research.official_website.available:
        logger.info("Selected official website for installation")
        return (
            "official",
            "Package managers unavailable; Official website ensures latest version and direct from source",
        )
    
    # Priority 4: Portable version (fallback)
    if research.portable.available:
        logger.info("Selected portable installation")
        return (
            "portable",
            "Last resort; Portable version requires no installation but may have limited functionality",
        )
    
    # Fallback
    logger.warning("No installation method available")
    return (
        "manual",
        "No automated installation method found; Manual installation required",
    )
