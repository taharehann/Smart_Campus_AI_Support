"""
Proof trace extraction and rejection explanation builders for First-Order Logic reasoning.
Generates human-readable deduction steps and diagnoses missing premises (design.md §6.4, LOGIC-008, LOGIC-009).
"""

from typing import Set, Dict, List, Tuple
from app.modules.logic_kb.terms import Atom, Rule
from app.modules.logic_kb.unify import unify, substitute
from app.modules.logic_kb.inference import Derivation
from app.modules.logic_kb.knowledge_base import KnowledgeBase


def extract_proof_trace(goal: Atom, provenance: Dict[Atom, Derivation]) -> List[str]:
    """
    Purpose : Reconstruct the forward deduction derivation tree into an ordered list of trace steps.
    Inputs  : goal (Atom): Target ground atom; provenance (dict): Derivation provenance map.
    Returns : list of str: Formatted human-readable derivation trace.
    Raises  : None.
    """
    if goal not in provenance:
        return []

    visited: Set[Atom] = set()
    trace_lines: List[str] = []

    def _traverse(atom: Atom) -> None:
        if atom in visited or atom not in provenance:
            return
        visited.add(atom)

        deriv = provenance[atom]
        if deriv.rule_id == "FACT":
            trace_lines.append(f"Fact: {atom}")
            return

        # First visit all ground premises
        for prem in deriv.premises:
            _traverse(prem)

        premises_str = " ∧ ".join(str(p) for p in deriv.premises)
        trace_lines.append(f"Rule {deriv.rule_id}: {premises_str} ⇒ {atom}")

    _traverse(goal)
    return trace_lines


def backward_explain(
    kb: KnowledgeBase, goal: Atom, closure: Set[Atom]
) -> Tuple[List[str], str]:
    """
    Purpose : Diagnose why a goal atom was not entailed by analyzing candidate rules and identifying missing premises.
    Inputs  : kb (KnowledgeBase): Knowledge base rules and facts; goal (Atom): Rejected goal; closure (set): Deductive closure.
    Returns : tuple: (missing_premises: list of str, explanation: str).
    Raises  : None.
    """
    missing_premises: List[str] = []
    explanation_parts: List[str] = []

    # Search for rules whose head can unify with the goal
    matching_rule_found = False

    for rule in kb.rules:
        theta = unify(rule.head, goal)
        if theta is not None:
            matching_rule_found = True
            unmet_for_rule: List[str] = []

            for body_atom in rule.body:
                specialized_premise = substitute(body_atom, theta)
                if specialized_premise not in closure:
                    prem_str = str(specialized_premise)
                    unmet_for_rule.append(prem_str)
                    if prem_str not in missing_premises:
                        missing_premises.append(prem_str)

            if unmet_for_rule:
                missing_str = ", ".join(unmet_for_rule)
                explanation_parts.append(
                    f"Rule {rule.rule_id} requires ({missing_str}) which is not established in the Knowledge Base."
                )

    if not matching_rule_found:
        subject = goal.args[0] if goal.args else "Subject"
        return [], f"No rule or fact in the Knowledge Base authorizes '{goal}' for {subject}."

    subj_name = goal.args[0] if goal.args else "Requester"
    detail = " ".join(explanation_parts)
    full_explanation = f"Request for '{goal}' denied. {detail}"
    return missing_premises, full_explanation

