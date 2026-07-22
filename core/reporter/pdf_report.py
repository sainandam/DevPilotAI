from pathlib import Path

from planner.schema import WorkflowReport


def save_pdf_report(report: WorkflowReport, path: Path | None = None) -> Path | None:
    # PDF requires extra dependency; save as text placeholder
    if path is None:
        from datetime import datetime
        from config import REPORTS_DIR
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = REPORTS_DIR / "pdf" / f"report_{timestamp}.txt"

    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"Request: {report.request}",
        f"Status: {report.status}",
        f"Duration: {report.duration}",
        f"Summary: {report.summary}",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
