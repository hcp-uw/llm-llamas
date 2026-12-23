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
    } == {
        ("Planner", "Researcher"): 2,
        ("Planner", "Reviewer"): 1,
        ("Researcher", "Reviewer"): 1,
    }


def test_demo_events_can_be_submitted_to_threat_trace():
    client = TestClient(app)
    sample = client.get("/demo/events")
    assert sample.status_code == 200

    response = client.post("/security/threat-trace", json=sample.json())
    assert response.status_code == 200
    assert response.json()["flagged_event_id"] == "demo-0"
    assert [
        (event["event_id"], event["source_agent_id"], event["target_agent_id"])
        for event in response.json()["exposures"]
    ] == [("demo-0", "Planner", "Researcher"), ("demo-3", "Researcher", "Reviewer")]
