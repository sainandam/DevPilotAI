import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import GEMINI_API_KEY, GEMINI_MODEL, PROMPTS_DIR
from planner.schema import Phase, PhaseStep, RequirementAnalysis, ResearchResult, Workflow
from planner.validator import validate_workflow
from utils.logger import get_logger

load_dotenv()
logger = get_logger(__name__)


def _get_client():
    if not GEMINI_API_KEY:
        return None
    return genai.Client(api_key=GEMINI_API_KEY)


def _load_prompt(name: str) -> str:
    path = PROMPTS_DIR / name
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def _build_fallback_workflow(
    request: str,
    analysis: RequirementAnalysis,
    research: ResearchResult,
) -> Workflow:
    package_id = research.winget.package_id or research.software_name
    install_cmd = f"winget install {package_id} --accept-package-agreements --accept-source-agreements -e"
    verify_cmd = _guess_verify_command(research.software_name)
    
    # Add environment configuration based on software type
    software_lower = research.software_name.lower()
    config_steps = []
    
    if "java" in software_lower:
        config_steps.extend([
            PhaseStep(name="Check JAVA_HOME", tool="powershell", command="[Environment]::GetEnvironmentVariable('JAVA_HOME', 'Machine')", action="Check JAVA_HOME environment variable", reason="Java requires JAVA_HOME for proper operation", confidence=85),
            PhaseStep(name="Verify Java in PATH", tool="powershell", command="java -version", action="Verify Java is accessible from PATH", reason="Ensure Java commands work system-wide", confidence=90),
        ])
    elif "node" in software_lower:
        config_steps.extend([
            PhaseStep(name="Verify npm", tool="powershell", command="npm --version", action="Check npm installation", reason="npm comes bundled with Node.js", confidence=90),
            PhaseStep(name="Check Node PATH", tool="powershell", command="node --version", action="Verify Node.js accessibility", reason="Ensure Node commands work system-wide", confidence=90),
        ])
    elif "git" in software_lower:
        config_steps.append(
            PhaseStep(name="Verify Git Config", tool="powershell", command="git config --global user.name", action="Check Git configuration", reason="Git requires user configuration for commits", confidence=70),
        )
    else:
        config_steps.append(
            PhaseStep(name="Verify Installation", tool="verify", command=verify_cmd, action="Run version check", reason="Confirm software is installed correctly", confidence=85),
        )

    phases = [
        Phase(
            phase_number=1,
            name="Analyze System",
            description="Detect OS, check connectivity, permissions, and disk space",
            steps=[
                PhaseStep(name="Detect OS", tool="powershell", command="systeminfo | findstr /B /C:\"OS Name\"", action="Detect operating system", reason="Confirm Windows environment", confidence=95),
                PhaseStep(name="Check Internet", tool="powershell", command="Test-Connection -ComputerName 8.8.8.8 -Count 1 -Quiet", action="Verify internet connectivity", reason="Installation requires network", confidence=95),
                PhaseStep(name="Check Admin", tool="powershell", command="([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)", action="Check administrator rights", reason="Some installs need elevation", confidence=90),
                PhaseStep(name="Check Disk Space", tool="powershell", command="(Get-CimInstance Win32_LogicalDisk -Filter \"DeviceID='C:'\").FreeSpace / 1GB", action="Check available disk space", reason="Ensure sufficient space for installation", confidence=95),
            ],
        ),
        Phase(
            phase_number=2,
            name="Research",
            description="Review installation options",
            steps=[
                PhaseStep(name="Review Methods", tool="manual", command=None, action=f"Selected method: {research.selected_method}", reason=research.selection_reason, confidence=85),
            ],
        ),
        Phase(
            phase_number=3,
            name="Choose Installation Method",
            description="Confirm safest installation approach",
            steps=[
                PhaseStep(name="Select Method", tool="manual", command=None, action=f"Use {research.selected_method}", reason=research.selection_reason, confidence=88),
            ],
        ),
        Phase(
            phase_number=4,
            name="Download/Prepare",
            description=f"Prepare installation files for {research.software_name}",
            steps=[
                PhaseStep(name="Check Prerequisites", tool="manual", command=None, action="Prepare dependencies and check prerequisites", reason="Preparation step", confidence=90),
            ],
        ),
        Phase(
            phase_number=5,
            name="Install",
            description=f"Install {research.software_name}",
            steps=[
                PhaseStep(name="Run Installer", tool="winget", command=install_cmd, action=f"Install {research.software_name}", reason="Primary installation step with auto-accept flags", confidence=80),
            ],
        ),
        Phase(
            phase_number=6,
            name="Configure",
            description="Post-install configuration and environment setup",
            steps=config_steps,
        ),
        Phase(
            phase_number=7,
            name="Verify",
            description="Validate installation success",
            steps=[
                PhaseStep(name="Final Verification", tool="verify", command=verify_cmd, action="Run final version check", reason="Confirm software is fully operational", confidence=85),
            ],
        ),
        Phase(
            phase_number=8,
            name="Report",
            description="Generate execution summary",
            steps=[
                PhaseStep(name="Generate Report", tool="manual", command=None, action="Summarize installation results", reason="Document outcome for user", confidence=95),
            ],
        ),
    ]

    return Workflow(
        goal=analysis.goal,
        estimated_time=analysis.estimated_time,
        rollback_plan=f"Rollback: winget uninstall {package_id} --accept-source-agreements; Remove environment variables if set; Clean up installation directories",
        phases=phases,
    )


def _guess_verify_command(software_name: str) -> str:
    name = software_name.lower()
    mapping = {
        "git": "git --version",
        "java": "java -version",
        "node": "node --version",
        "python": "python --version",
        "postman": "winget list Postman",
        "docker": "docker --version",
    }
    for key, cmd in mapping.items():
        if key in name:
            return cmd
    return f"winget list --query {software_name.split()[0]}"


def generate_workflow(
    user_request: str,
    analysis: RequirementAnalysis | None = None,
    research: ResearchResult | None = None,
) -> Workflow:
    from utils.llm_client import generate_workflow_from_llm

    try:
        logger.info(f"Generating workflow for request: {user_request}")
        return generate_workflow_from_llm(user_request)
    except Exception as exc:
        logger.error("AI planner failed: %s — using fallback", exc)
        if analysis is None:
            analysis = RequirementAnalysis(
                goal=user_request,
                category="Automation",
                platform="Windows",
                summary="Fallback plan due to AI planner error"
            )
        if research is None:
            software_guess = user_request.replace("install", "").replace("Install", "").strip()
            research = ResearchResult(
                software_name=software_guess,
                selected_method="winget",
                selection_reason="Fallback installer"
            )
        return _build_fallback_workflow(user_request, analysis, research)
