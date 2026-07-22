import json
from datetime import datetime
from pathlib import Path

from config import REPORTS_DIR
from planner.schema import WorkflowReport
from utils.helpers import format_duration


def save_json_report(report: WorkflowReport, path: Path | None = None) -> Path:
    if path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = REPORTS_DIR / "json" / f"report_{timestamp}.json"

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report.model_dump(), f, indent=2, default=str)
    return path
