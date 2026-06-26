from __future__ import annotations

from typing import Optional
from datetime import datetime
from pydantic import BaseModel

class PermissionRead(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

