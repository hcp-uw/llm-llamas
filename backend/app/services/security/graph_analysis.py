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
    return trace_potential_exposures(events, [flagged_event_id])[flagged_event_id]


def trace_potential_exposures(
    events: Iterable[AgentEvent], flagged_event_ids: Iterable[str]
) -> dict[str, list[AgentEvent]]:
    """Trace each distinct flagged event against the same ordered session events."""
    events_by_id: dict[str, AgentEvent] = {}
    session_ids: set[str] = set()
    for event in events:
        if event.event_id in events_by_id:
            raise ValueError("Event IDs must be unique within a trace.")
        events_by_id[event.event_id] = event
        session_ids.add(event.session_id)

    seeds: list[AgentEvent] = []
    for event_id in dict.fromkeys(flagged_event_ids):
        flagged_event = events_by_id.get(event_id)
        if flagged_event is None:
            raise ValueError(
                f"Flagged event {event_id!r} must be included in the event list."
            )
        seeds.append(flagged_event)
    if len(session_ids) > 1:
        raise ValueError("All events in a trace must belong to the same session.")
    if not seeds:
        return {}

    ordered_events = sorted(
        events_by_id.values(), key=lambda event: (event.timestamp, event.event_id)
    )
    return {
        flagged_event.event_id: _trace_from_event(ordered_events, flagged_event)
        for flagged_event in seeds
    }


def _trace_from_event(
    ordered_events: list[AgentEvent], flagged_event: AgentEvent
) -> list[AgentEvent]:
    trace = nx.DiGraph()
    trace.add_node(flagged_event.target_agent_id, exposed_at=flagged_event.timestamp)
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
