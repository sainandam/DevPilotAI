from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class RequirementAnalysis(BaseModel):
    goal: str
    platform: str = "Windows"
    category: str
    needs_internet: bool = True
    needs_admin: bool = False
    estimated_time: str = "2-5 minutes"
    risk: RiskLevel = RiskLevel.LOW
    summary: str = ""


class InstallationMethod(BaseModel):
    name: str
    available: bool = False
    package_id: Optional[str] = None
    version: Optional[str] = None
    notes: str = ""


class ResearchResult(BaseModel):
    software_name: str
    official_website: InstallationMethod = Field(default_factory=lambda: InstallationMethod(name="Official Website"))
    winget: InstallationMethod = Field(default_factory=lambda: InstallationMethod(name="Winget"))
    chocolatey: InstallationMethod = Field(default_factory=lambda: InstallationMethod(name="Chocolatey"))
    portable: InstallationMethod = Field(default_factory=lambda: InstallationMethod(name="Portable"))
    selected_method: str = "winget"
    selection_reason: str = ""
    prerequisites: list[str] = Field(default_factory=list)
    latest_version: Optional[str] = None


class PhaseStep(BaseModel):
    name: str
    tool: str
    command: Optional[str] = None
    action: str
    reason: str
    confidence: int = 80


class Phase(BaseModel):
    phase_number: int
    name: str
    description: str
    steps: list[PhaseStep] = Field(default_factory=list)


class Workflow(BaseModel):
    goal: str
    estimated_time: str = "5 minutes"
    rollback_plan: str = ""
    phases: list[Phase] = Field(default_factory=list)


class CommandResult(BaseModel):
    tool: str
    command: str
    stdout: str = ""
    stderr: str = ""
    exit_code: int = 0
    duration_seconds: float = 0.0
    success: bool = True


class VerificationResult(BaseModel):
    check_name: str
    command: str
    expected: str
    actual: str = ""
    passed: bool = False
    message: str = ""


class RecoveryAction(BaseModel):
    strategy: str
    command: Optional[str] = None
    reason: str = ""
    success: bool = False


class ThinkingEntry(BaseModel):
    message: str
    status: str = "pending"  # pending, running, done, error


class WorkflowReport(BaseModel):
    request: str
    status: str = "Pending"
    duration: str = "0s"
    installed: list[str] = Field(default_factory=list)
    configured: list[str] = Field(default_factory=list)
    verified: list[VerificationResult] = Field(default_factory=list)
    commands_executed: int = 0
    errors: int = 0
    recovered: bool = False
    warnings: list[str] = Field(default_factory=list)
    summary: str = ""
