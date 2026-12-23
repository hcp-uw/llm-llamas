from pydantic import BaseModel, Field

from app.models.events import AgentEvent


class ThreatTraceRequest(BaseModel):
    flagged_event_id: str = Field(min_length=1)
    events: list[AgentEvent] = Field(min_length=1)


class ThreatTraceResponse(BaseModel):
    flagged_event_id: str
    exposures: list[AgentEvent]
