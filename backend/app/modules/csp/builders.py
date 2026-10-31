"""
CSP problem builder from CampusRequests and campus resource inventory.
Translates user requirements into room-slot domains and availability constraints (design.md §6.5, CSP-009).
"""

from typing import List, Dict, Any, Tuple, Set
from app.schemas.request import CampusRequest
from app.modules.csp.variables import CSPVariable, CSPProblem, RoomSlotValue
from app.modules.csp.constraints import CapacityConstraint, AvailabilityConstraint


def build_booking_problem(
    request: CampusRequest,
    resources_data: List[Dict[str, Any]],
    confirmed_bookings: List[Dict[str, Any]],
    all_slots: List[str],
) -> Tuple[CSPProblem, List[str]]:
    """
    Purpose : Formulate a CSP booking problem from an inbound CampusRequest and resource catalog.
    Inputs  : request (CampusRequest): Validated booking request;
              resources_data (list): List of campus resource dicts (Lab1, ExamRoom1, etc.);
              confirmed_bookings (list): Existing active bookings;
              all_slots (list): Master slot grid.
    Returns : tuple: (CSPProblem: Formulated problem, alternative_slots: list of candidate slots).
    Raises  : None.
    """
    booking = request.booking
    raw_type = (booking.resource_type.lower() if booking and booking.resource_type else "lab").strip()

    # Map colloquial synonyms to canonical catalog types ('room', 'lab', 'hall')
    if raw_type in {"classroom", "room", "lecture_room", "class"}:
        req_type = "room"
    elif raw_type in {"lab", "computer_lab", "computing_lab", "laboratory"}:
        req_type = "lab"
    elif raw_type in {"hall", "seminar", "seminar_hall", "seminar_room", "auditorium"}:
        req_type = "hall"
    else:
        req_type = raw_type

    req_id = booking.resource_id if (booking and booking.resource_id) else None
    attendees = booking.attendees if booking else 1
    preferred_slots = booking.preferred_slots if (booking and booking.preferred_slots) else all_slots[:4]

    # 1. Filter eligible resources by type and capacity
    eligible_resources = []
    for r in resources_data:
        if req_id and r["id"] == req_id:
            eligible_resources.append(r)
        elif r["type"].lower() == req_type:
            eligible_resources.append(r)

    # 2. Build domain of RoomSlotValue choices
    domain: List[RoomSlotValue] = []
    for res in eligible_resources:
        for slot in preferred_slots:
            domain.append(
                RoomSlotValue(
                    room=res["id"],
                    slot=slot,
                    capacity=int(res["capacity"]),
                    campus_node=res["campus_node"],
                )
            )

    # 3. Create CSP Variable for this booking
    var_name = request.request_id
    problem = CSPProblem()
    problem.add_variable(CSPVariable(name=var_name, domain=domain))

    # 4. Add constraints: Capacity and Availability
    reserved_pairs: Set[Tuple[str, str]] = {
        (
            b.resource_id if hasattr(b, "resource_id") else b.get("resource_id", ""),
            b.slot if hasattr(b, "slot") else b.get("slot", ""),
        )
        for b in confirmed_bookings
    }

    problem.add_constraint(CapacityConstraint(var_name, required_attendees=attendees))
    problem.add_constraint(AvailabilityConstraint(var_name, reserved_pairs=reserved_pairs))

    # Calculate alternative slots (slots outside preferred that have open capacity)
    alt_slots = [s for s in all_slots if s not in preferred_slots]

    return problem, alt_slots
