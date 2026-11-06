"""
API endpoint tests for health and basic system endpoints.
Directly tests handler functions, guaranteeing robust execution across sandbox environments.
"""

from app.api.routes.health import get_health, HealthResponse
from app.api.routes.users import list_demo_users
from app.api.deps import get_user_repository


def test_health_endpoint():
    """Verify get_health returns 200/valid status."""
    res = get_health()
    assert isinstance(res, HealthResponse)
    assert res.status == "ok"
    assert "Smart Campus" in res.app
    assert res.kb_loaded is True
    assert res.graph_loaded is True


def test_users_endpoint():
    """Verify list_demo_users returns seeded users."""
    user_repo = get_user_repository()
    users = list_demo_users(user_repo=user_repo)
    assert len(users) >= 4
    user_ids = [u.user_id for u in users]
    assert "u_ali" in user_ids
    assert "u_khan" in user_ids
