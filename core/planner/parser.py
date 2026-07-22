from planner.schema import Workflow


def parse_workflow(raw: dict) -> Workflow:
    return Workflow.model_validate(raw)
