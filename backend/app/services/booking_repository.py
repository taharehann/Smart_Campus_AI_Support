"""
Booking repository for CampusAI.
Maintains confirmed reservations, checks room/slot availability, and supports snapshots.
"""

import json
from pathlib import Path
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, ConfigDict, Field


class ConfirmedBooking(BaseModel):
    """
    Confirmed room and slot reservation.
    """
    model_config = ConfigDict(extra="forbid")

    booking_id: str = Field(..., description="Unique booking tracking ID")
    resource_id: str = Field(..., description="ID of reserved resource, e.g. 'Lab1'")
    slot: str = Field(..., description="Time slot ID, e.g. 'Mon-10'")
    user_id: str = Field(..., description="ID of booking owner")
    attendees: int = Field(default=1, ge=1, description="Number of expected attendees")
    confirmed_at: str = Field(..., description="ISO timestamp of confirmation")


class BookingRepository:
    """Booking store initialized from seed data and persisted to a JSON text snapshot."""
    def __init__(self, seed_path: Optional[str] = None, snapshot_path: Optional[str] = None) -> None:
        """
        Purpose : Initialize booking repository and optionally load initial bookings.
        Inputs  : seed_path (str, optional): Path to initial bookings_seed.json;
                  snapshot_path (str, optional): Path for confirmed booking persistence.
        Returns : None.
        Raises  : None.
        """
        self._bookings: Dict[str, ConfirmedBooking] = {}
        self._snapshot_path = snapshot_path
        if seed_path and Path(seed_path).exists():
            self.load_seed(seed_path)
        if snapshot_path and Path(snapshot_path).exists():
            self.load_seed(snapshot_path)

    def load_seed(self, path: str) -> None:
        """
        Purpose : Load initial confirmed bookings from JSON seed file.
        Inputs  : path (str): File path.
        Returns : None.
        Raises  : Exception if JSON invalid.
        """
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            for item in data:
                b = ConfirmedBooking(**item)
                self._bookings[b.booking_id] = b

    def save(self, booking: ConfirmedBooking) -> None:
        """
        Purpose : Save a newly confirmed booking.
        Inputs  : booking (ConfirmedBooking): Validated booking object.
        Returns : None.
        Raises  : None.
        """
        self._bookings[booking.booking_id] = booking
        self._write_snapshot()

    def save_booking(self, data: Dict[str, Any] | ConfirmedBooking) -> None:
        """
        Purpose : Save a newly confirmed booking, converting dict if necessary.
        Inputs  : data: Dict or ConfirmedBooking.
        Returns : None.
        Raises  : None.
        """
        if isinstance(data, dict):
            payload = dict(data)
            if "confirmed_at" not in payload:
                payload["confirmed_at"] = datetime.now(timezone.utc).isoformat()
            booking = ConfirmedBooking(**payload)
        else:
            booking = data
        self.save(booking)

    def _write_snapshot(self) -> None:
        """Persist current confirmed bookings as readable JSON text."""
        if not self._snapshot_path:
            return
        path = Path(self._snapshot_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = path.with_suffix(path.suffix + ".tmp")
        temporary_path.write_text(
            json.dumps([booking.model_dump() for booking in self._bookings.values()], indent=2),
            encoding="utf-8",
        )
        temporary_path.replace(path)

    def get(self, booking_id: str) -> Optional[ConfirmedBooking]:
        """
        Purpose : Retrieve a single booking by ID.
        Inputs  : booking_id (str): ID of booking.
        Returns : ConfirmedBooking or None.
        Raises  : None.
        """
        return self._bookings.get(booking_id)

    def list(self, room: Optional[str] = None, slot: Optional[str] = None, user_id: Optional[str] = None) -> List[ConfirmedBooking]:
        """
        Purpose : Query confirmed bookings filtered by room, slot, or owner.
        Inputs  : room (str, optional): Filter by room; slot (str, optional): Filter by slot; user_id (str, optional): Filter by user.
        Returns : Filtered list of ConfirmedBooking items.
        Raises  : None.
        """
        res = list(self._bookings.values())
        if room:
            res = [b for b in res if b.resource_id == room]
        if slot:
            res = [b for b in res if b.slot == slot]
        if user_id:
            res = [b for b in res if b.user_id == user_id]
        return res

    list_all = list

    def is_slot_occupied(self, resource_id: str, slot: str) -> bool:
        """
        Purpose : Check if a particular room is already booked at a given slot.
        Inputs  : resource_id (str): Room ID; slot (str): Slot ID.
        Returns : bool (True if occupied, False if free).
        Raises  : None.
        """
        return any(b.resource_id == resource_id and b.slot == slot for b in self._bookings.values())

    def get_occupied_slots(self, resource_id: Optional[str] = None) -> List[str]:
        """
        Purpose : Return list of all occupied slot IDs, optionally filtered by room.
        Inputs  : resource_id (str, optional): Target resource.
        Returns : List of slot strings.
        Raises  : None.
        """
        if resource_id:
            return [b.slot for b in self._bookings.values() if b.resource_id == resource_id]
        return [b.slot for b in self._bookings.values()]

