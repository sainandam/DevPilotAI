from agent.desktop_agent import DesktopAgent


class AgentOrchestrator:

    def __init__(self):
        self.agent = DesktopAgent()

    def execute_step(self, step):

        return self.agent.execute(step)