# Planned integrations

The starter runs with local mock data. The interfaces below describe the proposed boundaries for future work.

| Integration | Proposed interface |
| --- | --- |
| Inspect AI adapter | Read a saved evaluation log and emit validated `AgentEvent` records. Map evaluation sessions, interaction endpoints, event kinds, and timezone-aware timestamps. Start with sanitized fixtures. |
| NetworkX | Pass events for one session to `build_interaction_graph`. Edge direction is sender to recipient and `event_count` tracks repeated interactions. |
| Custom rules | Evaluate normalized event and policy context, then emit findings with a rule ID and references to supporting events. |
| Prompt Guard 2 | Accept message text and return classifier labels and scores. Keep model installation and loading opt-in. The event schema currently stores interaction metadata. |
| Supabase PostgreSQL | Persist sessions, normalized events, and findings. Reserve `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` for server-side configuration. |
| Supabase Realtime | Subscribe the dashboard to authorized session updates after defining database access policies. |

Keep privileged Supabase keys in the backend environment. Vite exposes `VITE_*` variables to browser code.

The next adapter task should settle the event ID strategy and agree on which log fields are suitable to retain before introducing event ingestion.
