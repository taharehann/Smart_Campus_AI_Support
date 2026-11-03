"""
Pipeline Orchestrator Service for CampusAI.
Executes the module pipeline plan determined by the Request Router.
Enforces gatekeeper rules, error isolation, CSP guards, and history persistence (design.md §3.2, §4).
"""

import time
from typing import Optional, List, Dict, Any
from app.core.exceptions import CampusAIError, ValidationFailure
from app.core.ports import (
    PipelineContext,
    PreprocessingPort,
    RouterPort,
    ANNPort,
    LogicPort,
    CSPPort,
    SearchPort,
    ResponsePort,
)
from app.schemas.user import User
from app.schemas.request import RawRequestPayload, CampusRequest
from app.schemas.response import FinalResponse
from app.schemas.common import ModuleError
from app.schemas.enums import RequestType, Status
from app.services.history_repository import HistoryRepository
from app.services.booking_repository import BookingRepository


class PipelineService:
    """
    Central pipeline orchestrator executing router plans across AI modules.
    """
    def __init__(
        self,
        preprocessing: PreprocessingPort,
        router: RouterPort,
        ann: ANNPort,
        logic: LogicPort,
        csp: CSPPort,
        search: SearchPort,
        response: ResponsePort,
        history_repo: Optional[HistoryRepository] = None,
        booking_repo: Optional[BookingRepository] = None,
    ) -> None:
        """
        Purpose : Initialize PipelineService with injected ports and repositories.
        Inputs  : Module implementations for all 7 ports; optional history and booking repositories.
        Returns : None.
        Raises  : None.
        """
        self.preprocessing = preprocessing
        self.router = router
        self.ann = ann
        self.logic = logic
        self.csp = csp
        self.search = search
        self.response = response
        self.history_repo = history_repo
        self.booking_repo = booking_repo

    def run(self, raw: RawRequestPayload | Dict[str, Any], user: User) -> FinalResponse:
        """
        Purpose : Execute complete end-to-end request lifecycle across selected AI modules.
        Inputs  : raw (RawRequestPayload | dict): Raw user payload; user (User): Authenticated user.
        Returns : FinalResponse: Consolidated, explainable AI outcome.
        Raises  : ValidationFailure if preprocessing fails.
        """
        start_time = time.perf_counter()

        # Step 1: Input & Preprocessing
        pre = self.preprocessing.preprocess(raw, user)
        request = pre.request
        features = pre.features

        # Step 2: Request Router
        plan = self.router.build_plan(request)

        # Initialize Pipeline Context
        ctx = PipelineContext(
            request=request,
            plan=plan,
            started_at=start_time,
            start_time=start_time,
        )

        all_candidate_modules = ["ann", "logic_kb", "csp", "search"]
        planned_steps = list(plan.steps)

        # Step 3: Execute Selected Modules in Plan Order
        for idx, step in enumerate(planned_steps):
            try:
                if step == "ann":
                    if features is not None:
                        ctx.prediction = self.ann.predict_priority(features)
                    ctx.executed.append(step)

                elif step == "logic_kb":
                    ctx.validation = self.logic.validate(ctx.request)
                    ctx.executed.append(step)
                    # GATE RULE: If Logic / KB denies permission, stop subsequent modules
                    if not ctx.validation.allowed:
                        remaining_steps = planned_steps[idx + 1:]
                        ctx.skipped.extend(remaining_steps)
                        break

                elif step == "csp":
                    # CSP GUARD: CSP must never execute unless Logic / KB validated and allowed
                    if ctx.validation is not None:
                        assert ctx.validation.allowed is True, "CSP guard failure: validation was not approved."
                    ctx.assignment = self.csp.schedule(ctx.request)
                    ctx.executed.append(step)
                    # If CSP found no assignment, skip navigation in Full_Service
                    if not ctx.assignment.found:
                        remaining_steps = planned_steps[idx + 1:]
                        ctx.skipped.extend(remaining_steps)
                        break

                elif step == "search":
                    # Determine destination: user destination or assigned room node
                    dest = ctx.request.destination
                    if not dest and ctx.assignment and ctx.assignment.room_node:
                        dest = ctx.assignment.room_node
                    origin = ctx.request.origin or "Main_Gate"
                    ctx.route = self.search.find_route(
                        origin=origin,
                        destination=dest or "AI_Lab",
                        graph_mode=ctx.request.graph_mode.value if ctx.request.graph_mode else "weighted"
                    )
                    ctx.executed.append(step)

            except CampusAIError as exc:
                # Capture typed module error without crashing the pipeline
                ctx.errors.append(ModuleError(module=step, code=exc.code, message=str(exc)))
                if step == "logic_kb":
                    # If logic module crashed or errored, we cannot safely proceed to CSP
                    remaining_steps = planned_steps[idx + 1:]
                    ctx.skipped.extend(remaining_steps)
                    break
                if step == "logic_kb":
                    # If logic module crashed or errored, we cannot safely proceed to CSP
                    remaining_steps = planned_steps[idx + 1:]
                    ctx.skipped.extend(remaining_steps)
                    break

        # Compute elapsed time in milliseconds
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        # Step 4: Final Response Layer
        final_resp = self.response.build_response(ctx)
        final_resp.processing_ms = round(elapsed_ms, 2)

        # Save to history repository
        if self.history_repo:
            self.history_repo.save(final_resp)

        return final_resp
