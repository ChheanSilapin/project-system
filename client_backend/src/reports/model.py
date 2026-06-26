from __future__ import annotations

from typing import Dict, List, Optional
from pydantic import BaseModel


class TopClientItem(BaseModel):
    client_id: int
    full_name: Optional[str] = None
    project_count: int


class DashboardSummary(BaseModel):
    # Users / Roles / Permissions
    total_users: int
    users_by_status: Dict[str, int]
    total_roles: int
    total_permissions: int

    # Domain entities
    total_developers: int
    total_clients: int
    total_projects: int

    # Projects breakdown
    total_assignments: int
    projects_with_assignments: int
    projects_without_assignments: int
    developers_assigned: int
    developers_unassigned: int

    # Highlights
    top_clients_by_projects: List[TopClientItem]

