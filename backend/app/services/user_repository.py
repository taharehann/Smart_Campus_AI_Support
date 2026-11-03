"""
User repository for CampusAI.
Loads demo campus users from seed data and provides role/ID lookups.
"""

import json
from pathlib import Path
from typing import List, Optional, Dict
from app.schemas.user import User
from app.core.exceptions import NotFoundError, UnauthorizedError


class UserRepository:
    """
    In-memory user repository with seed loading.
    """
    def __init__(self, seed_path: Optional[str] = None) -> None:
        """
        Purpose : Initialize the user repository and load seed users if path provided.
        Inputs  : seed_path (str, optional): Path to users.json seed file.
        Returns : None.
        Raises  : None.
        """
        self._users: Dict[str, User] = {}
        if seed_path and Path(seed_path).exists():
            self.load_seed(seed_path)

    def load_seed(self, path: str) -> None:
        """
        Purpose : Parse and load user records from a JSON seed file.
        Inputs  : path (str): Path to users.json file.
        Returns : None.
        Raises  : FileNotFoundError if file missing; ValueError if JSON invalid.
        """
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            for item in data:
                user = User(**item)
                self._users[user.user_id] = user

    def get_by_id(self, user_id: str) -> Optional[User]:
        """
        Purpose : Look up a user by their unique user_id.
        Inputs  : user_id (str): User ID (e.g., 'u_ali').
        Returns : User object if found, or None.
        Raises  : None.
        """
        return self._users.get(user_id)

    get_user = get_by_id
    get = get_by_id

    def require_user(self, user_id: str) -> User:
        """
        Purpose : Enforce user existence for authentication dependency.
        Inputs  : user_id (str): User ID provided in headers.
        Returns : User object.
        Raises  : UnauthorizedError if user does not exist.
        """
        user = self.get_by_id(user_id)
        if not user:
            raise UnauthorizedError(f"User with ID '{user_id}' is not recognized.")
        return user

    def list_all(self) -> List[User]:
        """
        Purpose : Return list of all registered demo users for client-side user switching.
        Inputs  : None.
        Returns : List[User] of all users.
        Raises  : None.
        """
        return list(self._users.values())

