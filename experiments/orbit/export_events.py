import argparse
import json
from pathlib import Path

from inspect_ai.log import read_eval_log

from app.services.event_adapter import adapt_communication_events


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("log_file", type=Path)
    args = parser.parse_args()

    log = read_eval_log(args.log_file)
    all_events = []

    for sample in log.samples:
        session_id = f"{log.eval.eval_id}:{sample.id}:{sample.epoch}"

        records = [
            event.model_dump(mode="json", exclude_none=True)
            for event in sample.events
            if event.event == "communication"
        ]

        events = adapt_communication_events(records, session_id)
        all_events.extend(events)

        print(f"Session {session_id}: {len(events)} events")

    output_path = Path("logs/agent_events.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        json.dumps(
            [event.model_dump(mode="json") for event in all_events],
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"Exported {len(all_events)} events to {output_path}")


if __name__ == "__main__":
    main()