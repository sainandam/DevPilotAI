from analyzer.requirement_analyzer import RequirementAnalyzer
from planner.planner import generate_workflow
from research.researcher import ResearchAgent


def build_full_pipeline(user_request: str) -> tuple:
    analyzer = RequirementAnalyzer()
    researcher = ResearchAgent()

    analysis = analyzer.analyze(user_request)
    research = researcher.research(user_request)
    workflow = generate_workflow(user_request, analysis, research)

    return analysis, research, workflow
