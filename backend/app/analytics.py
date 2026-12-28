"""
Predefined, parameterized, read-only deterministic analytical functions.

Every dashboard metric is calculated directly from SQLite records with explicit
definitions, denominators, zero-division protection, and non-double-counted
overlapping financial exposure math.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import date, timedelta
from statistics import median
from typing import Any

from app.database import get_readonly_connection


def safe_pct(numerator: int | float, denominator: int | float, digits: int = 1) -> float:
    if not denominator:
        return 0.0
    return round((numerator / denominator) * 100.0, digits)


def cents_to_dollars(cents: int | None) -> float:
    return round((cents or 0) / 100.0, 2)


def get_metadata(conn: sqlite3.Connection) -> dict[str, str]:
    rows = conn.execute("SELECT key, value FROM dataset_metadata").fetchall()
    return {r["key"]: r["value"] for r in rows}


def get_departments(conn: sqlite3.Connection | None = None) -> list[dict[str, Any]]:
    if conn is not None:
        rows = conn.execute(
            "SELECT department_id, name, cost_center, functional_lead_role, description FROM departments ORDER BY department_id"
        ).fetchall()
        return [dict(r) for r in rows]
    with get_readonly_connection() as c:
        return get_departments(c)


def get_executive_overview(
    department_id: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict[str, Any]:
    with get_readonly_connection() as conn:
        meta = get_metadata(conn)
        as_of = date.fromisoformat(meta["as_of_date"])
        p_start = start_date or meta["period_start"]
        p_end = end_date or meta["period_end"]

        # --- 1. Operational Requests metrics ---
        req_where = ["submitted_date >= ?", "submitted_date <= ?"]
        req_params: list[Any] = [p_start, p_end]
        if department_id:
            req_where.append("responsible_department_id = ?")
            req_params.append(department_id)
        req_sql_where = " AND ".join(req_where)

        req_rows = conn.execute(
            f"""
            SELECT request_id, department_id, responsible_department_id, category, status,
                   priority, days_open, is_overdue, escalation_status, submitted_date,
                   resolved_date, is_repeated_question
            FROM operational_requests
            WHERE {req_sql_where}
            """,
            req_params,
        ).fetchall()

        total_requests = len(req_rows)
        open_reqs = [r for r in req_rows if r["status"] != "Resolved"]
        resolved_reqs = [r for r in req_rows if r["status"] == "Resolved"]
        overdue_reqs = [r for r in open_reqs if r["is_overdue"] == 1]
        escalated_reqs = [r for r in req_rows if r["escalation_status"] != "None"]

        resolved_days = [r["days_open"] for r in resolved_reqs]
        median_resolution_days = round(float(median(resolved_days)), 1) if resolved_days else 0.0
        avg_resolution_days = round(sum(resolved_days) / len(resolved_days), 1) if resolved_days else 0.0

        # --- 2. Corporate Card & Expense metrics ---
        txn_where = ["transaction_date >= ?", "transaction_date <= ?"]
        txn_params: list[Any] = [p_start, p_end]
        if department_id:
            txn_where.append("department_id = ?")
            txn_params.append(department_id)
        txn_sql_where = " AND ".join(txn_where)

        txn_agg = conn.execute(
            f"""
            SELECT
                COUNT(*) AS total_txns,
                COALESCE(SUM(amount_cents), 0) AS total_spend_cents,
                SUM(CASE WHEN reconciliation_status != 'Reconciled' THEN 1 ELSE 0 END) AS unreconciled_count,
                COALESCE(SUM(CASE WHEN reconciliation_status != 'Reconciled' THEN amount_cents ELSE 0 END), 0) AS unreconciled_spend_cents,
                SUM(CASE WHEN requires_manual_review = 1 THEN 1 ELSE 0 END) AS policy_exception_txns
            FROM card_transactions
            WHERE {txn_sql_where}
            """,
            txn_params,
        ).fetchone()

        # --- 3. Operational Policy Exceptions ---
        exc_where = ["report_date >= ?", "report_date <= ?"]
        exc_params: list[Any] = [p_start, p_end]
        if department_id:
            exc_where.append("department_id = ?")
            exc_params.append(department_id)
        exc_agg = conn.execute(
            f"""
            SELECT
                COUNT(*) AS total_exceptions,
                SUM(CASE WHEN status != 'Resolved' THEN 1 ELSE 0 END) AS open_exceptions
            FROM operational_exceptions
            WHERE {" AND ".join(exc_where)}
            """,
            exc_params,
        ).fetchone()

        # --- 4. Audit Evidence & Corrective Actions ---
        aud_where = ["1=1"]
        aud_params: list[Any] = []
        if department_id:
            aud_where.append("department_id = ?")
            aud_params.append(department_id)

        aud_agg = conn.execute(
            f"""
            SELECT
                COUNT(*) AS total_controls,
                SUM(CASE WHEN evidence_status != 'Submitted' THEN 1 ELSE 0 END) AS outstanding_evidence,
                SUM(CASE WHEN review_status = 'Exception Identified' THEN 1 ELSE 0 END) AS control_exceptions
            FROM audit_controls
            WHERE {" AND ".join(aud_where)}
            """,
            aud_params,
        ).fetchone()

        upcoming_window = (as_of + timedelta(days=30)).isoformat()
        capa_agg = conn.execute(
            f"""
            SELECT
                COUNT(*) AS total_capas,
                SUM(CASE WHEN completion_status = 'Overdue' THEN 1 ELSE 0 END) AS overdue_capas,
                SUM(CASE WHEN completion_status IN ('In Progress', 'Scheduled')
                          AND due_date >= ? AND due_date <= ? THEN 1 ELSE 0 END) AS upcoming_30d_capas,
                SUM(CASE WHEN completion_status != 'Completed' THEN 1 ELSE 0 END) AS open_capas
            FROM corrective_actions
            WHERE {" AND ".join(aud_where)}
            """,
            [as_of.isoformat(), upcoming_window] + aud_params,
        ).fetchone()

        # --- 5. Monthly Request Trends ---
        monthly_rows = conn.execute(
            f"""
            SELECT
                substr(submitted_date, 1, 7) AS month,
                COUNT(*) AS total_requests,
                SUM(CASE WHEN status != 'Resolved' THEN 1 ELSE 0 END) AS open_requests,
                SUM(CASE WHEN is_overdue = 1 THEN 1 ELSE 0 END) AS overdue_requests,
                SUM(CASE WHEN is_repeated_question = 1 THEN 1 ELSE 0 END) AS repeated_questions,
                SUM(CASE WHEN escalation_status != 'None' THEN 1 ELSE 0 END) AS escalated_requests
            FROM operational_requests
            WHERE {req_sql_where}
            GROUP BY substr(submitted_date, 1, 7)
            ORDER BY month
            """,
            req_params,
        ).fetchall()

        # --- 6. Department-Level Operational Bottlenecks ---
        dept_bottlenecks = conn.execute(
            f"""
            SELECT
                d.department_id,
                d.name AS department_name,
                COUNT(DISTINCT r.request_id) AS assigned_requests,
                SUM(CASE WHEN r.status != 'Resolved' THEN 1 ELSE 0 END) AS open_backlog,
                SUM(CASE WHEN r.is_overdue = 1 THEN 1 ELSE 0 END) AS overdue_requests,
                ROUND(AVG(CASE WHEN r.status = 'Resolved' THEN r.days_open END), 1) AS avg_resolution_days,
                (SELECT COUNT(*) FROM card_transactions t
                  WHERE t.department_id = d.department_id
                    AND t.reconciliation_status != 'Reconciled'
                    AND t.transaction_date >= ? AND t.transaction_date <= ?) AS unreconciled_txns,
                (SELECT COUNT(*) FROM corrective_actions ca
                  WHERE ca.department_id = d.department_id
                    AND ca.completion_status = 'Overdue') AS overdue_capas
            FROM departments d
            LEFT JOIN operational_requests r
              ON r.responsible_department_id = d.department_id
             AND r.submitted_date >= ? AND r.submitted_date <= ?
            GROUP BY d.department_id, d.name
            ORDER BY (COALESCE(SUM(CASE WHEN r.is_overdue = 1 THEN 1 ELSE 0 END), 0) * 3
                      + COALESCE(SUM(CASE WHEN r.status != 'Resolved' THEN 1 ELSE 0 END), 0)
                      + (SELECT COUNT(*) FROM corrective_actions ca2
                          WHERE ca2.department_id = d.department_id AND ca2.completion_status = 'Overdue') * 4) DESC
            """,
            [p_start, p_end, p_start, p_end],
        ).fetchall()

        # --- 7. Prioritized Issues Requiring Human Attention ---
        prioritized_issues: list[dict[str, Any]] = []

        # 7a. Top overdue High-priority corrective actions
        overdue_capa_rows = conn.execute(
            f"""
            SELECT ca.action_id, ca.control_id, ca.action_title, ca.priority, ca.due_date,
                   ca.owner_team, d.name AS department_name
            FROM corrective_actions ca
            JOIN departments d ON ca.department_id = d.department_id
            WHERE ca.completion_status = 'Overdue' {"AND ca.department_id = ?" if department_id else ""}
            ORDER BY CASE ca.priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END, ca.due_date ASC
            LIMIT 4
            """,
            [department_id] if department_id else [],
        ).fetchall()
        for row in overdue_capa_rows:
            days_past = (as_of - date.fromisoformat(row["due_date"])).days
            prioritized_issues.append(
                {
                    "issue_id": row["action_id"],
                    "module": "Audit & Compliance",
                    "route": "/audit",
                    "severity": "High" if row["priority"] == "High" else "Medium",
                    "department": row["department_name"],
                    "title": f"Overdue CAPA ({days_past}d past due): {row['action_title']}",
                    "evidence": f"Control {row['control_id']} | Owner: {row['owner_team']} | Due {row['due_date']}",
                    "recommended_action": "Follow up with responsible team lead to verify remediation evidence and confirm revised closure date.",
                }
            )

        # 7b. Top March/recent suspected duplicates or high-value threshold exceptions
        high_txn_rows = conn.execute(
            f"""
            SELECT t.transaction_id, t.vendor, t.amount_cents, t.transaction_date,
                   t.exception_reason, t.duplicate_group_id, d.name AS department_name
            FROM card_transactions t
            JOIN departments d ON t.department_id = d.department_id
            WHERE t.reconciliation_status != 'Reconciled'
              AND t.transaction_date >= ? AND t.transaction_date <= ?
              {"AND t.department_id = ?" if department_id else ""}
            ORDER BY (t.is_threshold_exceeded * 2 + t.is_suspected_duplicate + t.is_invoice_mismatch) DESC,
                     t.amount_cents DESC
            LIMIT 4
            """,
            ([p_start, p_end, department_id] if department_id else [p_start, p_end]),
        ).fetchall()
        for row in high_txn_rows:
            prioritized_issues.append(
                {
                    "issue_id": row["transaction_id"],
                    "module": "Expense Intelligence",
                    "route": "/expenses",
                    "severity": "High" if row["amount_cents"] >= 100000 else "Medium",
                    "department": row["department_name"],
                    "title": f"Unreconciled card charge (${row['amount_cents']/100:,.2f}) — {row['vendor']}",
                    "evidence": f"{row['transaction_date']} | {row['exception_reason']}",
                    "recommended_action": "Inspect transaction evidence in Expense Intelligence and coordinate Finance / cardholder resolution.",
                }
            )

        # 7c. Oldest overdue escalated requests
        overdue_req_rows = conn.execute(
            f"""
            SELECT r.request_id, r.subject, r.priority, r.days_open, r.sla_target_days,
                   r.escalation_status, d.name AS responsible_department
            FROM operational_requests r
            JOIN departments d ON r.responsible_department_id = d.department_id
            WHERE r.is_overdue = 1 AND r.status != 'Resolved'
              AND r.submitted_date >= ? AND r.submitted_date <= ?
              {"AND r.responsible_department_id = ?" if department_id else ""}
            ORDER BY CASE r.priority WHEN 'Urgent' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END,
                     r.days_open DESC
            LIMIT 4
            """,
            ([p_start, p_end, department_id] if department_id else [p_start, p_end]),
        ).fetchall()
        for row in overdue_req_rows:
            prioritized_issues.append(
                {
                    "issue_id": row["request_id"],
                    "module": "Request Center",
                    "route": "/requests",
                    "severity": "High" if row["priority"] in ("Urgent", "High") else "Medium",
                    "department": row["responsible_department"],
                    "title": f"Overdue {row['priority']} request ({row['days_open']}d open vs {row['sla_target_days']}d SLA): {row['subject']}",
                    "evidence": f"Status: {row['escalation_status']} | Assigned to {row['responsible_department']}",
                    "recommended_action": "Confirm active owner in responsible department and provide status update to employee.",
                }
            )

        kpis = [
            {
                "id": "open_requests",
                "label": "Open Employee Requests",
                "value": len(open_reqs),
                "display_value": f"{len(open_reqs):,}",
                "rate_pct": safe_pct(len(open_reqs), total_requests),
                "definition": "Unresolved employee operational requests (Open, In Progress, Pending Employee Info, Escalated) within the selected filter window.",
                "denominator_label": f"{total_requests:,} total requests in period",
            },
            {
                "id": "median_resolution_time",
                "label": "Median Resolution Time",
                "value": median_resolution_days,
                "display_value": f"{median_resolution_days:.1f} days",
                "secondary_text": f"Mean: {avg_resolution_days:.1f} days",
                "definition": "Median calendar days between submitted_date and resolved_date across all resolved requests in scope.",
                "denominator_label": f"{len(resolved_reqs):,} resolved requests",
            },
            {
                "id": "overdue_requests",
                "label": "Overdue Open Requests",
                "value": len(overdue_reqs),
                "display_value": f"{len(overdue_reqs):,}",
                "rate_pct": safe_pct(len(overdue_reqs), len(open_reqs)),
                "definition": "Active unresolved requests whose elapsed age as of 2026-03-31 exceeds their priority SLA target (Urgent 2d, High 4d, Medium 7d, Low 12d).",
                "denominator_label": f"{len(open_reqs):,} open requests",
            },
            {
                "id": "policy_exceptions",
                "label": "Open Policy & Ops Exceptions",
                "value": exc_agg["open_exceptions"] or 0,
                "display_value": f"{exc_agg['open_exceptions'] or 0:,}",
                "rate_pct": safe_pct(exc_agg["open_exceptions"] or 0, exc_agg["total_exceptions"] or 0),
                "definition": "Unresolved operational exception reports (expense exceptions, escalated requests, audit findings, and process gaps) in scope.",
                "denominator_label": f"{exc_agg['total_exceptions'] or 0:,} logged exception reports",
            },
            {
                "id": "unreconciled_transactions",
                "label": "Unreconciled Card Transactions",
                "value": txn_agg["unreconciled_count"] or 0,
                "display_value": f"{txn_agg['unreconciled_count'] or 0:,}",
                "secondary_text": f"${cents_to_dollars(txn_agg['unreconciled_spend_cents']):,.2f} deduplicated exposure",
                "rate_pct": safe_pct(txn_agg["unreconciled_count"] or 0, txn_agg["total_txns"] or 0),
                "definition": "Distinct corporate card transactions not yet marked Reconciled (deduplicated union across missing receipts, mismatches, duplicates, thresholds, and late docs).",
                "denominator_label": f"{txn_agg['total_txns'] or 0:,} card transactions (${cents_to_dollars(txn_agg['total_spend_cents']):,.2f})",
            },
            {
                "id": "outstanding_audit_evidence",
                "label": "Outstanding Audit Evidence",
                "value": aud_agg["outstanding_evidence"] or 0,
                "display_value": f"{aud_agg['outstanding_evidence'] or 0:,}",
                "rate_pct": safe_pct(aud_agg["outstanding_evidence"] or 0, aud_agg["total_controls"] or 0),
                "definition": "Internal administrative audit controls whose required documentation is currently Missing or Incomplete (non-regulatory scope).",
                "denominator_label": f"{aud_agg['total_controls'] or 0:,} internal audit controls",
            },
            {
                "id": "upcoming_capa_deadlines",
                "label": "Upcoming / Overdue CAPAs",
                "value": (capa_agg["upcoming_30d_capas"] or 0),
                "display_value": f"{capa_agg['upcoming_30d_capas'] or 0} due (30d)",
                "secondary_text": f"{capa_agg['overdue_capas'] or 0} currently overdue",
                "rate_pct": safe_pct(capa_agg["overdue_capas"] or 0, capa_agg["open_capas"] or 0),
                "definition": "Open corrective actions due within 30 days of 2026-03-31 (2026-03-31 to 2026-04-30), alongside overdue CAPAs past due date.",
                "denominator_label": f"{capa_agg['open_capas'] or 0:,} open corrective actions ({capa_agg['total_capas'] or 0:,} total)",
            },
        ]

        return {
            "as_of_date": meta["as_of_date"],
            "period_start": p_start,
            "period_end": p_end,
            "department_filter": department_id,
            "departments": get_departments(conn),
            "kpis": kpis,
            "summary_stats": {
                "total_requests": total_requests,
                "open_requests": len(open_reqs),
                "overdue_requests": len(overdue_reqs),
                "escalated_requests": len(escalated_reqs),
                "escalation_rate_pct": safe_pct(len(escalated_reqs), total_requests),
                "median_resolution_days": median_resolution_days,
                "avg_resolution_days": avg_resolution_days,
                "total_spend_cents": txn_agg["total_spend_cents"] or 0,
                "unreconciled_spend_cents": txn_agg["unreconciled_spend_cents"] or 0,
                "overdue_capas": capa_agg["overdue_capas"] or 0,
                "upcoming_30d_capas": capa_agg["upcoming_30d_capas"] or 0,
            },
            "monthly_trends": [dict(r) for r in monthly_rows],
            "department_bottlenecks": [dict(r) for r in dept_bottlenecks],
            "prioritized_issues": prioritized_issues,
        }


def get_requests_center(
    department_id: str | None = None,
    responsible_department_id: str | None = None,
    category: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    search: str | None = None,
    repeated_only: bool = False,
    overdue_only: bool = False,
    limit: int = 50,
    offset: int = 0,
) -> dict[str, Any]:
    with get_readonly_connection() as conn:
        where = ["1=1"]
        params: list[Any] = []
        if department_id:
            where.append("r.department_id = ?")
            params.append(department_id)
        if responsible_department_id:
            where.append("r.responsible_department_id = ?")
            params.append(responsible_department_id)
        if category:
            where.append("r.category = ?")
            params.append(category)
        if status:
            where.append("r.status = ?")
            params.append(status)
        if priority:
            where.append("r.priority = ?")
            params.append(priority)
        if repeated_only:
            where.append("r.is_repeated_question = 1")
        if overdue_only:
            where.append("r.is_overdue = 1")
        if search:
            like = f"%{search.strip()}%"
            where.append(
                "(r.request_id LIKE ? OR r.subject LIKE ? OR r.question_topic LIKE ? OR r.description LIKE ? OR e.display_name LIKE ?)"
            )
            params.extend([like, like, like, like, like])

        where_sql = " AND ".join(where)
        total_matching = conn.execute(
            f"""
            SELECT COUNT(*) FROM operational_requests r
            JOIN employees e ON r.employee_id = e.employee_id
            WHERE {where_sql}
            """,
            params,
        ).fetchone()[0]

        rows = conn.execute(
            f"""
            SELECT
                r.request_id, r.employee_id, e.display_name AS employee_name,
                d_req.name AS requester_department,
                r.responsible_department_id, d_resp.name AS responsible_department,
                r.category, r.question_topic, r.subject, r.description,
                r.submitted_date, r.resolved_date, r.status, r.priority,
                r.sla_target_days, r.days_open, r.is_overdue,
                r.escalation_status, r.escalation_reason,
                r.policy_id, p.title AS policy_title, p.version AS policy_version,
                r.is_repeated_question, r.recommended_next_action
            FROM operational_requests r
            JOIN employees e ON r.employee_id = e.employee_id
            JOIN departments d_req ON r.department_id = d_req.department_id
            JOIN departments d_resp ON r.responsible_department_id = d_resp.department_id
            JOIN policies p ON r.policy_id = p.policy_id
            WHERE {where_sql}
            ORDER BY r.is_overdue DESC, r.submitted_date DESC, r.request_id DESC
            LIMIT ? OFFSET ?
            """,
            params + [limit, offset],
        ).fetchall()

        # --- Analytics across full operational_requests table (or department scope) ---
        an_where = ["1=1"]
        an_params: list[Any] = []
        if responsible_department_id:
            an_where.append("r.responsible_department_id = ?")
            an_params.append(responsible_department_id)
        elif department_id:
            an_where.append("r.department_id = ?")
            an_params.append(department_id)
        an_sql = " AND ".join(an_where)

        # Resolution time by category (exact median + avg)
        cat_rows = conn.execute(
            f"""
            SELECT r.category, r.status, r.days_open, r.is_overdue, r.escalation_status, r.is_repeated_question
            FROM operational_requests r
            WHERE {an_sql}
            """,
            an_params,
        ).fetchall()

        cat_groups: dict[str, list[sqlite3.Row]] = {}
        for cr in cat_rows:
            cat_groups.setdefault(cr["category"], []).append(cr)

        resolution_by_category = []
        for cat_name, items in sorted(cat_groups.items(), key=lambda kv: len(kv[1]), reverse=True):
            res_days = [i["days_open"] for i in items if i["status"] == "Resolved"]
            open_cnt = sum(1 for i in items if i["status"] != "Resolved")
            overdue_cnt = sum(1 for i in items if i["is_overdue"] == 1)
            esc_cnt = sum(1 for i in items if i["escalation_status"] != "None")
            rep_cnt = sum(1 for i in items if i["is_repeated_question"] == 1)
            resolution_by_category.append(
                {
                    "category": cat_name,
                    "total_requests": len(items),
                    "open_requests": open_cnt,
                    "overdue_requests": overdue_cnt,
                    "escalated_requests": esc_cnt,
                    "escalation_rate_pct": safe_pct(esc_cnt, len(items)),
                    "repeated_questions": rep_cnt,
                    "median_resolution_days": round(float(median(res_days)), 1) if res_days else 0.0,
                    "avg_resolution_days": round(sum(res_days) / len(res_days), 1) if res_days else 0.0,
                }
            )

        # Repeated employee questions & policy documentation improvement opportunities
        repeated_topics = conn.execute(
            f"""
            SELECT
                r.question_topic,
                r.category,
                r.policy_id,
                p.title AS policy_title,
                p.version AS policy_version,
                d.name AS responsible_department,
                COUNT(*) AS inquiry_count,
                SUM(CASE WHEN r.status != 'Resolved' THEN 1 ELSE 0 END) AS still_open,
                SUM(CASE WHEN r.escalation_status != 'None' THEN 1 ELSE 0 END) AS escalated_count
            FROM operational_requests r
            JOIN policies p ON r.policy_id = p.policy_id
            JOIN departments d ON r.responsible_department_id = d.department_id
            WHERE {an_sql} AND r.is_repeated_question = 1
            GROUP BY r.question_topic, r.category, r.policy_id, p.title, p.version, d.name
            ORDER BY inquiry_count DESC
            """,
            an_params,
        ).fetchall()

        doc_opportunities = []
        for rt in repeated_topics:
            share_pct = safe_pct(rt["inquiry_count"], len(cat_rows))
            doc_opportunities.append(
                {
                    **dict(rt),
                    "share_of_all_requests_pct": share_pct,
                    "documentation_recommendation": (
                        f"Add a concise FAQ callout and decision checklist to {rt['policy_id']} v{rt['policy_version']} "
                        f"({rt['policy_title']}) covering '{rt['question_topic']}', which generated {rt['inquiry_count']} "
                        f"repeated employee inquiries ({share_pct}% of requests in scope)."
                    ),
                }
            )

        # Department-level backlog
        backlog_by_dept = conn.execute(
            """
            SELECT
                d.department_id,
                d.name AS department_name,
                COUNT(r.request_id) AS total_assigned,
                SUM(CASE WHEN r.status != 'Resolved' THEN 1 ELSE 0 END) AS unresolved_count,
                SUM(CASE WHEN r.is_overdue = 1 THEN 1 ELSE 0 END) AS overdue_count,
                SUM(CASE WHEN r.escalation_status != 'None' THEN 1 ELSE 0 END) AS escalated_count
            FROM departments d
            LEFT JOIN operational_requests r ON d.department_id = r.responsible_department_id
            GROUP BY d.department_id, d.name
            HAVING total_assigned > 0
            ORDER BY unresolved_count DESC, overdue_count DESC
            """
        ).fetchall()

        # Common escalation reasons
        escalation_reasons = conn.execute(
            f"""
            SELECT
                r.escalation_reason AS reason,
                COUNT(*) AS count,
                SUM(CASE WHEN r.status != 'Resolved' THEN 1 ELSE 0 END) AS open_count
            FROM operational_requests r
            WHERE {an_sql} AND r.escalation_reason IS NOT NULL
            GROUP BY r.escalation_reason
            ORDER BY count DESC
            """,
            an_params,
        ).fetchall()

        categories_list = [
            r[0]
            for r in conn.execute(
                "SELECT DISTINCT category FROM operational_requests ORDER BY category"
            ).fetchall()
        ]

        return {
            "total_matching": total_matching,
            "limit": limit,
            "offset": offset,
            "categories": categories_list,
            "departments": get_departments(conn),
            "requests": [dict(r) for r in rows],
            "analytics": {
                "total_in_scope": len(cat_rows),
                "unresolved_in_scope": sum(1 for r in cat_rows if r["status"] != "Resolved"),
                "overdue_in_scope": sum(1 for r in cat_rows if r["is_overdue"] == 1),
                "repeated_in_scope": sum(1 for r in cat_rows if r["is_repeated_question"] == 1),
                "resolution_by_category": resolution_by_category,
                "repeated_question_opportunities": doc_opportunities,
                "backlog_by_department": [dict(r) for r in backlog_by_dept],
                "escalation_reasons": [dict(r) for r in escalation_reasons],
            },
        }


def get_expense_reconciliation_summary(
    billing_month: str | None = None,
    department_id: str | None = None,
) -> dict[str, Any]:
    """
    Deterministic corporate card reconciliation analytics using integer cents.
    Explicitly tracks overlapping exception categories so exposures are never double-counted.
    """
    with get_readonly_connection() as conn:
        where = ["1=1"]
        params: list[Any] = []
        if billing_month and billing_month != "ALL":
            where.append("t.billing_month = ?")
            params.append(billing_month)
        if department_id:
            where.append("t.department_id = ?")
            params.append(department_id)
        where_sql = " AND ".join(where)

        agg = conn.execute(
            f"""
            SELECT
                COUNT(*) AS total_transactions,
                COALESCE(SUM(t.amount_cents), 0) AS total_spend_cents,
                SUM(CASE WHEN t.reconciliation_status = 'Reconciled' THEN 1 ELSE 0 END) AS reconciled_count,
                COALESCE(SUM(CASE WHEN t.reconciliation_status = 'Reconciled' THEN t.amount_cents ELSE 0 END), 0) AS reconciled_spend_cents,
                SUM(CASE WHEN t.reconciliation_status != 'Reconciled' THEN 1 ELSE 0 END) AS unreconciled_count,
                COALESCE(SUM(CASE WHEN t.reconciliation_status != 'Reconciled' THEN t.amount_cents ELSE 0 END), 0) AS unreconciled_spend_cents,

                SUM(CASE WHEN t.is_missing_receipt = 0 THEN 1 ELSE 0 END) AS documented_count,
                SUM(CASE WHEN t.is_missing_receipt = 1 THEN 1 ELSE 0 END) AS missing_receipt_count,
                COALESCE(SUM(CASE WHEN t.is_missing_receipt = 1 THEN t.amount_cents ELSE 0 END), 0) AS missing_receipt_spend_cents,

                COUNT(DISTINCT t.duplicate_group_id) AS suspected_duplicate_groups,
                SUM(CASE WHEN t.is_suspected_duplicate = 1 THEN 1 ELSE 0 END) AS suspected_duplicate_txns,
                COALESCE(SUM(CASE WHEN t.is_duplicate_excess = 1 THEN t.amount_cents ELSE 0 END), 0) AS suspected_duplicate_exposure_cents,

                SUM(CASE WHEN t.is_invoice_mismatch = 1 THEN 1 ELSE 0 END) AS invoice_mismatch_count,
                COALESCE(SUM(CASE WHEN t.is_invoice_mismatch = 1 THEN ABS(COALESCE(d.variance_cents, 0)) ELSE 0 END), 0) AS invoice_mismatch_variance_cents,
                COALESCE(SUM(CASE WHEN t.is_invoice_mismatch = 1 THEN t.amount_cents ELSE 0 END), 0) AS invoice_mismatch_gross_cents,

                SUM(CASE WHEN t.is_threshold_exceeded = 1 THEN 1 ELSE 0 END) AS threshold_exceeded_count,
                COALESCE(SUM(CASE WHEN t.is_threshold_exceeded = 1 THEN t.amount_cents ELSE 0 END), 0) AS threshold_exceeded_spend_cents,

                SUM(CASE WHEN t.is_late_documentation = 1 THEN 1 ELSE 0 END) AS late_documentation_count,
                COALESCE(SUM(CASE WHEN t.is_late_documentation = 1 THEN t.amount_cents ELSE 0 END), 0) AS late_documentation_spend_cents,

                SUM(CASE WHEN (t.is_missing_receipt + t.is_suspected_duplicate + t.is_invoice_mismatch + t.is_threshold_exceeded + t.is_late_documentation) > 1 THEN 1 ELSE 0 END) AS overlapping_exception_count,
                COALESCE(SUM(CASE WHEN (t.is_missing_receipt + t.is_suspected_duplicate + t.is_invoice_mismatch + t.is_threshold_exceeded + t.is_late_documentation) > 1 THEN t.amount_cents ELSE 0 END), 0) AS overlapping_exception_spend_cents,
                COALESCE(SUM(CASE WHEN t.is_missing_receipt = 1 AND t.is_duplicate_excess = 1 THEN t.amount_cents ELSE 0 END), 0) AS missing_and_duplicate_overlap_cents
            FROM card_transactions t
            LEFT JOIN receipts_invoices d ON t.transaction_id = d.transaction_id
            WHERE {where_sql}
            """,
            params,
        ).fetchone()

        # Monthly spending summary (always across full 12-month period for trend visibility, respecting department filter)
        m_where = ["1=1"]
        m_params: list[Any] = []
        if department_id:
            m_where.append("department_id = ?")
            m_params.append(department_id)
        monthly_series = conn.execute(
            f"""
            SELECT
                billing_month,
                COUNT(*) AS transaction_count,
                COALESCE(SUM(amount_cents), 0) AS total_spend_cents,
                COALESCE(SUM(CASE WHEN reconciliation_status != 'Reconciled' THEN amount_cents ELSE 0 END), 0) AS unreconciled_spend_cents,
                SUM(CASE WHEN reconciliation_status = 'Reconciled' THEN 1 ELSE 0 END) AS reconciled_count,
                SUM(CASE WHEN reconciliation_status != 'Reconciled' THEN 1 ELSE 0 END) AS exception_count
            FROM card_transactions
            WHERE {" AND ".join(m_where)}
            GROUP BY billing_month
            ORDER BY billing_month
            """,
            m_params,
        ).fetchall()

        # Category breakdown
        category_rows = conn.execute(
            f"""
            SELECT
                t.expense_category AS category,
                COUNT(*) AS transaction_count,
                COALESCE(SUM(t.amount_cents), 0) AS total_spend_cents,
                SUM(CASE WHEN t.reconciliation_status != 'Reconciled' THEN 1 ELSE 0 END) AS exception_count,
                COALESCE(SUM(CASE WHEN t.reconciliation_status != 'Reconciled' THEN t.amount_cents ELSE 0 END), 0) AS unreconciled_spend_cents
            FROM card_transactions t
            WHERE {where_sql}
            GROUP BY t.expense_category
            ORDER BY total_spend_cents DESC
            """,
            params,
        ).fetchall()

        # Department breakdown
        dept_rows = conn.execute(
            f"""
            SELECT
                d.department_id,
                d.name AS department_name,
                COUNT(*) AS transaction_count,
                COALESCE(SUM(t.amount_cents), 0) AS total_spend_cents,
                SUM(CASE WHEN t.reconciliation_status != 'Reconciled' THEN 1 ELSE 0 END) AS exception_count,
                SUM(CASE WHEN t.is_missing_receipt = 1 THEN 1 ELSE 0 END) AS missing_receipt_count,
                COALESCE(SUM(CASE WHEN t.reconciliation_status != 'Reconciled' THEN t.amount_cents ELSE 0 END), 0) AS unreconciled_spend_cents
            FROM card_transactions t
            JOIN departments d ON t.department_id = d.department_id
            WHERE {where_sql}
            GROUP BY d.department_id, d.name
            ORDER BY total_spend_cents DESC
            """,
            params,
        ).fetchall()

        months_available = [
            r[0]
            for r in conn.execute(
                "SELECT DISTINCT billing_month FROM card_transactions ORDER BY billing_month DESC"
            ).fetchall()
        ]

        total_txns = agg["total_transactions"] or 0
        reconciled_cnt = agg["reconciled_count"] or 0
        documented_cnt = agg["documented_count"] or 0

        recommendations: list[dict[str, str]] = []
        if (agg["suspected_duplicate_groups"] or 0) > 0:
            recommendations.append(
                {
                    "priority": "High",
                    "area": "Suspected Duplicate Charges",
                    "action": (
                        f"Investigate {agg['suspected_duplicate_groups']} suspected duplicate pair(s) "
                        f"(${cents_to_dollars(agg['suspected_duplicate_exposure_cents']):,.2f} excess exposure) "
                        "with employees and merchants to confirm whether duplicate vendor billing occurred (do not classify as fraud prior to verification)."
                    ),
                }
            )
        if (agg["invoice_mismatch_count"] or 0) > 0:
            recommendations.append(
                {
                    "priority": "High",
                    "area": "Invoice Discrepancies",
                    "action": (
                        f"Request updated vendor invoices or credit memos for {agg['invoice_mismatch_count']} "
                        f"mismatched transaction(s) totaling ${cents_to_dollars(agg['invoice_mismatch_variance_cents']):,.2f} "
                        "in absolute variance above the $5.00 tolerance."
                    ),
                }
            )
        if (agg["missing_receipt_count"] or 0) > 0:
            recommendations.append(
                {
                    "priority": "Medium",
                    "area": "Missing Documentation",
                    "action": (
                        f"Send targeted documentation follow-ups for {agg['missing_receipt_count']} transaction(s) "
                        f"(${cents_to_dollars(agg['missing_receipt_spend_cents']):,.2f}) lacking itemized receipts; "
                        "direct cardholders to obtain merchant copies or submit a Lost Receipt Affidavit (POL-LRA-021)."
                    ),
                }
            )
        if (agg["threshold_exceeded_count"] or 0) > 0:
            recommendations.append(
                {
                    "priority": "High",
                    "area": "Approval Threshold Exceptions",
                    "action": (
                        f"Route {agg['threshold_exceeded_count']} charge(s) exceeding POL-CRD-003 pre-approval thresholds "
                        "($500 manager / $2,500 VP + Controller) for retroactive human review and sign-off."
                    ),
                }
            )

        return {
            "billing_month": billing_month or "ALL",
            "department_filter": department_id,
            "months_available": months_available,
            "departments": get_departments(conn),
            "metrics": {
                "total_transactions": total_txns,
                "total_spend_cents": agg["total_spend_cents"],
                "total_spend_dollars": cents_to_dollars(agg["total_spend_cents"]),
                "reconciled_count": reconciled_cnt,
                "reconciled_spend_cents": agg["reconciled_spend_cents"],
                "reconciliation_completion_pct": safe_pct(reconciled_cnt, total_txns),
                "unreconciled_count": agg["unreconciled_count"] or 0,
                "unreconciled_spend_cents": agg["unreconciled_spend_cents"],
                "unreconciled_spend_dollars": cents_to_dollars(agg["unreconciled_spend_cents"]),
                "documentation_completion_pct": safe_pct(documented_cnt, total_txns),
                "missing_receipt_count": agg["missing_receipt_count"] or 0,
                "missing_receipt_spend_cents": agg["missing_receipt_spend_cents"],
                "missing_receipt_spend_dollars": cents_to_dollars(agg["missing_receipt_spend_cents"]),
                "suspected_duplicate_groups": agg["suspected_duplicate_groups"] or 0,
                "suspected_duplicate_txns": agg["suspected_duplicate_txns"] or 0,
                "suspected_duplicate_exposure_cents": agg["suspected_duplicate_exposure_cents"],
                "suspected_duplicate_exposure_dollars": cents_to_dollars(agg["suspected_duplicate_exposure_cents"]),
                "invoice_mismatch_count": agg["invoice_mismatch_count"] or 0,
                "invoice_mismatch_variance_cents": agg["invoice_mismatch_variance_cents"],
                "invoice_mismatch_variance_dollars": cents_to_dollars(agg["invoice_mismatch_variance_cents"]),
                "threshold_exceeded_count": agg["threshold_exceeded_count"] or 0,
                "threshold_exceeded_spend_cents": agg["threshold_exceeded_spend_cents"],
                "threshold_exceeded_spend_dollars": cents_to_dollars(agg["threshold_exceeded_spend_cents"]),
                "late_documentation_count": agg["late_documentation_count"] or 0,
                "late_documentation_spend_cents": agg["late_documentation_spend_cents"],
                "overlapping_exception_count": agg["overlapping_exception_count"] or 0,
                "overlapping_exception_spend_cents": agg["overlapping_exception_spend_cents"],
                "missing_and_duplicate_overlap_cents": agg["missing_and_duplicate_overlap_cents"],
                "overlap_disclosure": (
                    "Category exposures can overlap when one transaction triggers multiple flags "
                    "(e.g., both Missing Receipt and Suspected Duplicate or Threshold Exceeded). "
                    "Unreconciled Spend is the exact deduplicated union across distinct unreconciled transactions; "
                    "Suspected Duplicate Exposure counts only the excess duplicate charge (1x), not both charges in a pair."
                ),
            },
            "monthly_series": [
                {
                    **dict(r),
                    "total_spend_dollars": cents_to_dollars(r["total_spend_cents"]),
                    "unreconciled_spend_dollars": cents_to_dollars(r["unreconciled_spend_cents"]),
                    "reconciliation_pct": safe_pct(r["reconciled_count"], r["transaction_count"]),
                }
                for r in monthly_series
            ],
            "category_breakdown": [
                {
                    **dict(r),
                    "total_spend_dollars": cents_to_dollars(r["total_spend_cents"]),
                    "unreconciled_spend_dollars": cents_to_dollars(r["unreconciled_spend_cents"]),
                }
                for r in category_rows
            ],
            "department_breakdown": [
                {
                    **dict(r),
                    "total_spend_dollars": cents_to_dollars(r["total_spend_cents"]),
                    "unreconciled_spend_dollars": cents_to_dollars(r["unreconciled_spend_cents"]),
                }
                for r in dept_rows
            ],
            "recommendations": recommendations,
        }


def get_expense_transactions(
    billing_month: str | None = None,
    department_id: str | None = None,
    exception_type: str | None = None,
    reconciliation_status: str | None = None,
    search: str | None = None,
    limit: int = 60,
    offset: int = 0,
) -> dict[str, Any]:
    with get_readonly_connection() as conn:
        where = ["1=1"]
        params: list[Any] = []
        if billing_month and billing_month != "ALL":
            where.append("t.billing_month = ?")
            params.append(billing_month)
        if department_id:
            where.append("t.department_id = ?")
            params.append(department_id)
        if reconciliation_status:
            where.append("t.reconciliation_status = ?")
            params.append(reconciliation_status)
        if exception_type == "any_exception":
            where.append("t.reconciliation_status != 'Reconciled'")
        elif exception_type == "missing_receipt":
            where.append("t.is_missing_receipt = 1")
        elif exception_type == "suspected_duplicate":
            where.append("t.is_suspected_duplicate = 1")
        elif exception_type == "invoice_mismatch":
            where.append("t.is_invoice_mismatch = 1")
        elif exception_type == "threshold_exceeded":
            where.append("t.is_threshold_exceeded = 1")
        elif exception_type == "late_documentation":
            where.append("t.is_late_documentation = 1")
        elif exception_type == "overlapping":
            where.append(
                "(t.is_missing_receipt + t.is_suspected_duplicate + t.is_invoice_mismatch + t.is_threshold_exceeded + t.is_late_documentation) > 1"
            )
        if search:
            like = f"%{search.strip()}%"
            where.append(
                "(t.transaction_id LIKE ? OR t.vendor LIKE ? OR e.display_name LIKE ? OR COALESCE(t.exception_reason, '') LIKE ? OR COALESCE(t.duplicate_group_id, '') LIKE ?)"
            )
            params.extend([like, like, like, like, like])

        where_sql = " AND ".join(where)
        total = conn.execute(
            f"""
            SELECT COUNT(*) FROM card_transactions t
            JOIN employees e ON t.employee_id = e.employee_id
            WHERE {where_sql}
            """,
            params,
        ).fetchone()[0]

        rows = conn.execute(
            f"""
            SELECT
                t.transaction_id, t.employee_id, e.display_name AS employee_name,
                t.department_id, dp.name AS department_name,
                t.transaction_date, t.billing_month, t.vendor, t.amount_cents,
                t.expense_category, t.receipt_status, t.invoice_id,
                t.reconciliation_status, t.approval_status, t.exception_reason,
                t.is_missing_receipt, t.is_suspected_duplicate, t.duplicate_group_id,
                t.is_duplicate_excess, t.is_invoice_mismatch, t.is_threshold_exceeded,
                t.is_late_documentation, t.requires_manual_review, t.policy_id,
                d.invoice_amount_cents, d.variance_cents, d.verification_status, d.submitted_date AS receipt_submitted_date
            FROM card_transactions t
            JOIN employees e ON t.employee_id = e.employee_id
            JOIN departments dp ON t.department_id = dp.department_id
            LEFT JOIN receipts_invoices d ON t.transaction_id = d.transaction_id
            WHERE {where_sql}
            ORDER BY t.requires_manual_review DESC, t.transaction_date DESC, t.transaction_id DESC
            LIMIT ? OFFSET ?
            """,
            params + [limit, offset],
        ).fetchall()

        txns = []
        for r in rows:
            item = dict(r)
            item["amount_dollars"] = cents_to_dollars(r["amount_cents"])
            item["invoice_amount_dollars"] = (
                cents_to_dollars(r["invoice_amount_cents"]) if r["invoice_amount_cents"] is not None else None
            )
            item["variance_dollars"] = (
                cents_to_dollars(r["variance_cents"]) if r["variance_cents"] is not None else None
            )
            flags = []
            if r["is_missing_receipt"]:
                flags.append("Missing Receipt")
            if r["is_suspected_duplicate"]:
                flags.append("Suspected Duplicate")
            if r["is_invoice_mismatch"]:
                flags.append("Invoice Mismatch")
            if r["is_threshold_exceeded"]:
                flags.append("Threshold Exceeded")
            if r["is_late_documentation"]:
                flags.append("Late Documentation")
            item["exception_flags"] = flags
            txns.append(item)

        return {"total_matching": total, "limit": limit, "offset": offset, "transactions": txns}


def get_transaction_evidence(transaction_id: str) -> dict[str, Any] | None:
    with get_readonly_connection() as conn:
        row = conn.execute(
            """
            SELECT
                t.*, e.display_name AS employee_name, e.work_arrangement,
                dp.name AS department_name,
                p.title AS policy_title, p.version AS policy_version,
                p.effective_date AS policy_effective_date,
                p.approval_requirements, p.escalation_procedures
            FROM card_transactions t
            JOIN employees e ON t.employee_id = e.employee_id
            JOIN departments dp ON t.department_id = dp.department_id
            JOIN policies p ON t.policy_id = p.policy_id
            WHERE t.transaction_id = ?
            """,
            (transaction_id,),
        ).fetchone()
        if not row:
            return None

        doc = conn.execute(
            "SELECT * FROM receipts_invoices WHERE transaction_id = ?",
            (transaction_id,),
        ).fetchone()

        related_duplicates = []
        if row["duplicate_group_id"]:
            dup_rows = conn.execute(
                """
                SELECT transaction_id, transaction_date, vendor, amount_cents, receipt_status,
                       reconciliation_status, is_duplicate_excess
                FROM card_transactions
                WHERE duplicate_group_id = ? AND transaction_id != ?
                ORDER BY transaction_date
                """,
                (row["duplicate_group_id"], transaction_id),
            ).fetchall()
            related_duplicates = [
                {**dict(d), "amount_dollars": cents_to_dollars(d["amount_cents"])} for d in dup_rows
            ]

        checklist = []
        if row["is_missing_receipt"]:
            checklist.append(
                "Request itemized receipt from merchant; if unobtainable, collect signed Lost Receipt Affidavit (POL-LRA-021; Finance Controller sign-off if >= $150)."
            )
        if row["is_suspected_duplicate"]:
            checklist.append(
                f"Verify with cardholder and {row['vendor']} whether {row['duplicate_group_id']} represents two legitimate separate charges or a duplicate billing error requiring merchant credit."
            )
        if row["is_invoice_mismatch"]:
            checklist.append(
                "Compare line-item tax, gratuity, or currency rounding against the vendor invoice; request corrected invoice or credit memo for variances > $5.00."
            )
        if row["is_threshold_exceeded"]:
            checklist.append(
                "Confirm written pre-approval per POL-CRD-003 v1.4 (Manager > $500; Department VP + Finance Controller > $2,500) before Finance final close."
            )
        if row["is_late_documentation"]:
            checklist.append(
                "Log late submission (> 10 business days) for monthly reconciliation review and verify receipt line items."
            )
        if not checklist:
            checklist.append("All supporting documentation matches settled transaction; ready for Finance archival.")

        return {
            "transaction": {
                **dict(row),
                "amount_dollars": cents_to_dollars(row["amount_cents"]),
            },
            "supporting_document": (
                {
                    **dict(doc),
                    "invoice_amount_dollars": cents_to_dollars(doc["invoice_amount_cents"]),
                    "variance_dollars": cents_to_dollars(doc["variance_cents"]),
                }
                if doc
                else None
            ),
            "related_duplicate_transactions": related_duplicates,
            "human_review_checklist": checklist,
            "governance_note": (
                "Read-only decision support: Operations Intelligence never automatically approves expenses, "
                "reclassifies suspected duplicates as fraud, or executes financial/payroll transactions."
            ),
        }


def get_audit_dashboard(
    quarter: str | None = None,
    department_id: str | None = None,
) -> dict[str, Any]:
    with get_readonly_connection() as conn:
        meta = get_metadata(conn)
        as_of = date.fromisoformat(meta["as_of_date"])

        where = ["1=1"]
        params: list[Any] = []
        if quarter and quarter != "ALL":
            where.append("c.quarter = ?")
            params.append(quarter)
        if department_id:
            where.append("c.department_id = ?")
            params.append(department_id)
        where_sql = " AND ".join(where)

        controls = conn.execute(
            f"""
            SELECT
                c.*, d.name AS department_name,
                p.title AS policy_title, p.version AS policy_version,
                (SELECT COUNT(*) FROM corrective_actions ca WHERE ca.control_id = c.control_id) AS capa_count,
                (SELECT COUNT(*) FROM corrective_actions ca WHERE ca.control_id = c.control_id AND ca.completion_status = 'Overdue') AS overdue_capa_count
            FROM audit_controls c
            JOIN departments d ON c.department_id = d.department_id
            JOIN policies p ON c.policy_id = p.policy_id
            WHERE {where_sql}
            ORDER BY
                CASE c.review_status
                    WHEN 'Exception Identified' THEN 1
                    WHEN 'Pending Review' THEN 2
                    WHEN 'Passed with Observation' THEN 3
                    ELSE 4
                END,
                CASE c.exception_severity WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 WHEN 'Low' THEN 3 ELSE 4 END,
                c.control_id
            """,
            params,
        ).fetchall()

        total_controls = len(controls)
        reviewed_controls = sum(1 for c in controls if c["review_status"] != "Pending Review")
        evidence_submitted = sum(1 for c in controls if c["evidence_status"] == "Submitted")
        evidence_outstanding = sum(1 for c in controls if c["evidence_status"] != "Submitted")
        passed_controls = sum(1 for c in controls if c["review_status"] in ("Passed", "Passed with Observation"))
        exception_controls = sum(1 for c in controls if c["review_status"] == "Exception Identified")

        # Corrective actions linked to controls in scope
        capas = conn.execute(
            f"""
            SELECT
                ca.*, c.quarter, c.control_title, c.control_domain,
                c.exception_severity, d.name AS department_name
            FROM corrective_actions ca
            JOIN audit_controls c ON ca.control_id = c.control_id
            JOIN departments d ON ca.department_id = d.department_id
            WHERE {where_sql}
            ORDER BY
                CASE ca.completion_status WHEN 'Overdue' THEN 1 WHEN 'In Progress' THEN 2 WHEN 'Scheduled' THEN 3 ELSE 4 END,
                CASE ca.priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END,
                ca.due_date ASC
            """,
            params,
        ).fetchall()

        total_capas = len(capas)
        overdue_capas = sum(1 for a in capas if a["completion_status"] == "Overdue")
        open_capas = sum(1 for a in capas if a["completion_status"] != "Completed")
        completed_capas = sum(1 for a in capas if a["completion_status"] == "Completed")

        # Department-level internal administrative audit readiness
        dept_map: dict[str, dict[str, Any]] = {}
        for c in controls:
            did = c["department_id"]
            if did not in dept_map:
                dept_map[did] = {
                    "department_id": did,
                    "department_name": c["department_name"],
                    "total_controls": 0,
                    "evidence_submitted": 0,
                    "outstanding_evidence": 0,
                    "passed_controls": 0,
                    "exceptions": 0,
                    "overdue_capas": 0,
                }
            entry = dept_map[did]
            entry["total_controls"] += 1
            if c["evidence_status"] == "Submitted":
                entry["evidence_submitted"] += 1
            else:
                entry["outstanding_evidence"] += 1
            if c["review_status"] in ("Passed", "Passed with Observation"):
                entry["passed_controls"] += 1
            if c["review_status"] == "Exception Identified":
                entry["exceptions"] += 1

        for a in capas:
            if a["completion_status"] == "Overdue" and a["department_id"] in dept_map:
                dept_map[a["department_id"]]["overdue_capas"] += 1

        department_readiness = []
        for entry in dept_map.values():
            ev_pct = safe_pct(entry["evidence_submitted"], entry["total_controls"])
            pass_pct = safe_pct(entry["passed_controls"], entry["total_controls"])
            # Readiness score penalizes missing evidence, open exceptions, and overdue CAPAs
            # Explicitly framed as internal documentation/control readiness, NOT legal compliance
            readiness_pct = round(max(0.0, min(100.0, (0.5 * ev_pct) + (0.5 * pass_pct) - (entry["overdue_capas"] * 4.0))), 1)
            department_readiness.append(
                {
                    **entry,
                    "evidence_completion_pct": ev_pct,
                    "control_pass_pct": pass_pct,
                    "readiness_score_pct": readiness_pct,
                }
            )
        department_readiness.sort(key=lambda x: (x["readiness_score_pct"], -x["overdue_capas"]))

        # Exceptions by control domain
        domain_map: dict[str, dict[str, Any]] = {}
        for c in controls:
            dom = c["control_domain"]
            if dom not in domain_map:
                domain_map[dom] = {"domain": dom, "total_controls": 0, "exceptions": 0, "outstanding_evidence": 0}
            domain_map[dom]["total_controls"] += 1
            if c["review_status"] == "Exception Identified":
                domain_map[dom]["exceptions"] += 1
            if c["evidence_status"] != "Submitted":
                domain_map[dom]["outstanding_evidence"] += 1

        # Quarterly status summary across all 4 quarters
        q_rows = conn.execute(
            f"""
            SELECT
                c.quarter,
                COUNT(*) AS total_controls,
                SUM(CASE WHEN c.evidence_status = 'Submitted' THEN 1 ELSE 0 END) AS evidence_submitted,
                SUM(CASE WHEN c.review_status IN ('Passed', 'Passed with Observation') THEN 1 ELSE 0 END) AS passed_controls,
                SUM(CASE WHEN c.review_status = 'Exception Identified' THEN 1 ELSE 0 END) AS exceptions,
                SUM(CASE WHEN c.review_status = 'Pending Review' THEN 1 ELSE 0 END) AS pending_review
            FROM audit_controls c
            {"WHERE c.department_id = ?" if department_id else ""}
            GROUP BY c.quarter
            ORDER BY c.quarter
            """,
            [department_id] if department_id else [],
        ).fetchall()

        # Recommended remediation sequence (Priority 1 -> Priority 3)
        remediation_sequence = []
        high_overdue = [a for a in capas if a["completion_status"] == "Overdue" and a["priority"] == "High"]
        missing_ev = [c for c in controls if c["evidence_status"] != "Submitted"]
        med_overdue = [a for a in capas if a["completion_status"] == "Overdue" and a["priority"] != "High"]

        if high_overdue:
            remediation_sequence.append(
                {
                    "step": 1,
                    "priority": "Immediate",
                    "focus": f"Close {len(high_overdue)} High-priority overdue corrective action(s)",
                    "detail": ", ".join(f"{a['action_id']} ({a['department_name']})" for a in high_overdue[:4]),
                    "recommended_action": "Conduct immediate review with responsible department leads and verify remediation documentation before quarterly sign-off.",
                }
            )
        if missing_ev:
            remediation_sequence.append(
                {
                    "step": 2,
                    "priority": "High",
                    "focus": f"Collect {len(missing_ev)} missing/incomplete audit evidence packet(s)",
                    "detail": ", ".join(f"{c['control_id']} ({c['department_name']})" for c in missing_ev[:4]),
                    "recommended_action": "Issue 48-hour evidence submission reminders to control owners so Pending Review controls can be evaluated.",
                }
            )
        if med_overdue:
            remediation_sequence.append(
                {
                    "step": 3,
                    "priority": "Medium",
                    "focus": f"Resolve {len(med_overdue)} Medium/Low overdue corrective action(s)",
                    "detail": ", ".join(f"{a['action_id']} ({a['department_name']})" for a in med_overdue[:4]),
                    "recommended_action": "Align with control owners on realistic completion dates or document formal 10-day extension per POL-AUD-013.",
                }
            )

        quarters_available = [
            r[0] for r in conn.execute("SELECT DISTINCT quarter FROM audit_controls ORDER BY quarter DESC").fetchall()
        ]

        return {
            "as_of_date": meta["as_of_date"],
            "quarter": quarter or "ALL",
            "department_filter": department_id,
            "quarters_available": quarters_available,
            "departments": get_departments(conn),
            "scope_disclaimer": (
                "Internal Administrative Controls Only: These metrics track internal business-operations "
                "documentation readiness and corrective actions across synthetic records. A high evidence "
                "completion percentage does NOT establish legal, financial-statement, or nuclear regulatory compliance."
            ),
            "metrics": {
                "total_controls": total_controls,
                "controls_reviewed": reviewed_controls,
                "controls_reviewed_pct": safe_pct(reviewed_controls, total_controls),
                "evidence_submitted": evidence_submitted,
                "evidence_completion_pct": safe_pct(evidence_submitted, total_controls),
                "outstanding_evidence": evidence_outstanding,
                "passed_controls": passed_controls,
                "control_pass_pct": safe_pct(passed_controls, total_controls),
                "outstanding_exceptions": exception_controls,
                "total_capas": total_capas,
                "open_capas": open_capas,
                "overdue_capas": overdue_capas,
                "completed_capas": completed_capas,
                "capa_completion_pct": safe_pct(completed_capas, total_capas),
            },
            "department_readiness": department_readiness,
            "exceptions_by_domain": sorted(
                domain_map.values(), key=lambda x: (x["exceptions"], x["outstanding_evidence"]), reverse=True
            ),
            "quarterly_review_status": [
                {
                    **dict(r),
                    "evidence_completion_pct": safe_pct(r["evidence_submitted"], r["total_controls"]),
                    "control_pass_pct": safe_pct(r["passed_controls"], r["total_controls"]),
                }
                for r in q_rows
            ],
            "remediation_sequence": remediation_sequence,
            "controls": [dict(c) for c in controls],
            "corrective_actions": [
                {
                    **dict(a),
                    "days_past_due": (
                        max(0, (as_of - date.fromisoformat(a["due_date"])).days)
                        if a["completion_status"] == "Overdue"
                        else 0
                    ),
                }
                for a in capas
            ],
        }


def get_audit_control_detail(control_id: str) -> dict[str, Any] | None:
    with get_readonly_connection() as conn:
        ctrl = conn.execute(
            """
            SELECT c.*, d.name AS department_name,
                   p.title AS policy_title, p.version AS policy_version,
                   p.effective_date AS policy_effective_date,
                   p.summary AS policy_summary, p.escalation_procedures
            FROM audit_controls c
            JOIN departments d ON c.department_id = d.department_id
            JOIN policies p ON c.policy_id = p.policy_id
            WHERE c.control_id = ?
            """,
            (control_id,),
        ).fetchone()
        if not ctrl:
            return None

        capas = conn.execute(
            "SELECT * FROM corrective_actions WHERE control_id = ? ORDER BY due_date ASC",
            (control_id,),
        ).fetchall()
        exceptions = conn.execute(
            "SELECT * FROM operational_exceptions WHERE related_record_id = ? ORDER BY report_date DESC",
            (control_id,),
        ).fetchall()

        return {
            "control": dict(ctrl),
            "corrective_actions": [dict(a) for a in capas],
            "related_exceptions": [dict(e) for e in exceptions],
        }


def get_policies_directory(include_superseded: bool = True) -> list[dict[str, Any]]:
    with get_readonly_connection() as conn:
        where = "" if include_superseded else "WHERE p.status = 'active'"
        rows = conn.execute(
            f"""
            SELECT p.*, d.name AS responsible_department
            FROM policies p
            JOIN departments d ON p.responsible_department_id = d.department_id
            {where}
            ORDER BY p.status ASC, p.policy_id ASC
            """
        ).fetchall()
        results = []
        for r in rows:
            item = dict(r)
            item["sections"] = json.loads(item.pop("sections_json"))
            item["exceptions"] = json.loads(item.pop("exceptions_json"))
            results.append(item)
        return results
