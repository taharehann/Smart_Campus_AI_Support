"""
Response builder for Module 7 — Final Response Layer.
Computes overall lifecycle status, human-readable summaries, proof trace synthesis, and enforces safety invariants (design.md §6.7, BE-025..BE-030).
"""

import time
from typing import List, Optional
from app.core.ports import ResponsePort, PipelineContext
from app.schemas.response import FinalResponse
from app.schemas.enums import Status, RequestType


def compute_status(ctx: PipelineContext) -> Status:
    """
    Purpose : Compute the deterministic lifecycle status based on module outcomes and errors.
    Inputs  : ctx (PipelineContext): Execution context containing executed module outputs.
    Returns : Status: One of COMPLETED, REJECTED, UNSCHEDULABLE, TRIAGED, PARTIAL, FAILED.
    Raises  : None.
    """
    # 1. Error conditions
    if ctx.errors:
        if ctx.executed:
            return Status.PARTIAL
        return Status.FAILED

    # 2. Gatekeeper Logic Rejection
    if ctx.validation is not None and not ctx.validation.allowed:
        return Status.REJECTED

    # 3. CSP Unschedulable
    if ctx.assignment is not None and not ctx.assignment.found:
        return Status.UNSCHEDULABLE

    # 4. Urgent service request triage
    if ctx.request.request_type == RequestType.URGENT_SERVICE_REQUEST:
        return Status.TRIAGED

    return Status.COMPLETED


def build_summary(ctx: PipelineContext, status: Status) -> str:
    """
    Purpose : Synthesize a concise single-line summary from all executed AI module results.
    Inputs  : ctx (PipelineContext): Execution context; status (Status): Resolved status.
    Returns : str: Concise human-readable summary.
    Raises  : None.
    """
    parts: List[str] = []

    # Priority
    if ctx.prediction:
        parts.append(f"{ctx.prediction.priority.value} priority")

    # Eligibility
    if ctx.validation:
        if ctx.validation.allowed:
            parts.append("Eligible & Authorized")
        else:
            parts.append("Access Denied")

    # CSP Booking
    if ctx.assignment:
        if ctx.assignment.found and ctx.assignment.assignments:
            a = ctx.assignment.assignments[0]
            parts.append(f"Booked {a.room} {a.slot}")
        else:
            parts.append("No slot available")

    # Route
    if ctx.route:
        if ctx.route.found and ctx.route.path:
            path_str = " → ".join(ctx.route.path)
            parts.append(f"Route: {path_str}")
        else:
            parts.append("No route found")

    if not parts:
        return f"Request processed with status: {status.value}."

    return ". ".join(parts) + "."


def build_explanation(ctx: PipelineContext, status: Status) -> str:
    """
    Purpose : Build detailed explanation for the user, especially for denials and conflicts.
    Inputs  : ctx (PipelineContext): Execution context; status (Status): Resolved status.
    Returns : str: Detailed explanation text.
    Raises  : None.
    """
    if status == Status.REJECTED and ctx.validation:
        return ctx.validation.explanation

    if status == Status.UNSCHEDULABLE and ctx.assignment:
        conflict_desc = (
            ctx.assignment.conflicts[0].detail
            if ctx.assignment.conflicts
            else "Resource conflict."
        )
        alt_str = (
            ", ".join(f"{alt.room}@{alt.slot}" for alt in ctx.assignment.alternatives)
            if ctx.assignment.alternatives
            else "None"
        )
        return f"Unable to allocate slot: {conflict_desc} Suggested alternatives: {alt_str}."

    if status == Status.FAILED:
        err_msg = ctx.errors[0].message if ctx.errors else "Unknown error."
        return f"Pipeline failed during execution: {err_msg}"

    if status == Status.PARTIAL:
        return "Request was partially processed due to module errors."

    return "Request completed successfully through all required AI pipeline modules."


class ResponseBuilder(ResponsePort):
    """
    Production ResponseBuilder implementing the ResponsePort contract.
    """

    def build_response(self, ctx: PipelineContext) -> FinalResponse:
        """
        Purpose : Merge module execution context into a unified, schema-valid FinalResponse.
        Inputs  : ctx (PipelineContext): Execution context with module outcomes.
        Returns : FinalResponse: Output object for client consumption and history persistence.
        Raises  : None.
        """
        status = compute_status(ctx)
        summary = build_summary(ctx, status)
        explanation = build_explanation(ctx, status)

        # Invariance rule: If logical validation failed, assignment and route MUST be null
        assignment_result = ctx.assignment
        route_result = ctx.route

        if ctx.validation is not None and not ctx.validation.allowed:
            assignment_result = None
            route_result = None

        # Compute elapsed execution latency cleanly
        start = ctx.start_time or ctx.started_at
        if start > 1e9:
            # Epoch timestamp was provided
            elapsed = time.time() - start
        elif start > 0:
            # perf_counter was provided
            elapsed = time.perf_counter() - start
        else:
            elapsed = 0.001

        elapsed_ms = max(0.01, round(elapsed * 1000.0, 2))

        return FinalResponse(
            request_id=ctx.request.request_id,
            request_type=ctx.request.request_type,
            status=status,
            summary=summary,
            pipeline_executed=list(ctx.executed),
            pipeline_skipped=list(ctx.skipped),
            priority=ctx.prediction,
            validation=ctx.validation,
            assignment=assignment_result,
            route=route_result,
            explanation=explanation,
            errors=list(ctx.errors),
            processing_ms=elapsed_ms,
        )

