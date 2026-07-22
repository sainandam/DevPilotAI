"""Quick smoke test for DevPilot AI."""
import os

os.environ["DRY_RUN"] = "true"

from workflows.workflow_runner import WorkflowRunner


def main():
    runner = WorkflowRunner()
    request = "Install Git"

    print("=== PLANNING:", request, "===")
    state = runner.plan(request)
    print("Goal:", state.workflow.goal)
    print("Phases:", len(state.workflow.phases))
    for p in state.workflow.phases:
        print(f"  Phase {p.phase_number}: {p.name} ({len(p.steps)} steps)")

    if state.research:
        print()
        print("Research:", state.research.selected_method, "-", state.research.selection_reason)
        print("Winget package:", state.research.winget.package_id)

    print()
    print("=== EXECUTING (DRY RUN) ===")
    state = runner.execute()
    print("Status:", state.report.status)
    print("Duration:", state.report.duration)
    print("Commands run:", state.report.commands_executed)
    print("Errors:", state.report.errors)

    print()
    print("=== AI THOUGHTS (last 8) ===")
    for t in runner.memory.session.get_thoughts()[-8:]:
        print(f"  [{t['status']}] {t['message']}")

    print()
    print("=== VERIFICATION ===")
    for v in state.verifications[:5]:
        icon = "PASS" if v.passed else "FAIL"
        print(f"  [{icon}] {v.check_name}: {v.message}")

    print()
    print("=== DONE ===")


if __name__ == "__main__":
    main()
