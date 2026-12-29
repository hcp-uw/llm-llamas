from pydantic import BaseModel, Field


class SecurityFinding(BaseModel):
    """A detector's finding about one normalized event in the session."""

    finding_id: str = Field(min_length=1)
    event_id: str = Field(min_length=1)
    detector: str = Field(min_length=1)
    summary: str = Field(min_length=1)
