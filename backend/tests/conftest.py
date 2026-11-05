"""
Pytest configuration and shared test fixtures for CampusAI backend.
"""

import sys
from pathlib import Path
from typing import Dict, Any
import pytest

# Ensure backend root is in sys.path regardless of execution directory
_backend_dir = Path(__file__).resolve().parent.parent
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))


@pytest.fixture
def mock_user_student() -> Dict[str, Any]:
    """
    Purpose : Provide a fixture for a standard student user.
    Inputs  : None.
    Returns : Dict representing a student user.
    Raises  : None.
    """
    return {
        "user_id": "u_ali",
        "name": "Ali",
        "role": "student",
        "department": "CS",
        "kb_subject": "Ali"
    }


@pytest.fixture
def mock_user_instructor() -> Dict[str, Any]:
    """
    Purpose : Provide a fixture for an instructor user.
    Inputs  : None.
    Returns : Dict representing an instructor user.
    Raises  : None.
    """
    return {
        "user_id": "u_khan",
        "name": "Dr. Khan",
        "role": "instructor",
        "department": "CS",
        "kb_subject": "DrKhan"
    }


@pytest.fixture
def mock_user_staff() -> Dict[str, Any]:
    """
    Purpose : Provide a fixture for a staff user.
    Inputs  : None.
    Returns : Dict representing a staff user.
    Raises  : None.
    """
    return {
        "user_id": "u_staff1",
        "name": "Campus Staff",
        "role": "staff",
        "department": "Admin",
        "kb_subject": "Staff1"
    }
