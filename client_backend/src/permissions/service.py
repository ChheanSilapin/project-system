from __future__ import annotations

from typing import List, Optional, Tuple

from sqlalchemy import select, func
from sqlalchemy.orm import Session
from src.core.settings import Settings
from src.entities.permission import Permission


class PermissionService:
    def __init__(self, session: Session, settings: Settings):
        self.session = session
        self.settings = settings

    def get(self, permission_id: int) -> Optional[Permission]:
        return self.session.get(Permission, permission_id)

    def list(self, limit: int = 50, offset: int = 0, q: Optional[str] = None) -> Tuple[List[Permission], int]:
        query = select(Permission)
        count_q = select(func.count()).select_from(Permission)
        if q:
            like = f"%{q}%"
            query = query.where(Permission.name.ilike(like))
            count_q = select(func.count()).select_from(select(Permission.id).where(Permission.name.ilike(like)).subquery())
        total = self.session.execute(count_q).scalar_one()
        rows = self.session.execute(query.limit(limit).offset(offset)).scalars().all()
        return rows, int(total)



