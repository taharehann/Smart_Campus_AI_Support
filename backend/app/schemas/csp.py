"""
CSP scheduling and resource allocation schemas.
Directly implements design.md §7.6.
"""

from typing import List, Dict, Optional, Any
from pydantic import BaseModel, ConfigDict, Field


class VariableAssignment(BaseModel):
    """
    Concrete slot and room assignment for a variable.
    """
    model_config = ConfigDict(extra="forbid")

    variable: str = Field(..., description="Variable name (e.g. 'booking_req_0001')")
    room: str = Field(..., description="Assigned room identifier (e.g. 'Lab1')")
    slot: str = Field(..., description="Assigned timeslot identifier (e.g. 'Mon-10')")


class CSPConflict(BaseModel):
    """
    Detail of a constraint conflict that prevented an assignment.
    """
    model_config = ConfigDict(extra="forbid")

    constraint: str = Field(..., description="Constraint name or identifier")
    detail: str = Field(..., description="Explanation of why this constraint was violated")


class CSPAlternative(BaseModel):
    """
    Alternative suggestion when preferred slots fail.
    """
    model_config = ConfigDict(extra="forbid")

    room: str = Field(..., description="Available alternative room")
    slot: str = Field(..., description="Available alternative slot")


class CSPAssignment(BaseModel):
    """
    Resource allocation assignment produced by CSP Scheduler.
    """
    model_config = ConfigDict(extra="forbid")

    found: bool = Field(..., description="Whether a conflict-free schedule assignment was found")
    assignments: List[VariableAssignment] = Field(default_factory=list, description="Resolved variable assignments")
    room_node: Optional[str] = Field(default=None, description="Mapped campus graph node for assigned room (e.g. 'AI_Lab')")
    constraints_checked: int = Field(default=0, ge=0, description="Count of constraint checks during search")
    backtracks: int = Field(default=0, ge=0, description="Count of backtracks during search")
    conflicts: List[CSPConflict] = Field(default_factory=list, description="List of conflict details if unschedulable")
    alternatives: List[CSPAlternative] = Field(default_factory=list, description="Suggested alternative slots")

