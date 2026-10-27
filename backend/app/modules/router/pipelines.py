"""
Declarative pipeline definitions and gatekeeper sets for CampusAI Request Router.
Directly implements design.md §5.3.
"""

from typing import Dict, Tuple, Set
from app.schemas.enums import RequestType

# Ordered module sequences for all five canonical request types
PIPELINES: Dict[RequestType, Tuple[str, ...]] = {
    RequestType.NAVIGATION_ONLY: ("search",),
    RequestType.ELIGIBILITY_CHECK: ("logic_kb",),
    RequestType.BOOKING_OR_SCHEDULING: ("logic_kb", "csp"),
    RequestType.URGENT_SERVICE_REQUEST: ("ann",),
    RequestType.FULL_SERVICE_REQUEST: ("ann", "logic_kb", "csp", "search"),
}

# Modules that act as pipeline gatekeepers (denial stops subsequent downstream modules)
GATEKEEPERS: Set[str] = {"logic_kb"}

# Universe of valid AI processing modules
ALL_AI_MODULES: Set[str] = {"ann", "logic_kb", "csp", "search"}

