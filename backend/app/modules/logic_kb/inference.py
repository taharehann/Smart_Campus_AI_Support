"""
Forward-chaining inference engine for First-Order Logic Horn clauses.
Computes complete deductive closure with full provenance derivation trees (design.md §6.4, LOGIC-006, LOGIC-007).
"""

from dataclasses import dataclass
from typing import Set, Dict, Tuple, List, Optional
from app.modules.logic_kb.terms import Atom, Rule, Substitution
from app.modules.logic_kb.unify import unify, substitute
from app.modules.logic_kb.knowledge_base import KnowledgeBase


@dataclass(frozen=True)
class Derivation:
    """Provenance tracking record showing the rule and ground premises that derived a fact."""
    rule_id: str
    premises: Tuple[Atom, ...]


def match_body(
    body: Tuple[Atom, ...],
    known_facts: Set[Atom],
    current_subst: Optional[Substitution] = None,
) -> List[Substitution]:
    """
    Purpose : Recursively find all substitutions satisfying a conjunction of body atoms against known facts.
    Inputs  : body (tuple of Atom): Premises of a Horn rule;
              known_facts (set of Atom): Current deductive closure of ground atoms;
              current_subst (Substitution, optional): Accumulated variable bindings.
    Returns : list of Substitution dictionaries satisfying all premises in body.
    Raises  : None.
    """
    if current_subst is None:
        current_subst = {}

    if not body:
        return [current_subst]

    first_atom = substitute(body[0], current_subst)
    remaining_body = body[1:]
    matching_substs: List[Substitution] = []

    for fact in known_facts:
        unified_subst = unify(first_atom, fact, current_subst)
        if unified_subst is not None:
            # Recurse on remaining body atoms with the new substitution
            extensions = match_body(remaining_body, known_facts, unified_subst)
            matching_substs.extend(extensions)

    return matching_substs


def forward_chain(kb: KnowledgeBase) -> Tuple[Set[Atom], Dict[Atom, Derivation]]:
    """
    Purpose : Compute the complete fixed-point deductive closure of the knowledge base.
    Inputs  : kb (KnowledgeBase): Ground facts and Horn-clause rules.
    Returns : tuple: (closure: set of Atom, provenance: dict mapping derived Atom to Derivation).
    Raises  : None.
    """
    closure: Set[Atom] = set(kb.facts)
    provenance: Dict[Atom, Derivation] = {
        f: Derivation(rule_id="FACT", premises=()) for f in kb.facts
    }

    changed = True
    max_iterations = 100
    iteration = 0

    while changed and iteration < max_iterations:
        changed = False
        iteration += 1

        for rule in kb.rules:
            # Find all variable assignments matching the body against current closure
            valid_substs = match_body(rule.body, closure)

            for theta in valid_substs:
                derived_head = substitute(rule.head, theta)

                if derived_head.is_ground() and derived_head not in closure:
                    closure.add(derived_head)
                    actual_premises = tuple(substitute(b, theta) for b in rule.body)
                    provenance[derived_head] = Derivation(
                        rule_id=rule.rule_id, premises=actual_premises
                    )
                    changed = True

    return closure, provenance


def entails(closure: Set[Atom], goal: Atom) -> bool:
    """
    Purpose : Check whether a ground goal atom is semantically entailed by the knowledge base (KB ⊨ goal).
    Inputs  : closure (set of Atom): Pre-computed deductive closure; goal (Atom): Goal query atom.
    Returns : bool: True if goal is in closure.
    Raises  : None.
    """
    return goal in closure

