"""
Request history repository for CampusAI.
Stores FinalResponse records and provides filtering for the history page and dashboard.
"""

import json
from pathlib import Path
from typing import List, Optional, Dict
from app.schemas.response import FinalResponse
from app.schemas.enums import RequestType, Status


class HistoryRepository:
    """
    In-memory request history store with optional JSON snapshot persistence.
    """
    def __init__(self, snapshot_path: Optional[str] = None) -> None:
        """
        Purpose : Initialize history repository and optionally load historical snapshots.
        Inputs  : snapshot_path (str, optional): Path to history.json snapshot file.
        Returns : None.
        Raises  : None.
        """
        self._history: Dict[str, FinalResponse] = {}
        self._snapshot_path = snapshot_path
        if snapshot_path and Path(snapshot_path).exists():
            self.load_snapshot(snapshot_path)

    def load_snapshot(self, path: str) -> None:
        """
        Purpose : Load historical requests from JSON snapshot.
        Inputs  : path (str): Path to snapshot file.
        Returns : None.
        Raises  : None.
        """
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data:
                    resp = FinalResponse(**item)
                    self._history[resp.request_id] = resp
        except Exception:
            pass

    def save(self, response: FinalResponse) -> None:
        """
        Purpose : Record a newly completed or rejected request response.
        Inputs  : response (FinalResponse): Pipeline output object.
        Returns : None.
        Raises  : None.
        """
        self._history[response.request_id] = response
        if self._snapshot_path:
            self._write_snapshot()

    def _write_snapshot(self) -> None:
        """
        Purpose : Persist current history map to JSON snapshot file.
        Inputs  : None.
        Returns : None.
        Raises  : None.
        """
        try:
            path = Path(self._snapshot_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump([r.model_dump() for r in self._history.values()], f, indent=2, default=str)
        except Exception:
            pass

    def get(self, request_id: str) -> Optional[FinalResponse]:
        """
        Purpose : Look up single response by request_id.
        Inputs  : request_id (str): Unique request identifier.
        Returns : FinalResponse if found, else None.
        Raises  : None.
        """
        return self._history.get(request_id)

    def list(
        self,
        request_type: Optional[RequestType] = None,
        status: Optional[Status] = None,
        limit: int = 50
    ) -> List[FinalResponse]:
        """
        Purpose : Return list of requests filtered by type, status, and sorted newest first.
        Inputs  : request_type (RequestType, optional): Filter by type; status (Status, optional): Filter by status; limit (int): Max records.
        Returns : List[FinalResponse].
        Raises  : None.
        """
        items = list(self._history.values())
        if request_type:
            items = [r for r in items if r.request_type == request_type]
        if status:
            items = [r for r in items if r.status == status]
        return items[-limit:][::-1]

    def list_recent(self, limit: int = 50) -> List[FinalResponse]:
        """Return the newest history records first for API and analytics consumers."""
        return self.list(limit=limit)

