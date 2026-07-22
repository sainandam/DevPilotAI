import subprocess

from analyzer.permission_checker import check_winget_available
from analyzer.software_detector import extract_software_name
from planner.schema import InstallationMethod, ResearchResult
from research.installer_selector import select_installer
from research.package_finder import find_chocolatey_package, find_winget_package
from research.version_checker import get_latest_version_hint
from utils.logger import get_logger

logger = get_logger(__name__)


class ResearchAgent:
    def research(self, user_request: str) -> ResearchResult:
        software_name = extract_software_name(user_request)
        logger.info("Researching installation methods for: %s", software_name)

        winget_pkg = find_winget_package(software_name)
        choco_pkg = find_chocolatey_package(software_name)
        version_hint = get_latest_version_hint(software_name)

        winget_method = InstallationMethod(
            name="Winget",
            available=winget_pkg is not None and check_winget_available(),
            package_id=winget_pkg,
            version=version_hint,
            notes="Microsoft official package manager" if winget_pkg else "Package not found in winget",
        )

        choco_method = InstallationMethod(
            name="Chocolatey",
            available=choco_pkg is not None,
            package_id=choco_pkg,
            notes="Community package manager" if choco_pkg else "Chocolatey package not detected",
        )

        official = InstallationMethod(
            name="Official Website",
            available=True,
            notes=f"Download installer from official {software_name} website",
        )

        portable = InstallationMethod(
            name="Portable",
            available=True,
            notes="Manual portable/zip installation if package managers fail",
        )

        result = ResearchResult(
            software_name=software_name,
            official_website=official,
            winget=winget_method,
            chocolatey=choco_method,
            portable=portable,
            latest_version=version_hint,
            prerequisites=self._detect_prerequisites(software_name),
        )

        selected, reason = select_installer(result)
        result.selected_method = selected
        result.selection_reason = reason
        return result

    def _detect_prerequisites(self, software_name: str) -> list[str]:
        name_lower = software_name.lower()
        prereqs = []
        if "java" in name_lower:
            prereqs.append("Administrator rights may be required")
            prereqs.append("JAVA_HOME configuration after install")
        if "mysql" in name_lower or "postgres" in name_lower:
            prereqs.append("Administrator rights required")
            prereqs.append("Port availability check recommended")
        if "node" in name_lower:
            prereqs.append("npm comes bundled with Node.js")
        return prereqs
