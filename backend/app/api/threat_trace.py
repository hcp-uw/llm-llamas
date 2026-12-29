from fastapi import APIRouter, HTTPException

from app.models.threat_trace import (
    FindingTraceRequest,
    FindingTraceResponse,
    ThreatTraceRequest,
    ThreatTraceResponse,
)
from app.services.security.graph_analysis import (
    trace_potential_exposure,
    trace_potential_exposures,
)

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


@router.post("/security/trace-findings")
def trace_findings(request: FindingTraceRequest) -> FindingTraceResponse:
    """Attach a possible exposure trace to each distinct event flagged by detectors."""
    finding_ids = {finding.finding_id for finding in request.findings}
    if len(finding_ids) != len(request.findings):
        raise HTTPException(status_code=422, detail="Finding IDs must be unique.")

    try:
        traces = trace_potential_exposures(
            request.events, (finding.event_id for finding in request.findings)
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    return FindingTraceResponse(
        session_id=request.events[0].session_id,
        findings=request.findings,
        traces=[
            ThreatTraceResponse(flagged_event_id=event_id, exposures=exposures)
            for event_id, exposures in traces.items()
        ],
    )
