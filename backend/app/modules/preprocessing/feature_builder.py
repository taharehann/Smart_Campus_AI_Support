"""
ANN feature builder and canonical encoder functions for CampusAI.
Prepares fixed-order 7-element normalized feature vectors for priority inference.
Also imported by ANN training scripts to prevent train/serve skew (design.md §6.3.2).
"""

import math
from typing import Dict, Tuple, Optional
from app.schemas.enums import Role, RequestType
from app.schemas.request import CampusRequest
from app.schemas.ann import ANNFeatureVector

# Reference service desk location for incident distance estimation (design.md A-10)
SERVICE_DESK_LOCATION: str = "Admin_Block"


def encode_role(role: Role | str) -> float:
    """
    Purpose : Encode user role into normalized continuous scalar [0.0, 1.0].
    Inputs  : role (Role | str): User role ('student', 'instructor', 'staff').
    Returns : float: student=0.0, instructor=0.5, staff=1.0.
    Raises  : None (defaults to 0.0 for unknown roles).
    """
    val = role.value if isinstance(role, Role) else str(role).lower()
    if val == "student":
        return 0.0
    if val == "instructor":
        return 0.5
    if val == "staff":
        return 1.0
    return 0.0


def encode_request_type(request_type: RequestType | str) -> float:
    """
    Purpose : Encode request type into binary scalar for ANN-bound request types.
    Inputs  : request_type (RequestType | str): Canonical request type.
    Returns : float: Urgent_Service_Request=0.0, Full_Service_Request=1.0.
    Raises  : None.
    """
    val = request_type.value if isinstance(request_type, RequestType) else str(request_type)
    if val == RequestType.FULL_SERVICE_REQUEST.value:
        return 1.0
    return 0.0


def scale_1_to_5(value: Optional[int]) -> float:
    """
    Purpose : Scale 1-5 integer scale into normalized [0.0, 1.0] interval.
    Inputs  : value (int, optional): Raw integer value in 1..5.
    Returns : float: (v - 1) / 4.0 clipped to [0.0, 1.0].
    Raises  : None.
    """
    if value is None:
        return 0.5
    scaled = (float(value) - 1.0) / 4.0
    return max(0.0, min(1.0, scaled))


def encode_eligibility(status: Optional[str]) -> float:
    """
    Purpose : Encode user-declared eligibility status hint into continuous feature.
    Inputs  : status (str, optional): 'eligible', 'not_eligible', 'unknown'.
    Returns : float: eligible=1.0, unknown=0.5, not_eligible=0.0.
    Raises  : None.
    """
    if not status:
        return 0.5
    cleaned = status.strip().lower()
    if cleaned in ["eligible", "1", "true", "yes"]:
        return 1.0
    if cleaned in ["not_eligible", "ineligible", "0", "false", "no"]:
        return 0.0
    return 0.5


def compute_max_campus_distance(coords: Dict[str, Tuple[float, float]]) -> float:
    """
    Purpose : Calculate maximum pairwise Euclidean distance across all campus nodes.
    Inputs  : coords (dict): Map of campus node ID to (x, y) coordinates.
    Returns : float: Maximum pairwise Euclidean distance (minimum 1.0).
    Raises  : None.
    """
    if not coords or len(coords) < 2:
        return 10.0
    points = list(coords.values())
    max_d = 0.0
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            dx = points[i][0] - points[j][0]
            dy = points[i][1] - points[j][1]
            dist = math.sqrt(dx * dx + dy * dy)
            if dist > max_d:
                max_d = dist
    return max(max_d, 1.0)


def normalized_distance(
    loc_a: Optional[str],
    loc_b: Optional[str],
    coords: Dict[str, Tuple[float, float]],
    max_dist: Optional[float] = None
) -> float:
    """
    Purpose : Compute normalized Euclidean distance [0.0, 1.0] between two campus locations.
    Inputs  : loc_a, loc_b (str, optional): Location node IDs; coords (dict): Node coordinates;
              max_dist (float, optional): Precomputed maximum campus distance.
    Returns : float: Scaled distance in [0.0, 1.0].
    Raises  : None.
    """
    if not loc_a or not loc_b or loc_a not in coords or loc_b not in coords:
        return 0.5

    pt_a = coords[loc_a]
    pt_b = coords[loc_b]
    euclid = math.sqrt((pt_a[0] - pt_b[0]) ** 2 + (pt_a[1] - pt_b[1]) ** 2)

    limit = max_dist if max_dist is not None else compute_max_campus_distance(coords)
    return max(0.0, min(1.0, euclid / limit))


def build_ann_features(
    request: CampusRequest,
    coords: Dict[str, Tuple[float, float]]
) -> ANNFeatureVector:
    """
    Purpose : Assemble canonical 7-element normalized feature vector for priority prediction.
    Inputs  : request (CampusRequest): Standardized request object;
              coords (dict): Campus graph node coordinates.
    Returns : ANNFeatureVector with features strictly in canonical order:
              [x1 Role, x2 RequestType, x3 Severity, x4 TimeSensitivity, x5 CrowdLevel, x6 Distance, x7 Eligibility].
    Raises  : None.
    """
    # x1 Role
    x1 = encode_role(request.role)

    # x2 RequestType
    x2 = encode_request_type(request.request_type)

    # Urgent parameters block
    urgent = request.urgent

    # x3 Severity, x4 TimeSensitivity, x5 CrowdLevel
    if urgent:
        x3 = scale_1_to_5(urgent.severity)
        x4 = scale_1_to_5(urgent.time_sensitivity)
        x5 = scale_1_to_5(urgent.crowd_level)
        x7 = encode_eligibility(urgent.eligibility_status)
        # x6 Distance: measured from urgent.location (or origin for Full_Service) to SERVICE_DESK_LOCATION
        loc = urgent.location if request.request_type == RequestType.URGENT_SERVICE_REQUEST else (request.origin or urgent.location)
    else:
        x3 = 0.5
        x4 = 0.5
        x5 = 0.5
        x7 = 0.5
        loc = request.origin

    max_dist = compute_max_campus_distance(coords)
    x6 = normalized_distance(loc, SERVICE_DESK_LOCATION, coords, max_dist=max_dist)

    feature_values = [
        round(x1, 4),
        round(x2, 4),
        round(x3, 4),
        round(x4, 4),
        round(x5, 4),
        round(x6, 4),
        round(x7, 4),
    ]

    return ANNFeatureVector(features=feature_values)

