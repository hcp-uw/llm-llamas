from fastapi import APIRouter, HTTPException

from app.models.threat_trace import ThreatTraceRequest, ThreatTraceResponse
from app.services.security.graph_analysis import trace_potential_exposure

router = APIRouter()


@router.post("/security/threat-trace")
def threat_trace(request: ThreatTraceRequest) -> ThreatTraceResponse:
    """Trace possible downstream exposure from an interaction flagged elsewhere."""
    try:
        exposures = trace_potential_exposure(request.events, request.flagged_event_id)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return ThreatTraceResponse(
        flagged_event_id=request.flagged_event_id,
        exposures=exposures,
    )
