from pydantic import BaseModel, Field

from app.models.events import AgentEvent
from app.models.findings import SecurityFinding


class ThreatTraceRequest(BaseModel):
    flagged_event_id: str = Field(min_length=1)
    events: list[AgentEvent] = Field(min_length=1)


class ThreatTraceResponse(BaseModel):
    flagged_event_id: str
    exposures: list[AgentEvent]


class FindingTraceRequest(BaseModel):
    events: list[AgentEvent] = Field(min_length=1)
    findings: list[SecurityFinding]


class FindingTraceResponse(BaseModel):
    session_id: str
    findings: list[SecurityFinding]
    traces: list[ThreatTraceResponse]
