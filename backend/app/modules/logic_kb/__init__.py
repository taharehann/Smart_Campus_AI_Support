"""
First-Order Logic (Horn-clause fragment) module for CampusAI.
Implements forward chaining, syntactic unification, proof trace generation, and rejection explanation.
"""

from app.modules.logic_kb.terms import Var, Const, Atom, Rule, parse_atom, parse_term
from app.modules.logic_kb.unify import unify, substitute
from app.modules.logic_kb.knowledge_base import KnowledgeBase
from app.modules.logic_kb.inference import forward_chain, entails, match_body
from app.modules.logic_kb.explain import extract_proof_trace, backward_explain
from app.modules.logic_kb.goal_mapper import map_request_to_goal
from app.modules.logic_kb.validator import LogicValidator

__all__ = [
    "Var",
    "Const",
    "Atom",
    "Rule",
    "parse_atom",
    "parse_term",
    "unify",
    "substitute",
    "KnowledgeBase",
    "forward_chain",
    "entails",
    "match_body",
    "extract_proof_trace",
    "backward_explain",
    "map_request_to_goal",
    "LogicValidator",
]

