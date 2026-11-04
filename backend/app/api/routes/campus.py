"""
Campus Map and Graph API routes.
Exposes ground-truth nodes, coordinates, and weighted edges for visual map rendering (design.md §6.6).
"""

from pathlib import Path
import json
from typing import Dict, Any
from fastapi import APIRouter
from app.core.config import settings

router = APIRouter(prefix="/campus", tags=["Campus Map"])


@router.get("/graph", summary="Get campus graph topology")
def get_campus_graph() -> Dict[str, Any]:
    """
    Purpose : Retrieve the 13 nodes, coordinates, and 19 weighted edges.
    Inputs  : None.
    Returns : dict: JSON containing nodes dict and edges list.
    Raises  : FileNotFoundError if graph JSON is missing.
    """
    path = Path(settings.DATA_DIR) / "campus_graph.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

