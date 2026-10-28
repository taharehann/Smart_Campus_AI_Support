"""
Feature utilities and re-exports for the ANN priority module.
Provides access to feature builders, encoders, and names (design.md §6.3.2).
"""

from app.modules.ann.dataset import (
    FEATURE_NAMES,
    CLASS_NAMES,
    CLASS_TO_IDX,
    IDX_TO_CLASS,
)
from app.modules.preprocessing.feature_builder import (
    build_ann_features,
    encode_role,
    encode_request_type,
    scale_1_to_5,
    encode_eligibility,
    normalized_distance,
)

__all__ = [
    "FEATURE_NAMES",
    "CLASS_NAMES",
    "CLASS_TO_IDX",
    "IDX_TO_CLASS",
    "build_ann_features",
    "encode_role",
    "encode_request_type",
    "scale_1_to_5",
    "encode_eligibility",
    "normalized_distance",
]

