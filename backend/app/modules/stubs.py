"""
Stub implementations of all seven module Ports for testing and early pipeline validation.
Returns schema-valid canned responses adhering to frozen contracts.
"""

from datetime import datetime, timezone
from typing import Any
from app.core.ports import (
    PreprocessResult,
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
from app.schemas.ann import ANNFeatureVector, ANNPrediction
from app.schemas.logic import LogicalValidationResult
from app.schemas.csp import CSPAssignment, VariableAssignment
from app.schemas.navigation import NavigationResult
from app.schemas.response import RoutePlan, FinalResponse
from app.schemas.enums import Priority, Status, GraphMode, RequestType


class StubPreprocessing(PreprocessingPort):
    """Stub implementation of PreprocessingPort"""
    def preprocess(self, raw: RawRequestPayload | dict, user: User) -> PreprocessResult:
        """
        Purpose : Stub preprocessing returning valid CampusRequest and features.
        Inputs  : raw (RawRequestPayload | dict): Raw request payload; user (User): Authenticated user.
        Returns : PreprocessResult.
        Raises  : None.
        """
        data = raw.model_dump() if isinstance(raw, RawRequestPayload) else dict(raw)
        req_type = data.get("request_type")
        if isinstance(req_type, str):
            req_type = RequestType(req_type)

        req = CampusRequest(
            request_id="req_stub_0001",
            user_id=user.user_id,
            role=user.role,
            request_type=req_type,
            submitted_at=datetime.now(timezone.utc),
            origin=data.get("origin") or "Main_Gate",
            destination=data.get("destination") or "AI_Lab",
            graph_mode=data.get("graph_mode") or GraphMode.WEIGHTED,
            query=data.get("query"),
            booking=data.get("booking"),
            urgent=data.get("urgent"),
            description=data.get("description"),
        )
        features = None
        if req_type in [RequestType.URGENT_SERVICE_REQUEST, RequestType.FULL_SERVICE_REQUEST]:
            features = ANNFeatureVector(
                features=[0.0, 1.0, 0.75, 1.0, 0.25, 0.42, 0.5]
            )
        return PreprocessResult(request=req, features=features)


class StubRouter(RouterPort):
    """Stub implementation of RouterPort"""
    def build_plan(self, request: CampusRequest) -> RoutePlan:
        """
        Purpose : Stub router returning pipeline plan.
        Inputs  : request (CampusRequest): Request to route.
        Returns : RoutePlan.
        Raises  : None.
        """
        pipelines = {
            RequestType.NAVIGATION_ONLY: ["search"],
            RequestType.ELIGIBILITY_CHECK: ["logic_kb"],
            RequestType.BOOKING_OR_SCHEDULING: ["logic_kb", "csp"],
            RequestType.URGENT_SERVICE_REQUEST: ["ann"],
            RequestType.FULL_SERVICE_REQUEST: ["ann", "logic_kb", "csp", "search"],
        }
        steps = pipelines.get(request.request_type, ["search"])
        gatekeepers = ["logic_kb"] if "logic_kb" in steps else []
        return RoutePlan(steps=steps, gatekeepers=gatekeepers)


class StubANN(ANNPort):
    """Stub implementation of ANNPort"""
    def predict_priority(self, features: ANNFeatureVector) -> ANNPrediction:
        """
        Purpose : Stub ANN predicting High priority.
        Inputs  : features (ANNFeatureVector): 7-element vector.
        Returns : ANNPrediction.
        Raises  : None.
        """
        return ANNPrediction(
            priority=Priority.HIGH,
            probabilities={"Urgent": 0.18, "High": 0.61, "Normal": 0.17, "Low": 0.04},
            perceptron_urgent_flag=0,
            model="mlp-7-4-3-4",
            advisory_only=True,
        )


class StubLogic(LogicPort):
    """Stub implementation of LogicPort"""
    def validate(self, request: CampusRequest) -> LogicalValidationResult:
        """
        Purpose : Stub logic validating request as allowed.
        Inputs  : request (CampusRequest): Request to check.
        Returns : LogicalValidationResult.
        Raises  : None.
        """
        subj = request.user_id
        action = request.query.action if request.query else "action"
        target = request.query.subject if request.query else "resource"
        return LogicalValidationResult(
            allowed=True,
            goal=f"{action}({subj}, {target})",
            entailed=True,
            proof_trace=[f"Fact: Role({subj}, {request.role})", "Rule: Entailed"],
            missing_premises=[],
            explanation=f"User {subj} is authorized for {action} on {target}.",
        )


class StubCSP(CSPPort):
    """Stub implementation of CSPPort"""
    def schedule(self, problem: Any) -> CSPAssignment:
        """
        Purpose : Stub CSP scheduler returning valid assignment.
        Inputs  : problem (Any): Scheduling problem.
        Returns : CSPAssignment.
        Raises  : None.
        """
        return CSPAssignment(
            found=True,
            assignments=[
                VariableAssignment(variable="booking_stub", room="Lab1", slot="Mon-10")
            ],
            room_node="AI_Lab",
            constraints_checked=14,
            backtracks=1,
            conflicts=[],
            alternatives=[],
        )


class StubSearch(SearchPort):
    """Stub implementation of SearchPort"""
    def find_route(self, origin: str, destination: str, graph_mode: str) -> NavigationResult:
        """
        Purpose : Stub search returning canned route.
        Inputs  : origin (str): Start; destination (str): End; graph_mode (str): Mode.
        Returns : NavigationResult.
        Raises  : None.
        """
        return NavigationResult(
            found=True,
            algorithm_used="A*" if graph_mode == "weighted" else "BFS",
            reason="weighted graph, admissible scaled heuristic available" if graph_mode == "weighted" else "unweighted graph",
            path=[origin, "Cafeteria", destination],
            total_cost=4.0 if graph_mode == "weighted" else 2.0,
            hops=2,
            nodes_expanded=4,
            coordinates=[[2.0, 0.0], [4.0, 1.0], [9.0, 2.0]],
        )


class StubResponse(ResponsePort):
    """Stub implementation of ResponsePort"""
    def build_response(self, ctx: PipelineContext) -> FinalResponse:
        """
        Purpose : Stub final response builder aggregating context into FinalResponse.
        Inputs  : ctx (PipelineContext): Execution context.
        Returns : FinalResponse.
        Raises  : None.
        """
        status = Status.COMPLETED
        if ctx.validation and not ctx.validation.allowed:
            status = Status.REJECTED
        elif ctx.request.request_type == RequestType.URGENT_SERVICE_REQUEST and ctx.prediction:
            status = Status.TRIAGED

        all_modules = ["ann", "logic_kb", "csp", "search"]
        skipped = [m for m in all_modules if m not in ctx.executed]

        return FinalResponse(
            request_id=ctx.request.request_id,
            request_type=ctx.request.request_type,
            status=status,
            summary=f"Processed {ctx.request.request_type.value} with status {status.value}.",
            pipeline_executed=["preprocessing", "router"] + ctx.executed + ["response"],
            pipeline_skipped=skipped,
            priority=ctx.prediction,
            validation=ctx.validation,
            assignment=ctx.assignment,
            route=ctx.route,
            explanation="Processed successfully via stub pipeline.",
            errors=ctx.errors,
            processing_ms=12.5,
        )

