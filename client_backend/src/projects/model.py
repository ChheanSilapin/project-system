from __future__ import annotations

from typing import Optional
from datetime import date, datetime
from pydantic import BaseModel, Field, field_validator


class ProjectComponentSummary(BaseModel):
    """Simplified component info for project response."""
    id: int
    key: str
    repo_url: Optional[str] = None
    app_url: Optional[str] = None
    server_url: Optional[str] = None


class ProjectRead(BaseModel):
    id: int
    client_id: Optional[int] = None
    project_name: str
    description: Optional[str] = None
    start_at: Optional[date] = None
    completed_at: Optional[date] = None  # Renamed from done_at for consistency
    status: str
    created_at: datetime
    components: list[ProjectComponentSummary] = []  # Project components


class ProjectUpdate(BaseModel):
    project_name: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = None
    start_at: Optional[date] = None
    completed_at: Optional[date] = None
    status: Optional[str] = Field(default=None, max_length=20)


class ProjectComponentUpdate(BaseModel):
    """Model for updating individual project components."""
    key: Optional[str] = Field(default=None, pattern=r"^[A-Za-z0-9_-]{2,32}$")
    repo_url: Optional[str] = Field(default=None, max_length=500)
    app_url: Optional[str] = Field(default=None, max_length=500)
    server_url: Optional[str] = Field(default=None, max_length=500)
    start_at: Optional[date] = None
    completed_at: Optional[date] = None

    @field_validator("completed_at")
    @classmethod
    def validate_dates(cls, v, info):
        if hasattr(info, 'data') and info.data.get('start_at') and v:
            if info.data['start_at'] > v:
                raise ValueError("start_at must be before or equal to completed_at")
        return v


class ComponentAssignmentUpdate(BaseModel):
    """Model for updating component developer assignments."""
    add_developer_ids: list[int] = []
    remove_developer_ids: list[int] = []


# NOTE: ProjectComponentRead model removed - components managed via client bundle operations only
# This simplifies the API and ensures consistency in component management


# NOTE: Component CRUD models removed - components managed via client bundle only
# NOTE: Complex server update and developer listing models removed

