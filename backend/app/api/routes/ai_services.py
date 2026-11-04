"""
Dedicated auxiliary AI and service endpoints for CampusAI.
Implements endpoints 7, 13, 14, 15, 16 from design.md §8:
- GET /api/bookings
- GET /api/kb
- GET /api/ann/metrics
- GET /api/insights/summary
- GET /api/csp/demo/exam-groups
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, Query, status, HTTPException
from app.core.config import settings
from app.schemas.user import User
from app.services.booking_repository import BookingRepository, ConfirmedBooking
from app.services.history_repository import HistoryRepository
from app.api.deps import get_current_user, get_booking_repository, get_history_repository
from app.modules.csp.demo_exam_groups import solve_canonical_g1_g6

router = APIRouter(tags=["AI Modules & Resources"])

# Pipeline work is local and synchronous; values above one minute indicate
# invalid legacy timing data (formerly caused by mixing clock sources).
MAX_VALID_PROCESSING_MS = 60_000.0


# Endpoint 7: GET /api/bookings
@router.get(
    "/bookings",
    response_model=List[ConfirmedBooking],
    summary="List confirmed bookings",
    description="Retrieve confirmed room/resource bookings with optional room or slot filters.",
)
def list_bookings(
    room: Optional[str] = Query(default=None, description="Filter by resource ID, e.g. 'Lab1'"),
    slot: Optional[str] = Query(default=None, description="Filter by slot, e.g. 'Mon-10'"),
    booking_repo: BookingRepository = Depends(get_booking_repository),
) -> List[ConfirmedBooking]:
    """Retrieve list of confirmed room and slot reservations."""
    return booking_repo.list(room=room, slot=slot)


# Endpoint 13: GET /api/kb
@router.get(
    "/kb",
    summary="Knowledge Base facts and rules",
    description="Retrieve First-Order Logic facts and rules loaded in the authoritative KB engine.",
)
def get_knowledge_base() -> Dict[str, Any]:
    """Return raw facts and rules loaded in the Knowledge Base."""
    kb_path = Path(settings.DATA_DIR) / "kb_facts_rules.json"
    if not kb_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge base file not found.",
        )
    with open(kb_path, "r", encoding="utf-8") as f:
        return json.load(f)


# Endpoint 14: GET /api/ann/metrics
@router.get(
    "/ann/metrics",
    summary="ANN model evaluation metrics",
    description="Retrieve training history, test evaluation, per-class metrics, and confusion matrix for Perceptron and MLP.",
)
def get_ann_metrics() -> Dict[str, Any]:
    """Return evaluation metrics comparing Perceptron baseline and 7-4-3-4 MLP."""
    metrics_path = Path(settings.DATA_DIR) / "ann" / "metrics.json"
    metadata_path = Path(settings.DATA_DIR) / "ann" / "metadata.json"

    if not metrics_path.exists():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ANN metrics not found. Model training must be executed first.",
        )

    with open(metrics_path, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    metadata = {}
    if metadata_path.exists():
        with open(metadata_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)

    return {
        "metadata": metadata,
        "metrics": metrics,
    }


# Endpoint 15: GET /api/insights/summary
@router.get(
    "/insights/summary",
    summary="System insights & analytics summary",
    description="Aggregate statistics of processed campus requests across types, priorities, and outcomes.",
)
def get_insights_summary(
    history_repo: HistoryRepository = Depends(get_history_repository),
) -> Dict[str, Any]:
    """Aggregate statistics across historical requests."""
    records = history_repo.list_recent(limit=500)
    total = len(records)

    by_status: Dict[str, int] = {}
    by_type: Dict[str, int] = {}
    by_priority: Dict[str, int] = {}
    total_latency = 0.0
    valid_latency_count = 0

    for r in records:
        st = r.status.value if hasattr(r.status, "value") else str(r.status)
        by_status[st] = by_status.get(st, 0) + 1

        rt = r.request_type.value if hasattr(r.request_type, "value") else str(r.request_type)
        by_type[rt] = by_type.get(rt, 0) + 1

        if r.priority:
            pr = r.priority.priority.value if hasattr(r.priority.priority, "value") else str(r.priority.priority)
            by_priority[pr] = by_priority.get(pr, 0) + 1

        if 0.0 <= r.processing_ms <= MAX_VALID_PROCESSING_MS:
            total_latency += r.processing_ms
            valid_latency_count += 1

    avg_ms = round(total_latency / valid_latency_count, 2) if valid_latency_count else 0.0

    return {
        "total_requests": total,
        "average_processing_ms": avg_ms,
        "by_status": by_status,
        "by_request_type": by_type,
        "by_priority": by_priority,
    }


# Endpoint 16: GET /api/csp/demo/exam-groups
@router.get(
    "/csp/demo/exam-groups",
    summary="Solve canonical G1–G6 presentation CSP benchmark",
    description="Executes the official specification benchmark problem using pure Backtracking with MRV, LCV, and Forward Checking.",
)
def run_canonical_csp_demo() -> Dict[str, Any]:
    """Solve the canonical presentation scheduling problem from the PDF specification figure."""
    try:
        solution, checks, backtracks = solve_canonical_g1_g6()
        return {
            "scenario": "Canonical G1–G6 Presentation Scheduling Benchmark",
            "found": True,
            "assignment": solution,
            "constraints_checked": checks,
            "backtracks": backtracks,
            "heuristics_used": ["MRV (Minimum Remaining Values)", "Degree Tie-breaking", "LCV", "Forward Checking"],
        }
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"CSP solver error: {str(exc)}",
        )

