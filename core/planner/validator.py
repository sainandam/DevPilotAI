from planner.schema import Workflow


def validate_workflow(workflow: Workflow) -> bool:
    if not workflow.goal:
        return False
    if not workflow.phases:
        return False
    for phase in workflow.phases:
        if not phase.name or not phase.steps:
            return False
    return True
