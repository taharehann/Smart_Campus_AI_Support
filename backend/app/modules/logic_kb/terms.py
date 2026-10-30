"""
First-Order Logic term, atom, and rule representations for Horn-clause inference.
Implements Var, Const, Atom, Rule dataclasses and text parser (design.md §6.4, LOGIC-001, LOGIC-002).
"""

from dataclasses import dataclass
from typing import Tuple, Union, Dict
import re
from app.core.exceptions import LogicError


@dataclass(frozen=True)
class Var:
    """Logical variable (e.g., x, c, r). By convention, starts with lowercase."""
    name: str

    def __repr__(self) -> str:
        return self.name


@dataclass(frozen=True)
class Const:
    """Logical ground constant (e.g., Ali, AI, Lab1, staff)."""
    name: str

    def __repr__(self) -> str:
        return self.name


Term = Union[Var, Const]
Substitution = Dict[Var, Term]


@dataclass(frozen=True)
class Atom:
    """
    First-Order Logic atomic predicate with terms: Predicate(t1, t2, ...).
    """
    predicate: str
    args: Tuple[Term, ...]

    def is_ground(self) -> bool:
        """
        Purpose : Check if the atom contains only constants (no variables).
        Inputs  : None.
        Returns : bool: True if fully ground.
        Raises  : None.
        """
        return all(isinstance(arg, Const) for arg in self.args)

    def __repr__(self) -> str:
        arg_str = ", ".join(repr(arg) for arg in self.args)
        return f"{self.predicate}({arg_str})"


@dataclass(frozen=True)
class Rule:
    """
    Definite Horn-clause rule: body_1 ∧ ... ∧ body_n ⇒ head.
    """
    rule_id: str
    body: Tuple[Atom, ...]
    head: Atom

    def __repr__(self) -> str:
        body_str = " ∧ ".join(repr(b) for b in self.body)
        return f"{self.rule_id}: {body_str} ⇒ {self.head}"


def parse_term(text: str) -> Term:
    """
    Purpose : Parse a single argument text into a Var or Const.
    Inputs  : text (str): Raw token (e.g. 'x', 'Ali', 'staff').
    Returns : Var if token is lowercase variable identifier; Const otherwise.
    Raises  : LogicError if token is empty or invalid.
    """
    clean = text.strip()
    if not clean:
        raise LogicError("Empty term encountered in atom string")

    # Lowercase single letter or identifier starting with lowercase indicates variable (e.g. 'x', 'c')
    if clean[0].islower() and (len(clean) <= 2 or clean in {"user", "role", "room", "slot"}):
        return Var(clean)
    return Const(clean)


def parse_atom(text: str) -> Atom:
    """
    Purpose : Parse a string representation of an atom like 'Eligible(x, AI)' into an Atom instance.
    Inputs  : text (str): Atom string format 'Predicate(arg1, arg2, ...)'.
    Returns : Atom: Parsed First-Order Logic atomic formula.
    Raises  : LogicError if syntax is invalid or parenthesis is unbalanced.
    """
    clean = text.strip()
    match = re.match(r"^([A-Za-z0-9_]+)\s*\((.*?)\)$", clean)
    if not match:
        raise LogicError(f"Malformed atom string: '{text}'. Expected format: 'Predicate(arg1, arg2)'")

    predicate = match.group(1).strip()
    raw_args = match.group(2).strip()

    if not raw_args:
        return Atom(predicate=predicate, args=())

    arg_tokens = [a.strip() for a in raw_args.split(",")]
    args = tuple(parse_term(tok) for tok in arg_tokens)
    return Atom(predicate=predicate, args=args)

