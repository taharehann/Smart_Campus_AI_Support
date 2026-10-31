"""
CSP Scheduling Module for CampusAI.
Implements Backtracking Search with MRV, LCV, Forward Checking, and room allocation.
"""

from app.modules.csp.variables import RoomSlotValue, CSPVariable, CSPProblem
from app.modules.csp.constraints import (
    Constraint,
    BinaryNotEqualConstraint,
    PrecedenceConstraint,
    NoDoubleBookingConstraint,
    CapacityConstraint,
    AvailabilityConstraint,
)
from app.modules.csp.solver import CSPSolver
from app.modules.csp.demo_exam_groups import (
    build_canonical_g1_g6_problem,
    solve_canonical_g1_g6,
)
from app.modules.csp.builders import build_booking_problem
from app.modules.csp.scheduler import CSPScheduler

__all__ = [
    "RoomSlotValue",
    "CSPVariable",
    "CSPProblem",
    "Constraint",
    "BinaryNotEqualConstraint",
    "PrecedenceConstraint",
    "NoDoubleBookingConstraint",
    "CapacityConstraint",
    "AvailabilityConstraint",
    "CSPSolver",
    "build_canonical_g1_g6_problem",
    "solve_canonical_g1_g6",
    "build_booking_problem",
    "CSPScheduler",
]

