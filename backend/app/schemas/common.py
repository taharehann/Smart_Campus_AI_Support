"""
Common schema types, error wrappers, and shared models across CampusAI.
Implements error envelope from design.md §7.9.
"""

from typing import List, Optional, Any
from pydantic import BaseModel, ConfigDict, Field


class FieldIssueSchema(BaseModel):
    """
    Validation issue on a specific field.
    """
    model_config = ConfigDict(extra="forbid")

    field: str = Field(..., description="Name of the invalid field")
    issue: str = Field(..., description="Explanation of why the field is invalid")
    code: Optional[str] = Field(default="INVALID_FIELD", description="Machine error code")


class ErrorDetail(BaseModel):
    """
    Standard error envelope body.
    """
    model_config = ConfigDict(extra="forbid")

    code: str = Field(..., description="High-level machine-readable error code")
    message: str = Field(..., description="Human-readable description of error")
    details: Optional[List[FieldIssueSchema]] = Field(default=None, description="Optional field-level issues")


class ErrorEnvelope(BaseModel):
    """
    Top-level standard error response envelope for all non-2xx HTTP responses.
    """
    model_config = ConfigDict(extra="forbid")

    error: ErrorDetail


class ModuleError(BaseModel):
    """
    Non-fatal module execution error captured during pipeline execution.
    """
    model_config = ConfigDict(extra="forbid")

    module: str = Field(..., description="Module identifier (e.g., 'ann', 'search')")
    code: str = Field(..., description="Error code")
    message: str = Field(..., description="Human-readable error explanation")

