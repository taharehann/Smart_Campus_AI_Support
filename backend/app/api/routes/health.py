"""
Health and system liveness endpoint.
Implements endpoint 1 from design.md §8.
"""

from pathlib import Path
from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict
from app.core.config import settings

router = APIRouter(prefix="/health", tags=["Health"])


class HealthResponse(BaseModel):
    """
    Health check status response payload.
    """
    model_config = ConfigDict(extra="forbid")

    status: str
    app: str
    env: str
    ann_loaded: bool
    kb_loaded: bool
    graph_loaded: bool


@router.get("", response_model=HealthResponse)
def get_health() -> HealthResponse:
    """
    Purpose : Verify application health and availability of core AI data artifacts.
    Inputs  : None.
    Returns : HealthResponse object with component readiness status.
    Raises  : None.
    """
    data_dir = Path(settings.DATA_DIR)
    kb_path = data_dir / "kb_facts_rules.json"
    graph_path = data_dir / "campus_graph.json"
    ann_path = Path(settings.ANN_MODEL_DIR) / "metadata.json"

    return HealthResponse(
        status="ok",
        app=settings.APP_NAME,
        env=settings.APP_ENV,
        ann_loaded=ann_path.exists(),
        kb_loaded=kb_path.exists(),
        graph_loaded=graph_path.exists()
    )

