"""
Request Router module for CampusAI.
Provides declarative control-flow routing and invariant verification.
"""

from app.modules.router.router import RequestRouter, validate_plan, validate_all_pipelines_at_startup
from app.modules.router.pipelines import PIPELINES, GATEKEEPERS

__all__ = [
    "RequestRouter",
    "validate_plan",
    "validate_all_pipelines_at_startup",
    "PIPELINES",
    "GATEKEEPERS",
]

