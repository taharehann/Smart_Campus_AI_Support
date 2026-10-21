"""
Module Port interfaces (protocols) and PipelineContext for CampusAI.
Allows clean decoupling, dependency inversion, and independent testability.
"""

from typing import Protocol, List, Optional, Any
from dataclasses import dataclass, field
from app.schemas.user import User
from app.schemas.request import RawRequestPayload, CampusRequest
from app.schemas.ann import ANNFeatureVector, ANNPrediction
from app.schemas.logic import LogicalValidationResult
from app.schemas.csp import CSPAssignment
from app.schemas.navigation import NavigationResult
from app.schemas.response import RoutePlan, FinalResponse
from app.schemas.common import ModuleError


@dataclass
class PreprocessResult:
    """
    Result returned by the Input & Preprocessing module.
    """
    request: CampusRequest
    features: Optional[ANNFeatureVector] = None


@dataclass
class PipelineContext:
    """
    Context object carrying state across module execution in the PipelineService.
    """
    request: CampusRequest
    plan: RoutePlan
    prediction: Optional[ANNPrediction] = None
    validation: Optional[LogicalValidationResult] = None
    assignment: Optional[CSPAssignment] = None
    route: Optional[NavigationResult] = None
    errors: List[ModuleError] = field(default_factory=list)
    executed: List[str] = field(default_factory=list)
    skipped: List[str] = field(default_factory=list)
    started_at: float = 0.0
    start_time: float = 0.0

    def __post_init__(self) -> None:
        if not self.start_time and self.started_at:
            self.start_time = self.started_at
        elif not self.started_at and self.start_time:
            self.started_at = self.start_time


class PreprocessingPort(Protocol):
    """Interface for Input & Preprocessing Module"""
    def preprocess(self, raw: RawRequestPayload, user: User) -> PreprocessResult:
        """Process, validate, normalize request and prepare features if required."""
        ...


class RouterPort(Protocol):
    """Interface for Request Router Module"""
    def build_plan(self, request: CampusRequest) -> RoutePlan:
        """Determine module pipeline according to request_type."""
        ...


class ANNPort(Protocol):
    """Interface for ANN Priority Module"""
    def predict_priority(self, features: ANNFeatureVector) -> ANNPrediction:
        """Predict priority class and binary urgency."""
        ...


class LogicPort(Protocol):
    """Interface for Logic / Knowledge Base Module"""
    def validate(self, request: CampusRequest) -> LogicalValidationResult:
        """Evaluate logical eligibility and role-based permissions."""
        ...


class CSPPort(Protocol):
    """Interface for CSP Scheduler Module"""
    def schedule(self, problem: Any) -> CSPAssignment:
        """Solve constraint satisfaction scheduling problem."""
        ...


class SearchPort(Protocol):
    """Interface for Search & Navigation Module"""
    def find_route(self, origin: str, destination: str, graph_mode: str) -> NavigationResult:
        """Compute optimal or hop-minimal campus route."""
        ...


class ResponsePort(Protocol):
    """Interface for Final Response Layer Module"""
    def build_response(self, ctx: PipelineContext) -> FinalResponse:
        """Aggregate module outcomes into unified final response."""
        ...

