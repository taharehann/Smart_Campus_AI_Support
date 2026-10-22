"""
ANN feature vector, prediction schemas, and model metadata.
Directly implements design.md §7.4.
"""

from typing import List, Dict
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.enums import Priority


class ANNFeatureVector(BaseModel):
    """
    Fixed-order 7-element feature vector for ANN priority inference.
    Order: [Role, RequestType, Severity, TimeSensitivity, CrowdLevel, Distance, Eligibility]
    """
    model_config = ConfigDict(extra="forbid")

    features: List[float] = Field(
        ...,
        description="7 normalized floats in [0, 1] in strict canonical order"
    )
    feature_names: List[str] = Field(
        default=[
            "role",
            "request_type",
            "severity",
            "time_sensitivity",
            "crowd_level",
            "distance",
            "eligibility"
        ],
        description="Canonical names of features"
    )


class ANNPrediction(BaseModel):
    """
    Priority prediction output from ANN priority module.
    Advisory only: does NOT grant authorization or permissions.
    """
    model_config = ConfigDict(extra="forbid")

    priority: Priority = Field(..., description="Operational predicted priority class (Urgent, High, Normal, Low)")
    probabilities: Dict[str, float] = Field(..., description="Softmax probabilities across all four classes")
    perceptron_urgent_flag: int = Field(..., ge=0, le=1, description="Binary baseline urgency flag (0 or 1)")
    model: str = Field(default="mlp-7-4-3-4", description="Architecture identifier")
    advisory_only: bool = Field(default=True, description="Strictly true to guard against permission bypass")

