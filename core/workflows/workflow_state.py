from dataclasses import dataclass, field
from enum import Enum

from planner.schema import (
    CommandResult,
    RequirementAnalysis,
    ResearchResult,
    VerificationResult,
    Workflow,
    WorkflowReport,
)


class PhaseStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class WorkflowState:
    request: str = ""
    analysis: RequirementAnalysis | None = None
    research: ResearchResult | None = None
    workflow: Workflow | None = None
    report: WorkflowReport | None = None
    phase_statuses: dict[str, PhaseStatus] = field(default_factory=dict)
    command_results: list[CommandResult] = field(default_factory=list)
    verifications: list[VerificationResult] = field(default_factory=list)
    recovered: bool = False
    is_running: bool = False
    is_complete: bool = False

    def reset(self) -> None:
        self.__init__()
