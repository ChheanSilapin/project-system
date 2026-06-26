from __future__ import annotations

from typing import Optional
from datetime import datetime

from sqlalchemy import DateTime, String, Integer, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database.core import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_name: Mapped[str] = mapped_column(String(50), index=True, unique=True, nullable=False)
    #email: Mapped[Optional[str]] = mapped_column(String(150), unique=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role_id: Mapped[Optional[int]] = mapped_column(ForeignKey("roles.id", ondelete="SET NULL"), nullable=True, index=True)
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False, index=True)
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
    token_version: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Relationships
    role: Mapped[Optional["Role"]] = relationship("Role", back_populates="users")

    @property
    def permissions(self) -> list[str]:
        try:
            if self.role and getattr(self.role, "permissions", None) is not None:
                return [p.name for p in self.role.permissions if getattr(p, "name", None)]
        except Exception:
            pass
        return []
