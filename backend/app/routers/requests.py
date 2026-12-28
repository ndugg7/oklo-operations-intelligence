"""Operations Request Center API routes."""

from __future__ import annotations

from fastapi import APIRouter, Query
from app.analytics import get_requests_center

router = APIRouter(prefix="/api/requests", tags=["Operations Request Center"])


@router.get("")
def requests_center(
    department_id: str | None = Query(default=None, pattern=r"^DEPT-\d{2}$"),
    responsible_department_id: str | None = Query(default=None, pattern=r"^DEPT-\d{2}$"),
    category: str | None = Query(default=None, max_length=64),
    status: str | None = Query(
        default=None,
        pattern=r"^(Open|In Progress|Pending Employee Info|Escalated|Resolved)$",
    ),
    priority: str | None = Query(default=None, pattern=r"^(Urgent|High|Medium|Low)$"),
    search: str | None = Query(default=None, max_length=120),
    repeated_only: bool = False,
    overdue_only: bool = False,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    return get_requests_center(
        department_id=department_id,
        responsible_department_id=responsible_department_id,
        category=category,
        status=status,
        priority=priority,
        search=search,
        repeated_only=repeated_only,
        overdue_only=overdue_only,
        limit=limit,
        offset=offset,
    )
