from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from src.database.core import get_session
from src.core.settings import get_settings, Settings
from src.projects.service import ProjectService


def get_project_service(
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> ProjectService:
    return ProjectService(session=session, settings=settings)

