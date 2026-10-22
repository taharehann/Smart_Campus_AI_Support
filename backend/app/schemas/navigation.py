"""
Search and Navigation schemas.
Directly implements design.md §7.7.
"""

from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class NavigationResult(BaseModel):
    """
    Campus navigation route produced by Search & Navigation module.
    """
    model_config = ConfigDict(extra="forbid")

    found: bool = Field(..., description="Whether a path between origin and destination was found")
    algorithm_used: str = Field(..., description="Algorithm executed: 'BFS', 'A*', or 'UCS'")
    reason: str = Field(..., description="Justification for algorithm selection per system policy")
    path: List[str] = Field(default_factory=list, description="Ordered list of campus node identifiers along route")
    total_cost: float = Field(default=0.0, ge=0.0, description="Total weighted path cost (or hop count for BFS)")
    hops: int = Field(default=0, ge=0, description="Number of hops / edges in the path")
    nodes_expanded: int = Field(default=0, ge=0, description="Count of search nodes expanded during graph traversal")
    coordinates: List[List[float]] = Field(
        default_factory=list,
        description="List of [x, y] coordinates for path nodes to draw on campus map"
    )

