from collections.abc import Iterable

import networkx as nx

from app.models.events import AgentEvent


def build_interaction_graph(events: Iterable[AgentEvent]) -> nx.DiGraph:
    """Build a directed graph for one session, counting events per agent pair."""
    graph = nx.DiGraph()
    for event in events:
        source, target = event.source_agent_id, event.target_agent_id
        edge = graph.get_edge_data(source, target, default={})
        graph.add_edge(source, target, event_count=edge.get("event_count", 0) + 1)
    return graph


def trace_potential_exposure(
    events: Iterable[AgentEvent], flagged_event_id: str
) -> list[AgentEvent]:
    """Return the first interaction that could have exposed each reached agent."""
    events_by_id: dict[str, AgentEvent] = {}
    for event in events:
        if event.event_id in events_by_id:
            raise ValueError("Event IDs must be unique within a trace.")
        events_by_id[event.event_id] = event

    flagged_event = events_by_id.get(flagged_event_id)
    if flagged_event is None:
        raise ValueError("The flagged event must be included in the event list.")
    if any(
        event.session_id != flagged_event.session_id for event in events_by_id.values()
    ):
        raise ValueError("All events in a trace must belong to the same session.")

    trace = nx.DiGraph()
    trace.add_node(flagged_event.target_agent_id, exposed_at=flagged_event.timestamp)
    ordered_events = sorted(
        events_by_id.values(), key=lambda event: (event.timestamp, event.event_id)
    )
    for event in ordered_events:
        source, target = event.source_agent_id, event.target_agent_id
        if source not in trace or target in trace:
            continue
        if event.timestamp > trace.nodes[source]["exposed_at"]:
            trace.add_node(target, exposed_at=event.timestamp)
            trace.add_edge(source, target, exposure_event=event)

    downstream = sorted(
        (event for _, _, event in trace.edges(data="exposure_event")),
        key=lambda event: (event.timestamp, event.event_id),
    )
    return [flagged_event, *downstream]
