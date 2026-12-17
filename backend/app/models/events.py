from typing import Literal

from pydantic import AwareDatetime, BaseModel, Field


class AgentEvent(BaseModel):
    event_id: str = Field(min_length=1)
    session_id: str = Field(min_length=1)
    timestamp: AwareDatetime
    source_agent_id: str = Field(min_length=1)
    target_agent_id: str = Field(min_length=1)
    kind: Literal["message", "handoff"]
