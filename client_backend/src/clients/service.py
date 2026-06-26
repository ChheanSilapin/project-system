from __future__ import annotations

from typing import List, Optional, Tuple
from datetime import date

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.core.settings import Settings
from src.entities.client import Client
from src.entities.project import Project
from src.entities.developer import Developer
from src.entities.project_component import ProjectComponent
from src.entities.component_assignment import ComponentAssignment
from src.clients.model import (
    ClientWithProjectCreate,
    ClientWithProjectCreateResponse,
)


class ClientService:
    def __init__(self, session: Session, settings: Settings):
        self.session = session
        self.settings = settings

    def create(self, name: str, email: str, description: Optional[str], phone: Optional[str]) -> Client:
        # Unique email
        existing = self.session.execute(select(Client).where(Client.email == email)).scalar_one_or_none()
        if existing:
            raise HTTPException(status_code=400, detail="Email already exists")
        client = Client(name=name, description=description, email=email, phone=phone)
        self.session.add(client)
        self.session.commit()
        self.session.refresh(client)
        return client

    def get(self, client_id: int) -> Optional[Client]:
        return self.session.get(Client, client_id)

    def list(self, limit: int = 50, offset: int = 0, q: Optional[str] = None) -> Tuple[List[Client], int]:
        query = select(Client)
        count_q = select(func.count()).select_from(Client)
        if q:
            like = f"%{q}%"
            query = query.where((Client.name.ilike(like)) | (Client.email.ilike(like)))
            count_q = select(func.count()).select_from(select(Client.id).where((Client.name.ilike(like)) | (Client.email.ilike(like))).subquery())
        # Default ordering: newest first
        query = query.order_by(Client.created_at.desc())

        total = self.session.execute(count_q).scalar_one()
        rows = self.session.execute(query.limit(limit).offset(offset)).scalars().all()
        return rows, int(total)

    def update(self, client_id: int, name: Optional[str], email: Optional[str], description: Optional[str], phone: Optional[str]) -> Client:
        client = self.session.get(Client, client_id)
        if not client:
            raise HTTPException(status_code=404, detail="Client not found")
        if email is not None and email != client.email:
            exists = self.session.execute(select(Client).where(Client.email == email, Client.id != client_id)).scalar_one_or_none()
            if exists:
                raise HTTPException(status_code=400, detail="Email already exists")
            client.email = email
        if name is not None:
            client.name = name
        if description is not None:
            client.description = description
        if phone is not None:
            client.phone = phone
        self.session.add(client)
        self.session.commit()
        self.session.refresh(client)
        return client

    def delete(self, client_id: int) -> None:
        client = self.session.get(Client, client_id)
        if not client:
            return
        self.session.delete(client)
        self.session.commit()

    def get_project_names(self, client_id: int) -> List[str]:
        """Get list of project names for a client."""
        projects = self.session.execute(
            select(Project.project_name)
            .where(Project.client_id == client_id)
            .order_by(Project.created_at.desc())
        ).scalars().all()
        return list(projects)

    # NOTE: list_projects removed - use project service with client_id filter instead

    # Compound create: client + project + components
    def _validate_developers(self, developer_ids: List[int]) -> None:
        if not developer_ids:
            return
        found = (
            self.session.execute(select(Developer.id).where(Developer.id.in_(developer_ids)))
            .scalars()
            .all()
        )
        found_set = set(int(i) for i in found)
        missing = [int(i) for i in developer_ids if int(i) not in found_set]
        if missing:
            raise HTTPException(status_code=400, detail={"code": "developer_not_found", "ids": missing})

    @staticmethod
    def _derive_project_dates(components: List[dict]) -> Tuple[Optional[date], Optional[date]]:
        starts = [c.get("start_at") for c in components if c.get("start_at") is not None]
        dones = [c.get("completed_at") for c in components if c.get("completed_at") is not None]
        start_at = min(starts) if starts else None
        done_at = max(dones) if dones else None
        return start_at, done_at

    def create_with_project(self, payload: ClientWithProjectCreate) -> ClientWithProjectCreateResponse:
        # Unique email
        existing = self.session.execute(select(Client).where(Client.email == str(payload.email))).scalar_one_or_none()
        if existing:
            raise HTTPException(status_code=400, detail="Email already exists")

        # Validate developer IDs
        all_ids: List[int] = []
        for comp in payload.components:
            all_ids.extend(int(i) for i in (comp.developer_ids or []))
        self._validate_developers(sorted(set(all_ids)))

        comps_for_dates = [
            {"start_at": c.start_at, "completed_at": c.completed_at} for c in payload.components
        ]
        derived_start, derived_done = self._derive_project_dates(comps_for_dates)

        component_ids: List[int] = []
        total_members_assigned = 0

        try:
            # Client
            client = Client(
                name=payload.name,
                description=payload.description,
                email=str(payload.email),
                phone=payload.phone,
            )
            self.session.add(client)
            self.session.flush()

            # Project
            project = Project(
                client_id=client.id,  # type: ignore[arg-type]
                project_name=payload.project_name,
                description=payload.project_description,  # Use project_description field
                start_at=derived_start,
                completed_at=derived_done,  # Updated field name
                status=payload.status,
            )
            self.session.add(project)
            self.session.flush()

            # Components + assignments
            for comp in payload.components:
                pc = ProjectComponent(
                    project_id=project.id,  # type: ignore[arg-type]
                    key=comp.key,
                    repo_url=str(comp.repo_url) if comp.repo_url is not None else None,
                    app_url=str(comp.app_url) if comp.app_url is not None else None,
                    start_at=comp.start_at,
                    completed_at=comp.completed_at,
                    server_url=str(comp.server_url) if comp.server_url is not None else None,  # Simplified
                )
                self.session.add(pc)
                self.session.flush()
                component_ids.append(pc.id)  # type: ignore[arg-type]

                unique_dev_ids = sorted(set(int(i) for i in (comp.developer_ids or [])))
                for did in unique_dev_ids:
                    self.session.add(ComponentAssignment(component_id=pc.id, developer_id=int(did)))
                total_members_assigned += len(unique_dev_ids)
                
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

        return ClientWithProjectCreateResponse(
            client_id=int(client.id),  # type: ignore[arg-type]
            project_id=int(project.id),  # type: ignore[arg-type]
            component_ids=[int(i) for i in component_ids],
            total_components=len(component_ids),
            total_members_assigned=total_members_assigned,
            message="Client, project and components created successfully",
        )

    # NOTE: Complex bundle update removed for simplicity
    # Use separate client and project update endpoints instead
    # This makes operations more predictable and easier to test

