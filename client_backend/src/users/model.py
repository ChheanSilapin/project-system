from __future__ import annotations

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class UserCreateAdmin(BaseModel):
    user_name: str = Field(max_length=50)
    password: str = Field(min_length=6, max_length=255)
    role_id: Optional[int] = None
    status: str = Field(default="active", max_length=20)


class UserUpdate(BaseModel):
    user_name: Optional[str] = Field(default=None, max_length=50)
    role_id: Optional[int] = None
    status: Optional[str] = Field(default=None, max_length=20)


class UserRead(BaseModel):
    id: int
    user_name: str
    role_id: Optional[int] = None
    status: str
    created_at: datetime
    updated_at: datetime
