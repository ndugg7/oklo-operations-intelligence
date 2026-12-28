"""Knowledge, Methodology, Policies & Data Validation API routes."""

from __future__ import annotations

import sys
from fastapi import APIRouter
from app.analytics import get_policies_directory
from app.config import BACKEND_DIR, settings
from app.database import ensure_database_exists
from app.rag import retrieval_index

router = APIRouter(prefix="/api/knowledge", tags=["Knowledge and Methodology"])


@router.get("")
def knowledge_and_methodology():
    db_path = ensure_database_exists()
    data_dir = BACKEND_DIR / "data"
    if str(data_dir) not in sys.path:
        sys.path.insert(0, str(data_dir))
    from validate_data import run_validation  # type: ignore

    validation = run_validation(db_path)
    policies = get_policies_directory(include_superseded=True)
    retrieval_index.ensure_built()

    return {
        "provenance": {
            "seed": 20260401,
            "reporting_period": "2025-04-01 to 2026-03-31 (As of 2026-03-31)",
            "statement": (
                "All employees, departments, policy documents, operational requests, corporate card transactions, "
                "receipts/invoices, audit controls, exceptions, and corrective actions in this application are "
                "100% fictional and generated deterministically by backend/data/generate_data.py. No Oklo internal "
                "systems, proprietary data, or real employee records were accessed or used."
            ),
        },
        "public_sources": [
            {
                "title": "Oklo Inc. Official Website",
                "url": "https://oklo.com/",
                "usage": "Public company mission and context (advanced fast fission power plants delivering clean, reliable energy).",
            },
            {
                "title": "Oklo Operations Associate Job Description (Greenhouse)",
                "url": "https://job-boards.greenhouse.io/oklo/jobs/6239167004",
                "usage": "Public functional scope of the Operations Associate role: employee inquiries (HR/payroll/benefits/travel), internal policy refinement, cross-functional coordination, quarterly internal audits, process gap identification, and monthly corporate card invoice reconciliation.",
            },
        ],
        "validation_summary": validation,
        "data_dictionary": [
            {"table": "departments", "records": validation["table_counts"]["departments"], "purpose": "8 illustrative fictional internal corporate departments and cost centers."},
            {"table": "employees", "records": validation["table_counts"]["employees"], "purpose": "150 fictional employees with synthetic names, statuses, work arrangements, and onboarding dates (zero PII/salary/medical data)."},
            {"table": "policies", "records": validation["table_counts"]["policies"], "purpose": "25 clearly labeled fictional internal policies (21 active, 4 superseded versions for version-aware RAG)."},
            {"table": "operational_requests", "records": validation["table_counts"]["operational_requests"], "purpose": "1,500 employee operational inquiries across 12 months with SLA targets, resolution times, escalations, and repeated-question tags."},
            {"table": "card_transactions", "records": validation["table_counts"]["card_transactions"], "purpose": "2,000 corporate card transactions stored in integer cents with explicit reconciliation flags and intentional overlap scenarios."},
            {"table": "receipts_invoices", "records": validation["table_counts"]["receipts_invoices"], "purpose": "Itemized receipts and vendor invoices mapped 1:1 to non-missing transactions with exact arithmetic variance tracking."},
            {"table": "audit_controls", "records": validation["table_counts"]["audit_controls"], "purpose": "100 internal administrative control checks (25 per quarter x 4 quarters), explicitly non-regulatory."},
            {"table": "operational_exceptions", "records": validation["table_counts"]["operational_exceptions"], "purpose": "150 structured exception and process-review reports linked to departments and policies."},
            {"table": "corrective_actions", "records": validation["table_counts"]["corrective_actions"], "purpose": "75 CAPA records linked to audit findings with due dates, priorities, and completion states."},
        ],
        "analytical_formulas": [
            {
                "metric": "Median & Average Resolution Time",
                "formula": "Median and arithmetic mean of (resolved_date - submitted_date) in calendar days across all Resolved requests in scope.",
                "denominator": "Count of Resolved requests in selected filter window (0.0 when denominator is 0).",
            },
            {
                "metric": "Overdue Open Request Rate",
                "formula": "(Active unresolved requests with days_open > sla_target_days) / (Total open unresolved requests) * 100.",
                "denominator": "Active unresolved requests (Open, In Progress, Pending Employee Info, Escalated).",
            },
            {
                "metric": "Deduplicated Unreconciled Spend",
                "formula": "SUM(amount_cents) over distinct card_transactions WHERE reconciliation_status != 'Reconciled'.",
                "denominator": "Total corporate card spend in selected billing month/scope; prevents double counting when a transaction has multiple exception flags.",
            },
            {
                "metric": "Suspected Duplicate Exposure",
                "formula": "SUM(amount_cents) WHERE is_duplicate_excess = 1 (counts only the excess 1x duplicate charge per suspected pair, not 2x both charges).",
                "denominator": "Unverified suspected duplicate pairs flagged for human employee/merchant check (never auto-classified as fraud).",
            },
            {
                "metric": "Invoice Mismatch Variance",
                "formula": "SUM(ABS(card_transactions.amount_cents - receipts_invoices.invoice_amount_cents)) WHERE is_invoice_mismatch = 1.",
                "denominator": "Transactions whose vendor invoice differs from settled card amount by > $5.00.",
            },
            {
                "metric": "Department Internal Audit Readiness Score",
                "formula": "clamp(0, 100, 0.5 * evidence_completion_pct + 0.5 * control_pass_pct - 4.0 * overdue_capas).",
                "denominator": "Internal administrative controls per department; explicitly NOT a measure of legal or nuclear regulatory compliance.",
            },
        ],
        "retrieval_architecture": {
            "indexed_chunks": len(retrieval_index.chunks),
            "methods": [
                "Structured section-level document chunking (policies, exceptions, approvals, escalations, operational reports, audit controls)",
                "Okapi BM25 lexical scoring with domain synonym expansion",
                "TF-IDF unigram + bigram vector cosine similarity (sublinear TF)",
                "Version-aware metadata filtering (automatically excludes superseded policy versions while logging exclusions)",
                "Relevance threshold + out-of-scope guardrail abstention",
                "Predefined, parameterized read-only SQLite analytical functions (no free-form SQL generation)",
                "Untrusted-document prompt-injection sanitization",
            ],
            "gemini_synthesis_enabled": bool(settings.enable_gemini_synthesis and settings.gemini_api_key),
        },
        "implemented_vs_production_scope": {
            "implemented_in_prototype": [
                "Deterministic synthetic SQLite dataset & 11-point automated integrity validator",
                "Hybrid BM25 + TF-IDF policy retrieval with version filtering & strict abstention",
                "Executive Overview, Request Center, Expense Intelligence, Audit & Compliance, and Knowledge views",
                "Transaction-level evidence inspector & downloadable CSV/Markdown reconciliation and audit reports",
                "Read-only database guardrails, input validation, and API rate limiting",
            ],
            "requires_authorized_enterprise_systems": [
                "SSO / RBAC integration (e.g., Okta / Google Workspace identity)",
                "Live HRIS, Payroll, and Benefits carrier API feeds (e.g., Rippling, Workday, ADP)",
                "Live corporate card & ERP feeds (e.g., Ramp, Brex, NetSuite) with immutable audit trails",
                "Encrypted document storage for real receipts, W-9s, and confidential HR files",
                "Formal human approval routing and SOC 2 / enterprise security review",
            ],
        },
        "human_approval_requirements": [
            "Never automatically approves corporate card expenses or reimbursements.",
            "Never executes payments, ACH transfers, or payroll modifications.",
            "Never automatically classifies suspected duplicate charges as fraud.",
            "Never certifies legal, GAAP/SOX, or NRC nuclear regulatory compliance.",
            "Escalates sensitive payroll, active benefits coverage, threshold exceptions (> $500 / > $2,500), and overdue CAPAs for human review.",
        ],
        "policies": policies,
    }
