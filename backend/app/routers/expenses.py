"""Expense Intelligence & Monthly Corporate Card Reconciliation API routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse
from app.analytics import (
    get_expense_reconciliation_summary,
    get_expense_transactions,
    get_transaction_evidence,
)
from app.reports import (
    generate_reconciliation_report_csv,
    generate_reconciliation_report_markdown,
)

router = APIRouter(prefix="/api/expenses", tags=["Expense Intelligence"])


@router.get("/summary")
def expense_summary(
    billing_month: str | None = Query(default="2026-03", pattern=r"^(ALL|\d{4}-\d{2})$"),
    department_id: str | None = Query(default=None, pattern=r"^DEPT-\d{2}$"),
):
    return get_expense_reconciliation_summary(
        billing_month=billing_month,
        department_id=department_id,
    )


@router.get("/transactions")
def expense_transactions(
    billing_month: str | None = Query(default="2026-03", pattern=r"^(ALL|\d{4}-\d{2})$"),
    department_id: str | None = Query(default=None, pattern=r"^DEPT-\d{2}$"),
    exception_type: str | None = Query(
        default=None,
        pattern=r"^(any_exception|missing_receipt|suspected_duplicate|invoice_mismatch|threshold_exceeded|late_documentation|overlapping)$",
    ),
    reconciliation_status: str | None = Query(
        default=None,
        pattern=r"^(Reconciled|Needs Review|Exception|Pending Documentation)$",
    ),
    search: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=60, ge=1, le=250),
    offset: int = Query(default=0, ge=0),
):
    return get_expense_transactions(
        billing_month=billing_month,
        department_id=department_id,
        exception_type=exception_type,
        reconciliation_status=reconciliation_status,
        search=search,
        limit=limit,
        offset=offset,
    )


@router.get("/transactions/{transaction_id}")
def transaction_evidence(transaction_id: str):
    if not transaction_id.startswith("TXN-") or len(transaction_id) > 12:
        raise HTTPException(status_code=400, detail="Invalid transaction ID format.")
    evidence = get_transaction_evidence(transaction_id)
    if not evidence:
        raise HTTPException(status_code=404, detail="Transaction not found.")
    return evidence


@router.get("/report")
def download_reconciliation_report(
    billing_month: str | None = Query(default="2026-03", pattern=r"^(ALL|\d{4}-\d{2})$"),
    department_id: str | None = Query(default=None, pattern=r"^DEPT-\d{2}$"),
    format: str = Query(default="markdown", pattern=r"^(markdown|csv)$"),
):
    slug = billing_month or "all"
    if format == "csv":
        content = generate_reconciliation_report_csv(billing_month=billing_month, department_id=department_id)
        return PlainTextResponse(
            content=content,
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="reconciliation-report-{slug}.csv"'},
        )
    content = generate_reconciliation_report_markdown(billing_month=billing_month, department_id=department_id)
    return PlainTextResponse(
        content=content,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="reconciliation-report-{slug}.md"'},
    )
