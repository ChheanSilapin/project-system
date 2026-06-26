from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from src.auth.rbac import require_permissions
from src.permissions.deps import get_permission_service
from src.permissions.service import PermissionService
from src.permissions.model import PermissionRead


router = APIRouter(prefix="/permissions", tags=["permissions"]) 


@router.get("", response_model=list[PermissionRead], dependencies=[Depends(require_permissions(["permissions:read"]))])
def list_permissions(limit: int = 100, offset: int = 0, q: str | None = None, service: PermissionService = Depends(get_permission_service)) -> list[PermissionRead]:
    items, _ = service.list(limit=limit, offset=offset, q=q)
    return [
        PermissionRead(
            id=p.id,  # type: ignore
            name=p.name,
            description=p.description,
            created_at=p.created_at,
            updated_at=p.updated_at,
        )
        for p in items
    ]


@router.get("/{permission_id}", response_model=PermissionRead, dependencies=[Depends(require_permissions(["permissions:read"]))])
def get_permission(permission_id: int, service: PermissionService = Depends(get_permission_service)) -> PermissionRead:
    p = service.get(permission_id)
    if not p:
        raise HTTPException(status_code=404, detail="Permission not found")
    return PermissionRead(id=p.id, name=p.name, description=p.description, created_at=p.created_at, updated_at=p.updated_at)  # type: ignore

# Note: Permissions are managed via seeds/migrations. No create/update/delete endpoints are exposed.
