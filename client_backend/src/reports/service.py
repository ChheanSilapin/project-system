from __future__ import annotations

from typing import Dict

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.core.settings import Settings
from src.entities.user import User
from src.entities.role import Role
from src.entities.permission import Permission
from src.entities.developer import Developer
from src.entities.client import Client
from src.entities.project import Project
from src.entities.project_assignment import ProjectAssignment
from src.reports.model import DashboardSummary, TopClientItem


class ReportService:
    def __init__(self, session: Session, settings: Settings):
        self.session = session
        self.settings = settings

    def summary(self, top_clients_limit: int = 5) -> DashboardSummary:
        # Counts
        total_users = int(self.session.execute(select(func.count()).select_from(User)).scalar_one())
        total_roles = int(self.session.execute(select(func.count()).select_from(Role)).scalar_one())
        total_permissions = int(self.session.execute(select(func.count()).select_from(Permission)).scalar_one())
        total_developers = int(self.session.execute(select(func.count()).select_from(Developer)).scalar_one())
        total_clients = int(self.session.execute(select(func.count()).select_from(Client)).scalar_one())
        total_projects = int(self.session.execute(select(func.count()).select_from(Project)).scalar_one())
        total_assignments = int(self.session.execute(select(func.count()).select_from(ProjectAssignment)).scalar_one())

        # Users by status
        rows = self.session.execute(select(User.status, func.count()).group_by(User.status)).all()
        users_by_status: Dict[str, int] = {str(status or "unknown"): int(cnt) for status, cnt in rows}

        # Projects breakdown  
        projects_with_assignments = int(
            self.session.execute(select(func.count(func.distinct(ProjectAssignment.project_id)))).scalar_one()
        )
        developers_assigned = int(
            self.session.execute(select(func.count(func.distinct(ProjectAssignment.developer_id)))).scalar_one()
        )
        projects_without_assignments = max(0, total_projects - projects_with_assignments)
        developers_unassigned = max(0, total_developers - developers_assigned)

        # Top clients by project count
        top_rows = self.session.execute(
            select(Project.client_id, func.count().label("cnt"))
            .where(Project.client_id.is_not(None))
            .group_by(Project.client_id)
            .order_by(func.count().desc())
            .limit(top_clients_limit)
        ).all()
        # Fetch names for the top list
        client_ids = [int(cid) for cid, _ in top_rows]
        names_map: Dict[int, str] = {}
        if client_ids:
            name_rows = self.session.execute(select(Client.id, Client.name).where(Client.id.in_(client_ids))).all()
            names_map = {int(i): str(n) for i, n in name_rows}
        top_clients = [TopClientItem(client_id=int(cid), full_name=names_map.get(int(cid)), project_count=int(cnt)) for cid, cnt in top_rows]

        return DashboardSummary(
            total_users=total_users,
            users_by_status=users_by_status,
            total_roles=total_roles,
            total_permissions=total_permissions,
            total_developers=total_developers,
            total_clients=total_clients,
            total_projects=total_projects,
            total_assignments=total_assignments,
            projects_with_assignments=projects_with_assignments,
            projects_without_assignments=projects_without_assignments,
            developers_assigned=developers_assigned,
            developers_unassigned=developers_unassigned,
            top_clients_by_projects=top_clients,
        )

