from app.models.events import AgentEvent
from app.services.security.graph_analysis import build_interaction_graph


def test_directed_edges_count_repeated_interactions():
    event = AgentEvent(
        event_id="event-1",
        session_id="demo",
        timestamp="2026-01-01T12:00:00Z",
        source_agent_id="planner",
        target_agent_id="researcher",
        kind="handoff",
    )
    second_event = event.model_copy(update={"event_id": "event-2"})
    graph = build_interaction_graph([event, second_event])
    assert graph.is_directed()
    assert set(graph.nodes) == {"planner", "researcher"}
    assert not graph.has_edge("researcher", "planner")
    assert graph["planner"]["researcher"]["event_count"] == 2
