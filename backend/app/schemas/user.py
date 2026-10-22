"""
User data contracts.
Directly implements design.md §7.2.
"""

from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.enums import Role


class User(BaseModel):
    """
    Authenticated campus user representation.
    """
    model_config = ConfigDict(extra="forbid")

    user_id: str = Field(..., description="Unique user identifier (e.g. 'u_ali')")
    name: str = Field(..., description="Display name of user")
    role: Role = Field(..., description="System role: student, instructor, staff")
    department: str = Field(..., description="Academic department (e.g. 'CS')")
    kb_subject: str = Field(..., description="Logical constant in knowledge base (e.g. 'Ali')")

