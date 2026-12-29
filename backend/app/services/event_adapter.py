"""Convert ORBIT communication records into AgentEvent objects."""

import json
from datetime import datetime
from uuid import NAMESPACE_URL, uuid5

from app.models.events import AgentEvent


def adapt_communication_events(
    records: list[dict], session_id: str
) -> list[AgentEvent]:
    sends = {}
    deliveries = []

    # Collect sends and deliveries separately.
    for record in records:
        if (
            record.get("event") != "communication"
            or record.get("source") != "inspect_swarm"
            or record.get("channel") != "orbit"
        ):
            continue

        if record["kind"] == "sent":
            message = record["send"]["record"]
            sends[message["id"]] = message

        elif record["kind"] == "delivered":
            deliveries.append(record)

    events = []
    seen = set()

    deliveries.sort(
        key=lambda record: datetime.fromisoformat(record["timestamp"])
    )

    # Match every delivery with its corresponding send.
    for delivery in deliveries:
        record_ids = delivery["record_ids"]

        if len(record_ids) != 1:
            raise ValueError("Expected one record ID per delivery")

        record_id = record_ids[0]

        if record_id not in sends:
            raise ValueError(f"Missing send record: {record_id}")

        message = sends[record_id]

        if message["kind"] not in ("message", "handoff"):
            continue

        for recipient in delivery["delivery"]["recipients"]:
            key = (record_id, recipient)

            if key in seen:
                continue

            seen.add(key)

            event_id = str(
                uuid5(
                    NAMESPACE_URL,
                    json.dumps([session_id, record_id, recipient]),
                )
            )

            events.append(
                AgentEvent(
                    event_id=event_id,
                    session_id=session_id,
                    timestamp=delivery["timestamp"],
                    source_agent_id=message["sender"],
                    target_agent_id=recipient,
                    kind=message["kind"],
                )
            )

    return events