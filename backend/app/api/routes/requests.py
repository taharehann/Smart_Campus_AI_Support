"""
Requests API router for structured campus request submission.
Orchestrates request preprocessing, routing, execution, and history retrieval (design.md §8, §9).
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.user import User
from app.schemas.request import RawRequestPayload, QueryPayload, BookingPayload, UrgentPayload
from app.schemas.response import FinalResponse
from app.schemas.enums import RequestType, GraphMode
from app.core.exceptions import NotFoundError
from app.api.deps import get_current_user, get_pipeline_service, get_history_repository
from app.services.pipeline_service import PipelineService
from app.services.history_repository import HistoryRepository

router = APIRouter(tags=["Requests"])


# 1. Universal Submit Endpoint (all 5 canonical types)
@router.post(
    "/requests",
    response_model=FinalResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit a structured campus request",
    description="Validates, routes, and executes the appropriate AI module pipeline based on canonical request_type.",
)
def submit_request(
    payload: RawRequestPayload,
    current_user: User = Depends(get_current_user),
    pipeline_service: PipelineService = Depends(get_pipeline_service),
) -> FinalResponse:
    """
    Purpose : Process a structured user request through the CampusAI pipeline.
    Inputs  : payload (RawRequestPayload): Structured form data; current_user (User): Authenticated user.
    Returns : FinalResponse: Unified response with executed pipeline details and module outputs.
    Raises  : ValidationFailure (422) if fields are missing or invalid.
    """
    return pipeline_service.run(payload, current_user)


# 2. History Query Endpoint
@router.get(
    "/requests",
    response_model=List[FinalResponse],
    summary="Get request execution history",
    description="Retrieve all previously processed requests from the persistence layer.",
)
def get_request_history(
    limit: int = Query(default=50, ge=1, le=200),
    history_repo: HistoryRepository = Depends(get_history_repository),
) -> List[FinalResponse]:
    """
    Purpose : Fetch recent requests for audit log and history table.
    Inputs  : limit (int): Maximum records to retrieve.
    Returns : List of FinalResponse records.
    Raises  : None.
    """
    return history_repo.list_recent(limit=limit)


# 3. Single Request Retrieval by ID
@router.get(
    "/requests/{request_id}",
    response_model=FinalResponse,
    summary="Get single request by ID",
    description="Retrieve a single stored request outcome from the persistence layer.",
)
def get_request_by_id(
    request_id: str,
    history_repo: HistoryRepository = Depends(get_history_repository),
) -> FinalResponse:
    """
    Purpose : Retrieve a single request by its tracking ID.
    Inputs  : request_id (str): Unique request identifier.
    Returns : FinalResponse.
    Raises  : HTTPException(404) if request not found.
    """
    res = history_repo.get(request_id)
    if not res:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Request '{request_id}' not found.",
        )
    return res


# 4. Convenience Endpoint: Navigation Route
class NavigationConvenienceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    origin: str = Field(..., description="Origin location name or alias")
    destination: str = Field(..., description="Destination location name or alias")
    graph_mode: Optional[GraphMode] = Field(default=GraphMode.WEIGHTED, description="Traversal mode")


@router.post(
    "/navigation/route",
    response_model=FinalResponse,
    summary="Navigation route calculation",
    description="Convenience shortcut executing the Navigation_Only pipeline (Search & Navigation module).",
)
def compute_navigation_route(
    payload: NavigationConvenienceRequest,
    current_user: User = Depends(get_current_user),
    pipeline_service: PipelineService = Depends(get_pipeline_service),
) -> FinalResponse:
    """Convenience shortcut delegating to Navigation_Only pipeline."""
    raw = RawRequestPayload(
        request_type=RequestType.NAVIGATION_ONLY,
        origin=payload.origin,
        destination=payload.destination,
        graph_mode=payload.graph_mode or GraphMode.WEIGHTED,
    )
    return pipeline_service.run(raw, current_user)


# 5. Convenience Endpoint: Eligibility Check
class EligibilityConvenienceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: str = Field(..., description="Action to check, e.g. 'enroll_course', 'use_lab'")
    subject: str = Field(..., description="Subject parameter, e.g. 'AI', 'Lab1'")


@router.post(
    "/eligibility/check",
    response_model=FinalResponse,
    summary="Eligibility rule check",
    description="Convenience shortcut executing the Eligibility_Check pipeline (Logic / Knowledge Base module).",
)
def check_eligibility(
    payload: EligibilityConvenienceRequest,
    current_user: User = Depends(get_current_user),
    pipeline_service: PipelineService = Depends(get_pipeline_service),
) -> FinalResponse:
    """Convenience shortcut delegating to Eligibility_Check pipeline."""
    raw = RawRequestPayload(
        request_type=RequestType.ELIGIBILITY_CHECK,
        query=QueryPayload(action=payload.action, subject=payload.subject),
    )
    return pipeline_service.run(raw, current_user)


# 6. Convenience Endpoint: Booking / Scheduling
class BookingConvenienceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    resource_type: str = Field(..., description="Resource category: 'lab', 'room', etc.")
    resource_id: Optional[str] = Field(default=None, description="Optional specific room ID")
    preferred_slots: List[str] = Field(default_factory=list, description="Slot preferences, e.g. ['Mon-10']")
    duration_slots: int = Field(default=1, ge=1, le=3, description="Slot duration")
    attendees: int = Field(default=1, ge=1, description="Number of expected attendees")


@router.post(
    "/bookings",
    response_model=FinalResponse,
    summary="Book a campus resource",
    description="Convenience shortcut executing the Booking_or_Scheduling pipeline (Logic gatekeeper then CSP Scheduler).",
)
def submit_booking(
    payload: BookingConvenienceRequest,
    current_user: User = Depends(get_current_user),
    pipeline_service: PipelineService = Depends(get_pipeline_service),
) -> FinalResponse:
    """Convenience shortcut delegating to Booking_or_Scheduling pipeline."""
    raw = RawRequestPayload(
        request_type=RequestType.BOOKING_OR_SCHEDULING,
        booking=BookingPayload(
            resource_type=payload.resource_type,
            resource_id=payload.resource_id,
            preferred_slots=payload.preferred_slots,
            duration_slots=payload.duration_slots,
            attendees=payload.attendees,
        ),
    )
    return pipeline_service.run(raw, current_user)


# 7. Convenience Endpoint: Urgent Service
class UrgentConvenienceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    severity: int = Field(..., ge=1, le=5, description="Urgency severity 1 to 5")
    time_sensitivity: int = Field(..., ge=1, le=5, description="Time sensitivity 1 to 5")
    crowd_level: int = Field(default=1, ge=1, le=5, description="Crowd level 1 to 5")
    location: str = Field(..., description="Location of incident")
    description: Optional[str] = Field(default=None, description="Contextual incident description")


@router.post(
    "/urgent",
    response_model=FinalResponse,
    summary="Submit urgent service ticket",
    description="Convenience shortcut executing the Urgent_Service_Request pipeline (ANN Priority Predictor).",
)
def submit_urgent(
    payload: UrgentConvenienceRequest,
    current_user: User = Depends(get_current_user),
    pipeline_service: PipelineService = Depends(get_pipeline_service),
) -> FinalResponse:
    """Convenience shortcut delegating to Urgent_Service_Request pipeline."""
    raw = RawRequestPayload(
        request_type=RequestType.URGENT_SERVICE_REQUEST,
        urgent=UrgentPayload(
            severity=payload.severity,
            time_sensitivity=payload.time_sensitivity,
            crowd_level=payload.crowd_level,
            location=payload.location,
        ),
        description=payload.description,
    )
    return pipeline_service.run(raw, current_user)


# 8. Convenience Endpoint: Full Service Request
@router.post(
    "/full-service",
    response_model=FinalResponse,
    summary="Submit composite full-service request",
    description="Convenience shortcut executing the full pipeline (ANN -> Logic -> CSP -> Search).",
)
def submit_full_service(
    payload: RawRequestPayload,
    current_user: User = Depends(get_current_user),
    pipeline_service: PipelineService = Depends(get_pipeline_service),
) -> FinalResponse:
    """Convenience shortcut delegating to Full_Service_Request pipeline."""
    payload.request_type = RequestType.FULL_SERVICE_REQUEST
    return pipeline_service.run(payload, current_user)
