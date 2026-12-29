import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture
def trace_request():
    events = client.get("/demo/events").json()["events"]
    return {
        "events": events,
        "findings": [
            {
                "finding_id": "finding-1",
                "event_id": "demo-0",
                "detector": "policy-check",
                "summary": "Interaction flagged for review.",
            },
            {
                "finding_id": "finding-2",
                "event_id": "demo-0",
                "detector": "manual-review",
                "summary": "Reviewer flagged the same interaction.",
            },
            {
                "finding_id": "finding-3",
                "event_id": "demo-2",
                "detector": "manual-review",
                "summary": "Reviewer also flagged a later interaction.",
            },
        ],
    }


def test_findings_share_a_trace_when_they_reference_the_same_event(trace_request):
    response = client.post("/security/trace-findings", json=trace_request)

    assert response.status_code == 200
    result = response.json()
    assert result["session_id"] == "demo"
    assert result["findings"] == trace_request["findings"]
    assert [trace["flagged_event_id"] for trace in result["traces"]] == [
        "demo-0",
        "demo-2",
    ]
    assert [
        [event["event_id"] for event in trace["exposures"]]
        for trace in result["traces"]
    ] == [["demo-0", "demo-3"], ["demo-2"]]


def test_session_with_no_findings_returns_no_traces(trace_request):
    trace_request["findings"] = []
    response = client.post("/security/trace-findings", json=trace_request)
    assert response.status_code == 200
    assert response.json() == {"session_id": "demo", "findings": [], "traces": []}


def test_finding_must_reference_an_event_in_the_batch(trace_request):
    trace_request["findings"][0]["event_id"] = "missing"
    response = client.post("/security/trace-findings", json=trace_request)
    assert response.status_code == 422
    assert "missing" in response.json()["detail"]


def test_findings_must_have_unique_ids(trace_request):
    findings = trace_request["findings"]
    findings[1]["finding_id"] = findings[0]["finding_id"]
    response = client.post("/security/trace-findings", json=trace_request)
    assert response.status_code == 422
    assert "Finding IDs must be unique" in response.json()["detail"]


def test_empty_findings_still_require_events_from_one_session(trace_request):
    trace_request["findings"] = []
    trace_request["events"][-1]["session_id"] = "another-session"
    response = client.post("/security/trace-findings", json=trace_request)
    assert response.status_code == 422
    assert "same session" in response.json()["detail"]
