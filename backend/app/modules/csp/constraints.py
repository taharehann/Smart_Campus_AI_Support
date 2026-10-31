"""
Constraint definitions for campus booking and benchmark presentation scheduling.
Supports binary not-equal, precedence, capacity, availability, and double-booking checks (design.md §6.5, CSP-002).
"""

from abc import ABC, abstractmethod
from typing import Tuple, Dict, Any, Set
from app.modules.csp.variables import RoomSlotValue


class Constraint(ABC):
    """Abstract base class for CSP constraints."""

    def __init__(self, scope: Tuple[str, ...], name: str, description: str) -> None:
        """
        Purpose : Initialize constraint with its variable scope and description.
        Inputs  : scope (tuple of str): Variable names constrained; name (str): Identifier; description (str): Details.
        Returns : None.
        Raises  : None.
        """
        self.scope = scope
        self.name = name
        self.description = description

    @abstractmethod
    def is_satisfied(self, assignment: Dict[str, Any]) -> bool:
        """
        Purpose : Evaluate whether the constraint holds given the current partial or full assignment.
        Inputs  : assignment (dict): Map of variable names to assigned domain values.
        Returns : bool: True if constraint is satisfied or not all variables in scope are assigned yet.
        Raises  : None.
        """
        pass


class BinaryNotEqualConstraint(Constraint):
    """C1 / Graph coloring constraint: two variables must take distinct values."""

    def __init__(self, var1: str, var2: str, name: str = "≠", description: str = "Variables cannot share value") -> None:
        super().__init__(scope=(var1, var2), name=name, description=description)

    def is_satisfied(self, assignment: Dict[str, Any]) -> bool:
        v1, v2 = self.scope
        if v1 not in assignment or v2 not in assignment:
            return True
        val1 = assignment[v1]
        val2 = assignment[v2]

        # If domain values are RoomSlotValue objects, compare slots
        slot1 = val1.slot if isinstance(val1, RoomSlotValue) else val1
        slot2 = val2.slot if isinstance(val2, RoomSlotValue) else val2

        return slot1 != slot2


class PrecedenceConstraint(Constraint):
    """C5 Precedence constraint: slot(var_before) < slot(var_after)."""

    def __init__(self, var_before: str, var_after: str, name: str = "Precedence", description: str = "Before < After") -> None:
        super().__init__(scope=(var_before, var_after), name=name, description=description)

    def is_satisfied(self, assignment: Dict[str, Any]) -> bool:
        v_before, v_after = self.scope
        if v_before not in assignment or v_after not in assignment:
            return True
        val_b = assignment[v_before]
        val_a = assignment[v_after]

        slot_b = val_b.slot if isinstance(val_b, RoomSlotValue) else str(val_b)
        slot_a = val_a.slot if isinstance(val_a, RoomSlotValue) else str(val_a)

        return slot_b < slot_a


class NoDoubleBookingConstraint(Constraint):
    """C1: Two bookings cannot occupy the exact same (room, slot) pair."""

    def __init__(self, var1: str, var2: str, name: str = "NoDoubleBooking") -> None:
        super().__init__(scope=(var1, var2), name=name, description="Same room cannot be double-booked in same slot")

    def is_satisfied(self, assignment: Dict[str, Any]) -> bool:
        v1, v2 = self.scope
        if v1 not in assignment or v2 not in assignment:
            return True
        val1 = assignment[v1]
        val2 = assignment[v2]

        if isinstance(val1, RoomSlotValue) and isinstance(val2, RoomSlotValue):
            if val1.slot == val2.slot:
                return val1.room != val2.room
        return True


class CapacityConstraint(Constraint):
    """C2: Room capacity must be greater than or equal to required attendees."""

    def __init__(self, var: str, required_attendees: int) -> None:
        super().__init__(
            scope=(var,),
            name="Capacity",
            description=f"Room capacity must be >= {required_attendees}",
        )
        self.required_attendees = required_attendees

    def is_satisfied(self, assignment: Dict[str, Any]) -> bool:
        v = self.scope[0]
        if v not in assignment:
            return True
        val = assignment[v]
        if isinstance(val, RoomSlotValue):
            return val.capacity >= self.required_attendees
        return True


class AvailabilityConstraint(Constraint):
    """C3: Slot must not already be occupied by a confirmed existing booking."""

    def __init__(self, var: str, reserved_pairs: Set[Tuple[str, str]]) -> None:
        super().__init__(
            scope=(var,),
            name="Availability",
            description="Room must not be previously confirmed in this slot",
        )
        self.reserved_pairs = reserved_pairs

    def is_satisfied(self, assignment: Dict[str, Any]) -> bool:
        v = self.scope[0]
        if v not in assignment:
            return True
        val = assignment[v]
        if isinstance(val, RoomSlotValue):
            return (val.room, val.slot) not in self.reserved_pairs
        return True

