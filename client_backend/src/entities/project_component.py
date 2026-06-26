from __future__ import annotations

from typing import List, Optional
from datetime import date, datetime

from sqlalchemy import Integer, String, ForeignKey, Date, DateTime, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database.core import Base


class ProjectComponent(Base):
    __tablename__ = "project_components"
    __table_args__ = (
        UniqueConstraint("project_id", "key", name="uq_component_key_per_project"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Stable identifier for the component within a project (e.g., 'frontend', 'backend')
    key: Mapped[str] = mapped_column(String(32), nullable=False)

    # Optional links and planning
    repo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    app_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Timeline scoped to this component
    start_at: Mapped[Optional[date]] = mapped_column(Date, nullable=True, index=True)
    completed_at: Mapped[Optional[date]] = mapped_column(Date, nullable=True, index=True)

    # Simplified hosting metadata
    server_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="components")
    assignments: Mapped[List["ComponentAssignment"]] = relationship(
        "ComponentAssignment", back_populates="component", cascade="all, delete-orphan"
    )

