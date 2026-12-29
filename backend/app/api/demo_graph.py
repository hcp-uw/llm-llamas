from datetime import UTC, datetime

from fastapi import APIRouter
from pydantic import BaseModel

from app.models.events import AgentEvent
from app.models.findings import SecurityFinding
from app.models.threat_trace import FindingTraceRequest, ThreatTraceRequest
from app.services.security.graph_analysis import build_interaction_graph

router = APIRouter()


class Interaction(BaseModel):
    source: str
    target: str
    event_count: int


class DemoGraph(BaseModel):
    agents: list[str]
    interactions: list[Interaction]


def _sample_events() -> list[AgentEvent]:
    interactions = (
        ("Planner", "Researcher"),
        ("Planner", "Researcher"),
        ("Planner", "Reviewer"),
        ("Researcher", "Reviewer"),
    )
    return [
        AgentEvent(
            event_id=f"demo-{index}",
            session_id="demo",
            timestamp=datetime(2026, 1, 1, 12, index, tzinfo=UTC),
            source_agent_id=sender,
            target_agent_id=recipient,
            kind="message",
        )
        for index, (sender, recipient) in enumerate(interactions)
    ]


@router.get("/demo/events")
def demo_events() -> ThreatTraceRequest:
    events = _sample_events()
    return ThreatTraceRequest(flagged_event_id=events[0].event_id, events=events)


@router.get("/demo/findings")
def demo_findings() -> FindingTraceRequest:
    events = _sample_events()
    return FindingTraceRequest(
        events=events,
        findings=[
            SecurityFinding(
                finding_id="demo-finding-1",
                event_id=events[0].event_id,
                detector="Sample policy check",
                summary="Planner asked Researcher to share private session data.",
            ),
            SecurityFinding(
                finding_id="demo-finding-2",
                event_id=events[2].event_id,
                detector="Sample review check",
                summary="Planner sent Reviewer a session summary before review opened.",
            ),
        ],
    )


@router.get("/demo/graph")
def demo_graph() -> DemoGraph:
    graph = build_interaction_graph(_sample_events())
    return DemoGraph(
        agents=list(graph.nodes),
        interactions=[
            Interaction(source=source, target=target, event_count=data["event_count"])
            for source, target, data in graph.edges(data=True)
        ],
    )
