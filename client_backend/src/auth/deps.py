from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from src.core.settings import get_settings, Settings
from src.database.core import get_session
from src.auth.service import AuthService


def get_auth_service(
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> AuthService:
    return AuthService(session=session, settings=settings)

