"""
Final response schemas and route plan data structures.
Directly implements design.md §7.8.
"""

from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.enums import RequestType, Status
from app.schemas.common import ModuleError
from app.schemas.ann import ANNPrediction
from app.schemas.logic import LogicalValidationResult
from app.schemas.csp import CSPAssignment
from app.schemas.navigation import NavigationResult


class RoutePlan(BaseModel):
    """
    Module execution plan determined by Request Router.
    """
    model_config = ConfigDict(extra="forbid")

    steps: List[str] = Field(..., description="Ordered list of module names to execute")
    gatekeepers: List[str] = Field(default_factory=list, description="Modules that can halt pipeline execution on denial")


class FinalResponse(BaseModel):
    """
    Unified end-to-end response produced by Final Response Layer.
    Only contains results from modules that actually ran.
    """
    model_config = ConfigDict(extra="forbid")

    request_id: str = Field(..., description="Unique request tracking identifier")
    request_type: RequestType = Field(..., description="Canonical request type handled")
    status: Status = Field(..., description="Overall status: completed, rejected, triaged, unschedulable, partial, failed")
    summary: str = Field(..., description="Concise human-readable synthesis of all module outcomes")
    pipeline_executed: List[str] = Field(..., description="Names of modules that were executed")
    pipeline_skipped: List[str] = Field(default_factory=list, description="Names of modules that were skipped")
    priority: Optional[ANNPrediction] = Field(default=None, description="ANN priority output (if ANN ran)")
    validation: Optional[LogicalValidationResult] = Field(default=None, description="Logic/KB result (if Logic ran)")
    assignment: Optional[CSPAssignment] = Field(default=None, description="CSP scheduling result (if CSP ran)")
    route: Optional[NavigationResult] = Field(default=None, description="Route result (if Search ran)")
    explanation: str = Field(..., description="Detailed explanation including proof trace, assignment, or conflict reason")
    errors: List[ModuleError] = Field(default_factory=list, description="Any non-fatal module errors encountered")
    processing_ms: float = Field(default=0.0, ge=0.0, description="Total pipeline processing time in milliseconds")

