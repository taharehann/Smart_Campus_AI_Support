"""
Final Response Layer module for CampusAI.
Implements ResponseBuilder, status resolution, summary synthesis, and invariant guards.
"""

from app.modules.response.builder import (
    compute_status,
    build_summary,
    build_explanation,
    ResponseBuilder,
)

__all__ = [
    "compute_status",
    "build_summary",
    "build_explanation",
    "ResponseBuilder",
]

