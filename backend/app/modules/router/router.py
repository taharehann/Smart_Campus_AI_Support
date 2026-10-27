"""
Request Router module implementation for CampusAI.
Reads request_type and maps it to an ordered module plan with gatekeeper designations.
Validates architectural invariants and performs boot-time self-checks (design.md §5.4, §6.2).
"""

from typing import List, Set
from app.core.exceptions import InvalidPlanError, UnknownRequestTypeError
from app.core.ports import RouterPort
from app.schemas.enums import RequestType
from app.schemas.request import CampusRequest
from app.schemas.response import RoutePlan
from app.modules.router.pipelines import PIPELINES, GATEKEEPERS, ALL_AI_MODULES


def validate_plan(plan: RoutePlan, request_type: RequestType) -> None:
    """
    Purpose : Verify architectural invariants for a generated RoutePlan.
    Inputs  : plan (RoutePlan): Generated plan; request_type (RequestType): Request type.
    Returns : None.
    Raises  : InvalidPlanError if any architectural invariant is violated.
    """
    steps = plan.steps

    # Invariant 1: No module outside approved AI modules
    for step in steps:
        if step not in ALL_AI_MODULES:
            raise InvalidPlanError(f"RoutePlan contains unauthorized module '{step}'.")

    # Invariant 2: CSP must never be scheduled without or before Logic / KB
    if "csp" in steps:
        if "logic_kb" not in steps:
            raise InvalidPlanError("Architectural violation: CSP cannot be planned without logic_kb validation.")
        if steps.index("logic_kb") > steps.index("csp"):
            raise InvalidPlanError("Architectural violation: logic_kb must strictly precede csp in module plan.")

    # Invariant 3: Navigation_Only executes only Search
    if request_type == RequestType.NAVIGATION_ONLY:
        if steps != ["search"]:
            raise InvalidPlanError(f"Navigation_Only must plan ['search'] only, got {steps}.")

    # Invariant 4: Eligibility_Check executes only Logic/KB
    if request_type == RequestType.ELIGIBILITY_CHECK:
        if steps != ["logic_kb"]:
            raise InvalidPlanError(f"Eligibility_Check must plan ['logic_kb'] only, got {steps}.")

    # Invariant 5: Booking_or_Scheduling executes Logic/KB then CSP
    if request_type == RequestType.BOOKING_OR_SCHEDULING:
        if steps != ["logic_kb", "csp"]:
            raise InvalidPlanError(f"Booking_or_Scheduling must plan ['logic_kb', 'csp'], got {steps}.")

    # Invariant 6: Urgent_Service_Request executes ANN only
    if request_type == RequestType.URGENT_SERVICE_REQUEST:
        if steps != ["ann"]:
            raise InvalidPlanError(f"Urgent_Service_Request must plan ['ann'] only, got {steps}.")

    # Invariant 7: Full_Service_Request executes ANN -> Logic/KB -> CSP -> Search
    if request_type == RequestType.FULL_SERVICE_REQUEST:
        if steps != ["ann", "logic_kb", "csp", "search"]:
            raise InvalidPlanError(f"Full_Service_Request must plan ['ann', 'logic_kb', 'csp', 'search'], got {steps}.")


def validate_all_pipelines_at_startup() -> None:
    """
    Purpose : Boot-time self-check asserting all canonical pipelines satisfy architectural invariants.
    Inputs  : None.
    Returns : None.
    Raises  : InvalidPlanError if any canonical pipeline violates invariants.
    """
    for req_type in RequestType:
        if req_type not in PIPELINES:
            raise InvalidPlanError(f"Missing pipeline registration for canonical request type '{req_type}'.")
        steps = list(PIPELINES[req_type])
        gatekeepers = [m for m in steps if m in GATEKEEPERS]
        plan = RoutePlan(steps=steps, gatekeepers=gatekeepers)
        validate_plan(plan, req_type)


class RequestRouter(RouterPort):
    """
    Standard implementation of RequestRouter Port.
    """
    def build_plan(self, request: CampusRequest) -> RoutePlan:
        """
        Purpose : Generate ordered RoutePlan with gatekeeper flags based on request_type.
        Inputs  : request (CampusRequest): Validated campus request object.
        Returns : RoutePlan with ordered module names and gatekeepers.
        Raises  : UnknownRequestTypeError if request_type is unrecognized.
                  InvalidPlanError if plan violates architectural invariants.
        """
        req_type = request.request_type
        if req_type not in PIPELINES:
            raise UnknownRequestTypeError(str(req_type))

        steps = list(PIPELINES[req_type])
        gatekeepers = [m for m in steps if m in GATEKEEPERS]

        plan = RoutePlan(steps=steps, gatekeepers=gatekeepers)
        validate_plan(plan, req_type)
        return plan

