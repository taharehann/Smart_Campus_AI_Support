"""
Main CSP Scheduler service implementing CSPPort.
Resolves room and slot allocations using backtracking search and suggests alternatives upon conflict (design.md §6.5, CSP-012, CSP-013).
"""

from pathlib import Path
import json
from typing import List, Dict, Any, Optional
from app.core.ports import CSPPort
from app.schemas.request import CampusRequest
from app.schemas.csp import CSPAssignment, VariableAssignment, CSPConflict, CSPAlternative
from app.services.booking_repository import BookingRepository
from app.modules.csp.variables import RoomSlotValue, CSPProblem
from app.modules.csp.solver import CSPSolver
from app.modules.csp.builders import build_booking_problem


class CSPScheduler(CSPPort):
    """
    Constraint-based resource and slot allocation service for CampusAI.
    """

    def __init__(
        self,
        resources_path: Path | str,
        booking_repo: Optional[BookingRepository] = None,
    ) -> None:
        """
        Purpose : Initialize CSPScheduler with campus resources inventory and confirmed bookings repository.
        Inputs  : resources_path (Path | str): Path to resources_slots.json; booking_repo (BookingRepository, optional).
        Returns : None.
        Raises  : FileNotFoundError if resources JSON does not exist.
        """
        self.resources_path = Path(resources_path)
        self.booking_repo = booking_repo
        self.resources: List[Dict[str, Any]] = []
        self.slot_grid: List[str] = []
        self._load_resources()

    def _load_resources(self) -> None:
        """Load resources catalog and slot grid from JSON file."""
        with open(self.resources_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.resources = data.get("resources", [])
        self.slot_grid = data.get("slot_grid", [])

    def schedule(self, problem_or_request: Any) -> CSPAssignment:
        """
        Purpose : Solve resource allocation for a CampusRequest or direct CSPProblem.
        Inputs  : problem_or_request (CampusRequest | CSPProblem): Inbound request or pre-built CSP problem.
        Returns : CSPAssignment: Containing assignment list, campus node, constraint checks, and alternatives.
        Raises  : None.
        """
        # If problem is already a CSPProblem (e.g. for benchmark testing)
        if isinstance(problem_or_request, CSPProblem):
            solver = CSPSolver()
            solution, checks, backtracks, conflicts = solver.solve(problem_or_request)
            if solution is not None:
                assignments = [
                    VariableAssignment(
                        variable=k,
                        room=v.room if isinstance(v, RoomSlotValue) else str(v),
                        slot=v.slot if isinstance(v, RoomSlotValue) else str(v),
                    )
                    for k, v in solution.items()
                ]
                first_node = (
                    solution[list(solution.keys())[0]].campus_node
                    if any(isinstance(v, RoomSlotValue) for v in solution.values())
                    else "AI_Lab"
                )
                return CSPAssignment(
                    found=True,
                    assignments=assignments,
                    room_node=first_node,
                    constraints_checked=checks,
                    backtracks=backtracks,
                    conflicts=[],
                    alternatives=[],
                )
            return CSPAssignment(
                found=False,
                assignments=[],
                room_node="",
                constraints_checked=checks,
                backtracks=backtracks,
                conflicts=conflicts,
                alternatives=[],
            )

        # Handle standard CampusRequest
        request: CampusRequest = problem_or_request
        confirmed = self.booking_repo.list() if self.booking_repo else []

        problem, alt_slots = build_booking_problem(
            request, self.resources, confirmed, self.slot_grid
        )

        solver = CSPSolver()
        solution, checks, backtracks, conflicts = solver.solve(problem)

        if solution is not None and request.request_id in solution:
            val: RoomSlotValue = solution[request.request_id]
            assignment_obj = VariableAssignment(
                variable=request.request_id,
                room=val.room,
                slot=val.slot,
            )

            # Record confirmed booking in repository if present
            if self.booking_repo is not None:
                self.booking_repo.save_booking({
                    "booking_id": f"book_{request.request_id}",
                    "resource_id": val.room,
                    "slot": val.slot,
                    "user_id": request.user_id,
                    "attendees": request.booking.attendees if request.booking else 1,
                })

            return CSPAssignment(
                found=True,
                assignments=[assignment_obj],
                room_node=val.campus_node,
                constraints_checked=checks,
                backtracks=backtracks,
                conflicts=[],
                alternatives=[],
            )

        # No assignment found -> report conflicts and alternative suggestions
        conflict_objs: List[CSPConflict] = []
        if conflicts:
            for c_str in conflicts:
                conflict_objs.append(
                    CSPConflict(
                        constraint="Capacity/Availability",
                        detail=str(c_str),
                    )
                )
        else:
            conflict_objs.append(
                CSPConflict(
                    constraint="DomainEmpty",
                    detail="All candidate rooms are occupied or capacity is insufficient for preferred slots.",
                )
            )

        alt_objs: List[CSPAlternative] = []
        default_room = self.resources[0]["id"] if self.resources else "Lab1"
        for s in alt_slots[:3]:
            alt_objs.append(CSPAlternative(room=default_room, slot=s))

        return CSPAssignment(
            found=False,
            assignments=[],
            room_node="",
            constraints_checked=checks,
            backtracks=backtracks,
            conflicts=conflict_objs,
            alternatives=alt_objs,
        )
