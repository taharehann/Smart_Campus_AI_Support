"""
Typed exception hierarchy for the CampusAI platform.
All domain and module errors inherit from CampusAIError with standard error codes.
"""

from typing import List, Optional, Any
from dataclasses import dataclass, field


@dataclass
class FieldIssue:
    """
    Represents a specific validation issue on an input field.
    """
    field: str
    issue: str
    code: str = "INVALID_FIELD"


class CampusAIError(Exception):
    """
    Base exception class for all CampusAI errors.
    """
    code: str = "INTERNAL_ERROR"

    def __init__(self, message: str, code: Optional[str] = None) -> None:
        """
        Purpose : Initialize CampusAIError with message and optional custom code.
        Inputs  : message (str): Human-readable error description; code (str, optional): Machine code.
        Returns : None.
        Raises  : None.
        """
        super().__init__(message)
        if code:
            self.code = code
        self.message = message


class ValidationFailure(CampusAIError):
    """
    Raised when structured request validation fails.
    Carries structured list of FieldIssue items.
    """
    code: str = "VALIDATION_ERROR"

    def __init__(self, issues: List[FieldIssue], message: str = "Validation failed for request payload") -> None:
        """
        Purpose : Initialize ValidationFailure with a collection of field issues.
        Inputs  : issues (list[FieldIssue]): List of detected validation problems.
                  message (str): High-level error message.
        Returns : None.
        Raises  : None.
        """
        super().__init__(message, code=self.code)
        self.issues = issues


class UnauthorizedError(CampusAIError):
    """
    Raised when user identification header (X-User-Id) is missing or invalid.
    """
    code: str = "UNAUTHORIZED"


class ForbiddenError(CampusAIError):
    """
    Raised when an authenticated user does not have role authorization for an action.
    """
    code: str = "FORBIDDEN"


class NotFoundError(CampusAIError):
    """
    Raised when a requested resource, entity, or object is not found.
    """
    code: str = "NOT_FOUND"


class LocationNotFound(NotFoundError):
    """
    Raised when a campus graph node or location identifier is unrecognized.
    """
    code: str = "LOCATION_NOT_FOUND"


class UnknownRequestTypeError(ValidationFailure):
    """
    Raised when request_type does not match one of the five canonical types.
    """
    code: str = "UNKNOWN_REQUEST_TYPE"

    def __init__(self, request_type: str) -> None:
        """
        Purpose : Initialize UnknownRequestTypeError with the unrecognized type.
        Inputs  : request_type (str): Unrecognized request type string.
        Returns : None.
        Raises  : None.
        """
        issue = FieldIssue(field="request_type", issue=f"Unknown request_type '{request_type}'", code=self.code)
        super().__init__(issues=[issue], message=f"Unknown request_type: {request_type}")


class InvalidPlanError(CampusAIError):
    """
    Raised when router plan violates architectural invariants.
    """
    code: str = "INVALID_PLAN"


class ANNPredictionError(CampusAIError):
    """
    Raised when ANN inference encounters shape mismatch, NaNs, or calculation failure.
    """
    code: str = "ANN_PREDICTION_ERROR"


class ANNUnavailableError(ANNPredictionError):
    """
    Raised when ANN model weights or artifacts are not trained/loaded.
    """
    code: str = "ANN_UNAVAILABLE"


class LogicError(CampusAIError):
    """
    Raised when knowledge base parsing or logical unification suffers structural failure.
    """
    code: str = "LOGIC_ERROR"


class CSPConfigError(CampusAIError):
    """
    Raised when CSP variable or constraint configuration is invalid.
    """
    code: str = "CSP_CONFIG_ERROR"


class CSPTimeout(CampusAIError):
    """
    Raised when CSP solver exceeds step or time budget.
    """
    code: str = "CSP_TIMEOUT"

