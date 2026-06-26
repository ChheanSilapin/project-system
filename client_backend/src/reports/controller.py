from __future__ import annotations

from fastapi import APIRouter, Depends
from src.auth.rbac import require_permissions
from src.reports.deps import get_report_service
from src.reports.service import ReportService
from src.reports.model import DashboardSummary



router = APIRouter(prefix="/reports", tags=["reports"]) 


@router.get("/summary", response_model=DashboardSummary, dependencies=[Depends(require_permissions(["reports:read"]))])
def get_summary(
    top_clients_limit: int = 5,
    service: ReportService = Depends(get_report_service),
) -> DashboardSummary:
    return service.summary(top_clients_limit=top_clients_limit)
