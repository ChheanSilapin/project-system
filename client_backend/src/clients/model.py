from __future__ import annotations

from typing import Optional
from datetime import datetime, date
from typing import Literal
from pydantic import BaseModel, Field, EmailStr, AnyUrl, field_validator


# NOTE: ClientCreate model removed - use ClientWithProjectCreate instead
# This ensures all clients are created with projects for consistency


class ClientUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=150)  # Consistent naming
    description: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=30)


class ClientRead(BaseModel):
    id: int
    name: str  # Consistent naming
    description: Optional[str]
    email: str
    phone: Optional[str]
    created_at: datetime
    project_names: list[str] = []  # Project names associated with this client


# --- Simplified component schema for bundle creation ---

class ComponentCreate(BaseModel):
    key: str = Field(pattern=r"^[A-Za-z0-9_-]{2,32}$")  # Allow uppercase
    repo_url: Optional[AnyUrl] = None
    app_url: Optional[AnyUrl] = None
    start_at: Optional[date] = None
    completed_at: Optional[date] = None
    server_url: Optional[AnyUrl] = None  # Simplified hosting
    developer_ids: list[int] = []

    @field_validator("completed_at")
    @classmethod
    def validate_dates(cls, v, info):
        if hasattr(info, 'data') and info.data.get('start_at') and v:
            if info.data['start_at'] > v:
                raise ValueError("start_at must be before or equal to completed_at")
        return v


class ClientWithProjectCreate(BaseModel):
    # Client fields
    name: str = Field(max_length=150)
    email: EmailStr
    phone: Optional[str] = Field(default=None, max_length=30)
    description: Optional[str] = None
    
    # Project fields  
    project_name: str = Field(max_length=200)
    project_description: Optional[str] = None
    status: Literal["planned", "active", "paused", "completed"] = "planned"
    
    # Components
    components: list[ComponentCreate]
    
    @field_validator("components")
    @classmethod
    def validate_unique_keys(cls, v):
        keys = [c.key for c in v]
        if len(set(keys)) != len(keys):
            raise ValueError("Component keys must be unique")
        return v


class ClientWithProjectCreateResponse(BaseModel):
    client_id: int
    project_id: int
    component_ids: list[int]
    total_components: int
    total_members_assigned: int
    message: str


# NOTE: Complex bundle update schemas removed - use separate client/project updates instead
# This simplifies the API and makes operations more predictable
