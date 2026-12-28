"""
Downloadable management and reconciliation report generators (CSV and Markdown).

All metrics are derived directly from the read-only SQLite database with clear
synthetic-data disclaimers and human review sign-off blocks.
"""

from __future__ import annotations

import csv
import io

from app.analytics import (
    cents_to_dollars,
    get_audit_dashboard,
    get_expense_reconciliation_summary,
    get_expense_transactions,
)


def generate_reconciliation_report_markdown(
    billing_month: str | None = None,
    department_id: str | None = None,
) -> str:
    summary = get_expense_reconciliation_summary(billing_month=billing_month, department_id=department_id)
    txns = get_expense_transactions(
        billing_month=billing_month,
        department_id=department_id,
        exception_type="any_exception",
        limit=250,
    )["transactions"]
    m = summary["metrics"]
    period = billing_month if (billing_month and billing_month != "ALL") else "Full 12-Month Period (2025-04 to 2026-03)"

    lines = [
        f"# Monthly Corporate Card Reconciliation Report — {period}",
        "",
        "> **SYNTHETIC DEMONSTRATION REPORT**: Generated from 100% fictional records in Operations Intelligence.",
        "> For Finance review only. This system does not automatically approve expenses, classify duplicates as fraud, or execute financial transactions.",
        "",
        "## 1. Executive Financial Summary",
        "",
        "| Metric | Value | Notes / Denominator |",
        "|---|---:|---|",
        f"| Total Corporate Card Spend | ${m['total_spend_dollars']:,.2f} | {m['total_transactions']:,} transactions |",
        f"| Reconciled Transactions | {m['reconciled_count']:,} ({m['reconciliation_completion_pct']:.1f}%) | ${cents_to_dollars(m['reconciled_spend_cents']):,.2f} |",
        f"| Unreconciled Spend (Deduplicated Union) | ${m['unreconciled_spend_dollars']:,.2f} | {m['unreconciled_count']:,} distinct unreconciled transactions |",
        f"| Documentation Completion Rate | {m['documentation_completion_pct']:.1f}% | {m['total_transactions'] - m['missing_receipt_count']:,} / {m['total_transactions']:,} with uploaded receipt/invoice |",
        f"| Missing Receipt Exposure | ${m['missing_receipt_spend_dollars']:,.2f} | {m['missing_receipt_count']:,} transactions lacking itemized receipt |",
        f"| Suspected Duplicate Exposure (Excess 1x) | ${m['suspected_duplicate_exposure_dollars']:,.2f} | {m['suspected_duplicate_groups']:,} suspected pair(s) ({m['suspected_duplicate_txns']} txns) — unverified |",
        f"| Invoice Mismatch Variance (Absolute) | ${m['invoice_mismatch_variance_dollars']:,.2f} | {m['invoice_mismatch_count']:,} transactions exceeding $5.00 tolerance |",
        f"| Approval Threshold Exceptions | ${m['threshold_exceeded_spend_dollars']:,.2f} | {m['threshold_exceeded_count']:,} transactions missing required pre-approval |",
        f"| Late Documentation (> 10 Business Days) | {m['late_documentation_count']:,} txns | ${cents_to_dollars(m['late_documentation_spend_cents']):,.2f} |",
        f"| Multi-Flag Overlapping Transactions | {m['overlapping_exception_count']:,} txns | ${cents_to_dollars(m['overlapping_exception_spend_cents']):,.2f} (missing+dup overlap: ${cents_to_dollars(m['missing_and_duplicate_overlap_cents']):,.2f}) |",
        "",
        f"**Overlap Disclosure:** {m['overlap_disclosure']}",
        "",
        "## 2. Recommended Finance Follow-Up Actions (Human Review Required)",
        "",
    ]
    for rec in summary["recommendations"]:
        lines.append(f"- **[{rec['priority']}] {rec['area']}:** {rec['action']}")

    lines.extend(
        [
            "",
            "## 3. Departmental Spending Summary",
            "",
            "| Department | Transactions | Total Spend | Exceptions | Unreconciled Spend |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for d in summary["department_breakdown"]:
        lines.append(
            f"| {d['department_name']} | {d['transaction_count']:,} | ${d['total_spend_dollars']:,.2f} | {d['exception_count']:,} | ${d['unreconciled_spend_dollars']:,.2f} |"
        )

    lines.extend(
        [
            "",
            f"## 4. Detailed Unreconciled Exceptions ({len(txns)} records)",
            "",
            "| Transaction ID | Date | Employee | Department | Vendor | Amount | Status | Flags |",
            "|---|---|---|---|---|---:|---|---|",
        ]
    )
    for t in txns:
        flags = ", ".join(t["exception_flags"]) or t["reconciliation_status"]
        lines.append(
            f"| {t['transaction_id']} | {t['transaction_date']} | {t['employee_name']} | {t['department_name']} | {t['vendor']} | ${t['amount_dollars']:,.2f} | {t['reconciliation_status']} | {flags} |"
        )

    lines.extend(
        [
            "",
            "## 5. Human Review Sign-Off (Demonstration Template)",
            "",
            "- Prepared by (Business Operations): _______________________ Date: __________",
            "- Reviewed & Approved by (Finance Controller): _______________ Date: __________",
        ]
    )
    return "\n".join(lines)


def generate_reconciliation_report_csv(
    billing_month: str | None = None,
    department_id: str | None = None,
) -> str:
    txns = get_expense_transactions(
        billing_month=billing_month,
        department_id=department_id,
        exception_type="any_exception",
        limit=500,
    )["transactions"]
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "transaction_id",
            "billing_month",
            "transaction_date",
            "employee_id",
            "employee_name",
            "department_name",
            "vendor",
            "expense_category",
            "amount_dollars",
            "invoice_amount_dollars",
            "variance_dollars",
            "receipt_status",
            "reconciliation_status",
            "approval_status",
            "duplicate_group_id",
            "exception_flags",
            "exception_reason",
            "policy_id",
        ]
    )
    for t in txns:
        writer.writerow(
            [
                t["transaction_id"],
                t["billing_month"],
                t["transaction_date"],
                t["employee_id"],
                t["employee_name"],
                t["department_name"],
                t["vendor"],
                t["expense_category"],
                f"{t['amount_dollars']:.2f}",
                "" if t["invoice_amount_dollars"] is None else f"{t['invoice_amount_dollars']:.2f}",
                "" if t["variance_dollars"] is None else f"{t['variance_dollars']:.2f}",
                t["receipt_status"],
                t["reconciliation_status"],
                t["approval_status"],
                t["duplicate_group_id"] or "",
                "; ".join(t["exception_flags"]),
                t["exception_reason"] or "",
                t["policy_id"],
            ]
        )
    return buf.getvalue()


def generate_audit_report_markdown(
    quarter: str | None = None,
    department_id: str | None = None,
) -> str:
    data = get_audit_dashboard(quarter=quarter, department_id=department_id)
    m = data["metrics"]
    q_label = quarter if (quarter and quarter != "ALL") else "Full 12-Month Review (2025-Q2 to 2026-Q1)"

    lines = [
        f"# Quarterly Internal Administrative Audit Management Report — {q_label}",
        "",
        f"> **SYNTHETIC DEMONSTRATION REPORT (As of {data['as_of_date']})**",
        f"> {data['scope_disclaimer']}",
        "",
        "## 1. Internal Audit Readiness Summary",
        "",
        "| Metric | Value | Denominator / Basis |",
        "|---|---:|---|",
        f"| Controls Reviewed | {m['controls_reviewed']} / {m['total_controls']} ({m['controls_reviewed_pct']:.1f}%) | Internal administrative controls in scope |",
        f"| Evidence Submission Completion | {m['evidence_submitted']} / {m['total_controls']} ({m['evidence_completion_pct']:.1f}%) | Controls with Submitted evidence |",
        f"| Outstanding Evidence Packets | {m['outstanding_evidence']} | Controls with Missing or Incomplete evidence |",
        f"| Identified Control Exceptions | {m['outstanding_exceptions']} | Controls rated Exception Identified |",
        f"| Corrective Actions Completed | {m['completed_capas']} / {m['total_capas']} ({m['capa_completion_pct']:.1f}%) | Linked CAPA records |",
        f"| Overdue Corrective Actions | {m['overdue_capas']} | Open CAPAs past due date as of {data['as_of_date']} |",
        "",
        "## 2. Recommended Remediation Priority Sequence",
        "",
    ]
    for item in data["remediation_sequence"]:
        lines.append(
            f"{item['step']}. **[{item['priority']}] {item['focus']}** — {item['detail']}. *{item['recommended_action']}*"
        )

    lines.extend(
        [
            "",
            "## 3. Department-Level Internal Administrative Readiness",
            "",
            "| Department | Controls | Evidence Submitted | Exceptions | Overdue CAPAs | Internal Readiness Score |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for d in data["department_readiness"]:
        lines.append(
            f"| {d['department_name']} | {d['total_controls']} | {d['evidence_submitted']} ({d['evidence_completion_pct']:.1f}%) | {d['exceptions']} | {d['overdue_capas']} | {d['readiness_score_pct']:.1f}% |"
        )

    lines.extend(
        [
            "",
            "## 4. Controls Requiring Attention (Exceptions & Pending Evidence)",
            "",
            "| Control ID | Quarter | Department | Policy | Evidence | Review Status | Severity | Title |",
            "|---|---|---|---|---|---|---|---|",
        ]
    )
    for c in data["controls"]:
        if c["review_status"] in ("Exception Identified", "Pending Review") or c["evidence_status"] != "Submitted":
            lines.append(
                f"| {c['control_id']} | {c['quarter']} | {c['department_name']} | {c['policy_id']} | {c['evidence_status']} | {c['review_status']} | {c['exception_severity']} | {c['control_title']} |"
            )

    lines.extend(
        [
            "",
            "## 5. Open & Overdue Corrective Actions (CAPA Register)",
            "",
            "| Action ID | Control | Department | Priority | Due Date | Status | Owner Team | Action |",
            "|---|---|---|---|---|---|---|---|",
        ]
    )
    for a in data["corrective_actions"]:
        if a["completion_status"] != "Completed":
            lines.append(
                f"| {a['action_id']} | {a['control_id']} | {a['department_name']} | {a['priority']} | {a['due_date']} | {a['completion_status']} | {a['owner_team']} | {a['action_title']} |"
            )

    lines.extend(
        [
            "",
            "## 6. Governance & Scope Boundary",
            "",
            "This report supports internal business-operations management review only. It does not certify statutory, GAAP/SOX financial-statement, or nuclear regulatory compliance.",
        ]
    )
    return "\n".join(lines)


def generate_audit_report_csv(
    quarter: str | None = None,
    department_id: str | None = None,
) -> str:
    data = get_audit_dashboard(quarter=quarter, department_id=department_id)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "control_id",
            "quarter",
            "control_domain",
            "control_title",
            "department_name",
            "policy_id",
            "evidence_status",
            "evidence_submission_date",
            "review_status",
            "exception_severity",
            "responsible_team",
            "capa_count",
            "overdue_capa_count",
            "scope_classification",
        ]
    )
    for c in data["controls"]:
        writer.writerow(
            [
                c["control_id"],
                c["quarter"],
                c["control_domain"],
                c["control_title"],
                c["department_name"],
                c["policy_id"],
                c["evidence_status"],
                c["evidence_submission_date"] or "",
                c["review_status"],
                c["exception_severity"],
                c["responsible_team"],
                c["capa_count"],
                c["overdue_capa_count"],
                c["scope_classification"],
            ]
        )
    return buf.getvalue()
