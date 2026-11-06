"""
Integration tests for CampusAI end-to-end request pipelines.
Verifies all 5 canonical request types execute their exact designated module sequences,
enforce gatekeeper halts on denial, and produce valid FinalResponse envelopes (INTEGRATION-001..008).
"""

import pytest
from app.api.deps import get_pipeline_service, get_user_repository
from app.schemas.enums import RequestType, Status, Role, Priority
from app.schemas.request import RawRequestPayload, QueryPayload, BookingPayload, UrgentPayload


@pytest.fixture(scope="module")
def pipeline_service():
    """Module-level PipelineService singleton fixture."""
    return get_pipeline_service()


@pytest.fixture(scope="module")
def user_repo():
    """Module-level UserRepository fixture."""
    return get_user_repository()


def test_pipeline_navigation_only(pipeline_service, user_repo):
    """
    INTEGRATION-001: Navigation_Only pipeline
    Plan: ['search']
    Expected: Status COMPLETED, route populated with optimal path, ANN/Logic/CSP skipped.
    """
    user = user_repo.require_user("u_ali")
    raw = RawRequestPayload(
        request_type=RequestType.NAVIGATION_ONLY,
        origin="Hostel",
        destination="Central Library",
        graph_mode="weighted",
    )
    resp = pipeline_service.run(raw, user)

    assert resp.status == Status.COMPLETED
    assert resp.pipeline_executed == ["search"]
    assert resp.pipeline_skipped == []
    assert resp.route is not None
    assert resp.route.found is True
    assert resp.route.path[0] == "Hostel"
    assert resp.route.path[-1] == "Library"
    assert resp.route.total_cost > 0.0
    assert resp.priority is None
    assert resp.validation is None
    assert resp.assignment is None


def test_pipeline_eligibility_check_entailed(pipeline_service, user_repo):
    """
    INTEGRATION-002: Eligibility_Check pipeline (Entailed)
    Plan: ['logic_kb']
    Expected: Ali completed ProgrammingFundamentals, so Eligible(Ali, AI) is entailed.
    """
    user = user_repo.require_user("u_ali")
    raw = RawRequestPayload(
        request_type=RequestType.ELIGIBILITY_CHECK,
        query=QueryPayload(action="enroll_course", subject="AI"),
    )
    resp = pipeline_service.run(raw, user)

    assert resp.status == Status.COMPLETED
    assert resp.pipeline_executed == ["logic_kb"]
    assert resp.validation is not None
    assert resp.validation.allowed is True
    assert resp.validation.entailed is True
    assert "Eligible(Ali, AI)" in resp.validation.goal


def test_pipeline_eligibility_check_denied(pipeline_service, user_repo):
    """
    INTEGRATION-003: Eligibility_Check pipeline (Denied)
    Plan: ['logic_kb']
    Expected: Sara has not completed ProgrammingFundamentals, so Eligible(Sara, AI) fails.
    """
    user = user_repo.require_user("u_sara")
    raw = RawRequestPayload(
        request_type=RequestType.ELIGIBILITY_CHECK,
        query=QueryPayload(action="enroll_course", subject="AI"),
    )
    resp = pipeline_service.run(raw, user)

    assert resp.status == Status.REJECTED
    assert resp.pipeline_executed == ["logic_kb"]
    assert resp.validation is not None
    assert resp.validation.allowed is False
    assert resp.validation.entailed is False
    assert len(resp.validation.missing_premises) > 0


def test_pipeline_booking_allowed_and_scheduled(pipeline_service, user_repo):
    """
    INTEGRATION-004: Booking_or_Scheduling pipeline (Allowed & Scheduled)
    Plan: ['logic_kb', 'csp']
    Expected: Dr. Khan (Instructor) is logically authorized to book ExamRoom; CSP finds slot.
    """
    user = user_repo.require_user("u_khan")
    raw = RawRequestPayload(
        request_type=RequestType.BOOKING_OR_SCHEDULING,
        booking=BookingPayload(
            resource_type="room",
            resource_id="Lab1",
            preferred_slots=["Mon-10", "Tue-10"],
            duration_slots=1,
            attendees=20,
        ),
    )
    resp = pipeline_service.run(raw, user)

    assert resp.status == Status.COMPLETED
    assert resp.pipeline_executed == ["logic_kb", "csp"]
    assert resp.validation is not None
    assert resp.validation.allowed is True
    assert resp.assignment is not None
    assert resp.assignment.found is True


def test_pipeline_booking_denied_halts_before_csp(pipeline_service, user_repo):
    """
    INTEGRATION-005: Booking_or_Scheduling gatekeeper invariant
    Expected: Student Ali is NOT authorized to book Exam_Hall (only instructors per R8); pipeline HALTS before CSP.
    """
    user = user_repo.require_user("u_ali")
    raw = RawRequestPayload(
        request_type=RequestType.BOOKING_OR_SCHEDULING,
        booking=BookingPayload(
            resource_type="room",
            resource_id="Exam_Hall",
            preferred_slots=["Mon-10"],
            duration_slots=1,
            attendees=5,
        ),
    )
    resp = pipeline_service.run(raw, user)

    assert resp.status == Status.REJECTED
    assert resp.pipeline_executed == ["logic_kb"]
    assert "csp" in resp.pipeline_skipped
    assert resp.assignment is None
    assert resp.validation.allowed is False


def test_pipeline_urgent_service_request(pipeline_service, user_repo):
    """
    INTEGRATION-006: Urgent_Service_Request pipeline
    Plan: ['ann']
    Expected: Status TRIAGED, ANN priority prediction populated, advisory_only True.
    """
    user = user_repo.require_user("u_staff1")
    raw = RawRequestPayload(
        request_type=RequestType.URGENT_SERVICE_REQUEST,
        urgent=UrgentPayload(
            severity=5,
            time_sensitivity=5,
            crowd_level=4,
            location="Library",
        ),
        description="Water pipe burst in central library basement.",
    )
    resp = pipeline_service.run(raw, user)

    assert resp.status == Status.TRIAGED
    assert resp.pipeline_executed == ["ann"]
    assert resp.priority is not None
    assert resp.priority.priority in [Priority.HIGH, Priority.URGENT]
    assert resp.priority.advisory_only is True


def test_pipeline_full_service_request_end_to_end(pipeline_service, user_repo):
    """
    INTEGRATION-007: Full_Service_Request composite pipeline
    Plan: ['ann', 'logic_kb', 'csp', 'search']
    Expected: Dr. Khan submits full request -> ANN prioritizes -> Logic approves -> CSP schedules -> Search navigates.
    """
    user = user_repo.require_user("u_khan")
    raw = RawRequestPayload(
        request_type=RequestType.FULL_SERVICE_REQUEST,
        origin="Admin Block",
        destination="Science Block",
        graph_mode="weighted",
        booking=BookingPayload(
            resource_type="room",
            resource_id="Lab1",
            preferred_slots=["Tue-10"],
            duration_slots=1,
            attendees=15,
        ),
        urgent=UrgentPayload(
            severity=4,
            time_sensitivity=4,
            crowd_level=3,
            location="Admin Block",
        ),
    )
    resp = pipeline_service.run(raw, user)

    assert resp.status == Status.COMPLETED
    assert resp.pipeline_executed == ["ann", "logic_kb", "csp", "search"]
    assert resp.priority is not None
    assert resp.validation is not None
    assert resp.validation.allowed is True
    assert resp.assignment is not None
    assert resp.assignment.found is True
    assert resp.route is not None
    assert resp.route.found is True
    assert 0.0 < resp.processing_ms < 10_000.0
