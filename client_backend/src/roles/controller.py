from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status, Response

from src.auth.rbac import require_permissions
from src.roles.deps import get_role_service
from src.roles.service import RoleService
from src.roles.model import RoleCreate, RoleUpdate, RoleRead, RolePermissionsAssign



router = APIRouter(prefix="/roles", tags=["roles"]) 


@router.get("", response_model=list[RoleRead], dependencies=[Depends(require_permissions(["roles:read"]))])
def list_roles(limit: int = 50, offset: int = 0, q: str | None = None, service: RoleService = Depends(get_role_service)) -> list[RoleRead]:
    roles, _ = service.list(limit=limit, offset=offset, q=q)
    return [
        RoleRead(
            id=r.id,  # type: ignore
            name=r.name,
            description=r.description,
            created_at=r.created_at,
            updated_at=r.updated_at,
        )
        for r in roles
    ]


@router.post("", response_model=RoleRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_permissions(["roles:write"]))])
def create_role(payload: RoleCreate, service: RoleService = Depends(get_role_service)) -> RoleRead:
    role = service.create(name=payload.name, description=payload.description)
    return RoleRead(
        id=role.id,  # type: ignore
        name=role.name,
        description=role.description,
        created_at=role.created_at,
        updated_at=role.updated_at,
    )


@router.get("/{role_id}", response_model=RoleRead, dependencies=[Depends(require_permissions(["roles:read"]))])
def get_role(role_id: int, service: RoleService = Depends(get_role_service)) -> RoleRead:
    role = service.get(role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return RoleRead(
        id=role.id,  # type: ignore
        name=role.name,
        description=role.description,
        created_at=role.created_at,
        updated_at=role.updated_at,
    )


@router.patch("/{role_id}", response_model=RoleRead, dependencies=[Depends(require_permissions(["roles:write"]))])
def update_role(role_id: int, payload: RoleUpdate, service: RoleService = Depends(get_role_service)) -> RoleRead:
    role = service.update(role_id, name=payload.name, description=payload.description)
    return RoleRead(
        id=role.id,  # type: ignore
        name=role.name,
        description=role.description,
        created_at=role.created_at,
        updated_at=role.updated_at,
    )


@router.delete(
    "/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(require_permissions(["roles:write"]))],
)
def delete_role(
    role_id: int,
    service: RoleService = Depends(get_role_service),
) -> Response:
    service.delete(role_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{role_id}/permissions", response_model=list[str], dependencies=[Depends(require_permissions(["roles:read"]))])
def list_role_permissions(role_id: int, service: RoleService = Depends(get_role_service)) -> list[str]:
    perms = service.list_permissions(role_id)
    return [p.name for p in perms]


@router.post("/{role_id}/permissions", response_model=list[str], dependencies=[Depends(require_permissions(["roles:write"]))])
def assign_role_permissions(role_id: int, payload: RolePermissionsAssign, service: RoleService = Depends(get_role_service)) -> list[str]:
    perms = service.assign_permissions(role_id, payload.permission_ids)
    return [p.name for p in perms]


@router.delete(
    "/{role_id}/permissions/{permission_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(require_permissions(["roles:write"]))],
)
def unassign_role_permission(
    role_id: int,
    permission_id: int,
    service: RoleService = Depends(get_role_service),
) -> Response:
    service.unassign_permission(role_id, permission_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
