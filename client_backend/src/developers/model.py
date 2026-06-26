from __future__ import annotations

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class DeveloperCreate(BaseModel):
    name: str = Field(max_length=150)  # Consistent naming
    position: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = None


class DeveloperUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=150)  # Consistent naming
    position: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = None


class DeveloperComponentAssignment(BaseModel):
    """Component assignment info for developer response."""
    project_id: int
    project_name: str
    component_id: int
    component_key: str


class DeveloperRead(BaseModel):
    id: int
    owner_id: int  # Clearer than user_id
    name: str      # Consistent with client.name
    position: Optional[str]
    description: Optional[str]
    created_at: datetime
    component_assignments: list[DeveloperComponentAssignment] = []  # Components this developer works on


# NOTE: Deprecated schemas and project lookup models removed for simplicity
