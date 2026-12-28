"""Executive Overview API routes."""

from __future__ import annotations

from fastapi import APIRouter, Query
from app.analytics import get_executive_overview

router = APIRouter(prefix="/api/overview", tags=["Executive Overview"])


@router.get("")
def executive_overview(
    department_id: str | None = Query(default=None, pattern=r"^DEPT-\d{2}$"),
    start_date: str | None = Query(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$"),
    end_date: str | None = Query(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$"),
):
    return get_executive_overview(
        department_id=department_id,
        start_date=start_date,
        end_date=end_date,
    )
