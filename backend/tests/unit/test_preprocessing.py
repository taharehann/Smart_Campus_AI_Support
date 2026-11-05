"""
Unit tests for Module 1 — Input & Preprocessing.
Verifies alias resolution, required field checks, range validation, location validation,
role-spoofing prevention, and ANN feature vector generation.
"""

import sys
from pathlib import Path

# Ensure backend root is in sys.path
_backend_dir = Path(__file__).resolve().parent.parent.parent
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))

import pytest
from app.modules.preprocessing.service import PreprocessingService
from app.modules.preprocessing.feature_builder import (
    encode_role,
    encode_request_type,
    scale_1_to_5,
    encode_eligibility,
    normalized_distance,
)
from app.schemas.user import User
from app.schemas.enums import Role, RequestType, GraphMode
from app.schemas.request import RawRequestPayload
from app.core.exceptions import ValidationFailure


@pytest.fixture
def prep_service():
    """Create PreprocessingService pointing to seed campus_graph.json."""
    graph_path = Path(__file__).resolve().parent.parent.parent / "app" / "data" / "campus_graph.json"
    return PreprocessingService(graph_path=str(graph_path))


@pytest.fixture
def student_user():
    """Sample student user."""
    return User(
        user_id="u_ali",
        name="Ali",
        role=Role.STUDENT,
        department="CS",
        kb_subject="Ali"
    )


@pytest.fixture
def instructor_user():
    """Sample instructor user."""
    return User(
        user_id="u_khan",
        name="Dr. Khan",
        role=Role.INSTRUCTOR,
        department="CS",
        kb_subject="DrKhan"
    )


def test_navigation_preprocessing_success(prep_service, student_user):
    """Verify valid Navigation_Only request passes preprocessing."""
    payload = {
        "request_type": "Navigation_Only",
        "origin": "Main_Gate",
        "destination": "AI_Lab",
        "graph_mode": "weighted"
    }
    result = prep_service.preprocess(payload, student_user)
    assert result.request.request_type == RequestType.NAVIGATION_ONLY
    assert result.request.origin == "Main_Gate"
    assert result.request.destination == "AI_Lab"
    assert result.request.role == Role.STUDENT
    assert result.features is None  # Navigation_Only does not build ANN features


def test_navigation_missing_required_fields(prep_service, student_user):
    """Verify missing origin and destination raise ValidationFailure."""
    payload = {
        "request_type": "Navigation_Only"
    }
    with pytest.raises(ValidationFailure) as exc_info:
        prep_service.preprocess(payload, student_user)

    fields = [issue.field for issue in exc_info.value.issues]
    assert "origin" in fields
    assert "destination" in fields


def test_eligibility_preprocessing_success(prep_service, student_user):
    """Verify valid Eligibility_Check request passes preprocessing."""
    payload = {
        "request_type": "Eligibility_Check",
        "query": {
            "action": "enroll_course",
            "subject": "AI"
        }
    }
    result = prep_service.preprocess(payload, student_user)
    assert result.request.request_type == RequestType.ELIGIBILITY_CHECK
    assert result.request.query.action == "enroll_course"
    assert result.request.query.subject == "AI"
    assert result.features is None


def test_eligibility_missing_query(prep_service, student_user):
    """Verify missing query block in Eligibility_Check raises ValidationFailure."""
    payload = {"request_type": "Eligibility_Check"}
    with pytest.raises(ValidationFailure) as exc_info:
        prep_service.preprocess(payload, student_user)
    assert any("query" in issue.field for issue in exc_info.value.issues)


def test_booking_preprocessing_success(prep_service, instructor_user):
    """Verify valid Booking_or_Scheduling request passes preprocessing."""
    payload = {
        "request_type": "Booking_or_Scheduling",
        "booking": {
            "resource_type": "lab",
            "resource_id": "Lab1",
            "preferred_slots": ["Mon-10"],
            "duration_slots": 1,
            "attendees": 25
        }
    }
    result = prep_service.preprocess(payload, instructor_user)
    assert result.request.booking.resource_type == "lab"
    assert result.request.booking.preferred_slots == ["Mon-10"]
    assert result.request.role == Role.INSTRUCTOR


def test_booking_missing_preferred_slots(prep_service, instructor_user):
    """Verify booking without preferred slots raises ValidationFailure."""
    payload = {
        "request_type": "Booking_or_Scheduling",
        "booking": {
            "resource_type": "lab",
            "preferred_slots": []
        }
    }
    with pytest.raises(ValidationFailure) as exc_info:
        prep_service.preprocess(payload, instructor_user)
    assert any("preferred_slots" in issue.field for issue in exc_info.value.issues)


def test_urgent_preprocessing_and_ann_features(prep_service, student_user):
    """Verify Urgent request builds 7-element ANN feature vector."""
    payload = {
        "request_type": "Urgent_Service_Request",
        "urgent": {
            "severity": 4,
            "time_sensitivity": 5,
            "crowd_level": 2,
            "location": "Library",
            "eligibility_status": "eligible"
        }
    }
    result = prep_service.preprocess(payload, student_user)
    assert result.request.request_type == RequestType.URGENT_SERVICE_REQUEST
    assert result.features is not None
    assert len(result.features.features) == 7
    # All features must be within [0.0, 1.0]
    for val in result.features.features:
        assert 0.0 <= val <= 1.0


def test_full_service_preprocessing_success(prep_service, student_user):
    """Verify Full_Service request validates booking + urgent + origin."""
    payload = {
        "request_type": "Full_Service_Request",
        "origin": "Hostel",
        "booking": {
            "resource_type": "lab",
            "preferred_slots": ["Mon-10", "Mon-11"],
            "attendees": 15
        },
        "urgent": {
            "severity": 3,
            "time_sensitivity": 4,
            "crowd_level": 1,
            "location": "Library"
        }
    }
    result = prep_service.preprocess(payload, student_user)
    assert result.request.request_type == RequestType.FULL_SERVICE_REQUEST
    assert result.request.origin == "Hostel"
    assert result.features is not None
    assert len(result.features.features) == 7


def test_range_violations_caught(prep_service, student_user):
    """Verify numeric range checks on severity (1-5) and duration_slots (1-3)."""
    payload = {
        "request_type": "Urgent_Service_Request",
        "urgent": {
            "severity": 6,  # Invalid: > 5
            "time_sensitivity": 0,  # Invalid: < 1
            "crowd_level": 3,
            "location": "Library"
        }
    }
    with pytest.raises(ValidationFailure) as exc_info:
        prep_service.preprocess(payload, student_user)

    issues = {issue.field: issue.code for issue in exc_info.value.issues}
    assert issues.get("urgent.severity") == "RANGE_ERROR"
    assert issues.get("urgent.time_sensitivity") == "RANGE_ERROR"


def test_unknown_location_rejected(prep_service, student_user):
    """Verify unknown campus node raises UNKNOWN_LOCATION."""
    payload = {
        "request_type": "Navigation_Only",
        "origin": "Main_Gate",
        "destination": "Non_Existent_Building"
    }
    with pytest.raises(ValidationFailure) as exc_info:
        prep_service.preprocess(payload, student_user)
    assert any(issue.code == "UNKNOWN_LOCATION" for issue in exc_info.value.issues)


def test_invalid_timeslot_rejected(prep_service, instructor_user):
    """Verify timeslot outside the active slot grid raises INVALID_SLOT."""
    payload = {
        "request_type": "Booking_or_Scheduling",
        "booking": {
            "resource_type": "lab",
            "preferred_slots": ["Sunday-25:00"]
        }
    }
    with pytest.raises(ValidationFailure) as exc_info:
        prep_service.preprocess(payload, instructor_user)
    assert any(issue.code == "INVALID_SLOT" for issue in exc_info.value.issues)


def test_alias_normalization(prep_service, student_user):
    """Verify aliases like 'main gate' and 'lab 1' are normalized to canonical IDs."""
    payload = {
        "request_type": "Navigation_Only",
        "origin": "main gate",
        "destination": "ai lab"
    }
    result = prep_service.preprocess(payload, student_user)
    assert result.request.origin == "Main_Gate"
    assert result.request.destination == "AI_Lab"


def test_role_spoofing_prevention(prep_service, student_user):
    """Verify role in request payload is strictly ignored in favor of server user role."""
    payload = {
        "request_type": "Navigation_Only",
        "origin": "Main_Gate",
        "destination": "Library",
        "role": "staff"  # Attacker attempts to spoof staff role in body
    }
    # Raw payload schema ignores extra fields, and prep service forces user.role
    result = prep_service.preprocess(payload, student_user)
    assert result.request.role == Role.STUDENT  # Enforced from student_user record!


def test_encoder_functions():
    """Verify individual feature encoders adhere to design.md §6.3.2 specifications."""
    assert encode_role(Role.STUDENT) == 0.0
    assert encode_role(Role.INSTRUCTOR) == 0.5
    assert encode_role(Role.STAFF) == 1.0

    assert encode_request_type(RequestType.URGENT_SERVICE_REQUEST) == 0.0
    assert encode_request_type(RequestType.FULL_SERVICE_REQUEST) == 1.0

    assert scale_1_to_5(1) == 0.0
    assert scale_1_to_5(3) == 0.5
    assert scale_1_to_5(5) == 1.0

    assert encode_eligibility("eligible") == 1.0
    assert encode_eligibility("not_eligible") == 0.0
    assert encode_eligibility("unknown") == 0.5

