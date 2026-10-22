"""
Structured request models and schemas for CampusAI.
Directly implements design.md §7.3.
"""

from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.enums import Role, RequestType, GraphMode


class QueryPayload(BaseModel):
    """
    Query payload for eligibility and rule verification.
    """
    model_config = ConfigDict(extra="forbid")

    action: str = Field(..., description="Action to verify (e.g., 'enroll_course', 'use_lab')")
    subject: str = Field(..., description="Target entity/course/resource (e.g., 'AI', 'Lab1')")


class BookingPayload(BaseModel):
    """
    Booking and resource allocation parameters.
    """
    model_config = ConfigDict(extra="forbid")

    resource_type: str = Field(..., description="Resource class: 'lab', 'hall', 'room', etc.")
    resource_id: Optional[str] = Field(default=None, description="Specific resource id if requested")
    preferred_slots: List[str] = Field(default_factory=list, description="List of preferred slot IDs, e.g. ['Mon-10']")
    duration_slots: int = Field(default=1, ge=1, le=3, description="Duration in number of continuous slots")
    attendees: int = Field(default=1, ge=1, description="Expected headcount")


class UrgentPayload(BaseModel):
    """
    Urgency and triage parameters for ANN priority prediction.
    """
    model_config = ConfigDict(extra="forbid")

    severity: int = Field(..., ge=1, le=5, description="Urgency severity scale 1 to 5")
    time_sensitivity: int = Field(..., ge=1, le=5, description="Time sensitivity scale 1 to 5")
    crowd_level: int = Field(..., ge=1, le=5, description="Crowd level impact 1 to 5")
    location: str = Field(..., description="Reported campus incident or service location")
    eligibility_status: Optional[str] = Field(
        default="unknown",
        description="Declared eligibility hint: 'eligible', 'not_eligible', 'unknown'"
    )


class RawRequestPayload(BaseModel):
    """
    Inbound request payload from client.
    Note: role is determined server-side from authenticated user to prevent spoofing.
    """
    model_config = ConfigDict(extra="forbid")

    request_type: RequestType = Field(..., description="One of the five canonical request types")
    origin: Optional[str] = Field(default=None, description="Starting campus location for navigation")
    destination: Optional[str] = Field(default=None, description="Destination campus location")
    graph_mode: Optional[GraphMode] = Field(default=GraphMode.WEIGHTED, description="unweighted (BFS) or weighted (A*/UCS)")
    query: Optional[QueryPayload] = Field(default=None, description="Eligibility query block")
    booking: Optional[BookingPayload] = Field(default=None, description="Booking specification block")
    urgent: Optional[UrgentPayload] = Field(default=None, description="Urgent parameters block")
    description: Optional[str] = Field(default=None, max_length=500, description="Optional textual context")


class CampusRequest(BaseModel):
    """
    Standardized internal request object produced by Input & Preprocessing.
    """
    model_config = ConfigDict(extra="forbid")

    request_id: str = Field(..., description="Unique request tracking identifier")
    user_id: str = Field(..., description="ID of submitting user")
    role: Role = Field(..., description="Server-validated role of submitting user")
    request_type: RequestType = Field(..., description="Validated canonical request type")
    submitted_at: datetime = Field(..., description="Timestamp of submission")
    origin: Optional[str] = Field(default=None, description="Validated origin campus location")
    destination: Optional[str] = Field(default=None, description="Validated destination location")
    graph_mode: GraphMode = Field(default=GraphMode.WEIGHTED, description="Graph traversal mode")
    query: Optional[QueryPayload] = Field(default=None, description="Validated query parameters")
    booking: Optional[BookingPayload] = Field(default=None, description="Validated booking parameters")
    urgent: Optional[UrgentPayload] = Field(default=None, description="Validated urgent parameters")
    description: Optional[str] = Field(default=None, description="Normalized description")

