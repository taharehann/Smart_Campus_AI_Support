"""
Semantic and structural validation rules for CampusAI requests.
Implements field requirements, numeric ranges, campus location verification, and timeslot grid checks.
"""

from typing import Dict, Any, List, Set, Optional
from app.core.exceptions import FieldIssue
from app.schemas.enums import RequestType
from app.core.constants import CAMPUS_LOCATIONS, SLOT_GRID


def check_required_fields(payload: Dict[str, Any], request_type: RequestType) -> List[FieldIssue]:
    """
    Purpose : Verify presence of mandatory fields per canonical request type.
    Inputs  : payload (dict): Normalized request payload; request_type (RequestType): Target type.
    Returns : list[FieldIssue]: Identified missing field issues.
    Raises  : None.
    """
    issues: List[FieldIssue] = []

    if request_type == RequestType.NAVIGATION_ONLY:
        if not payload.get("origin"):
            issues.append(FieldIssue(field="origin", issue="Origin location is required for Navigation_Only requests."))
        if not payload.get("destination"):
            issues.append(FieldIssue(field="destination", issue="Destination location is required for Navigation_Only requests."))

    elif request_type == RequestType.ELIGIBILITY_CHECK:
        query = payload.get("query")
        if not isinstance(query, dict):
            issues.append(FieldIssue(field="query", issue="Query block is required for Eligibility_Check requests."))
        else:
            if not query.get("action"):
                issues.append(FieldIssue(field="query.action", issue="Query action is required."))
            if not query.get("subject"):
                issues.append(FieldIssue(field="query.subject", issue="Query subject is required."))

    elif request_type == RequestType.BOOKING_OR_SCHEDULING:
        booking = payload.get("booking")
        if not isinstance(booking, dict):
            issues.append(FieldIssue(field="booking", issue="Booking block is required for Booking_or_Scheduling requests."))
        else:
            if not booking.get("resource_type"):
                issues.append(FieldIssue(field="booking.resource_type", issue="Booking resource_type is required."))
            slots = booking.get("preferred_slots")
            if not slots or not isinstance(slots, list) or len(slots) == 0:
                issues.append(FieldIssue(field="booking.preferred_slots", issue="At least one preferred slot is required."))

    elif request_type == RequestType.URGENT_SERVICE_REQUEST:
        urgent = payload.get("urgent")
        if not isinstance(urgent, dict):
            issues.append(FieldIssue(field="urgent", issue="Urgent block is required for Urgent_Service_Request."))
        else:
            if urgent.get("severity") is None:
                issues.append(FieldIssue(field="urgent.severity", issue="Severity (1-5) is required."))
            if urgent.get("time_sensitivity") is None:
                issues.append(FieldIssue(field="urgent.time_sensitivity", issue="Time sensitivity (1-5) is required."))
            if urgent.get("crowd_level") is None:
                issues.append(FieldIssue(field="urgent.crowd_level", issue="Crowd level (1-5) is required."))
            if not urgent.get("location"):
                issues.append(FieldIssue(field="urgent.location", issue="Incident or service location is required."))

    elif request_type == RequestType.FULL_SERVICE_REQUEST:
        # Full Service requires origin, booking, and urgent
        if not payload.get("origin"):
            issues.append(FieldIssue(field="origin", issue="Origin location is required for Full_Service_Request."))

        booking = payload.get("booking")
        if not isinstance(booking, dict):
            issues.append(FieldIssue(field="booking", issue="Booking block is required for Full_Service_Request."))
        else:
            if not booking.get("resource_type"):
                issues.append(FieldIssue(field="booking.resource_type", issue="Booking resource_type is required."))
            slots = booking.get("preferred_slots")
            if not slots or not isinstance(slots, list) or len(slots) == 0:
                issues.append(FieldIssue(field="booking.preferred_slots", issue="At least one preferred slot is required."))

        urgent = payload.get("urgent")
        if not isinstance(urgent, dict):
            issues.append(FieldIssue(field="urgent", issue="Urgent block is required for Full_Service_Request."))
        else:
            if urgent.get("severity") is None:
                issues.append(FieldIssue(field="urgent.severity", issue="Severity (1-5) is required."))
            if urgent.get("time_sensitivity") is None:
                issues.append(FieldIssue(field="urgent.time_sensitivity", issue="Time sensitivity (1-5) is required."))
            if urgent.get("crowd_level") is None:
                issues.append(FieldIssue(field="urgent.crowd_level", issue="Crowd level (1-5) is required."))
            if not urgent.get("location"):
                issues.append(FieldIssue(field="urgent.location", issue="Location is required."))

    return issues


def check_ranges(payload: Dict[str, Any]) -> List[FieldIssue]:
    """
    Purpose : Verify numeric bounds on urgent parameters, slot durations, and attendee counts.
    Inputs  : payload (dict): Normalized request payload.
    Returns : list[FieldIssue]: Range violation issues.
    Raises  : None.
    """
    issues: List[FieldIssue] = []

    urgent = payload.get("urgent")
    if isinstance(urgent, dict):
        for field_name in ["severity", "time_sensitivity", "crowd_level"]:
            val = urgent.get(field_name)
            if val is not None:
                if not isinstance(val, int) or val < 1 or val > 5:
                    issues.append(FieldIssue(
                        field=f"urgent.{field_name}",
                        issue=f"{field_name.replace('_', ' ').capitalize()} must be an integer between 1 and 5 (got {val}).",
                        code="RANGE_ERROR"
                    ))

    booking = payload.get("booking")
    if isinstance(booking, dict):
        duration = booking.get("duration_slots")
        if duration is not None:
            if not isinstance(duration, int) or duration < 1 or duration > 3:
                issues.append(FieldIssue(
                    field="booking.duration_slots",
                    issue=f"duration_slots must be between 1 and 3 (got {duration}).",
                    code="RANGE_ERROR"
                ))
        attendees = booking.get("attendees")
        if attendees is not None:
            if not isinstance(attendees, int) or attendees < 1:
                issues.append(FieldIssue(
                    field="booking.attendees",
                    issue=f"attendees must be a positive integer >= 1 (got {attendees}).",
                    code="RANGE_ERROR"
                ))

    return issues


def check_locations(payload: Dict[str, Any], valid_locations: Optional[Set[str]] = None) -> List[FieldIssue]:
    """
    Purpose : Verify that referenced origin, destination, and incident locations exist on campus map.
    Inputs  : payload (dict): Normalized payload; valid_locations (set[str], optional): Valid node IDs.
    Returns : list[FieldIssue]: Location mismatch issues.
    Raises  : None.
    """
    valid = valid_locations if valid_locations is not None else set(CAMPUS_LOCATIONS)
    issues: List[FieldIssue] = []

    origin = payload.get("origin")
    if origin and origin not in valid:
        issues.append(FieldIssue(
            field="origin",
            issue=f"Unknown campus origin location '{origin}'.",
            code="UNKNOWN_LOCATION"
        ))

    destination = payload.get("destination")
    if destination and destination not in valid:
        issues.append(FieldIssue(
            field="destination",
            issue=f"Unknown campus destination location '{destination}'.",
            code="UNKNOWN_LOCATION"
        ))

    urgent = payload.get("urgent")
    if isinstance(urgent, dict):
        loc = urgent.get("location")
        if loc and loc not in valid:
            issues.append(FieldIssue(
                field="urgent.location",
                issue=f"Unknown campus urgent incident location '{loc}'.",
                code="UNKNOWN_LOCATION"
            ))

    return issues


def check_slots(payload: Dict[str, Any], valid_slots: Optional[Set[str]] = None) -> List[FieldIssue]:
    """
    Purpose : Verify that user preferred slots conform to the university discrete slot grid.
    Inputs  : payload (dict): Normalized payload; valid_slots (set[str], optional): Valid slot strings.
    Returns : list[FieldIssue]: Slot mismatch issues.
    Raises  : None.
    """
    valid = valid_slots if valid_slots is not None else set(SLOT_GRID)
    issues: List[FieldIssue] = []

    booking = payload.get("booking")
    if isinstance(booking, dict):
        preferred = booking.get("preferred_slots", [])
        if isinstance(preferred, list):
            for slot in preferred:
                if slot not in valid:
                    issues.append(FieldIssue(
                        field="booking.preferred_slots",
                        issue=f"Timeslot '{slot}' is not on the active campus slot grid (e.g. 'Mon-10').",
                        code="INVALID_SLOT"
                    ))

    return issues

