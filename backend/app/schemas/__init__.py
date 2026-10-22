"""
Pydantic contracts and schemas for CampusAI.
All schemas use Pydantic v2 with extra='forbid' validation.
"""

from app.schemas.enums import Role, RequestType, Priority, GraphMode, Status
from app.schemas.common import FieldIssueSchema, ErrorDetail, ErrorEnvelope, ModuleError
from app.schemas.user import User
from app.schemas.request import (
    QueryPayload,
    BookingPayload,
    UrgentPayload,
    RawRequestPayload,
    CampusRequest,
)
from app.schemas.ann import ANNFeatureVector, ANNPrediction
from app.schemas.logic import LogicalValidationResult
from app.schemas.csp import (
    VariableAssignment,
    CSPConflict,
    CSPAlternative,
    CSPAssignment,
)
from app.schemas.navigation import NavigationResult
from app.schemas.response import RoutePlan, FinalResponse

__all__ = [
    "Role",
    "RequestType",
    "Priority",
    "GraphMode",
    "Status",
    "FieldIssueSchema",
    "ErrorDetail",
    "ErrorEnvelope",
    "ModuleError",
    "User",
    "QueryPayload",
    "BookingPayload",
    "UrgentPayload",
    "RawRequestPayload",
    "CampusRequest",
    "ANNFeatureVector",
    "ANNPrediction",
    "LogicalValidationResult",
    "VariableAssignment",
    "CSPConflict",
    "CSPAlternative",
    "CSPAssignment",
    "NavigationResult",
    "RoutePlan",
    "FinalResponse",
]

