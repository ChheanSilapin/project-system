from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status, Response

from src.auth.rbac import require_permissions
from src.users.deps import get_user_service
from src.users.service import UserService
from src.users.model import UserCreateAdmin, UserUpdate, UserRead


router = APIRouter(prefix="/users", tags=["users"]) 


@router.get("", response_model=list[UserRead], dependencies=[Depends(require_permissions(["users:read"]))])
def list_users(limit: int = 50, offset: int = 0, service: UserService = Depends(get_user_service)) -> list[UserRead]:
    items, _total = service.list_users(limit=limit, offset=offset)
    return [
        UserRead(
            id=u.id,  # type: ignore
            user_name=u.user_name,
            role_id=u.role_id,
            status=u.status,
            created_at=u.created_at,
            updated_at=u.updated_at,
        )
        for u in items
    ]

@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_permissions(["users:write"]))])
def create_user(payload: UserCreateAdmin, service: UserService = Depends(get_user_service)) -> UserRead:
    user = service.create_user(
        user_name=payload.user_name,
        password=payload.password,
        role_id=payload.role_id,
        status=payload.status,
    )
    return UserRead(
        id=user.id,  # type: ignore
        user_name=user.user_name,
        role_id=user.role_id,
        status=user.status,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.get("/{user_id}", response_model=UserRead, dependencies=[Depends(require_permissions(["users:read"]))])
def get_user(user_id: int, service: UserService = Depends(get_user_service)) -> UserRead:
    user = service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserRead(
        id=user.id,  # type: ignore
        user_name=user.user_name,
        role_id=user.role_id,
        status=user.status,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.patch("/{user_id}", response_model=UserRead, dependencies=[Depends(require_permissions(["users:write"]))])
def update_user(user_id: int, payload: UserUpdate, service: UserService = Depends(get_user_service)) -> UserRead:
    user = service.update_user(user_id, user_name=payload.user_name, role_id=payload.role_id, status=payload.status)
    return UserRead(
        id=user.id,  # type: ignore
        user_name=user.user_name,
        role_id=user.role_id,
        status=user.status,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(require_permissions(["users:write"]))],
)
def delete_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
) -> Response:
    service.delete_user(user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# Developer profile is no longer managed via nested user routes. Use /developers endpoints instead.
