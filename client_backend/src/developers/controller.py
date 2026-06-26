from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status, Response
from src.auth.rbac import require_permissions
from src.developers.deps import get_developer_service
from src.developers.service import DeveloperService
from src.developers.model import DeveloperUpdate, DeveloperRead, DeveloperCreate, DeveloperComponentAssignment
from src.auth.service import get_current_user
from src.entities.user import User



router = APIRouter(prefix="/developers", tags=["developers"]) 


@router.get("", response_model=list[DeveloperRead], dependencies=[Depends(require_permissions(["developers:read"]))])
def list_developers(
    limit: int = 50,
    offset: int = 0,
    q: str | None = None,
    service: DeveloperService = Depends(get_developer_service),
) -> list[DeveloperRead]:
    items, _ = service.list(limit=limit, offset=offset, q=q)
    return [
        DeveloperRead(
            id=d.id,  # type: ignore
            owner_id=d.owner_id,  # Updated field name
            name=d.name,          # Updated field name
            position=d.position,
            description=d.description,
            created_at=d.created_at,
            component_assignments=[
                DeveloperComponentAssignment(**assignment)
                for assignment in service.get_component_assignments(d.id)  # type: ignore
            ],
        )
        for d in items
    ]


@router.post(
    "",
    response_model=DeveloperRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_permissions(["developers:write"]))],
)
def create_developer(
    payload: DeveloperCreate,
    current_user: User = Depends(get_current_user),
    service: DeveloperService = Depends(get_developer_service),
) -> DeveloperRead:
    d = service.create(
        owner_id=current_user.id,  # type: ignore[arg-type]  # Updated parameter name
        name=payload.name,         # Updated parameter name
        position=payload.position,
        description=payload.description,
    )
    return DeveloperRead(
        id=d.id,  # type: ignore
        owner_id=d.owner_id,       # Updated field name
        name=d.name,               # Updated field name
        position=d.position,
        description=d.description,
        created_at=d.created_at,
        component_assignments=[
            DeveloperComponentAssignment(**assignment)
            for assignment in service.get_component_assignments(d.id)  # type: ignore
        ],
    )


@router.get("/{developer_id}", response_model=DeveloperRead, dependencies=[Depends(require_permissions(["developers:read"]))])
def get_developer(
    developer_id: int,
    service: DeveloperService = Depends(get_developer_service),
) -> DeveloperRead:
    d = service.get(developer_id)
    if not d:
        raise HTTPException(status_code=404, detail="Developer not found")
    return DeveloperRead(
        id=d.id,
        owner_id=d.owner_id,
        name=d.name,
        position=d.position,
        description=d.description,
        created_at=d.created_at,
        component_assignments=[
            DeveloperComponentAssignment(**assignment)
            for assignment in service.get_component_assignments(d.id)  # type: ignore
        ]
    )  # type: ignore


@router.patch("/{developer_id}", response_model=DeveloperRead, dependencies=[Depends(require_permissions(["developers:write"]))])
def update_developer(
    developer_id: int,
    payload: DeveloperUpdate,
    service: DeveloperService = Depends(get_developer_service),
) -> DeveloperRead:
    d = service.update(developer_id, name=payload.name, position=payload.position, description=payload.description)
    return DeveloperRead(
        id=d.id,
        owner_id=d.owner_id,
        name=d.name,
        position=d.position,
        description=d.description,
        created_at=d.created_at,
        component_assignments=[
            DeveloperComponentAssignment(**assignment)
            for assignment in service.get_component_assignments(d.id)  # type: ignore
        ]
    )  # type: ignore


@router.delete(
    "/{developer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(require_permissions(["developers:write"]))],
)
def delete_developer(
    developer_id: int,
    service: DeveloperService = Depends(get_developer_service),
) -> Response:
    service.delete(developer_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# NOTE: Developer-project lookup removed to reduce complexity
# Use project listing with filters instead for better performance
