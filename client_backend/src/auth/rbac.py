from __future__ import annotations

from typing import Iterable

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
import sqlalchemy as sa

from src.database.core import get_session
from src.auth.service import get_current_user
from src.entities.user import User


def get_effective_permissions(session: Session, user: User) -> set[str]:
    # Robustly compute permissions via join to avoid ORM schema drift issues
    try:
        user_db = session.get(User, user.id) or user
        role_id = getattr(user_db, "role_id", None)
        if not role_id:
            return set()
        rows = session.execute(
            sa.text(
                "SELECT p.name FROM permissions p "
                "JOIN role_permissions rp ON rp.permission_id = p.id "
                "WHERE rp.role_id = :rid"
            ),
            {"rid": int(role_id)},
        ).scalars().all()
        return {name for name in rows if name}
    except Exception:
        return set()


def require_permissions(required: Iterable[str]):
    required_set = set(required)

    async def _dependency(
        current_user: User = Depends(get_current_user),
        session: Session = Depends(get_session),
    ) -> None:
        have = get_effective_permissions(session, current_user)
        if not required_set.issubset(have):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

    return _dependency


# Note: role-name-based requirement removed in favor of permission checks.
