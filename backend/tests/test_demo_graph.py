from fastapi.testclient import TestClient

from app.main import app


def test_demo_graph_groups_interactions_by_direction():
    response = TestClient(app).get("/demo/graph")
    assert response.status_code == 200
    graph = response.json()
    assert set(graph["agents"]) == {"Planner", "Researcher", "Reviewer"}
    assert {
        (edge["source"], edge["target"]): edge["event_count"]
        for edge in graph["interactions"]
    } == {("Planner", "Researcher"): 2, ("Planner", "Reviewer"): 1}
