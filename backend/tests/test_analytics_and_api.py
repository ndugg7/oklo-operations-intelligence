"""
Hand-calculated SQL cross-checks and API integration tests for Scenarios 2 & 3,
Executive Overview, Operations Request Center, and downloadable reports.
"""

from __future__ import annotations

from statistics import median
from fastapi.testclient import TestClient

from app.database import get_readonly_connection
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["synthetic_data_only"] is True
    assert body["database_records"]["employees"] == 150
    assert body["database_records"]["policies"] == 25
    assert body["database_records"]["card_transactions"] == 2000
    assert body["indexed_chunks"] > 80


def test_hand_calculated_overview_totals_match_database():
    r = client.get("/api/overview")
    assert r.status_code == 200
    data = r.json()

    with get_readonly_connection() as conn:
        open_reqs = conn.execute("SELECT COUNT(*) FROM operational_requests WHERE status != 'Resolved'").fetchone()[0]
        overdue_reqs = conn.execute("SELECT COUNT(*) FROM operational_requests WHERE status != 'Resolved' AND is_overdue = 1").fetchone()[0]
        resolved_days = [row[0] for row in conn.execute("SELECT days_open FROM operational_requests WHERE status = 'Resolved'").fetchall()]
        expected_median = round(float(median(resolved_days)), 1)
        expected_unrecon_spend = conn.execute(
            "SELECT SUM(amount_cents) FROM card_transactions WHERE reconciliation_status != 'Reconciled'"
        ).fetchone()[0]
        expected_overdue_capas = conn.execute(
            "SELECT COUNT(*) FROM corrective_actions WHERE completion_status = 'Overdue'"
        ).fetchone()[0]

    stats = data["summary_stats"]
    assert stats["open_requests"] == open_reqs
    assert stats["overdue_requests"] == overdue_reqs
    assert stats["median_resolution_days"] == expected_median
    assert stats["unreconciled_spend_cents"] == expected_unrecon_spend
    assert stats["overdue_capas"] == expected_overdue_capas

    # Verify department filter consistency between KPI card and Bottlenecks table
    fin_overview = client.get("/api/overview?department_id=DEPT-03").json()
    fin_row = next(d for d in fin_overview["department_bottlenecks"] if d["department_id"] == "DEPT-03")
    assert fin_overview["summary_stats"]["open_requests"] == fin_row["open_backlog"]
    assert fin_overview["summary_stats"]["overdue_requests"] == fin_row["overdue_requests"]


def test_scenario_2_march_2026_reconciliation_hand_calculated():
    r = client.get("/api/expenses/summary?billing_month=2026-03")
    assert r.status_code == 200
    m = r.json()["metrics"]

    with get_readonly_connection() as conn:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS cnt,
                SUM(t.amount_cents) AS total_cents,
                SUM(CASE WHEN t.reconciliation_status != 'Reconciled' THEN t.amount_cents ELSE 0 END) AS unrecon_cents,
                SUM(CASE WHEN t.reconciliation_status != 'Reconciled' THEN 1 ELSE 0 END) AS unrecon_cnt,
                SUM(CASE WHEN t.is_missing_receipt = 1 THEN 1 ELSE 0 END) AS missing_cnt,
                SUM(CASE WHEN t.is_missing_receipt = 1 THEN t.amount_cents ELSE 0 END) AS missing_cents,
                COUNT(DISTINCT t.duplicate_group_id) AS dup_groups,
                SUM(CASE WHEN t.is_duplicate_excess = 1 THEN t.amount_cents ELSE 0 END) AS dup_excess_cents,
                SUM(CASE WHEN t.is_invoice_mismatch = 1 THEN 1 ELSE 0 END) AS mismatch_cnt,
                SUM(CASE WHEN t.is_invoice_mismatch = 1 THEN ABS(COALESCE(d.variance_cents, 0)) ELSE 0 END) AS mismatch_var_cents
            FROM card_transactions t
            LEFT JOIN receipts_invoices d ON t.transaction_id = d.transaction_id
            WHERE t.billing_month = '2026-03'
            """
        ).fetchone()

    assert m["total_transactions"] == row["cnt"] == 190
    assert m["total_spend_cents"] == row["total_cents"]
    assert m["unreconciled_spend_cents"] == row["unrecon_cents"]
    assert m["unreconciled_count"] == row["unrecon_cnt"]
    assert m["missing_receipt_count"] == row["missing_cnt"]
    assert m["missing_receipt_spend_cents"] == row["missing_cents"]
    assert m["suspected_duplicate_groups"] == row["dup_groups"] == 5
    assert m["suspected_duplicate_exposure_cents"] == row["dup_excess_cents"]
    assert m["invoice_mismatch_count"] == row["mismatch_cnt"]
    assert m["invoice_mismatch_variance_cents"] == row["mismatch_var_cents"]
    assert m["overlapping_exception_count"] >= 1

    # Verify transaction evidence inspection endpoint
    txns_resp = client.get("/api/expenses/transactions?billing_month=2026-03&exception_type=suspected_duplicate")
    assert txns_resp.status_code == 200
    dup_txns = txns_resp.json()["transactions"]
    assert len(dup_txns) == 10  # 5 pairs = 10 transactions
    ev_resp = client.get(f"/api/expenses/transactions/{dup_txns[0]['transaction_id']}")
    assert ev_resp.status_code == 200
    ev = ev_resp.json()
    assert len(ev["related_duplicate_transactions"]) == 1
    assert "never automatically approves" in ev["governance_note"].lower()

    # Verify downloadable reconciliation reports (Markdown & CSV)
    md_rep = client.get("/api/expenses/report?billing_month=2026-03&format=markdown")
    assert md_rep.status_code == 200
    assert f"${m['total_spend_dollars']:,.2f}" in md_rep.text
    assert f"${m['unreconciled_spend_dollars']:,.2f}" in md_rep.text

    csv_rep = client.get("/api/expenses/report?billing_month=2026-03&format=csv")
    assert csv_rep.status_code == 200
    lines = [ln for ln in csv_rep.text.strip().splitlines() if ln]
    assert len(lines) == m["unreconciled_count"] + 1


def test_scenario_3_q1_2026_audit_hand_calculated():
    r = client.get("/api/audit?quarter=2026-Q1")
    assert r.status_code == 200
    data = r.json()
    m = data["metrics"]

    with get_readonly_connection() as conn:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN review_status != 'Pending Review' THEN 1 ELSE 0 END) AS reviewed,
                SUM(CASE WHEN evidence_status = 'Submitted' THEN 1 ELSE 0 END) AS ev_sub,
                SUM(CASE WHEN review_status = 'Exception Identified' THEN 1 ELSE 0 END) AS exc_cnt
            FROM audit_controls
            WHERE quarter = '2026-Q1'
            """
        ).fetchone()
        overdue_capas = conn.execute(
            """
            SELECT COUNT(*) FROM corrective_actions ca
            JOIN audit_controls c ON ca.control_id = c.control_id
            WHERE c.quarter = '2026-Q1' AND ca.completion_status = 'Overdue'
            """
        ).fetchone()[0]

    assert m["total_controls"] == row["total"] == 25
    assert m["controls_reviewed"] == row["reviewed"]
    assert m["evidence_submitted"] == row["ev_sub"]
    assert m["outstanding_exceptions"] == row["exc_cnt"]
    assert m["overdue_capas"] == overdue_capas
    assert "does not establish legal" in data["scope_disclaimer"].lower()
    assert len(data["remediation_sequence"]) >= 2

    # Verify control inspection detail
    first_ctrl = data["controls"][0]["control_id"]
    detail = client.get(f"/api/audit/controls/{first_ctrl}")
    assert detail.status_code == 200
    assert detail.json()["control"]["control_id"] == first_ctrl

    # Verify downloadable quarterly audit management reports
    md_rep = client.get("/api/audit/report?quarter=2026-Q1&format=markdown")
    assert md_rep.status_code == 200
    assert "2026-Q1" in md_rep.text
    assert "does not certify statutory" in md_rep.text.lower()

    csv_rep = client.get("/api/audit/report?quarter=2026-Q1&format=csv")
    assert csv_rep.status_code == 200
    lines = [ln for ln in csv_rep.text.strip().splitlines() if ln]
    assert len(lines) == 26  # header + 25 controls


def test_requests_center_and_knowledge_endpoints():
    req_resp = client.get("/api/requests?repeated_only=true&limit=20")
    assert req_resp.status_code == 200
    req_data = req_resp.json()
    assert req_data["total_matching"] > 300
    assert len(req_data["analytics"]["repeated_question_opportunities"]) >= 4

    know_resp = client.get("/api/knowledge")
    assert know_resp.status_code == 200
    know = know_resp.json()
    assert know["validation_summary"]["all_passed"] is True
    assert len(know["policies"]) == 25
