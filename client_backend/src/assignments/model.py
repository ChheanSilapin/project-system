from __future__ import annotations

from pydantic import BaseModel


class AssignmentCreate(BaseModel):
    project_id: int
    developer_id: int


class AssignmentRead(BaseModel):
    id: int
    project_id: int
    developer_id: int

