"""
Logical validation service implementing LogicPort.
Performs First-Order Logic entailment queries, proof trace extraction, and rejection explanations (design.md §6.4, LOGIC-013, LOGIC-015).
"""

from typing import Optional
from app.core.ports import LogicPort
from app.schemas.request import CampusRequest
from app.schemas.logic import LogicalValidationResult
from app.services.user_repository import UserRepository
from app.modules.logic_kb.knowledge_base import KnowledgeBase
from app.modules.logic_kb.inference import forward_chain, entails
from app.modules.logic_kb.explain import extract_proof_trace, backward_explain
from app.modules.logic_kb.goal_mapper import map_request_to_goal


class LogicValidator(LogicPort):
    """
    Authoritative First-Order Logic validator and gatekeeper for CampusAI.
    """

    def __init__(
        self,
        kb: KnowledgeBase,
        user_repo: Optional[UserRepository] = None,
    ) -> None:
        """
        Purpose : Initialize LogicValidator, compute the deductive closure, and cache provenance.
        Inputs  : kb (KnowledgeBase): Ground facts and rules; user_repo (UserRepository, optional): For user lookup.
        Returns : None.
        Raises  : None.
        """
        self.kb = kb
        self.user_repo = user_repo
        # Pre-compute and cache fixed-point closure and derivation provenance
        self.closure, self.provenance = forward_chain(self.kb)

    def validate(self, request: CampusRequest) -> LogicalValidationResult:
        """
        Purpose : Validate an inbound campus request against the First-Order Logic Knowledge Base.
        Inputs  : request (CampusRequest): Validated campus request object.
        Returns : LogicalValidationResult: Containing allowed boolean, goal atom, proof trace, and explanations.
        Raises  : None (handles unknown entities cleanly by producing an explained rejection).
        """
        # Resolve requester KB subject (e.g. 'u_ali' -> 'Ali')
        kb_subject = request.user_id
        if self.user_repo is not None:
            user = self.user_repo.get_user(request.user_id)
            if user is not None and user.kb_subject:
                kb_subject = user.kb_subject
        elif "_" in kb_subject:
            kb_subject = kb_subject.split("_")[-1].capitalize()

        # Map request to ground goal atom
        goal = map_request_to_goal(request, kb_subject)

        # Query closure for semantic entailment: KB ⊨ goal
        is_entailed = entails(self.closure, goal)

        if is_entailed:
            proof = extract_proof_trace(goal, self.provenance)
            explanation = (
                f"{kb_subject} is authorized: '{goal}' is entailed by the Knowledge Base "
                f"via rule deduction."
            )
            return LogicalValidationResult(
                allowed=True,
                goal=str(goal),
                entailed=True,
                proof_trace=proof,
                missing_premises=[],
                explanation=explanation,
            )

        # Goal is not entailed -> generate backward explanation of missing premises
        missing, explanation = backward_explain(self.kb, goal, self.closure)
        return LogicalValidationResult(
            allowed=False,
            goal=str(goal),
            entailed=False,
            proof_trace=[],
            missing_premises=missing,
            explanation=explanation,
        )

