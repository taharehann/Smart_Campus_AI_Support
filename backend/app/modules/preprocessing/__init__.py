"""
Input & Preprocessing Module for CampusAI.
Handles cleaning, normalization, validation, and ANN feature preparation.
"""

from app.modules.preprocessing.service import PreprocessingService
from app.modules.preprocessing.feature_builder import build_ann_features, encode_role, scale_1_to_5
from app.modules.preprocessing.normalizer import normalize_payload
from app.modules.preprocessing.alias_map import resolve_location_alias, resolve_resource_alias

__all__ = [
    "PreprocessingService",
    "build_ann_features",
    "encode_role",
    "scale_1_to_5",
    "normalize_payload",
    "resolve_location_alias",
    "resolve_resource_alias",
]

