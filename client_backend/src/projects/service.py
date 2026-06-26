from __future__ import annotations

from typing import List, Optional, Tuple
from datetime import date

from fastapi import HTTPException
from sqlalchemy import select, func, and_
from sqlalchemy.orm import Session

from src.core.settings import Settings
from src.entities.project import Project
from src.entities.client import Client
from src.entities.developer import Developer
from src.entities.project_assignment import ProjectAssignment
from src.entities.project_component import ProjectComponent
from src.entities.component_assignment import ComponentAssignment


def _validate_dates(start_at: Optional[date], completed_at: Optional[date]) -> None:
    if start_at and completed_at and start_at > completed_at:
        raise HTTPException(status_code=400, detail="start_at must be before or equal to completed_at")


class ProjectService:
    def __init__(self, session: Session, settings: Settings):
        self.session = session
        self.settings = settings

    # CRUD
    def create(
        self,
        client_id: Optional[int],
        project_name: str,
        description: Optional[str],
        start_at: Optional[date],
        done_at: Optional[date],
        on_server: bool,
        created_by_user_id: Optional[int] = None,
    ) -> Project:
        _validate_dates(start_at, done_at)
        if client_id is not None:
            client = self.session.get(Client, client_id)
            if not client:
                raise HTTPException(status_code=400, detail="Invalid client_id")
        p = Project(
            client_id=client_id,
            project_name=project_name,
            description=description,
            start_at=start_at,
            done_at=done_at,
            on_server=on_server,
            user_id=created_by_user_id,
        )
        self.session.add(p)
        self.session.commit()
        self.session.refresh(p)
        return p

    def get(self, project_id: int) -> Optional[Project]:
        return self.session.get(Project, project_id)

    def list(
        self,
        limit: int = 50,
        offset: int = 0,
        q: Optional[str] = None,
        client_id: Optional[int] = None,
        status: Optional[str] = None,
    ) -> Tuple[List[Project], int]:
        query = select(Project)
        count_q = select(func.count()).select_from(Project)

        filters = []
        if client_id is not None:
            filters.append(Project.client_id == client_id)
        if status is not None:
            filters.append(Project.status == status)
        if q:
            filters.append(Project.project_name.ilike(f"%{q}%"))

        if filters:
            query = query.where(and_(*filters))
            count_q = select(func.count(Project.id)).where(and_(*filters))

        # Simple ordering: newest first
        query = query.order_by(Project.created_at.desc())

        total = self.session.execute(count_q).scalar_one()
        rows = self.session.execute(query.limit(limit).offset(offset)).scalars().all()
        return rows, int(total)

    def update(
        self,
        project_id: int,
        project_name: Optional[str] = None,
        description: Optional[str] = None,
        start_at: Optional[date] = None,
        completed_at: Optional[date] = None,
        status: Optional[str] = None,
    ) -> Project:
        p = self.session.get(Project, project_id)
        if not p:
            raise HTTPException(status_code=404, detail="Project not found")
        if start_at is not None or completed_at is not None:
            _validate_dates(start_at if start_at is not None else p.start_at, completed_at if completed_at is not None else p.completed_at)
        if project_name is not None:
            p.project_name = project_name
        if description is not None:
            p.description = description
        if start_at is not None:
            p.start_at = start_at
        if completed_at is not None:
            p.completed_at = completed_at
        if status is not None:
            p.status = status
        self.session.add(p)
        self.session.commit()
        self.session.refresh(p)
        return p

    def delete(self, project_id: int) -> None:
        p = self.session.get(Project, project_id)
        if not p:
            return
        self.session.delete(p)
        self.session.commit()

    def get_project_components(self, project_id: int) -> List[ProjectComponent]:
        """Get components for a project."""
        components = self.session.execute(
            select(ProjectComponent)
            .where(ProjectComponent.project_id == project_id)
            .order_by(ProjectComponent.key)
        ).scalars().all()
        return list(components)

    def update_component(
        self,
        component_id: int,
        key: Optional[str] = None,
        repo_url: Optional[str] = None,
        app_url: Optional[str] = None,
        server_url: Optional[str] = None,
        start_at: Optional[date] = None,
        completed_at: Optional[date] = None,
    ) -> ProjectComponent:
        """Update an individual project component."""
        component = self.session.get(ProjectComponent, component_id)
        if not component:
            raise HTTPException(status_code=404, detail="Component not found")
        
        # Validate key uniqueness if changing
        if key is not None and key != component.key:
            existing = self.session.execute(
                select(ProjectComponent)
                .where(ProjectComponent.project_id == component.project_id)
                .where(ProjectComponent.key == key)
                .where(ProjectComponent.id != component_id)
            ).scalar_one_or_none()
            
            if existing:
                raise HTTPException(status_code=400, detail="Component key already exists in this project")
        
        # Validate dates if provided
        if start_at is not None or completed_at is not None:
            final_start = start_at if start_at is not None else component.start_at
            final_completed = completed_at if completed_at is not None else component.completed_at
            if final_start and final_completed and final_start > final_completed:
                raise HTTPException(status_code=400, detail="start_at must be before or equal to completed_at")
        
        # Update fields
        if key is not None:
            component.key = key
        if repo_url is not None:
            component.repo_url = repo_url
        if app_url is not None:
            component.app_url = app_url
        if server_url is not None:
            component.server_url = server_url
        if start_at is not None:
            component.start_at = start_at
        if completed_at is not None:
            component.completed_at = completed_at
            
        self.session.add(component)
        self.session.commit()
        self.session.refresh(component)
        
        # Recompute project dates after component update
        self._recompute_project_dates(component.project_id)
        
        return component

    def update_component_assignments(
        self,
        component_id: int,
        add_developer_ids: List[int] = None,
        remove_developer_ids: List[int] = None,
    ) -> None:
        """Update component developer assignments by adding/removing developers."""
        if add_developer_ids is None:
            add_developer_ids = []
        if remove_developer_ids is None:
            remove_developer_ids = []

        # Verify component exists
        component = self.session.get(ProjectComponent, component_id)
        if not component:
            raise HTTPException(status_code=404, detail="Component not found")

        # Validate that all developers exist
        all_developer_ids = list(set(add_developer_ids + remove_developer_ids))
        if all_developer_ids:
            from src.entities.developer import Developer
            found_developers = self.session.execute(
                select(Developer.id).where(Developer.id.in_(all_developer_ids))
            ).scalars().all()
            found_set = set(int(d) for d in found_developers)
            missing = [d for d in all_developer_ids if d not in found_set]
            if missing:
                raise HTTPException(status_code=400, detail=f"Developers not found: {missing}")

        # Remove assignments (ignore if not assigned)
        if remove_developer_ids:
            # Delete existing assignments
            self.session.query(ComponentAssignment).filter(
                ComponentAssignment.component_id == component_id,
                ComponentAssignment.developer_id.in_(remove_developer_ids)
            ).delete(synchronize_session=False)

        # Add new assignments (ignore if already assigned)
        if add_developer_ids:
            # Get currently assigned developers
            existing_assignments = self.session.execute(
                select(ComponentAssignment.developer_id)
                .where(ComponentAssignment.component_id == component_id)
            ).scalars().all()
            existing_set = set(int(d) for d in existing_assignments)

            # Only add developers that aren't already assigned
            new_developer_ids = [d for d in add_developer_ids if d not in existing_set]
            for developer_id in new_developer_ids:
                assignment = ComponentAssignment(
                    component_id=component_id,
                    developer_id=developer_id
                )
                self.session.add(assignment)

        self.session.commit()

    # NOTE: Complex server update and developer listing removed for simplicity
    # Use simple project updates and component details instead

    def _recompute_project_dates(self, project_id: int) -> None:
        comps = (
            self.session.execute(select(ProjectComponent).where(ProjectComponent.project_id == project_id))
            .scalars()
            .all()
        )
        p = self.session.get(Project, project_id)
        if not p:
            return
        starts = [c.start_at for c in comps if c.start_at]
        dones = [c.completed_at for c in comps if c.completed_at]
        p.start_at = min(starts) if starts else None
        p.completed_at = max(dones) if dones else None
        self.session.add(p)
        self.session.commit()
