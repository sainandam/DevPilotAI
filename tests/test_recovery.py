"""DevPilot AI recovery tests."""

def test_fallback_already_installed():
    from planner.schema import CommandResult, PhaseStep
    from recovery.fallback import get_fallback_command
    step = PhaseStep(name="Install", tool="winget", command="winget install Git.Git", action="Install", reason="test")
    failed = CommandResult(tool="winget", command=step.command, stdout="Already installed", success=False)
    fallback = get_fallback_command(step, failed)
    assert fallback and "upgrade" in fallback
