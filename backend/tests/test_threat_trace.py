import os
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.events import AgentEvent

client = TestClient(app)


def interaction(
    event_id: str, minute: int, source: str, target: str, session: str = "demo"
) -> AgentEvent:
    return AgentEvent(
        event_id=event_id,
        session_id=session,
        timestamp=datetime(2026, 1, 1, 12, minute, tzinfo=UTC),
        source_agent_id=source,
        target_agent_id=target,
        kind="message",
    )


def submit_trace(events: list[AgentEvent], flagged_event_id: str = "flagged"):
    return client.post(
        "/security/threat-trace",
        json={
            "flagged_event_id": flagged_event_id,
            "events": [event.model_dump(mode="json") for event in events],
        },
    )


def test_trace_follows_direction_and_strict_time_order():
    response = submit_trace(
        [
            interaction("third-hop", 3, "reviewer", "coordinator"),
            interaction("repeat", 4, "researcher", "reviewer"),
            interaction("cycle", 5, "coordinator", "researcher"),
            interaction("same-time", 1, "researcher", "simultaneous"),
            interaction("too-early", 0, "researcher", "observer"),
            interaction("incoming", 4, "unexposed", "reviewer"),
            interaction("flagged", 1, "planner", "researcher"),
            interaction("second-hop", 2, "researcher", "reviewer"),
        ]
    )

    assert response.status_code == 200
    result = response.json()
    assert result["flagged_event_id"] == "flagged"
    assert [
        (event["event_id"], event["source_agent_id"], event["target_agent_id"])
        for event in result["exposures"]
    ] == [
        ("flagged", "planner", "researcher"),
        ("second-hop", "researcher", "reviewer"),
        ("third-hop", "reviewer", "coordinator"),
    ]


@pytest.mark.parametrize(
    ("extra_event", "flagged_event_id", "error"),
    [
        (interaction("other", 2, "b", "c", "other"), "flagged", "same session"),
        (interaction("flagged", 2, "b", "c"), "flagged", "unique"),
        (interaction("other", 2, "b", "c"), "missing", "must be included"),
    ],
)
def test_trace_rejects_invalid_event_batches(extra_event, flagged_event_id, error):
    events = [interaction("flagged", 1, "a", "b"), extra_event]
    response = submit_trace(events, flagged_event_id)
    assert response.status_code == 422
    assert error in response.json()["detail"]


def test_local_frontend_can_submit_json_trace():
    origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
    response = client.options(
        "/security/threat-trace",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin
