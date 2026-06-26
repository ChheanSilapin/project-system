from __future__ import annotations

from typing import List, Optional, Tuple

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.core.settings import Settings
from src.entities.project_assignment import ProjectAssignment
from src.entities.project import Project
from src.entities.developer import Developer


class AssignmentService:
    def __init__(self, session: Session, settings: Settings):
        self.session = session
        self.settings = settings

    def list(self, limit: int = 50, offset: int = 0, project_id: Optional[int] = None, developer_id: Optional[int] = None) -> Tuple[List[ProjectAssignment], int]:
        query = select(ProjectAssignment)
        count_q = select(func.count()).select_from(ProjectAssignment)
        if project_id is not None:
            query = query.where(ProjectAssignment.project_id == project_id)
            count_q = select(func.count()).select_from(select(ProjectAssignment.id).where(ProjectAssignment.project_id == project_id).subquery())
        if developer_id is not None:
            query = query.where(ProjectAssignment.developer_id == developer_id)
            count_q = select(func.count()).select_from(select(ProjectAssignment.id).where(ProjectAssignment.developer_id == developer_id).subquery())
        total = self.session.execute(count_q).scalar_one()
        rows = self.session.execute(query.limit(limit).offset(offset)).scalars().all()
        return rows, int(total)

    def create(self, project_id: int, developer_id: int) -> ProjectAssignment:
        # Validate foreigns
        if not self.session.get(Project, project_id):
            raise HTTPException(status_code=400, detail="Invalid project_id")
        if not self.session.get(Developer, developer_id):
            raise HTTPException(status_code=400, detail="Invalid developer_id")
        # Uniqueness check
        existing = self.session.execute(
            select(ProjectAssignment).where(
                ProjectAssignment.project_id == project_id, ProjectAssignment.developer_id == developer_id
            )
        ).scalar_one_or_none()
        if existing:
            raise HTTPException(status_code=409, detail="Assignment already exists")
        row = ProjectAssignment(project_id=project_id, developer_id=developer_id)
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return row

    def delete(self, assignment_id: int) -> None:
        row = self.session.get(ProjectAssignment, assignment_id)
        if not row:
            return
        self.session.delete(row)
        self.session.commit()

