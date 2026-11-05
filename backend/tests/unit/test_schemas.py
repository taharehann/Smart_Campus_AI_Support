"""
Contract tests verifying that all frozen Pydantic schemas in app/schemas
parse every canonical JSON example from design.md §7.
"""

import sys
from pathlib import Path

# Ensure backend root is in sys.path
_backend_dir = Path(__file__).resolve().parent.parent.parent
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))

import pytest
from pydantic import ValidationError
from app.schemas.user import User
from app.schemas.request import CampusRequest, RawRequestPayload
from app.schemas.ann import ANNFeatureVector, ANNPrediction
from app.schemas.logic import LogicalValidationResult
from app.schemas.csp import CSPAssignment
from app.schemas.navigation import NavigationResult
from app.schemas.response import FinalResponse
from app.schemas.common import ErrorEnvelope


def test_user_schema_contract():
    """Verify User schema matches design.md §7.2 example."""
    data = {
        "user_id": "u_ali",
        "name": "Ali",
        "role": "student",
        "department": "CS",
        "kb_subject": "Ali"
    }
    user = User(**data)
    assert user.user_id == "u_ali"
    assert user.role.value == "student"


def test_campus_request_schema_contract():
    """Verify CampusRequest schema matches design.md §7.3 example."""
    data = {
        "request_id": "req_20261109_0001",
        "user_id": "u_ali",
        "role": "student",
        "request_type": "Full_Service_Request",
        "submitted_at": "2026-11-09T10:15:00Z",
        "origin": "Hostel",
        "destination": None,
        "graph_mode": "weighted",
        "query": {"action": "use_lab", "subject": "Lab1"},
        "booking": {
            "resource_type": "lab",
            "resource_id": None,
            "preferred_slots": ["Mon-10", "Mon-11"],
            "duration_slots": 1,
            "attendees": 20
        },
        "urgent": {
            "severity": 4,
            "time_sensitivity": 5,
            "crowd_level": 2,
            "location": "Library",
            "eligibility_status": "unknown"
        },
        "description": "Lab equipment failure before exam"
    }
    req = CampusRequest(**data)
    assert req.request_id == "req_20261109_0001"
    assert req.urgent.severity == 4
    assert req.booking.attendees == 20


def test_ann_schemas_contract():
    """Verify ANN schemas match design.md §7.4 examples."""
    feature_data = {
        "features": [0.0, 1.0, 0.75, 1.0, 0.25, 0.42, 0.5],
        "feature_names": [
            "role", "request_type", "severity", "time_sensitivity",
            "crowd_level", "distance", "eligibility"
        ]
    }
    vec = ANNFeatureVector(**feature_data)
    assert len(vec.features) == 7

    pred_data = {
        "priority": "High",
        "probabilities": {"Urgent": 0.18, "High": 0.61, "Normal": 0.17, "Low": 0.04},
        "perceptron_urgent_flag": 0,
        "model": "mlp-7-4-3-4",
        "advisory_only": True
    }
    pred = ANNPrediction(**pred_data)
    assert pred.priority.value == "High"
    assert pred.advisory_only is True


def test_logic_schema_contract():
    """Verify LogicalValidationResult matches design.md §7.5 example."""
    data = {
        "allowed": True,
        "goal": "Eligible(Ali, AI)",
        "entailed": True,
        "proof_trace": [
            "Fact: Student(Ali)",
            "Fact: Completed(Ali, ProgrammingFundamentals)",
            "R3: Student(x) ∧ Completed(x, ProgrammingFundamentals) ⇒ Eligible(x, AI)"
        ],
        "missing_premises": [],
        "explanation": "Ali is eligible for AI because Ali is a student who completed ProgrammingFundamentals (rule R3)."
    }
    res = LogicalValidationResult(**data)
    assert res.allowed is True
    assert res.entailed is True


def test_csp_schema_contract():
    """Verify CSPAssignment matches design.md §7.6 example."""
    data = {
        "found": True,
        "assignments": [
            {"variable": "booking_req_0001", "room": "Lab1", "slot": "Mon-10"}
        ],
        "room_node": "AI_Lab",
        "constraints_checked": 14,
        "backtracks": 3,
        "conflicts": [],
        "alternatives": []
    }
    assignment = CSPAssignment(**data)
    assert assignment.found is True
    assert assignment.room_node == "AI_Lab"
    assert len(assignment.assignments) == 1


def test_navigation_schema_contract():
    """Verify NavigationResult matches design.md §7.7 example."""
    data = {
        "found": True,
        "algorithm_used": "A*",
        "reason": "weighted graph, admissible scaled heuristic available",
        "path": ["Hostel", "Cafeteria", "Library"],
        "total_cost": 4,
        "hops": 2,
        "nodes_expanded": 4,
        "coordinates": [[2, 0], [4, 1], [6, 2]]
    }
    nav = NavigationResult(**data)
    assert nav.found is True
    assert nav.algorithm_used == "A*"
    assert nav.total_cost == 4.0


def test_final_response_schema_contract():
    """Verify FinalResponse matches design.md §7.8 example."""
    data = {
        "request_id": "req_20261109_0001",
        "request_type": "Full_Service_Request",
        "status": "completed",
        "summary": "High priority. Eligible. Booked Lab1 Mon-10. Route: Hostel → Cafeteria → Library.",
        "pipeline_executed": [
            "preprocessing", "router", "ann", "logic_kb", "csp", "search", "response"
        ],
        "pipeline_skipped": [],
        "priority": {
            "priority": "High",
            "probabilities": {"Urgent": 0.18, "High": 0.61, "Normal": 0.17, "Low": 0.04},
            "perceptron_urgent_flag": 0,
            "model": "mlp-7-4-3-4",
            "advisory_only": True
        },
        "validation": {
            "allowed": True,
            "goal": "Eligible(Ali, AI)",
            "entailed": True,
            "proof_trace": ["Fact: Student(Ali)"],
            "missing_premises": [],
            "explanation": "Eligible."
        },
        "assignment": {
            "found": True,
            "assignments": [{"variable": "booking_req_0001", "room": "Lab1", "slot": "Mon-10"}],
            "room_node": "AI_Lab",
            "constraints_checked": 14,
            "backtracks": 3,
            "conflicts": [],
            "alternatives": []
        },
        "route": {
            "found": True,
            "algorithm_used": "A*",
            "reason": "admissible scaled heuristic",
            "path": ["Hostel", "Cafeteria", "Library"],
            "total_cost": 4.0,
            "hops": 2,
            "nodes_expanded": 4,
            "coordinates": [[2.0, 0.0], [4.0, 1.0], [6.0, 2.0]]
        },
        "explanation": "Request completed successfully.",
        "errors": [],
        "processing_ms": 18.0
    }
    resp = FinalResponse(**data)
    assert resp.status.value == "completed"
    assert resp.priority.priority.value == "High"


def test_error_envelope_schema_contract():
    """Verify ErrorEnvelope matches design.md §7.9 example."""
    data = {
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "Invalid payload",
            "details": [
                {"field": "urgent.severity", "issue": "must be 1-5", "code": "RANGE_ERROR"}
            ]
        }
    }
    err = ErrorEnvelope(**data)
    assert err.error.code == "VALIDATION_ERROR"
    assert len(err.error.details) == 1


def test_extra_forbid_invariant():
    """Verify extra='forbid' rejects unknown fields across models."""
    invalid_data = {
        "user_id": "u_test",
        "name": "Test",
        "role": "student",
        "department": "CS",
        "kb_subject": "Test",
        "unauthorized_field": "malicious"
    }
    with pytest.raises(ValidationError):
        User.model_validate(invalid_data)
