"""DevPilot AI test placeholders."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def test_planner_fallback():
    from planner.planner import generate_workflow

    workflow = generate_workflow("Install Git")

    assert workflow.goal
    assert len(workflow.phases) > 0