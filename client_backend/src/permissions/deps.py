from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from src.database.core import get_session
from src.core.settings import get_settings, Settings
from src.permissions.service import PermissionService


def get_permission_service(
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> PermissionService:
    return PermissionService(session=session, settings=settings)

