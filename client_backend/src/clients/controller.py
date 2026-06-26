from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status, Response

from src.auth.rbac import require_permissions
from src.clients.deps import get_client_service
from src.clients.service import ClientService
from src.clients.model import (
    ClientRead,
    ClientUpdate,
    ClientWithProjectCreate,
    ClientWithProjectCreateResponse,
)


router = APIRouter(prefix="/clients", tags=["clients"]) 


@router.get("", response_model=list[ClientRead], dependencies=[Depends(require_permissions(["clients:read"]))])
def list_clients(
    limit: int = 50,
    offset: int = 0,
    q: str | None = None,
    service: ClientService = Depends(get_client_service),
) -> list[ClientRead]:
    items, _ = service.list(limit=limit, offset=offset, q=q)
    return [
        ClientRead(
            id=c.id,  # type: ignore
            name=c.name,  # Updated field name
            description=c.description,
            email=c.email,
            phone=c.phone,
            created_at=c.created_at,
            project_names=service.get_project_names(c.id),  # type: ignore
        )
        for c in items
    ]


@router.post(
    "/with_project",
    response_model=ClientWithProjectCreateResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_permissions(["clients:write"]))],
)
def create_client_with_project(
    payload: ClientWithProjectCreate,
    service: ClientService = Depends(get_client_service),
) -> ClientWithProjectCreateResponse:
    return service.create_with_project(payload)


# Note: standalone client creation endpoint has been removed to avoid duplication.


@router.get("/{client_id}", response_model=ClientRead, dependencies=[Depends(require_permissions(["clients:read"]))])
def get_client(
    client_id: int,
    service: ClientService = Depends(get_client_service),
) -> ClientRead:
    c = service.get(client_id)
    if not c:
        raise HTTPException(status_code=404, detail="Client not found")
    return ClientRead(
        id=c.id, 
        name=c.name, 
        description=c.description, 
        email=c.email, 
        phone=c.phone, 
        created_at=c.created_at,
        project_names=service.get_project_names(c.id)
    )  # type: ignore


# NOTE: Standalone client creation endpoint removed - use /clients/with_project instead
# This ensures all clients are created with projects for consistency


@router.patch("/{client_id}", response_model=ClientRead, dependencies=[Depends(require_permissions(["clients:write"]))])
def update_client(
    client_id: int,
    payload: ClientUpdate,
    service: ClientService = Depends(get_client_service),
) -> ClientRead:
    """Update client details only."""
    c = service.update(client_id=client_id, name=payload.name, email=payload.email, description=payload.description, phone=payload.phone)
    return ClientRead(
        id=c.id, 
        name=c.name, 
        description=c.description, 
        email=c.email, 
        phone=c.phone, 
        created_at=c.created_at,
        project_names=service.get_project_names(c.id)
    )  # type: ignore


@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(require_permissions(["clients:write"]))],
)
def delete_client(
    client_id: int,
    service: ClientService = Depends(get_client_service),
) -> Response:
    service.delete(client_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# NOTE: Client projects listing removed - use GET /projects?client_id={id} instead
# This reduces endpoint duplication and provides consistent project filtering
