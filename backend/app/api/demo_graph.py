from datetime import UTC, datetime

from fastapi import APIRouter
from pydantic import BaseModel

from app.models.events import AgentEvent
from app.services.security.graph_analysis import build_interaction_graph

router = APIRouter()


class Interaction(BaseModel):
    source: str
    target: str
    event_count: int


class DemoGraph(BaseModel):
    agents: list[str]
    interactions: list[Interaction]


@router.get("/demo/graph")
def demo_graph() -> DemoGraph:
    events = [
        AgentEvent(
            event_id=f"demo-{index}",
            session_id="demo",
            timestamp=datetime(2026, 1, 1, 12, index, tzinfo=UTC),
            source_agent_id="Planner",
            target_agent_id=recipient,
            kind="message",
        )
        for index, recipient in enumerate(("Researcher", "Researcher", "Reviewer"))
    ]
    graph = build_interaction_graph(events)
    return DemoGraph(
        agents=list(graph.nodes),
        interactions=[
            Interaction(source=source, target=target, event_count=data["event_count"])
            for source, target, data in graph.edges(data=True)
        ],
    )
