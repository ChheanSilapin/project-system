from __future__ import annotations

from typing import List, Optional, Tuple

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.core.settings import Settings
from src.entities.role import Role
from src.entities.permission import Permission


class RoleService:
    def __init__(self, session: Session, settings: Settings):
        self.session = session
        self.settings = settings

    # CRUD
    def create(self, name: str, description: Optional[str]) -> Role:
        existing = self.session.execute(select(Role).where(Role.name == name)).scalar_one_or_none()
        if existing:
            raise HTTPException(status_code=400, detail="Role name already exists")
        role = Role(name=name, description=description)
        self.session.add(role)
        self.session.commit()
        self.session.refresh(role)
        return role

    def get(self, role_id: int) -> Optional[Role]:
        return self.session.get(Role, role_id)

    def list(self, limit: int = 50, offset: int = 0, q: Optional[str] = None) -> Tuple[List[Role], int]:
        query = select(Role)
        count_q = select(func.count()).select_from(Role)
        if q:
            like = f"%{q}%"
            query = query.where(Role.name.ilike(like))
            count_q = select(func.count()).select_from(select(Role.id).where(Role.name.ilike(like)).subquery())
        total = self.session.execute(count_q).scalar_one()
        rows = self.session.execute(query.limit(limit).offset(offset)).scalars().all()
        return rows, int(total)

    def update(self, role_id: int, name: Optional[str], description: Optional[str]) -> Role:
        role = self.session.get(Role, role_id)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        if name and name != role.name:
            exists = self.session.execute(select(Role).where(Role.name == name)).scalar_one_or_none()
            if exists:
                raise HTTPException(status_code=400, detail="Role name already exists")
            role.name = name
        if description is not None:
            role.description = description
        self.session.add(role)
        self.session.commit()
        self.session.refresh(role)
        return role

    def delete(self, role_id: int) -> None:
        role = self.session.get(Role, role_id)
        if not role:
            return
        self.session.delete(role)
        self.session.commit()

    # Permissions linkage
    def list_permissions(self, role_id: int) -> List[Permission]:
        role = self.session.get(Role, role_id)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        return list(getattr(role, "permissions", []) or [])

    def assign_permissions(self, role_id: int, permission_ids: List[int]) -> List[Permission]:
        role = self.session.get(Role, role_id)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        current_ids = {p.id for p in getattr(role, "permissions", [])}
        to_fetch = [pid for pid in permission_ids if pid not in current_ids]
        if to_fetch:
            perms = self.session.execute(select(Permission).where(Permission.id.in_(to_fetch))).scalars().all()
            if len(perms) != len(to_fetch):
                raise HTTPException(status_code=400, detail="One or more permission_ids invalid")
            role.permissions.extend(perms)  # type: ignore[attr-defined]
            self.session.add(role)
            self.session.commit()
            self.session.refresh(role)
        return list(getattr(role, "permissions", []) or [])

    def unassign_permission(self, role_id: int, permission_id: int) -> None:
        role = self.session.get(Role, role_id)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        perms = list(getattr(role, "permissions", []) or [])
        remaining = [p for p in perms if p.id != permission_id]
        if len(remaining) != len(perms):
            role.permissions = remaining  # type: ignore[attr-defined]
            self.session.add(role)
            self.session.commit()

