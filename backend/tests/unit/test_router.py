"""
Unit tests for Module 2 — Request Router & Orchestrator.
Verifies pipeline selection, architectural invariants, gatekeeper enforcement,
CSP execution guards, and module error resilience (design.md §5, §6.2).
"""

import sys
from pathlib import Path
from datetime import datetime, timezone

# Ensure backend root is in sys.path
_backend_dir = Path(__file__).resolve().parent.parent.parent
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))

import pytest
from app.modules.router.router import RequestRouter, validate_plan, validate_all_pipelines_at_startup
from app.modules.router.pipelines import PIPELINES, GATEKEEPERS
from app.modules.stubs import (
    StubPreprocessing,
    StubRouter,
    StubANN,
    StubLogic,
    StubCSP,
    StubSearch,
    StubResponse,
)
from app.services.pipeline_service import PipelineService
from app.schemas.user import User
from app.schemas.enums import Role, RequestType, Status, GraphMode
from app.schemas.request import CampusRequest, QueryPayload, BookingPayload, UrgentPayload
from app.schemas.response import RoutePlan
from app.schemas.logic import LogicalValidationResult
from app.schemas.csp import CSPAssignment
from app.core.exceptions import InvalidPlanError, UnknownRequestTypeError, CampusAIError


@pytest.fixture
def router():
    """RequestRouter instance."""
    return RequestRouter()


@pytest.fixture
def student_user():
    """Standard student user."""
    return User(
        user_id="u_ali",
        name="Ali",
        role=Role.STUDENT,
        department="CS",
        kb_subject="Ali"
    )


def test_router_all_five_canonical_pipelines(router):
    """Verify router maps all five canonical types to their exact expected module sequences."""
    test_cases = [
        (RequestType.NAVIGATION_ONLY, ["search"], []),
        (RequestType.ELIGIBILITY_CHECK, ["logic_kb"], ["logic_kb"]),
        (RequestType.BOOKING_OR_SCHEDULING, ["logic_kb", "csp"], ["logic_kb"]),
        (RequestType.URGENT_SERVICE_REQUEST, ["ann"], []),
        (RequestType.FULL_SERVICE_REQUEST, ["ann", "logic_kb", "csp", "search"], ["logic_kb"]),
    ]
    for req_type, expected_steps, expected_gatekeepers in test_cases:
        req = CampusRequest(
            request_id="test_req",
            user_id="u_ali",
            role=Role.STUDENT,
            request_type=req_type,
            submitted_at=datetime.now(timezone.utc),
        )
        plan = router.build_plan(req)
        assert plan.steps == expected_steps, f"Failed for {req_type}"
        assert set(plan.gatekeepers) == set(expected_gatekeepers), f"Gatekeeper mismatch for {req_type}"


def test_router_invariant_no_csp_without_or_before_logic():
    """Verify plan with CSP before logic_kb or CSP without logic_kb raises InvalidPlanError."""
    # CSP without logic_kb
    bad_plan_1 = RoutePlan(steps=["csp"])
    with pytest.raises(InvalidPlanError):
        validate_plan(bad_plan_1, RequestType.BOOKING_OR_SCHEDULING)

    # CSP before logic_kb
    bad_plan_2 = RoutePlan(steps=["csp", "logic_kb"])
    with pytest.raises(InvalidPlanError):
        validate_plan(bad_plan_2, RequestType.BOOKING_OR_SCHEDULING)


def test_router_invariant_navigation_only_search_only():
    """Verify Navigation_Only rejects any extraneous planned modules."""
    bad_plan = RoutePlan(steps=["search", "ann"])
    with pytest.raises(InvalidPlanError):
        validate_plan(bad_plan, RequestType.NAVIGATION_ONLY)


def test_startup_self_check():
    """Verify startup self-check validates all registered pipelines without errors."""
    validate_all_pipelines_at_startup()


def test_pipeline_navigation_only_executes_only_search(student_user):
    """Verify orchestrator running Navigation_Only executes only search and response."""
    service = PipelineService(
        preprocessing=StubPreprocessing(),
        router=StubRouter(),
        ann=StubANN(),
        logic=StubLogic(),
        csp=StubCSP(),
        search=StubSearch(),
        response=StubResponse(),
    )
    raw = {
        "request_type": "Navigation_Only",
        "origin": "Main_Gate",
        "destination": "AI_Lab"
    }
    response = service.run(raw, student_user)
    assert response.status == Status.COMPLETED
    assert "search" in response.pipeline_executed
    assert "ann" in response.pipeline_skipped
    assert "logic_kb" in response.pipeline_skipped
    assert "csp" in response.pipeline_skipped
    assert response.route is not None
    assert response.priority is None
    assert response.validation is None
    assert response.assignment is None


def test_pipeline_gatekeeper_stops_on_logic_denial(student_user):
    """Verify orchestrator halts downstream modules (csp, search) when Logic/KB denies permission."""
    class DenyingLogic(StubLogic):
        def validate(self, request):
            return LogicalValidationResult(
                allowed=False,
                goal="Eligible(Sara, AI)",
                entailed=False,
                proof_trace=[],
                missing_premises=["Completed(Sara, ProgrammingFundamentals)"],
                explanation="Prerequisite ProgrammingFundamentals not completed."
            )

    service = PipelineService(
        preprocessing=StubPreprocessing(),
        router=StubRouter(),
        ann=StubANN(),
        logic=DenyingLogic(),
        csp=StubCSP(),
        search=StubSearch(),
        response=StubResponse(),
    )
    raw = {
        "request_type": "Full_Service_Request",
        "origin": "Hostel",
        "booking": {"resource_type": "lab", "preferred_slots": ["Mon-10"]},
        "urgent": {"severity": 4, "time_sensitivity": 5, "crowd_level": 2, "location": "Library"}
    }
    response = service.run(raw, student_user)
    assert response.status == Status.REJECTED
    assert "logic_kb" in response.pipeline_executed
    # Gatekeeper must skip downstream csp and search
    assert "csp" in response.pipeline_skipped
    assert "search" in response.pipeline_skipped
    assert response.assignment is None
    assert response.route is None


def test_pipeline_csp_failure_skips_search(student_user):
    """Verify Full_Service skips search if CSP cannot find an assignment."""
    class FailingCSP(StubCSP):
        def schedule(self, problem):
            return CSPAssignment(
                found=False,
                assignments=[],
                room_node=None,
                conflicts=[]
            )

    service = PipelineService(
        preprocessing=StubPreprocessing(),
        router=StubRouter(),
        ann=StubANN(),
        logic=StubLogic(),
        csp=FailingCSP(),
        search=StubSearch(),
        response=StubResponse(),
    )
    raw = {
        "request_type": "Full_Service_Request",
        "origin": "Hostel",
        "booking": {"resource_type": "lab", "preferred_slots": ["Mon-10"]},
        "urgent": {"severity": 4, "time_sensitivity": 5, "crowd_level": 2, "location": "Library"}
    }
    response = service.run(raw, student_user)
    assert "csp" in response.pipeline_executed
    assert "search" in response.pipeline_skipped
    assert response.route is None


def test_pipeline_module_error_isolation(student_user):
    """Verify that an unexpected module error is captured in errors without crashing the pipeline."""
    class ErroredANN(StubANN):
        def predict_priority(self, features):
            raise CampusAIError("Simulated neural inference numerical overflow", code="ANN_OVERFLOW")

    service = PipelineService(
        preprocessing=StubPreprocessing(),
        router=StubRouter(),
        ann=ErroredANN(),
        logic=StubLogic(),
        csp=StubCSP(),
        search=StubSearch(),
        response=StubResponse(),
    )
    raw = {
        "request_type": "Urgent_Service_Request",
        "urgent": {"severity": 4, "time_sensitivity": 5, "crowd_level": 2, "location": "Library"}
    }
    response = service.run(raw, student_user)
    assert len(response.errors) == 1
    assert response.errors[0].module == "ann"
    assert response.errors[0].code == "ANN_OVERFLOW"

