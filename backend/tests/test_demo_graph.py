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


def test_demo_findings_return_distinct_reasons_and_traces_for_the_dashboard():
    client = TestClient(app)
    sample = client.get("/demo/findings")
    assert sample.status_code == 200

    response = client.post("/security/trace-findings", json=sample.json())
    assert response.status_code == 200
    result = response.json()
    assert result["findings"] == [
        {
            "finding_id": "demo-finding-1",
            "event_id": "demo-0",
            "detector": "Sample policy check",
            "summary": "Planner asked Researcher to share private session data.",
        },
        {
            "finding_id": "demo-finding-2",
            "event_id": "demo-2",
            "detector": "Sample review check",
            "summary": "Planner sent Reviewer a session summary before review opened.",
        },
    ]
    assert {
        trace["flagged_event_id"]: [event["event_id"] for event in trace["exposures"]]
        for trace in result["traces"]
    } == {"demo-0": ["demo-0", "demo-3"], "demo-2": ["demo-2"]}
