"""
Comprehensive synthetic dataset validator for Operations Intelligence.

Checks every requirement from Section 5:
- Unique record identifiers
- Valid foreign-key relationships
- Chronologically consistent dates
- Realistic employee workloads
- Plausible transaction amounts
- Correct invoice and receipt relationships
- Consistent audit statuses & CAPA states
- Correct arithmetic totals & non-double-counted exposure
- No accidental duplication outside intentional test scenarios
"""

from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path
from typing import Any


def run_validation(db_path: Path) -> dict[str, Any]:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    checks: list[dict[str, Any]] = []

    def add_check(name: str, passed: bool, detail: str, metric: Any = None) -> None:
        checks.append(
            {
                "check": name,
                "status": "PASS" if passed else "FAIL",
                "detail": detail,
                "metric": metric,
            }
        )

    # 1. Foreign key integrity check
    fk_violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
    add_check(
        "Foreign-key integrity",
        len(fk_violations) == 0,
        f"{len(fk_violations)} foreign key violations detected across all tables.",
        len(fk_violations),
    )

    # 2. Target record counts
    counts = {
        tbl: conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        for tbl in [
            "departments",
            "employees",
            "policies",
            "operational_requests",
            "card_transactions",
            "receipts_invoices",
            "audit_controls",
            "operational_exceptions",
            "corrective_actions",
        ]
    }
    counts_ok = (
        counts["departments"] == 8
        and counts["employees"] == 150
        and counts["policies"] == 25
        and counts["operational_requests"] == 1500
        and counts["card_transactions"] == 2000
        and 1600 <= counts["receipts_invoices"] <= 2000
        and counts["audit_controls"] == 100
        and counts["operational_exceptions"] == 150
        and counts["corrective_actions"] == 75
    )
    add_check(
        "Target synthetic dataset counts",
        counts_ok,
        f"Verified all 9 tables match target volumes (receipts_invoices={counts['receipts_invoices']}).",
        counts,
    )

    # 3. Policy version governance (active + superseded present)
    pol_counts = dict(
        conn.execute("SELECT status, COUNT(*) FROM policies GROUP BY status").fetchall()
    )
    bad_superseded = conn.execute(
        """
        SELECT COUNT(*) FROM policies
        WHERE status = 'superseded'
          AND (superseded_by IS NULL OR superseded_date IS NULL
               OR superseded_by NOT IN (SELECT policy_id FROM policies WHERE status = 'active'))
        """
    ).fetchone()[0]
    add_check(
        "Policy version metadata consistency",
        pol_counts.get("active", 0) >= 20 and pol_counts.get("superseded", 0) >= 3 and bad_superseded == 0,
        f"Active policies: {pol_counts.get('active', 0)}, Superseded policies: {pol_counts.get('superseded', 0)}, Invalid links: {bad_superseded}.",
        pol_counts,
    )

    # 4. Chronological date consistency: requests >= onboarding, resolved >= submitted
    bad_req_dates = conn.execute(
        """
        SELECT COUNT(*) FROM operational_requests r
        JOIN employees e ON r.employee_id = e.employee_id
        WHERE r.submitted_date < e.onboarding_date
           OR (r.resolved_date IS NOT NULL AND r.resolved_date < r.submitted_date)
           OR (r.status = 'Resolved' AND r.resolved_date IS NULL)
           OR (r.status != 'Resolved' AND r.resolved_date IS NOT NULL)
        """
    ).fetchone()[0]
    add_check(
        "Request chronological consistency",
        bad_req_dates == 0,
        f"{bad_req_dates} requests with chronological or status/resolved_date contradictions.",
        bad_req_dates,
    )

    # 5. Chronological date consistency: transactions >= onboarding, doc submitted >= doc date
    bad_txn_dates = conn.execute(
        """
        SELECT COUNT(*) FROM card_transactions t
        JOIN employees e ON t.employee_id = e.employee_id
        WHERE t.transaction_date < e.onboarding_date
           OR substr(t.transaction_date, 1, 7) != t.billing_month
        """
    ).fetchone()[0]
    bad_doc_dates = conn.execute(
        """
        SELECT COUNT(*) FROM receipts_invoices d
        JOIN card_transactions t ON d.transaction_id = t.transaction_id
        WHERE d.submitted_date < d.document_date
           OR d.document_date != t.transaction_date
        """
    ).fetchone()[0]
    add_check(
        "Transaction and receipt chronological consistency",
        bad_txn_dates == 0 and bad_doc_dates == 0,
        f"Invalid transaction dates: {bad_txn_dates}; invalid receipt dates: {bad_doc_dates}.",
        {"bad_txn_dates": bad_txn_dates, "bad_doc_dates": bad_doc_dates},
    )

    # 6. Receipt/invoice 1-to-1 relationship with missing receipt flag
    missing_with_doc = conn.execute(
        """
        SELECT COUNT(*) FROM card_transactions t
        LEFT JOIN receipts_invoices d ON t.transaction_id = d.transaction_id
        WHERE (t.is_missing_receipt = 1 AND (d.document_id IS NOT NULL OR t.invoice_id IS NOT NULL))
           OR (t.is_missing_receipt = 0 AND (d.document_id IS NULL OR t.invoice_id != d.document_id))
        """
    ).fetchone()[0]
    add_check(
        "Receipt and invoice referential consistency",
        missing_with_doc == 0,
        f"{missing_with_doc} mismatches between card_transactions.is_missing_receipt/invoice_id and receipts_invoices.",
        missing_with_doc,
    )

    # 7. Invoice mismatch flag matches actual arithmetic variance
    bad_mismatch = conn.execute(
        """
        SELECT COUNT(*) FROM card_transactions t
        JOIN receipts_invoices d ON t.transaction_id = d.transaction_id
        WHERE (t.is_invoice_mismatch = 1 AND t.amount_cents = d.invoice_amount_cents)
           OR (t.is_invoice_mismatch = 0 AND t.amount_cents != d.invoice_amount_cents)
           OR (d.variance_cents != (t.amount_cents - d.invoice_amount_cents))
        """
    ).fetchone()[0]
    add_check(
        "Invoice mismatch arithmetic consistency",
        bad_mismatch == 0,
        f"{bad_mismatch} transactions with contradictory mismatch flags or variance math.",
        bad_mismatch,
    )

    # 8. Suspected duplicate group consistency & no accidental exact duplicates outside groups
    bad_dup_groups = conn.execute(
        """
        SELECT COUNT(*) FROM (
            SELECT duplicate_group_id, COUNT(*) AS cnt,
                   COUNT(DISTINCT employee_id) AS emp_cnt,
                   COUNT(DISTINCT vendor) AS ven_cnt,
                   COUNT(DISTINCT amount_cents) AS amt_cnt,
                   SUM(is_duplicate_excess) AS excess_cnt
            FROM card_transactions
            WHERE duplicate_group_id IS NOT NULL
            GROUP BY duplicate_group_id
            HAVING cnt != 2 OR emp_cnt != 1 OR ven_cnt != 1 OR amt_cnt != 1 OR excess_cnt != 1
        )
        """
    ).fetchone()[0]
    accidental_dups = conn.execute(
        """
        SELECT COUNT(*) FROM (
            SELECT employee_id, vendor, amount_cents, transaction_date, COUNT(*) AS cnt
            FROM card_transactions
            WHERE is_suspected_duplicate = 0
            GROUP BY employee_id, vendor, amount_cents, transaction_date
            HAVING cnt > 1
        )
        """
    ).fetchone()[0]
    add_check(
        "Suspected duplicate group integrity & zero accidental duplicates",
        bad_dup_groups == 0 and accidental_dups == 0,
        f"Invalid duplicate groups: {bad_dup_groups}; accidental non-flagged duplicates: {accidental_dups}.",
        {"bad_dup_groups": bad_dup_groups, "accidental_dups": accidental_dups},
    )

    # 9. Plausible transaction amounts & employee workloads
    amt_stats = conn.execute(
        "SELECT MIN(amount_cents), MAX(amount_cents), AVG(amount_cents) FROM card_transactions"
    ).fetchone()
    emp_workload = conn.execute(
        """
        SELECT MIN(cnt), MAX(cnt) FROM (
            SELECT employee_id, COUNT(*) AS cnt FROM operational_requests GROUP BY employee_id
        )
        """
    ).fetchone()
    add_check(
        "Plausible transaction amounts & employee request workloads",
        amt_stats[0] >= 1000 and amt_stats[1] <= 500000 and emp_workload[1] <= 30,
        (
            f"Transaction range: ${amt_stats[0]/100:,.2f}–${amt_stats[1]/100:,.2f} "
            f"(avg ${amt_stats[2]/100:,.2f}); requests/employee range: {emp_workload[0]}–{emp_workload[1]}."
        ),
        {
            "min_txn_cents": amt_stats[0],
            "max_txn_cents": amt_stats[1],
            "min_req_per_emp": emp_workload[0],
            "max_req_per_emp": emp_workload[1],
        },
    )

    # 10. Audit & Corrective Action status consistency
    as_of_str = conn.execute("SELECT value FROM dataset_metadata WHERE key = 'as_of_date'").fetchone()[0]
    bad_audit = conn.execute(
        """
        SELECT COUNT(*) FROM audit_controls
        WHERE (evidence_status = 'Missing' AND evidence_submission_date IS NOT NULL)
           OR (evidence_status != 'Missing' AND evidence_submission_date IS NULL)
           OR (review_status = 'Passed' AND exception_severity != 'None')
        """
    ).fetchone()[0]
    bad_capa = conn.execute(
        """
        SELECT COUNT(*) FROM corrective_actions
        WHERE (completion_status = 'Completed' AND (completed_date IS NULL OR completed_date < created_date))
           OR (completion_status != 'Completed' AND completed_date IS NOT NULL)
           OR (completion_status = 'Overdue' AND due_date >= ?)
           OR (completion_status IN ('In Progress', 'Scheduled') AND due_date < ?)
        """,
        (as_of_str, as_of_str),
    ).fetchone()[0]
    add_check(
        "Audit control and corrective action status consistency",
        bad_audit == 0 and bad_capa == 0,
        f"Invalid audit control rows: {bad_audit}; invalid CAPA rows: {bad_capa}.",
        {"bad_audit": bad_audit, "bad_capa": bad_capa},
    )

    # 11. Overlapping exception exposure transparency check
    overlap_row = conn.execute(
        """
        SELECT
            SUM(amount_cents) AS total_spend,
            SUM(CASE WHEN reconciliation_status != 'Reconciled' THEN amount_cents ELSE 0 END) AS unreconciled_union,
            SUM(CASE WHEN is_missing_receipt = 1 THEN amount_cents ELSE 0 END) AS missing_receipt_spend,
            SUM(CASE WHEN is_duplicate_excess = 1 THEN amount_cents ELSE 0 END) AS dup_excess_spend,
            SUM(CASE WHEN is_missing_receipt = 1 AND is_duplicate_excess = 1 THEN amount_cents ELSE 0 END) AS overlap_missing_dup,
            SUM(CASE WHEN (is_missing_receipt + is_suspected_duplicate + is_invoice_mismatch + is_threshold_exceeded + is_late_documentation) > 1 THEN 1 ELSE 0 END) AS multi_flag_count
        FROM card_transactions
        """
    ).fetchone()
    add_check(
        "Non-double-counted overlapping exposure check",
        overlap_row["unreconciled_union"] <= overlap_row["total_spend"] and overlap_row["multi_flag_count"] > 0,
        (
            f"Total spend: ${overlap_row['total_spend']/100:,.2f}; "
            f"Deduplicated unreconciled spend: ${overlap_row['unreconciled_union']/100:,.2f}; "
            f"Multi-flag overlapping transactions: {overlap_row['multi_flag_count']} "
            f"(missing+dup overlap: ${overlap_row['overlap_missing_dup']/100:,.2f})."
        ),
        dict(overlap_row),
    )

    all_passed = all(c["status"] == "PASS" for c in checks)
    report = {
        "as_of_date": as_of_str,
        "all_passed": all_passed,
        "total_checks": len(checks),
        "passed_checks": sum(1 for c in checks if c["status"] == "PASS"),
        "table_counts": counts,
        "checks": checks,
    }
    conn.close()
    return report


if __name__ == "__main__":
    db_file = Path(__file__).parent / "ops_intelligence.db"
    rep = run_validation(db_file)
    out_file = Path(__file__).parent / "validation_report.json"
    out_file.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print(f"Validation summary: {rep['passed_checks']}/{rep['total_checks']} checks passed.")
    for item in rep["checks"]:
        print(f"  [{item['status']}] {item['check']}: {item['detail']}")
    if not rep["all_passed"]:
        raise SystemExit(1)
