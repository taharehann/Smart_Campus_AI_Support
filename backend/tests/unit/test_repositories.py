"""Regression tests for text-backed history and confirmed booking repositories."""

from app.api.routes.ai_services import get_insights_summary
from app.api.routes.requests import get_request_history
from app.schemas.enums import RequestType, Status
from app.schemas.response import FinalResponse
from app.services.booking_repository import BookingRepository
from app.services.history_repository import HistoryRepository


def make_response(request_id: str, request_type: RequestType, status: Status) -> FinalResponse:
    """Create a minimal final response for repository and analytics checks."""
    return FinalResponse(
        request_id=request_id,
        request_type=request_type,
        status=status,
        summary=f"{request_id} processed",
        pipeline_executed=["search"],
        pipeline_skipped=[],
        explanation="Test response",
        processing_ms=2.5,
    )


def test_recent_history_drives_request_and_insights_endpoints(tmp_path):
    """Ensure API helpers read saved history in newest-first order and aggregate it."""
    repo = HistoryRepository(str(tmp_path / "history.json"))
    repo.save(make_response("req_old", RequestType.NAVIGATION_ONLY, Status.COMPLETED))
    repo.save(make_response("req_new", RequestType.URGENT_SERVICE_REQUEST, Status.TRIAGED))
    legacy_bad_latency = make_response("req_legacy", RequestType.NAVIGATION_ONLY, Status.COMPLETED)
    legacy_bad_latency.processing_ms = 1_795_539_766_077.74
    repo.save(legacy_bad_latency)

    assert [item.request_id for item in get_request_history(limit=1, history_repo=repo)] == ["req_legacy"]
    summary = get_insights_summary(history_repo=repo)
    assert summary["total_requests"] == 3
    assert summary["average_processing_ms"] == 2.5
    assert summary["by_status"] == {"completed": 2, "triaged": 1}
    assert summary["by_request_type"]["Urgent_Service_Request"] == 1


def test_confirmed_bookings_persist_as_json_text_and_reload(tmp_path):
    """Ensure a booking survives repository recreation without a database."""
    snapshot = tmp_path / "bookings.json"
    repo = BookingRepository(snapshot_path=str(snapshot))
    repo.save_booking({
        "booking_id": "book_test_001",
        "resource_id": "Lab1",
        "slot": "Tue-10",
        "user_id": "u_khan",
        "attendees": 12,
    })

    reloaded = BookingRepository(snapshot_path=str(snapshot))
    booking = reloaded.get("book_test_001")
    assert booking is not None
    assert booking.resource_id == "Lab1"
    assert booking.slot == "Tue-10"
    assert snapshot.read_text(encoding="utf-8").startswith("[")
