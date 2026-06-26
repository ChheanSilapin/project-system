from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Response

from src.auth.rbac import require_permissions
from src.projects.deps import get_project_service
from src.projects.service import ProjectService
from src.projects.model import (
    ProjectRead,
    ProjectUpdate,
    ProjectComponentSummary,
    ProjectComponentUpdate,
    ComponentAssignmentUpdate,
)


router = APIRouter(prefix="/projects", tags=["projects"]) 


@router.get("", response_model=list[ProjectRead], dependencies=[Depends(require_permissions(["projects:read"]))])
def list_projects(
    limit: int = 50,
    offset: int = 0,
    q: str | None = None,
    client_id: int | None = None,
    status: str | None = None,
    service: ProjectService = Depends(get_project_service),
) -> list[ProjectRead]:
    """Simplified project listing with essential filters only."""
    items, _ = service.list(
        limit=limit,
        offset=offset,
        q=q,
        client_id=client_id,
        status=status,
    )
    return [
        ProjectRead(
            id=p.id,  # type: ignore
            client_id=p.client_id,
            project_name=p.project_name,
            description=p.description,
            start_at=p.start_at,
            completed_at=p.completed_at,  # Updated field name
            status=p.status or "planned",  # Provide default if None
            created_at=p.created_at,
            components=[
                ProjectComponentSummary(
                    id=c.id,  # type: ignore
                    key=c.key,
                    repo_url=c.repo_url,
                    app_url=c.app_url,
                    server_url=c.server_url,
                )
                for c in service.get_project_components(p.id)  # type: ignore
            ],
        )
        for p in items
    ]


# Note: standalone project creation endpoint removed in favor of client bundle create.


@router.get("/{project_id}", response_model=ProjectRead, dependencies=[Depends(require_permissions(["projects:read"]))])
def get_project(
    project_id: int,
    service: ProjectService = Depends(get_project_service),
) -> ProjectRead:
    p = service.get(project_id)
    if not p:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectRead(
        id=p.id,  # type: ignore
        client_id=p.client_id,
        project_name=p.project_name,
        description=p.description,
        start_at=p.start_at,
        completed_at=p.completed_at,  # Updated field name
        status=p.status or "planned",  # Provide default if None
        created_at=p.created_at,
        components=[
            ProjectComponentSummary(
                id=c.id,  # type: ignore
                key=c.key,
                repo_url=c.repo_url,
                app_url=c.app_url,
                server_url=c.server_url,
            )
            for c in service.get_project_components(p.id)  # type: ignore
        ],
    )


@router.patch("/{project_id}", response_model=ProjectRead, dependencies=[Depends(require_permissions(["projects:write"]))])
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    service: ProjectService = Depends(get_project_service),
) -> ProjectRead:
    """Update project details."""
    p = service.update(
        project_id=project_id,
        project_name=payload.project_name,
        description=payload.description,
        start_at=payload.start_at,
        completed_at=payload.completed_at,
        status=payload.status,
    )
    return ProjectRead(
        id=p.id,  # type: ignore
        client_id=p.client_id,
        project_name=p.project_name,
        description=p.description,
        start_at=p.start_at,
        completed_at=p.completed_at,
        status=p.status or "planned",  # Provide default if None
        created_at=p.created_at,
        components=[
            ProjectComponentSummary(
                id=c.id,  # type: ignore
                key=c.key,
                repo_url=c.repo_url,
                app_url=c.app_url,
                server_url=c.server_url,
            )
            for c in service.get_project_components(p.id)  # type: ignore
        ],
    )


@router.patch(
    "/{project_id}/components/{component_id}", 
    response_model=ProjectComponentSummary,
    dependencies=[Depends(require_permissions(["projects:write"]))]
)
def update_project_component(
    project_id: int,
    component_id: int,
    payload: ProjectComponentUpdate,
    service: ProjectService = Depends(get_project_service),
) -> ProjectComponentSummary:
    """Update a specific project component."""
    # Verify project exists
    project = service.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Update component and verify it belongs to this project
    component = service.update_component(
        component_id=component_id,
        key=payload.key,
        repo_url=payload.repo_url,
        app_url=payload.app_url,
        server_url=payload.server_url,
        start_at=payload.start_at,
        completed_at=payload.completed_at,
    )
    
    # Verify component belongs to the specified project
    if component.project_id != project_id:
        raise HTTPException(status_code=404, detail="Component not found in this project")
    
    return ProjectComponentSummary(
        id=component.id,  # type: ignore
        key=component.key,
        repo_url=component.repo_url,
        app_url=component.app_url,
        server_url=component.server_url,
    )


@router.patch(
    "/{project_id}/components/{component_id}/assignments",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions(["projects:write"]))]
)
def update_component_assignments(
    project_id: int,
    component_id: int,
    payload: ComponentAssignmentUpdate,
    service: ProjectService = Depends(get_project_service),
) -> dict:
    """Update component developer assignments by adding/removing developers."""
    # Verify project exists
    project = service.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Verify component belongs to this project
    components = service.get_project_components(project_id)
    component_ids = [c.id for c in components]
    if component_id not in component_ids:
        raise HTTPException(status_code=404, detail="Component not found in this project")

    # Update assignments
    service.update_component_assignments(
        component_id=component_id,
        add_developer_ids=payload.add_developer_ids,
        remove_developer_ids=payload.remove_developer_ids,
    )

    return {
        "message": "Component assignments updated successfully",
        "added_developers": len(payload.add_developer_ids),
        "removed_developers": len(payload.remove_developer_ids)
    }


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(require_permissions(["projects:write"]))],
)
def delete_project(
    project_id: int,
    service: ProjectService = Depends(get_project_service),
) -> Response:
    service.delete(project_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# NOTE: Developer listing removed to reduce complex join queries
# Developer assignments visible in component details instead


# NOTE: Project components endpoint removed - components are managed via client bundle operations only
# This simplifies the API and ensures consistency in component management


# NOTE: Component CRUD operations removed - components are managed via client bundle operations only
# This simplifies the API and ensures consistency in component management
