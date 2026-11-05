"""
Unit tests for Module 5 — CSP Scheduler (MRV, LCV, Forward Checking, G1-G6 benchmark, booking).
Verifies constraint enforcement, conflict detection, and canonical benchmark solvability.
"""

from pathlib import Path
import pytest
from app.modules.csp.variables import CSPVariable, CSPProblem, RoomSlotValue
from app.modules.csp.constraints import (
    BinaryNotEqualConstraint,
    PrecedenceConstraint,
    CapacityConstraint,
    AvailabilityConstraint,
)
from app.modules.csp.solver import CSPSolver
from app.modules.csp.demo_exam_groups import build_canonical_g1_g6_problem, solve_canonical_g1_g6
from app.modules.csp.scheduler import CSPScheduler
from app.schemas.request import CampusRequest, BookingPayload
from app.schemas.enums import RequestType, Role
from datetime import datetime, timezone


def test_canonical_g1_g6_benchmark_solvability():
    """
    Verify canonical G1..G6 presentation scheduling problem from design.md §6.5
    is solved without conflicts and satisfies all clashing and precedence constraints.
    """
    assignment, checks, backtracks = solve_canonical_g1_g6()

    assert len(assignment) == 6
    assert all(k in assignment for k in ["G1", "G2", "G3", "G4", "G5", "G6"])

    # Verify Clique 1 distinct
    assert assignment["G1"] != assignment["G2"]
    assert assignment["G1"] != assignment["G4"]
    assert assignment["G2"] != assignment["G4"]

    # Verify Clique 2 distinct
    assert assignment["G3"] != assignment["G5"]
    assert assignment["G3"] != assignment["G6"]
    assert assignment["G5"] != assignment["G6"]

    # Verify Examiner clash: G1 != G3
    assert assignment["G1"] != assignment["G3"]

    # Verify Supervisor clash: G2 != G5
    assert assignment["G2"] != assignment["G5"]

    # Verify Precedence constraint: G4 < G3
    assert assignment["G4"] < assignment["G3"]


def test_forward_checking_detects_dead_ends():
    """Verify forward checking detects domain wipeouts and triggers backtracks."""
    problem = CSPProblem()
    # 3 variables with domain of size 2 -> Pigeonhole principle!
    problem.add_variable(CSPVariable("A", ["Slot1", "Slot2"]))
    problem.add_variable(CSPVariable("B", ["Slot1", "Slot2"]))
    problem.add_variable(CSPVariable("C", ["Slot1", "Slot2"]))

    # Pairwise not equal
    problem.add_constraint(BinaryNotEqualConstraint("A", "B"))
    problem.add_constraint(BinaryNotEqualConstraint("B", "C"))
    problem.add_constraint(BinaryNotEqualConstraint("A", "C"))

    solver = CSPSolver()
    solution, checks, backtracks, conflicts = solver.solve(problem)

    # 3 variables pairwise unequal in 2 slots is impossible
    assert solution is None
    assert backtracks > 0


def test_capacity_and_availability_constraints():
    """Verify capacity and availability constraints filter invalid room-slot values."""
    cap_c = CapacityConstraint("v1", required_attendees=35)
    avail_c = AvailabilityConstraint("v1", reserved_pairs={("Lab1", "Mon-10")})

    # Under-capacity value fails
    small_room = RoomSlotValue(room="Lab2", slot="Mon-10", capacity=25, campus_node="AI_Lab")
    assert cap_c.is_satisfied({"v1": small_room}) is False

    # Adequate room passes capacity
    adequate_room = RoomSlotValue(room="Room101", slot="Mon-10", capacity=40, campus_node="Science_Block")
    assert cap_c.is_satisfied({"v1": adequate_room}) is True

    # Reserved pair fails availability
    reserved = RoomSlotValue(room="Lab1", slot="Mon-10", capacity=30, campus_node="AI_Lab")
    assert avail_c.is_satisfied({"v1": reserved}) is False


def test_csp_scheduler_service_success():
    """Verify CSPScheduler schedules a valid room and returns CSPAssignment."""
    resources_path = Path(__file__).resolve().parent.parent.parent / "app" / "data" / "resources_slots.json"
    scheduler = CSPScheduler(resources_path=resources_path)

    request = CampusRequest(
        request_id="req_test_book_001",
        user_id="u_ali",
        role=Role.STUDENT,
        request_type=RequestType.BOOKING_OR_SCHEDULING,
        submitted_at=datetime.now(timezone.utc),
        booking=BookingPayload(
            resource_type="lab",
            preferred_slots=["Mon-10", "Tue-10"],
            attendees=20,
        ),
    )

    assignment = scheduler.schedule(request)
    assert assignment.found is True
    assert len(assignment.assignments) == 1
    assert assignment.assignments[0].slot in ["Mon-10", "Tue-10"]
    assert assignment.room_node == "AI_Lab"
    assert len(assignment.conflicts) == 0


def test_csp_scheduler_conflict_and_alternatives():
    """Verify CSPScheduler detects conflicts and suggests alternative slots when preferred are unavailable."""
    resources_path = Path(__file__).resolve().parent.parent.parent / "app" / "data" / "resources_slots.json"
    scheduler = CSPScheduler(resources_path=resources_path)

    # Request requiring impossible headcount (150 people) in a lab (max 30)
    request = CampusRequest(
        request_id="req_test_book_overflow",
        user_id="u_ali",
        role=Role.STUDENT,
        request_type=RequestType.BOOKING_OR_SCHEDULING,
        submitted_at=datetime.now(timezone.utc),
        booking=BookingPayload(
            resource_type="lab",
            preferred_slots=["Mon-10"],
            attendees=150,
        ),
    )

    assignment = scheduler.schedule(request)
    assert assignment.found is False
    assert len(assignment.assignments) == 0
    assert len(assignment.conflicts) > 0

