"""
Main service implementation for Module 1 — Input & Preprocessing.
Implements PreprocessingPort interface, cleans payloads, prevents role spoofing,
validates contracts, prepares ANN feature vectors, and raises typed ValidationFailure.
"""

import json
import uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Tuple, Optional, Any

from app.core.config import settings
from app.core.exceptions import ValidationFailure, FieldIssue
from app.core.ports import PreprocessingPort, PreprocessResult
from app.schemas.user import User
from app.schemas.enums import RequestType, GraphMode
from app.schemas.request import (
    RawRequestPayload,
    CampusRequest,
    QueryPayload,
    BookingPayload,
    UrgentPayload,
)
from app.modules.preprocessing.normalizer import normalize_payload, normalize_enum_value
from app.modules.preprocessing.validators import (
    check_required_fields,
    check_ranges,
    check_locations,
    check_slots,
)
from app.modules.preprocessing.feature_builder import build_ann_features


class PreprocessingService(PreprocessingPort):
    """
    Standard implementation of Input & Preprocessing module.
    """
    def __init__(self, graph_path: Optional[str] = None) -> None:
        """
        Purpose : Initialize PreprocessingService and load campus graph coordinates for distance calculations.
        Inputs  : graph_path (str, optional): Path to campus_graph.json file.
        Returns : None.
        Raises  : None (falls back to empty coordinates on missing file).
        """
        self._coords: Dict[str, Tuple[float, float]] = {}
        path = graph_path or str(Path(settings.DATA_DIR) / "campus_graph.json")
        self._load_coords(path)

    def _load_coords(self, path: str) -> None:
        """
        Purpose : Load 2D (x, y) coordinates from campus graph JSON file.
        Inputs  : path (str): Path to JSON file.
        Returns : None.
        Raises  : None.
        """
        try:
            if Path(path).exists():
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    nodes = data.get("nodes", {})
                    self._coords = {k: (float(v[0]), float(v[1])) for k, v in nodes.items()}
        except Exception:
            self._coords = {}

    def preprocess(self, raw: RawRequestPayload | Dict[str, Any], user: User) -> PreprocessResult:
        """
        Purpose : Clean, validate, normalize request, prevent role spoofing, and construct CampusRequest.
        Inputs  : raw (RawRequestPayload | dict): Raw incoming user payload;
                  user (User): Authenticated user record providing server-set role.
        Returns : PreprocessResult: Standardized CampusRequest and optional 7-element ANNFeatureVector.
        Raises  : ValidationFailure if required fields are missing, out of range, or reference invalid entities.
        """
        # Extract dictionary payload
        raw_dict = raw.model_dump() if isinstance(raw, RawRequestPayload) else dict(raw)

        # Normalize and resolve aliases
        normalized = normalize_payload(raw_dict)

        # Validate request_type
        req_type_raw = normalized.get("request_type")
        normalized_req_type = normalize_enum_value(req_type_raw, RequestType)
        try:
            request_type = RequestType(normalized_req_type)
        except (ValueError, KeyError):
            raise ValidationFailure(
                issues=[FieldIssue(field="request_type", issue=f"Invalid or missing request_type '{req_type_raw}'.", code="INVALID_REQUEST_TYPE")],
                message=f"Unknown request_type: {req_type_raw}"
            )

        # Validate graph_mode if present
        graph_mode_val = normalized.get("graph_mode")
        if graph_mode_val is not None:
            normalized_mode = normalize_enum_value(graph_mode_val, GraphMode)
            try:
                graph_mode = GraphMode(normalized_mode)
            except (ValueError, KeyError):
                graph_mode = GraphMode.WEIGHTED
        else:
            graph_mode = GraphMode.WEIGHTED

        # Perform semantic validation checks
        issues: list[FieldIssue] = []
        issues.extend(check_required_fields(normalized, request_type))
        issues.extend(check_ranges(normalized))
        valid_locs = set(self._coords.keys()) if self._coords else None
        issues.extend(check_locations(normalized, valid_locs))
        issues.extend(check_slots(normalized))

        if issues:
            raise ValidationFailure(issues=issues)

        # Generate unique request identifier
        timestamp_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        req_id = f"req_{timestamp_str}_{uuid.uuid4().hex[:6]}"

        # Construct sub-payloads safely
        query_obj = QueryPayload(**normalized["query"]) if normalized.get("query") else None
        booking_obj = BookingPayload(**normalized["booking"]) if normalized.get("booking") else None
        urgent_obj = UrgentPayload(**normalized["urgent"]) if normalized.get("urgent") else None

        # Build standard CampusRequest ensuring role is SERVER-SET from user
        campus_request = CampusRequest(
            request_id=req_id,
            user_id=user.user_id,
            role=user.role,  # Enforces role from server-side authenticated user (design.md §6.1)
            request_type=request_type,
            submitted_at=datetime.now(timezone.utc),
            origin=normalized.get("origin"),
            destination=normalized.get("destination"),
            graph_mode=graph_mode,
            query=query_obj,
            booking=booking_obj,
            urgent=urgent_obj,
            description=normalized.get("description"),
        )

        # Build ANN feature vector for ANN-bound request types
        features = None
        if request_type in [RequestType.URGENT_SERVICE_REQUEST, RequestType.FULL_SERVICE_REQUEST]:
            features = build_ann_features(campus_request, self._coords)

        return PreprocessResult(request=campus_request, features=features)

