from memory.context import ContextMemory
from memory.history import WorkflowHistory
from memory.session import SessionMemory, get_session


class AgentMemory:
    def __init__(self):
        self.session = get_session()
        self.history = WorkflowHistory()
        self.context = ContextMemory()

    def reset_session(self) -> None:
        self.session.clear()
        self.context.clear()


def get_memory() -> AgentMemory:
    return AgentMemory()
