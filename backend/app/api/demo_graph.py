import json
import os
from datetime import UTC, datetime
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from app.models.events import AgentEvent
from app.models.threat_trace import ThreatTraceRequest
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

def _demo_events() -> list[AgentEvent]:
    orbit_file = os.getenv("ORBIT_EVENTS_FILE")

    if not orbit_file:
        return _sample_events()

    records = json.loads(
        Path(orbit_file).read_text(encoding="utf-8")
    )

    events = [
        AgentEvent.model_validate(record)
        for record in records
    ]

    if not events:
        raise ValueError("No ORBIT events found")

    # Use one session so independent experiments aren't combined.
    session_id = events[0].session_id

    return [
        event for event in events
        if event.session_id == session_id
    ]

@router.get("/demo/events")
def demo_events() -> ThreatTraceRequest:
    events = _demo_events()
    return ThreatTraceRequest(flagged_event_id=events[0].event_id, events=events)


@router.get("/demo/graph")
def demo_graph() -> DemoGraph:
    graph = build_interaction_graph(_demo_events())
    return DemoGraph(
        agents=list(graph.nodes),
        interactions=[
            Interaction(source=source, target=target, event_count=data["event_count"])
            for source, target, data in graph.edges(data=True)
        ],
    )
