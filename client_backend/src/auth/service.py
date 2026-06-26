import os
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from sqlalchemy import select

from src.database.core import get_session
from src.entities.user import User
from src.entities.role import Role
from src.core.settings import Settings


# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
REFRESH_SECRET_KEY = os.getenv("REFRESH_SECRET_KEY", SECRET_KEY)
REFRESH_TOKEN_EXPIRE_MINUTES = int(os.getenv("REFRESH_TOKEN_EXPIRE_MINUTES", "43200"))

# Use pbkdf2_sha256 to avoid platform-specific bcrypt backend issues
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
http_bearer = HTTPBearer(auto_error=True)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None, token_version: Optional[int] = None) -> str:
    to_encode = data.copy()
    if token_version is not None:
        to_encode["tver"] = int(token_version)
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
    
def access_token_expires_in(expires_delta: Optional[timedelta] = None) -> int:
    """Return seconds until expiry for responses."""
    return int((expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)).total_seconds())


def create_refresh_token(user_id: int, token_version: int, expires_delta: Optional[timedelta] = None) -> str:
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES))
    payload = {"sub": str(user_id), "tver": int(token_version), "type": "refresh", "exp": expire}
    return jwt.encode(payload, REFRESH_SECRET_KEY, algorithm=ALGORITHM)


def refresh_token_expires_in(expires_delta: Optional[timedelta] = None) -> int:
    return int((expires_delta or timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES)).total_seconds())


def get_user_by_username(session: Session, username: str) -> Optional[User]:
    result = session.execute(select(User).where(User.user_name == username))
    return result.scalar_one_or_none()


def get_user_by_id(session: Session, user_id: int) -> Optional[User]:
    result = session.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


def authenticate_user(session: Session, username: str, password: str) -> Optional[User]:
    user = get_user_by_username(session, username)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    if user.status != "active":
        return None
    return user


def ensure_role(session: Session, role_id: Optional[int]) -> int:
    if role_id is not None:
        role = session.get(Role, role_id)
        if not role:
            raise HTTPException(status_code=400, detail="Invalid role_id")
        return role_id

    # Try to find a default role named 'user'
    role = session.execute(select(Role).where(Role.name == "user")).scalar_one_or_none()
    if role:
        return role.id  # type: ignore

    # Create default 'user' role if not exists
    new_role = Role(name="user")
    session.add(new_role)
    session.commit()
    session.refresh(new_role)
    return new_role.id  # type: ignore


def change_user_password(session: Session, user: User, current_password: str, new_password: str) -> None:
    # Refresh from DB to ensure latest
    db_user = session.get(User, user.id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    if not verify_password(current_password, db_user.password_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    db_user.password_hash = get_password_hash(new_password)
    session.add(db_user)
    session.commit()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(http_bearer),
    session: Session = Depends(get_session),
) -> User:
    token = credentials.credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        user_id = int(user_id)
        token_tver = int(payload.get("tver", 0))
    except (JWTError, ValueError):
        raise credentials_exception

    user = get_user_by_id(session, user_id)
    if user is None:
        raise credentials_exception
    # Enforce active status and token version match
    if getattr(user, "status", None) != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is not active")
    try:
        if int(getattr(user, "token_version", 0)) != token_tver:
            raise credentials_exception
    except Exception:
        raise credentials_exception
    return user


class AuthService:
    def __init__(self, session: Session, settings: Settings):
        self.session = session
        self.settings = settings

    # Registration
    def register_user(self, user_name: str, password: str, role_id: Optional[int]) -> User:
        existing = self.session.execute(select(User).where(User.user_name == user_name)).scalar_one_or_none()
        if existing:
            raise HTTPException(status_code=400, detail="Username already registered")
        role_id_final = ensure_role(self.session, role_id)
        user = User(
            user_name=user_name,
            password_hash=get_password_hash(password),
            role_id=role_id_final,
            status="active",
            last_login=None,
        )
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    # Login
    def login_and_issue_tokens(self, username: str, password: str) -> tuple[str, int, str, int]:
        user = authenticate_user(self.session, username, password)
        if not user:
            raise HTTPException(status_code=400, detail="Incorrect username or password")
        try:
            user.last_login = datetime.now(timezone.utc)  # type: ignore[attr-defined]
            self.session.add(user)
            self.session.commit()
        except Exception:
            self.session.rollback()
        tver = int(getattr(user, "token_version", 0))
        access = create_access_token({"sub": str(user.id)}, token_version=tver)  # type: ignore[arg-type]
        refresh = create_refresh_token(int(user.id), tver)  # type: ignore[arg-type]
        return access, access_token_expires_in(), refresh, refresh_token_expires_in()

    # Refresh
    def exchange_refresh_token(self, refresh_token: str) -> tuple[str, int]:
        """Validate refresh token and issue a new access token only.
        The same refresh token remains valid until expiry; it is not reissued here."""
        try:
            payload = jwt.decode(refresh_token, REFRESH_SECRET_KEY, algorithms=[ALGORITHM])
            if payload.get("type") != "refresh":
                raise JWTError("Invalid token type")
            user_id = int(payload.get("sub"))
            token_tver = int(payload.get("tver", 0))
        except Exception:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        user = get_user_by_id(self.session, user_id)
        if not user or getattr(user, "status", None) != "active":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
        try:
            if int(getattr(user, "token_version", 0)) != token_tver:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
        except Exception:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        # No rotation: keep token_version as-is; issue new access token only
        access = create_access_token({"sub": str(user.id)}, token_version=token_tver)  # type: ignore[arg-type]
        return access, access_token_expires_in()

    # Change password
    def change_password(self, user: User, current_password: str, new_password: str) -> None:
        change_user_password(self.session, user, current_password, new_password)
        # Bump token version to revoke tokens after password change
        db_user = self.session.get(User, user.id)
        if db_user:
            try:
                db_user.token_version = int(getattr(db_user, "token_version", 0)) + 1  # type: ignore[attr-defined]
                self.session.add(db_user)
                self.session.commit()
            except Exception:
                self.session.rollback()
