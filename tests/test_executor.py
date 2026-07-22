"""DevPilot AI executor tests."""

def test_executor_manual_step():
    from executor.executor import ExecutionEngine
    from planner.schema import PhaseStep
    engine = ExecutionEngine()
    step = PhaseStep(name="Manual", tool="manual", action="Review plan", reason="Planning only")
    result = engine.execute_step(step)
    assert result.success
