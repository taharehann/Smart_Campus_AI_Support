"""
Unit tests for Module 4 — Logic / Knowledge Base (FOL Horn-clause inference).
Tests terms, unification, forward chaining, entails, backward explanation, and proof traces.
"""

from pathlib import Path
import pytest
from app.core.exceptions import LogicError
from app.modules.logic_kb.terms import Var, Const, Atom, Rule, parse_atom, parse_term
from app.modules.logic_kb.unify import unify, substitute
from app.modules.logic_kb.knowledge_base import KnowledgeBase
from app.modules.logic_kb.inference import forward_chain, entails
from app.modules.logic_kb.explain import extract_proof_trace, backward_explain


@pytest.fixture
def sample_kb() -> KnowledgeBase:
    """Fixture loading the ratified campus knowledge base."""
    kb_path = Path(__file__).resolve().parent.parent.parent / "app" / "data" / "kb_facts_rules.json"
    return KnowledgeBase.from_json(kb_path)


def test_terms_and_parser():
    """Verify Var, Const, Atom representations and parse_atom function."""
    atom1 = parse_atom("Eligible(Ali, AI)")
    assert atom1.predicate == "Eligible"
    assert atom1.args == (Const("Ali"), Const("AI"))
    assert atom1.is_ground() is True

    atom2 = parse_atom("Teaches(x, c)")
    assert atom2.predicate == "Teaches"
    assert atom2.args == (Var("x"), Var("c"))
    assert atom2.is_ground() is False

    with pytest.raises(LogicError):
        parse_atom("InvalidFormatWithoutBrackets")


def test_unification_and_substitution():
    """Verify Robinson unification algorithm and substitutions."""
    pattern = parse_atom("Teaches(x, AI)")
    fact = parse_atom("Teaches(DrKhan, AI)")

    # Unify variable with constant
    theta = unify(pattern, fact)
    assert theta is not None
    assert theta[Var("x")] == Const("DrKhan")

    # Substitute variable in a new atom
    head = parse_atom("Instructor(x, AI)")
    ground_head = substitute(head, theta)
    assert ground_head == parse_atom("Instructor(DrKhan, AI)")

    # Mismatch between distinct constants
    mismatch = parse_atom("Teaches(DrKhan, Math)")
    assert unify(pattern, mismatch) is None


def test_forward_chaining_and_derived_facts(sample_kb: KnowledgeBase):
    """
    Verify forward chaining computes complete closure matching design.md §6.4:
    Instructor(DrKhan, AI), UsedLab(DrKhan, Lab1), UsedLab(Ali, Lab1), Eligible(Ali, AI).
    """
    closure, provenance = forward_chain(sample_kb)

    # 1. DrKhan is Instructor for AI (Rule R1: Teaches(DrKhan, AI))
    assert entails(closure, parse_atom("Instructor(DrKhan, AI)"))

    # 2. Ali used Lab1 (Rule R2: Enrolled(Ali, AI))
    assert entails(closure, parse_atom("UsedLab(Ali, Lab1)"))

    # 3. DrKhan used Lab1 (Rule R4: Instructor(DrKhan, AI))
    assert entails(closure, parse_atom("UsedLab(DrKhan, Lab1)"))

    # 4. Ali is eligible for AI (Rule R3: Student(Ali) and Completed(Ali, ProgrammingFundamentals))
    assert entails(closure, parse_atom("Eligible(Ali, AI)"))


def test_proof_trace_extraction(sample_kb: KnowledgeBase):
    """Verify proof trace lists facts and rule R3 for Eligible(Ali, AI)."""
    closure, provenance = forward_chain(sample_kb)
    goal = parse_atom("Eligible(Ali, AI)")

    trace = extract_proof_trace(goal, provenance)
    assert len(trace) >= 2
    # Trace must cite base facts and rule R3
    full_trace_text = " ".join(trace)
    assert "Student(Ali)" in full_trace_text
    assert "Completed(Ali, ProgrammingFundamentals)" in full_trace_text
    assert "R3" in full_trace_text


def test_backward_explanation_for_sara(sample_kb: KnowledgeBase):
    """
    Verify Sara is NOT eligible for AI and backward_explain identifies
    missing premise: Completed(Sara, ProgrammingFundamentals).
    """
    closure, _ = forward_chain(sample_kb)
    goal = parse_atom("Eligible(Sara, AI)")

    assert entails(closure, goal) is False

    missing, explanation = backward_explain(sample_kb, goal, closure)
    assert any("Completed(Sara, ProgrammingFundamentals)" in m for m in missing)
    assert "R3" in explanation
    assert "not established" in explanation.lower() or "requires" in explanation.lower()


def test_role_based_authorizations(sample_kb: KnowledgeBase):
    """
    Verify role-based authorization differences:
    - Ali (Student who used Lab1) MayBook Lab1 (R6)
    - DrKhan (Instructor) MayBook Exam_Hall (R8)
    - Sara (Student who did not use Lab1) cannot MayBook Lab1
    """
    closure, _ = forward_chain(sample_kb)

    # Ali MayBook Lab1 via R6 (Student(Ali) ∧ UsedLab(Ali, Lab1))
    assert entails(closure, parse_atom("MayBook(Ali, Lab1)")) is True

    # DrKhan MayBook Exam_Hall via R8 (Instructor(DrKhan, AI))
    assert entails(closure, parse_atom("MayBook(DrKhan, Exam_Hall)")) is True

    # Sara has NOT used Lab1, so cannot MayBook Lab1
    assert entails(closure, parse_atom("MayBook(Sara, Lab1)")) is False

