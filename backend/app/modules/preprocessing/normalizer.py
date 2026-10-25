"""
Payload normalization and cleaning functions for CampusAI Preprocessing.
Performs string trimming, case-folding, alias resolution, and enum alignment.
"""

from typing import Dict, Any, Type, Optional
from enum import Enum
from app.modules.preprocessing.alias_map import (
    resolve_location_alias,
    resolve_resource_alias,
    resolve_action_alias,
)


def normalize_enum_value(val: Any, enum_cls: Type[Enum]) -> Any:
    """
    Purpose : Case-insensitively map a string value to an Enum member's value.
    Inputs  : val (Any): Input string or enum; enum_cls (Type[Enum]): Target enum class.
    Returns : Any: Matching enum value, or original value if no case-insensitive match.
    Raises  : None.
    """
    if isinstance(val, enum_cls):
        return val.value
    if not isinstance(val, str):
        return val

    cleaned = val.strip().lower()
    for member in enum_cls:
        if member.value.lower() == cleaned:
            return member.value
        # Check by member name
        if member.name.lower() == cleaned:
            return member.value
    return val


def normalize_payload(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Purpose : Standardize, trim, and resolve aliases within an inbound request dictionary.
    Inputs  : data (dict): Raw dictionary parsed from request body.
    Returns : dict: Normalized dictionary with resolved locations, aliases, and trimmed text.
    Raises  : None.
    """
    normalized = {}
    for key, val in data.items():
        if isinstance(val, str):
            val = val.strip()

        if key in ["origin", "destination"]:
            normalized[key] = resolve_location_alias(val)
        elif key == "description":
            normalized[key] = val.strip() if isinstance(val, str) else val
        elif key == "query" and isinstance(val, dict):
            q_norm = dict(val)
            if "action" in q_norm and isinstance(q_norm["action"], str):
                q_norm["action"] = resolve_action_alias(q_norm["action"])
            if "subject" in q_norm and isinstance(q_norm["subject"], str):
                q_norm["subject"] = resolve_resource_alias(q_norm["subject"])
            normalized[key] = q_norm
        elif key == "booking" and isinstance(val, dict):
            b_norm = dict(val)
            if "resource_type" in b_norm and isinstance(b_norm["resource_type"], str):
                b_norm["resource_type"] = b_norm["resource_type"].strip().lower()
            if "resource_id" in b_norm and isinstance(b_norm["resource_id"], str):
                b_norm["resource_id"] = resolve_resource_alias(b_norm["resource_id"])
            if "preferred_slots" in b_norm and isinstance(b_norm["preferred_slots"], list):
                b_norm["preferred_slots"] = [
                    s.strip() for s in b_norm["preferred_slots"] if isinstance(s, str)
                ]
            normalized[key] = b_norm
        elif key == "urgent" and isinstance(val, dict):
            u_norm = dict(val)
            if "location" in u_norm and isinstance(u_norm["location"], str):
                u_norm["location"] = resolve_location_alias(u_norm["location"])
            if "eligibility_status" in u_norm and isinstance(u_norm["eligibility_status"], str):
                u_norm["eligibility_status"] = u_norm["eligibility_status"].strip().lower()
            normalized[key] = u_norm
        else:
            normalized[key] = val

    return normalized

