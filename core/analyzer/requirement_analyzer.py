from analyzer.os_detector import detect_os
from analyzer.permission_checker import check_admin, check_internet
from analyzer.software_detector import detect_installed_software
from planner.schema import RequirementAnalysis, RiskLevel
from utils.logger import get_logger

logger = get_logger(__name__)

CATEGORY_KEYWORDS = {
    "install": "Software Installation",
    "setup": "Environment Setup",
    "configure": "Configuration",
    "update": "Software Update",
    "uninstall": "Software Removal",
    "verify": "Verification",
    "fix": "Troubleshooting",
}


class RequirementAnalyzer:
    def analyze(self, user_request: str) -> RequirementAnalysis:
        logger.info("Analyzing requirement: %s", user_request)
        request_lower = user_request.lower()

        category = "General Task"
        for keyword, cat in CATEGORY_KEYWORDS.items():
            if keyword in request_lower:
                category = cat
                break

        os_info = detect_os()
        has_internet = check_internet()
        is_admin = check_admin()
        installed = detect_installed_software(user_request)

        needs_admin = category in ("Software Installation", "Environment Setup", "Configuration")
        risk = RiskLevel.LOW
        if "uninstall" in request_lower or "remove" in request_lower:
            risk = RiskLevel.MEDIUM
        if "system" in request_lower and "path" in request_lower:
            risk = RiskLevel.MEDIUM

        summary_parts = [
            f"Platform: {os_info['os']} {os_info['version']}",
            f"Internet: {'Connected' if has_internet else 'Offline'}",
            f"Admin: {'Yes' if is_admin else 'No'}",
        ]
        if installed:
            summary_parts.append(f"Already installed: {', '.join(installed)}")

        return RequirementAnalysis(
            goal=user_request.strip(),
            platform=os_info["os"],
            category=category,
            needs_internet=has_internet or category != "Verification",
            needs_admin=needs_admin and not is_admin,
            estimated_time="2-10 minutes" if category == "Software Installation" else "1-5 minutes",
            risk=risk,
            summary=" | ".join(summary_parts),
        )
