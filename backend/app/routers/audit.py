"""Internal Audit and Compliance API routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse
from app.analytics import get_audit_control_detail, get_audit_dashboard
from app.reports import generate_audit_report_csv, generate_audit_report_markdown

router = APIRouter(prefix="/api/audit", tags=["Audit and Compliance"])


@router.get("")
def audit_dashboard(
    quarter: str | None = Query(default="2026-Q1", pattern=r"^(ALL|2025-Q2|2025-Q3|2025-Q4|2026-Q1)$"),
    department_id: str | None = Query(default=None, pattern=r"^DEPT-\d{2}$"),
):
    return get_audit_dashboard(quarter=quarter, department_id=department_id)


@router.get("/controls/{control_id}")
def audit_control_detail(control_id: str):
    if not control_id.startswith("AUD-") or len(control_id) > 10:
        raise HTTPException(status_code=400, detail="Invalid control ID format.")
    detail = get_audit_control_detail(control_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Audit control not found.")
    return detail


@router.get("/report")
def download_audit_report(
    quarter: str | None = Query(default="2026-Q1", pattern=r"^(ALL|2025-Q2|2025-Q3|2025-Q4|2026-Q1)$"),
    department_id: str | None = Query(default=None, pattern=r"^DEPT-\d{2}$"),
    format: str = Query(default="markdown", pattern=r"^(markdown|csv)$"),
):
    slug = quarter or "all"
    if format == "csv":
        content = generate_audit_report_csv(quarter=quarter, department_id=department_id)
        return PlainTextResponse(
            content=content,
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="quarterly-audit-report-{slug}.csv"'},
        )
    content = generate_audit_report_markdown(quarter=quarter, department_id=department_id)
    return PlainTextResponse(
        content=content,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="quarterly-audit-report-{slug}.md"'},
    )
