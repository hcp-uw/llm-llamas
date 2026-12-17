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
