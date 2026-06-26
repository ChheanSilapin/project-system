from fastapi import APIRouter, Depends, status, Response, Request, Body
from sqlalchemy.orm import Session

from src.auth.model import UserRead, Token, PasswordChange, LoginRequest
from src.auth.service import get_current_user
from src.auth.deps import get_auth_service
from src.auth.service import AuthService
from src.entities.user import User
from src.database.core import get_session
from src.auth.rbac import get_effective_permissions
from src.core.settings import get_settings, Settings

router = APIRouter(prefix="/auth", tags=["auth"])


# Registration moved to /users (admin-only). This endpoint is intentionally removed.


@router.post("/login", response_model=Token)
def login(
    response: Response,
    payload: LoginRequest = Body(..., example={"user_name": "admin", "password": "Admin123!"}),
    service: AuthService = Depends(get_auth_service),
    settings: Settings = Depends(get_settings),
) -> Token:
    access, access_expires, refresh, refresh_expires = service.login_and_issue_tokens(
        payload.user_name, payload.password
    )
    # Set HttpOnly refresh cookie; SameSite/secure tuned by environment
    env = (settings.environment or "dev").lower()
    cookie_secure = env != "dev"
    cookie_samesite = "lax" if env == "dev" else "none"
    response.set_cookie(
        key="rt",
        value=refresh,
        httponly=True,
        secure=cookie_secure,
        samesite=cookie_samesite,  # type: ignore[arg-type]
        path="/auth/refresh",
        max_age=refresh_expires if refresh_expires else None,
    )
    # Do not expose refresh token in body
    return Token(access_token=access, expires_in=access_expires, refresh_token=None, refresh_expires_in=None)


@router.get("/me", response_model=UserRead)
async def read_users_me(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> UserRead:
    perms = sorted(get_effective_permissions(session, current_user))
    return UserRead(
        id=current_user.id,  # type: ignore
        user_name=current_user.user_name,
        role_id=current_user.role_id,
        status=current_user.status,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at,
        permissions=perms,
    )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    request: Request,
    response: Response,
    service: AuthService = Depends(get_auth_service),
    settings: Settings = Depends(get_settings),
) -> Token:
    refresh_cookie = request.cookies.get("rt")
    if not refresh_cookie:
        # Align with 401 for invalid refresh
        return Response(status_code=status.HTTP_401_UNAUTHORIZED)
    access, access_expires = service.exchange_refresh_token(refresh_cookie)
    # Optional re-set cookie (same value) to ensure attributes; not rotating here
    env = (settings.environment or "dev").lower()
    cookie_secure = env != "dev"
    cookie_samesite = "lax" if env == "dev" else "none"
    response.set_cookie(
        key="rt",
        value=refresh_cookie,
        httponly=True,
        secure=cookie_secure,
        samesite=cookie_samesite,  # type: ignore[arg-type]
        path="/auth/refresh",
    )
    return Token(access_token=access, expires_in=access_expires)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def logout(
    response: Response,
    _: User = Depends(get_current_user),
) -> Response:
    # Remove refresh cookie on logout (stateless access tokens are just discarded client-side)
    response.delete_cookie(key="rt", path="/auth/refresh")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/change-password")
async def change_password(
    payload: PasswordChange,
    current_user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
) -> dict:
    service.change_password(current_user, payload.current_password, payload.new_password)
    return {"detail": "Password changed"}
