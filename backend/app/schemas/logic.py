"""
Logic / Knowledge Base schemas and validation result types.
Directly implements design.md §7.5.
"""

from typing import List
from pydantic import BaseModel, ConfigDict, Field


class LogicalValidationResult(BaseModel):
    """
    Result of logical reasoning and authorization check from Logic / Knowledge Base module.
    Acts as gatekeeper: if allowed is False, subsequent booking and routing modules are halted.
    """
    model_config = ConfigDict(extra="forbid")

    allowed: bool = Field(..., description="Whether the request is logically permitted and entailed")
    goal: str = Field(..., description="First-Order Logic goal atom verified (e.g. 'Eligible(Ali, AI)')")
    entailed: bool = Field(..., description="Whether the goal is entailed by the knowledge base closure")
    proof_trace: List[str] = Field(default_factory=list, description="Forward chaining inference steps / facts")
    missing_premises: List[str] = Field(default_factory=list, description="Unsatisfied premises when not entailed")
    explanation: str = Field(..., description="Human-readable explanation of approval or rejection")

