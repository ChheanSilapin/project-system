from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    user_name: str = Field(max_length=50)
    password: str = Field(min_length=6, max_length=255)
    role_id: Optional[int] = None


class LoginRequest(BaseModel):
    user_name: str
    password: str


class UserRead(BaseModel):
    id: int
    user_name: str
    role_id: Optional[int]
    status: str
    created_at: datetime
    updated_at: datetime
    # Optional list of effective permission strings (e.g., "projects:read")
    permissions: list[str] | None = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int | None = None
    refresh_token: str | None = None
    refresh_expires_in: int | None = None


class TokenData(BaseModel):
    user_id: Optional[int] = None
    user_name: Optional[str] = None


class PasswordChange(BaseModel):
    current_password: str = Field(min_length=6, max_length=255)
    new_password: str = Field(min_length=6, max_length=255)


class RefreshRequest(BaseModel):
    refresh_token: str
