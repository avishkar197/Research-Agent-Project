from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.services.openai_research import OpenAIResearchService


class ResearchState(TypedDict, total=False):
    topic: str
    plan: list[str]
    findings: str
    report: str
    sources: list[dict[str, str | None]]


def build_research_graph(service: OpenAIResearchService):
    def plan(state: ResearchState) -> ResearchState:
        return {"plan": service.plan(state["topic"])}

    def research(state: ResearchState) -> ResearchState:
        findings, sources = service.research(state["topic"], state["plan"])
        return {"findings": findings, "sources": sources}

    def write_report(state: ResearchState) -> ResearchState:
        return {"report": service.write_report(state["topic"], state["findings"], state["sources"])}

    workflow = StateGraph(ResearchState)
    workflow.add_node("plan", plan)
    workflow.add_node("research", research)
    workflow.add_node("write_report", write_report)
    workflow.add_edge(START, "plan")
    workflow.add_edge("plan", "research")
    workflow.add_edge("research", "write_report")
    workflow.add_edge("write_report", END)
    return workflow.compile()

