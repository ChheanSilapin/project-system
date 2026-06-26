from __future__ import annotations

from sqlalchemy import Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database.core import Base


class ComponentAssignment(Base):
    __tablename__ = "component_assignments"
    __table_args__ = (
        UniqueConstraint("component_id", "developer_id", name="uq_component_developer"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    component_id: Mapped[int] = mapped_column(
        ForeignKey("project_components.id", ondelete="CASCADE"), nullable=False
    )
    developer_id: Mapped[int] = mapped_column(
        ForeignKey("developers.id", ondelete="CASCADE"), nullable=False
    )

    # Relationships
    component = relationship("ProjectComponent", back_populates="assignments")
    developer = relationship("Developer")

