"""
User directory route for demo user selection.
Implements endpoint 2 from design.md §8.
"""

from typing import List
from fastapi import APIRouter, Depends
from app.schemas.user import User
from app.services.user_repository import UserRepository
from app.api.deps import get_user_repository

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=List[User])
def list_demo_users(user_repo: UserRepository = Depends(get_user_repository)) -> List[User]:
    """
    Purpose : Retrieve all registered demo campus users for frontend user switching.
    Inputs  : user_repo (UserRepository): Injected user repository.
    Returns : List of User records.
    Raises  : None.
    """
    return user_repo.list_all()

