from __future__ import annotations

from fastapi import APIRouter, Depends, status, Response

from src.auth.rbac import require_permissions
from src.assignments.deps import get_assignment_service
from src.assignments.service import AssignmentService
from src.assignments.model import AssignmentCreate, AssignmentRead


router = APIRouter(prefix="/assignments", tags=["assignments"]) 


@router.get("", response_model=list[AssignmentRead], dependencies=[Depends(require_permissions(["projects:read"]))])
def list_assignments(
    limit: int = 50,
    offset: int = 0,
    project_id: int | None = None,
    developer_id: int | None = None,
    service: AssignmentService = Depends(get_assignment_service),
) -> list[AssignmentRead]:
    items, _ = service.list(limit=limit, offset=offset, project_id=project_id, developer_id=developer_id)
    return [AssignmentRead(id=a.id, project_id=a.project_id, developer_id=a.developer_id) for a in items]  # type: ignore


@router.post("", response_model=AssignmentRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_permissions(["projects:assign"]))])
def create_assignment(
    payload: AssignmentCreate,
    service: AssignmentService = Depends(get_assignment_service),
) -> AssignmentRead:
    a = service.create(payload.project_id, payload.developer_id)
    return AssignmentRead(id=a.id, project_id=a.project_id, developer_id=a.developer_id)  # type: ignore


@router.delete(
    "/{assignment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(require_permissions(["projects:assign"]))],
)
def delete_assignment(
    assignment_id: int,
    service: AssignmentService = Depends(get_assignment_service),
) -> Response:
    service.delete(assignment_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
