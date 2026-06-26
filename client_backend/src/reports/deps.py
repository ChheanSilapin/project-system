from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from src.core.settings import get_settings, Settings
from src.database.core import get_session
from src.reports.service import ReportService


def get_report_service(
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> ReportService:
    return ReportService(session=session, settings=settings)

