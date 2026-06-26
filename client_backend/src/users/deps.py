from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from src.database.core import get_session
from src.core.settings import get_settings, Settings
from src.users.service import UserService


def get_user_service(
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> UserService:
    return UserService(session=session, settings=settings)

