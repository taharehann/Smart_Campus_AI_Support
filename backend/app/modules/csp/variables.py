"""
CSP variable, domain value, and problem formulation dataclasses.
Implements foundational structures for constraint satisfaction problems (design.md §6.5, CSP-001).
"""

from dataclasses import dataclass, field
from typing import List, Any, Dict, Optional


@dataclass(frozen=True)
class RoomSlotValue:
    """Domain value for campus room/slot booking."""
    room: str
    slot: str
    capacity: int
    campus_node: str

    def __repr__(self) -> str:
        return f"{self.room}@{self.slot}"


@dataclass
class CSPVariable:
    """Variable in a constraint satisfaction problem with its allowable domain."""
    name: str
    domain: List[Any]

    def __repr__(self) -> str:
        return f"Var({self.name}, domain_size={len(self.domain)})"


@dataclass
class CSPProblem:
    """Complete CSP problem formulation consisting of variables and constraints."""
    variables: Dict[str, CSPVariable] = field(default_factory=dict)
    constraints: List[Any] = field(default_factory=list)

    def add_variable(self, variable: CSPVariable) -> None:
        """Add a variable to the problem."""
        self.variables[variable.name] = variable

    def add_constraint(self, constraint: Any) -> None:
        """Add a constraint to the problem."""
        self.constraints.append(constraint)

