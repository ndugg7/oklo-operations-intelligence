# Test & Quality Assurance Report — Operations Intelligence

## 1. Automated Synthetic Data Validation (`backend/data/validate_data.py`)

**Result: 11 / 11 Checks PASS** (deterministic seed `20260401`, reporting period `2025-04-01` to `2026-03-31`, as of `2026-03-31`)

| # | Validation Check | Result | Verified Output |
|---:|---|---|---|
| 1 | Foreign-key integrity (`PRAGMA foreign_key_check`) | PASS | 0 violations across all 9 tables |
| 2 | Target synthetic dataset counts | PASS | 8 depts, 150 employees, 25 policies, 1,500 requests, 2,000 txns, 1,843 docs, 100 audit controls, 150 exceptions, 75 CAPAs |
| 3 | Policy version metadata consistency | PASS | 21 active, 4 superseded, 0 invalid successor links |
| 4 | Request chronological consistency | PASS | 0 requests before employee onboarding or invalid `resolved_date` |
| 5 | Transaction & receipt chronological consistency | PASS | 0 transactions before onboarding; 0 docs submitted before txn date |
| 6 | Receipt & invoice 1:1 referential consistency | PASS | 0 mismatches between `is_missing_receipt`/`invoice_id` and `receipts_invoices` |
| 7 | Invoice mismatch arithmetic consistency | PASS | 0 contradictions between mismatch flags and `amount_cents - invoice_amount_cents` |
| 8 | Suspected duplicate integrity & zero accidental duplicates | PASS | 0 malformed duplicate groups; 0 accidental unflagged exact duplicates |
| 9 | Plausible transaction amounts & employee workloads | PASS | Txns `$18.25`–`$3,194.75` (avg `$562.46`); requests/employee `3`–`20` |
| 10 | Audit control & CAPA status consistency | PASS | 0 invalid evidence/review states; 0 invalid CAPA due/completion states |
| 11 | Non-double-counted overlapping exposure check | PASS | Total spend `$1,124,911.50`; deduplicated unreconciled `$231,092.50`; 26 multi-flag txns (`$6,234.00` missing+dup overlap) |

---

## 2. Backend Pytest Suite (`pytest -v`)

**Result: 16 / 16 Tests PASS**

- `test_data_validation.py` — Deterministic double-run regeneration parity & 11-point validation verification.
- `test_rag_and_copilot.py` — Scenario 1 travel policy retrieval (`POL-TRV-001 v2.1`), explicit exclusion of `POL-TRV-001-V1`, payroll/lost-receipt/benefits inquiries, dynamic expense threshold checks (`$850` and `$3,200` against active v1.4 rules), out-of-scope abstention across 5 unrelated/nuclear/PII/stock prompts, prompt-injection text sanitization, and explicit historical toggle.
- `test_analytics_and_api.py` — Independent hand-calculated SQL cross-checks against `/api/overview` (including department filter consistency), Scenario 2 (`/api/expenses/summary?billing_month=2026-03`, evidence inspector, Markdown & CSV downloads), Scenario 3 (`/api/audit?quarter=2026-Q1`, control inspector, Markdown & CSV downloads), `/api/requests`, `/api/knowledge`, and `/api/health`.
- `test_security.py` — Read-only SQLite write-rejection (`sqlite3.OperationalError`), strict regex/Pydantic rejection of malformed parameters (`422`/`400`), HTTP security headers (`X-Content-Type-Options`, `X-Frame-Options`), and SQL-injection prompt abstention.

---

## 3. Hand-Calculated Scenario Cross-Check Summary

| Scenario | Metric | Independent SQL Value | Application API / UI Value | Match |
|---|---|---:|---:|---|
| Overview (All) | Open / Overdue Requests | 103 / 81 | 103 / 81 | Exact |
| Overview (All) | Median Resolution Time | 4.0 days | 4.0 days | Exact |
| Overview (Finance filter) | Assigned Open / Overdue | 17 / 11 | 17 / 11 | Exact |
| Scenario 2 (March 2026) | Total Spend (190 txns) | $113,230.25 | $113,230.25 | Exact |
| Scenario 2 (March 2026) | Deduplicated Unreconciled (65 txns) | $45,812.75 | $45,812.75 | Exact |
| Scenario 2 (March 2026) | Missing Receipts (29 txns) | $20,965.25 | $20,965.25 | Exact |
| Scenario 2 (March 2026) | Suspected Duplicate Excess (5 pairs, 1x) | $2,114.00 | $2,114.00 | Exact |
| Scenario 2 (March 2026) | Invoice Mismatch Variance (14 txns) | $1,768.10 | $1,768.10 | Exact |
| Scenario 3 (2026-Q1) | Controls Reviewed / Evidence Submitted | 21 / 19 (of 25) | 21 / 19 (of 25) | Exact |
| Scenario 3 (2026-Q1) | Control Exceptions / Overdue CAPAs | 6 / 4 | 6 / 4 | Exact |

---

## 4. Frontend Build & Independent Browser QA

- **TypeScript + Vite Production Build:** `tsc -b && vite build` passed cleanly with zero errors.
- **Browser QA Audit (Desktop `1440x900` & Mobile `390x844`):** Zero console errors and zero HTTP errors across all 7 routes.
- **Defects Found During Skeptical Review & Fixed Prior to Release:**
  1. **Department Filter Alignment (`/overview`):** Aligned Overview request KPI filter (`responsible_department_id`) with the Department-Level Operational Bottlenecks table so filtered KPI counts match the table row 1-to-1 (added regression test).
  2. **Retrieval Verb Lemmatization (`rag.py`):** Added `"lose"`/`"misplace"` synonym mappings so *"What happens if I lose a corporate card receipt?"* directly retrieves `POL-LRA-021` (Lost Receipt Affidavit) as the primary policy.
  3. **Mid-Word CAPA Title Truncation (`generate_data.py`):** Removed arbitrary 52-character slice so all 75 CAPA titles render cleanly in full.
  4. **Compact Side-by-Side Tables & Mobile Overflow (`index.css`, `OverviewPage`, `RequestsPage`, `AuditPage`):** Added `min-width: 0` grid containment, compact side-by-side table typography, non-wrapping ID/date cells, and missing chart legend on `/requests` to eliminate horizontal page overflow on mobile (`390x844`) and column clipping on desktop (`1440x900`).

---

## 5. Production Render Deployment Verification

- **Live Public URL:** `https://oklo-operations-intelligence.onrender.com`
- **Repository:** `https://github.com/ndugg7/operations-intelligence` (`main`, public)
- **Deployment Mode:** Single-container Docker Web Service (`Dockerfile` + `render.yaml`) on Render Free plan (`$0/month`), `ENABLE_GEMINI_SYNTHESIS=false` (zero external API keys required).
- **Health Check (`/api/health`):** HTTP `200`, `status: "ok"`, `synthetic_data_only: true`, `indexed_chunks: 149`, `employees: 150`, `policies: 25`, `card_transactions: 2000`.
