from __future__ import annotations

from typing import Optional, Tuple, List

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.core.settings import Settings
from src.entities.user import User
from src.entities.role import Role
from src.auth.service import get_password_hash, ensure_role


class UserService:
    def __init__(self, session: Session, settings: Settings):
        self.session = session
        self.settings = settings

    # Create a user (admin only)
    def create_user(self, user_name: str, password: str, role_id: Optional[int], status: str = "active") -> User:
        existing = self.session.execute(select(User).where(User.user_name == user_name)).scalar_one_or_none()
        if existing:
            raise HTTPException(status_code=400, detail="Username already exists")
        role_id_final = ensure_role(self.session, role_id) if role_id is not None else ensure_role(self.session, None)
        user = User(
            user_name=user_name,
            password_hash=get_password_hash(password),
            role_id=role_id_final,
            status=status,
        )
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    # Read operations
    def get_user(self, user_id: int) -> Optional[User]:
        return self.session.get(User, user_id)

    def list_users(self, limit: int = 50, offset: int = 0) -> Tuple[List[User], int]:
        total = self.session.execute(select(func.count()).select_from(User)).scalar_one()
        result = self.session.execute(select(User).limit(limit).offset(offset)).scalars().all()
        return result, int(total)

    # Update
    def update_user(self, user_id: int, user_name: Optional[str] = None, role_id: Optional[int] = None, status: Optional[str] = None) -> User:
        user = self.session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        # Update username with uniqueness guard
        if user_name is not None and user_name != user.user_name:
            exists = self.session.execute(
                select(User).where(User.user_name == user_name, User.id != user_id)
            ).scalar_one_or_none()
            if exists:
                raise HTTPException(status_code=400, detail="Username already exists")
            user.user_name = user_name
        if role_id is not None:
            role = self.session.get(Role, role_id)
            if not role:
                raise HTTPException(status_code=400, detail="Invalid role_id")
            user.role_id = role_id
        if status is not None:
            user.status = status
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    # Delete
    def delete_user(self, user_id: int) -> None:
        user = self.session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        self.session.delete(user)
        self.session.commit()
