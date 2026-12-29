# Planned integrations

The starter runs with local mock data. The interfaces below describe the proposed boundaries for future work.

| Integration | Proposed interface |
| --- | --- |
| Inspect AI adapter | Read a saved evaluation log and emit validated `AgentEvent` records. Map evaluation sessions, interaction endpoints, event kinds, and timezone-aware timestamps. Start with sanitized fixtures. |
| NetworkX | Use `build_interaction_graph` to count events per sender and recipient. Use `trace_potential_exposure` with a flagged event ID to trace possible downstream exposure in one session. |
| Custom rules | Evaluate normalized events and policy context, then emit `SecurityFinding` records that reference the flagged event IDs. |
| Prompt Guard 2 | Accept message text and return classifier labels and scores. Keep model installation and loading opt-in. The event schema currently stores interaction metadata. |
| Supabase PostgreSQL | Persist sessions, normalized events, and findings. Reserve `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` for server-side configuration. |
| Supabase Realtime | Subscribe the dashboard to authorized session updates after defining database access policies. |

Keep privileged Supabase keys in the backend environment. Vite exposes `VITE_*` variables to browser code.

The next adapter task should settle the event ID strategy and agree on which log fields are suitable to retain before introducing event ingestion.

## Trace possible exposure

The dashboard's **Run sample trace** button sends sample events and findings from `GET /demo/findings` to `POST /security/trace-findings`. Select a flagged interaction to see its reasons, graph highlights, and supporting event IDs.

Use `POST /security/threat-trace` in the [local API docs](http://127.0.0.1:8000/docs). The body takes `flagged_event_id` from a reviewer or detector and an `events` array of `AgentEvent` records from one session, including the flagged event. IDs must be unique. Events may arrive out of order.

The trace begins at the flagged message or handoff's recipient. It follows outgoing interactions only when they happen strictly after the sender's first possible exposure. The response's `exposures` array contains the flagged event followed by the first supporting event for each additional agent, in timestamp order. The array gives reviewers a possible path to investigate. A rule or model can supply the flagged event ID once its integration is ready.

For example, submit these events with `flagged_event_id` set to `evt-1`.

```json
{
  "flagged_event_id": "evt-1",
  "events": [
    {
      "event_id": "evt-1",
      "session_id": "demo",
      "timestamp": "2026-01-01T12:00:00Z",
      "source_agent_id": "Planner",
      "target_agent_id": "Researcher",
      "kind": "message"
    },
    {
      "event_id": "evt-2",
      "session_id": "demo",
      "timestamp": "2026-01-01T12:01:00Z",
      "source_agent_id": "Researcher",
      "target_agent_id": "Reviewer",
      "kind": "handoff"
    }
  ]
}
```

The trace reports Researcher's possible exposure through `evt-1` and Reviewer's through `evt-2`.

## Connect detector findings

Send `events` and `findings` arrays to `POST /security/trace-findings` after a rule, model, or reviewer flags interactions. Each finding references one event in the same session. A finding for the sample above looks like this.

```json
{
  "finding_id": "finding-1",
  "event_id": "evt-1",
  "detector": "policy-check",
  "summary": "Interaction flagged for review."
}
```

The response includes the `session_id`, the submitted `findings`, and one entry in `traces` per distinct flagged event. Match a finding's `event_id` to the trace's `flagged_event_id`. Two detectors can flag the same event and share its trace. Send an empty `findings` array for a session with no findings.

The endpoint rejects duplicate event or finding IDs, events from multiple sessions, and findings that refer to missing events. Each trace reports possible exposure through later interactions within the session.
