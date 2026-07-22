import time

from planner.schema import CommandResult, VerificationResult, Workflow, WorkflowReport
from reporter.html_report import save_html_report
from reporter.json_report import save_json_report
from reporter.pdf_report import save_pdf_report
from utils.helpers import format_duration
from utils.logger import get_logger

logger = get_logger(__name__)


class ReportGenerator:
    def generate(
        self,
        request: str,
        workflow: Workflow,
        command_results: list[CommandResult],
        verifications: list[VerificationResult],
        start_time: float,
        recovered: bool = False,
        warnings: list[str] | None = None,
    ) -> WorkflowReport:
        duration = time.time() - start_time
        errors = sum(1 for r in command_results if not r.success)
        all_verified = all(v.passed for v in verifications) if verifications else errors == 0

        status = "Success" if all_verified and errors == 0 else ("Partial" if errors > 0 and recovered else "Failed")

        installed = []
        for phase in workflow.phases:
            if phase.name.lower() in ("install", "download"):
                for step in phase.steps:
                    if step.command and "install" in (step.command or "").lower():
                        installed.append(step.action)

        report = WorkflowReport(
            request=request,
            status=status,
            duration=format_duration(duration),
            installed=installed or [workflow.goal],
            configured=[s.name for p in workflow.phases if "config" in p.name.lower() for s in p.steps],
            verified=verifications,
            commands_executed=len(command_results),
            errors=errors,
            recovered=recovered,
            warnings=warnings or [],
            summary=self._build_summary(request, status, errors, recovered),
        )

        json_path = save_json_report(report)
        html_path = save_html_report(report)
        save_pdf_report(report)
        logger.info("Reports saved: %s, %s", json_path, html_path)
        return report

    def _build_summary(self, request: str, status: str, errors: int, recovered: bool) -> str:
        parts = [f"Completed '{request}' with status {status}."]
        if errors:
            parts.append(f"Encountered {errors} error(s).")
        if recovered:
            parts.append("Automatic recovery was applied successfully.")
        return " ".join(parts)
