from __future__ import annotations

from typing import List, Optional, Tuple

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.core.settings import Settings
from src.entities.developer import Developer
from src.entities.user import User


class DeveloperService:
    def __init__(self, session: Session, settings: Settings):
        self.session = session
        self.settings = settings

    # Create developer profile linked to the owner user (no 1:1 restriction)
    def create(self, owner_id: int, name: str, position: Optional[str], description: Optional[str]) -> Developer:
        user = self.session.get(User, owner_id)
        if not user:
            raise HTTPException(status_code=400, detail="Invalid owner_id")
        # No uniqueness constraint - allow multiple developers with same name
        dev = Developer(owner_id=owner_id, name=name, position=position, description=description)
        self.session.add(dev)
        self.session.commit()
        self.session.refresh(dev)
        return dev

    # Read operations
    def get(self, developer_id: int) -> Optional[Developer]:
        return self.session.get(Developer, developer_id)

    def get_by_owner_id(self, owner_id: int) -> Optional[Developer]:
        # Return the most recently created developer for this owner
        row = (
            self.session.execute(
                select(Developer).where(Developer.owner_id == owner_id).order_by(Developer.id.desc())
            ).scalar_one_or_none()
        )
        return row

    def list(self, limit: int = 50, offset: int = 0, q: Optional[str] = None) -> Tuple[List[Developer], int]:
        query = select(Developer)
        count_q = select(func.count()).select_from(Developer)
        if q:
            like = f"%{q}%"
            query = query.where(Developer.name.ilike(like))
            count_q = select(func.count()).select_from(select(Developer.id).where(Developer.name.ilike(like)).subquery())
        # Default ordering: newest first
        query = query.order_by(Developer.created_at.desc())

        total = self.session.execute(count_q).scalar_one()
        rows = self.session.execute(query.limit(limit).offset(offset)).scalars().all()
        return rows, int(total)

    # Update
    def update(self, developer_id: int, name: Optional[str], position: Optional[str], description: Optional[str]) -> Developer:
        dev = self.session.get(Developer, developer_id)
        if not dev:
            raise HTTPException(status_code=404, detail="Developer not found")
        if name is not None:
            dev.name = name
        if position is not None:
            dev.position = position
        if description is not None:
            dev.description = description
        self.session.add(dev)
        self.session.commit()
        self.session.refresh(dev)
        return dev

    # Delete
    def delete(self, developer_id: int) -> None:
        dev = self.session.get(Developer, developer_id)
        if not dev:
            return
        self.session.delete(dev)
        self.session.commit()

    def get_component_assignments(self, developer_id: int) -> List[dict]:
        """Get component assignments for a developer with project and component details."""
        from src.entities.component_assignment import ComponentAssignment
        from src.entities.project_component import ProjectComponent
        from src.entities.project import Project

        assignments = self.session.execute(
            select(
                ComponentAssignment.component_id,
                ProjectComponent.key.label('component_key'),
                ProjectComponent.project_id,
                Project.project_name
            )
            .join(ProjectComponent, ComponentAssignment.component_id == ProjectComponent.id)
            .join(Project, ProjectComponent.project_id == Project.id)
            .where(ComponentAssignment.developer_id == developer_id)
            .order_by(Project.project_name, ProjectComponent.key)
        ).all()

        return [
            {
                "project_id": int(assignment.project_id),
                "project_name": assignment.project_name,
                "component_id": int(assignment.component_id),
                "component_key": assignment.component_key,
            }
            for assignment in assignments
        ]

    # NOTE: list_projects method removed to reduce complexity
    # Use project listing with developer filters instead

