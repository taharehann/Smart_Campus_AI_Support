"""
Unit tests for Module 7 — Final Response Layer.
Tests compute_status, summary synthesis, invariant enforcement, and ResponseBuilder output.
"""

import time
from datetime import datetime, timezone
import pytest
from app.core.ports import PipelineContext
from app.schemas.enums import RequestType, Role, Status, Priority
from app.schemas.request import CampusRequest
from app.schemas.response import FinalResponse
from app.schemas.ann import ANNPrediction
from app.schemas.logic import LogicalValidationResult
from app.schemas.csp import CSPAssignment, VariableAssignment
from app.schemas.navigation import NavigationResult
from app.schemas.common import ModuleError
from app.modules.router.router import RoutePlan
from app.modules.response.builder import compute_status, build_summary, ResponseBuilder


@pytest.fixture
def base_context() -> PipelineContext:
    """Fixture providing a basic PipelineContext."""
    req = CampusRequest(
        request_id="req_test_001",
        user_id="u_ali",
        role=Role.STUDENT,
        request_type=RequestType.FULL_SERVICE_REQUEST,
        submitted_at=datetime.now(timezone.utc),
    )
    plan = RoutePlan(steps=["ann", "logic_kb", "csp", "search"], gatekeepers={"logic_kb"})
    return PipelineContext(request=req, plan=plan, start_time=time.perf_counter())


def test_compute_status_completed(base_context: PipelineContext):
    """Verify Status.COMPLETED when all modules succeed."""
    base_context.validation = LogicalValidationResult(
        allowed=True,
        goal="Eligible(Ali, AI)",
        entailed=True,
        explanation="Eligible for course.",
    )
    base_context.assignment = CSPAssignment(
        found=True,
        assignments=[VariableAssignment(variable="v", room="Lab1", slot="Mon-10")],
    )
    base_context.route = NavigationResult(
        found=True,
        algorithm_used="A*",
        reason="Heuristic available",
        path=["Hostel", "Library"],
        total_cost=4.0,
    )

    assert compute_status(base_context) == Status.COMPLETED


def test_compute_status_rejected_on_logic_denial(base_context: PipelineContext):
    """Verify Status.REJECTED when Logic denies request."""
    base_context.validation = LogicalValidationResult(
        allowed=False,
        goal="Eligible(Sara, AI)",
        entailed=False,
        explanation="Denied",
    )
    assert compute_status(base_context) == Status.REJECTED


def test_compute_status_unschedulable_on_csp_failure(base_context: PipelineContext):
    """Verify Status.UNSCHEDULABLE when CSP cannot find an assignment."""
    base_context.validation = LogicalValidationResult(
        allowed=True,
        goal="MayBook(Ali, Lab1)",
        entailed=True,
        explanation="Permitted to book.",
    )
    base_context.assignment = CSPAssignment(found=False, assignments=[])
    assert compute_status(base_context) == Status.UNSCHEDULABLE


def test_compute_status_triaged_for_urgent(base_context: PipelineContext):
    """Verify Status.TRIAGED for urgent service requests."""
    base_context.request.request_type = RequestType.URGENT_SERVICE_REQUEST
    base_context.prediction = ANNPrediction(
        priority=Priority.HIGH,
        probabilities={"Low": 0.1, "Normal": 0.2, "High": 0.6, "Urgent": 0.1},
        perceptron_urgent_flag=0,
        model="mlp-7-4-3-4",
        advisory_only=True,
    )
    assert compute_status(base_context) == Status.TRIAGED


def test_invariant_denial_nullifies_assignment_and_route(base_context: PipelineContext):
    """
    Verify invariant: If validation.allowed is False, ResponseBuilder enforces
    assignment=None and route=None in the FinalResponse (BE-028).
    """
    builder = ResponseBuilder()
    base_context.validation = LogicalValidationResult(
        allowed=False,
        goal="Eligible(Sara, AI)",
        entailed=False,
        explanation="Prerequisite missing.",
    )
    # Even if an assignment was somehow present in context, builder MUST nullify it
    base_context.assignment = CSPAssignment(found=True, assignments=[VariableAssignment(variable="v", room="Lab1", slot="Mon-10")])
    base_context.route = NavigationResult(
        found=True,
        algorithm_used="A*",
        reason="Heuristic available",
        path=["Hostel", "Library"],
        total_cost=4.0,
    )

    resp = builder.build_response(base_context)
    assert resp.status == Status.REJECTED
    assert resp.assignment is None
    assert resp.route is None
    assert "Prerequisite missing." in resp.explanation


def test_response_builder_pipeline_executed_and_skipped(base_context: PipelineContext):
    """Verify executed and skipped step lists are accurately recorded."""
    builder = ResponseBuilder()
    base_context.executed = ["ann", "logic_kb"]
    base_context.skipped = ["csp", "search"]
    base_context.validation = LogicalValidationResult(
        allowed=False,
        goal="Eligible(Sara, AI)",
        entailed=False,
        explanation="Prerequisite missing.",
    )

    resp = builder.build_response(base_context)
    assert resp.pipeline_executed == ["ann", "logic_kb"]
    assert resp.pipeline_skipped == ["csp", "search"]
    assert resp.processing_ms >= 0.0
