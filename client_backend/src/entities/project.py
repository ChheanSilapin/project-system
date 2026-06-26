from __future__ import annotations

from typing import List, Optional
from datetime import date, datetime

from sqlalchemy import Integer, String, Boolean, Date, ForeignKey, DateTime, Text, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from src.database.core import Base


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        # Ensure start_at is not after completed_at when both are present
        CheckConstraint(
            "(start_at IS NULL OR completed_at IS NULL OR start_at <= completed_at)",
            name="ck_projects_dates_order",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    client_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("clients.id", ondelete="SET NULL"), nullable=True, index=True
    )
    project_name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    start_at: Mapped[Optional[date]] = mapped_column(Date, nullable=True, index=True)
    completed_at: Mapped[Optional[date]] = mapped_column(Date, nullable=True, index=True)  # Renamed from done_at
    status: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    client: Mapped[Optional["Client"]] = relationship("Client", back_populates="projects")
    assignments: Mapped[List["ProjectAssignment"]] = relationship(
        "ProjectAssignment", back_populates="project", cascade="all, delete-orphan"
    )
    developers: Mapped[List["Developer"]] = relationship(
        "Developer", secondary="project_assignments", back_populates="projects", viewonly=True
    )

    # Normalized components under a project
    components: Mapped[List["ProjectComponent"]] = relationship(
        "ProjectComponent", back_populates="project", cascade="all, delete-orphan"
    )
