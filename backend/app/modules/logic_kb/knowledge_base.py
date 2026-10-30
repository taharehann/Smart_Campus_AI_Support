"""
Knowledge base storage and loader for Horn-clause facts and rules.
Loads and validates kb_facts_rules.json with line-aware error reporting (design.md §6.4, LOGIC-004).
"""

from pathlib import Path
import json
from typing import Set, List
from app.core.exceptions import LogicError
from app.modules.logic_kb.terms import Atom, Rule, parse_atom


class KnowledgeBase:
    """
    In-memory knowledge base containing First-Order ground facts and Horn rules.
    """

    def __init__(self) -> None:
        """
        Purpose : Initialize an empty knowledge base.
        Inputs  : None.
        Returns : None.
        Raises  : None.
        """
        self.facts: Set[Atom] = set()
        self.rules: List[Rule] = []

    def add_fact(self, atom: Atom) -> None:
        """
        Purpose : Add a verified ground fact to the knowledge base.
        Inputs  : atom (Atom): Ground fact atom.
        Returns : None.
        Raises  : LogicError if the atom is not ground.
        """
        if not atom.is_ground():
            raise LogicError(f"Cannot add non-ground fact to knowledge base: {atom}")
        self.facts.add(atom)

    def add_rule(self, rule: Rule) -> None:
        """
        Purpose : Add a Horn-clause rule to the knowledge base.
        Inputs  : rule (Rule): Definite rule.
        Returns : None.
        Raises  : None.
        """
        self.rules.append(rule)

    @classmethod
    def from_json(cls, path: Path | str) -> "KnowledgeBase":
        """
        Purpose : Load ground facts and definite rules from a JSON file.
        Inputs  : path (Path | str): Filepath to kb_facts_rules.json.
        Returns : KnowledgeBase: Initialized and populated knowledge base.
        Raises  : LogicError if JSON is missing, malformed, or contains invalid logic syntax.
        """
        target = Path(path)
        if not target.exists():
            raise LogicError(f"Knowledge base file not found at: {target}")

        try:
            with open(target, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            raise LogicError(f"Failed to parse knowledge base JSON from {target}: {e}") from e

        kb = cls()

        # 1. Parse base facts
        raw_facts = data.get("facts", [])
        for f_text in raw_facts:
            try:
                atom = parse_atom(f_text)
                kb.add_fact(atom)
            except Exception as e:
                raise LogicError(f"Error parsing fact '{f_text}': {e}") from e

        # 2. Parse definite rules
        raw_rules = data.get("rules", [])
        for r_entry in raw_rules:
            r_id = r_entry.get("id", "R_anon")
            body_texts = r_entry.get("if", [])
            then_text = r_entry.get("then", "")

            if not then_text:
                raise LogicError(f"Rule '{r_id}' missing 'then' conclusion")

            try:
                head = parse_atom(then_text)
                body = tuple(parse_atom(b) for b in body_texts)
                kb.add_rule(Rule(rule_id=r_id, body=body, head=head))
            except Exception as e:
                raise LogicError(f"Error parsing rule '{r_id}': {e}") from e

        return kb

