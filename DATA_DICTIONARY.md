# Data Dictionary — Operations Intelligence

All tables live in `backend/data/ops_intelligence.db` (SQLite with `PRAGMA foreign_keys = ON`).
- **Deterministic Seed:** `20260401` (`backend/data/generate_data.py`)
- **Reporting Period:** `2025-04-01` through `2026-03-31` (`as_of_date = 2026-03-31`)
- **Disclaimer:** 100% fictional demonstration records. Contains zero real individuals, personal addresses, SSNs/government IDs, salary records, or medical data.

---

## Summary of Tables & Verified Counts

| Table | Rows | Primary Key | Description |
|---|---:|---|---|
| `departments` | 8 | `department_id` | Illustrative internal corporate departments and cost centers. |
| `employees` | 150 | `employee_id` | Fictional employee directory (synthetic names, statuses, work arrangements, onboarding dates). |
| `policies` | 25 | `policy_id` | Clearly labeled fictional internal policies (21 `active`, 4 `superseded`). |
| `operational_requests` | 1,500 | `request_id` | Simulated employee inquiries across 12 months with SLA, resolution, escalation, and repeated-topic flags. |
| `card_transactions` | 2,000 | `transaction_id` | Simulated corporate card ledger stored in integer cents with explicit reconciliation exception flags. |
| `receipts_invoices` | 1,843 | `document_id` | Itemized receipts and vendor invoices mapped 1:1 to every non-missing card transaction. |
| `audit_controls` | 100 | `control_id` | Internal administrative audit control checks (25 per quarter across 4 quarters, non-regulatory). |
| `operational_exceptions` | 150 | `exception_id` | Structured exception and process-review reports linked to departments and policies. |
| `corrective_actions` | 75 | `action_id` | CAPA remediation records tied to audit control findings. |

---

## Key Table Specifications

### 1. `departments`
- `department_id` (`TEXT PK`): `DEPT-01` through `DEPT-08`
- `name` (`TEXT UNIQUE`): Business Operations, People Operations, Finance, Information Technology, Engineering, Business Development, Legal and Administration, Executive Operations
- `cost_center`, `functional_lead_role`, `description`

### 2. `employees`
- `employee_id` (`TEXT PK`): `EMP-0001` to `EMP-0150`
- `display_name` (`TEXT`): Synthetic non-real name
- `department_id` (`TEXT FK -> departments`)
- `employment_status`: `Active` (140), `On Leave` (4), `Separated` (6)
- `work_arrangement`: `HQ - Santa Clara`, `Remote (Quarterly HQ Travel)`, `Hybrid`
- `onboarding_date` (`TEXT ISO-8601`): Chronologically precedes every request and card transaction by that employee
- `is_synthetic` (`INTEGER CHECK = 1`)

### 3. `policies`
- `policy_id` (`TEXT PK`): e.g., `POL-TRV-001`, `POL-TRV-001-V1`
- `policy_family_id`, `title`, `category`, `version`
- `status`: `active` (21) or `superseded` (4)
- `superseded_by` (`TEXT NULL`): Points to active successor policy ID when `status = 'superseded'`
- `effective_date`, `superseded_date`, `responsible_department_id` (`FK -> departments`)
- `summary`, `sections_json`, `exceptions_json`, `approval_requirements`, `escalation_procedures`, `disclaimer`

### 4. `operational_requests`
- `request_id` (`TEXT PK`): `REQ-0001` to `REQ-1500`
- `employee_id` (`FK -> employees`), `department_id` (requester dept), `responsible_department_id` (owning queue dept)
- `category`, `question_topic`, `subject`, `description`
- `submitted_date`, `resolved_date` (`NULL` iff unresolved), `status` (`Open`, `In Progress`, `Pending Employee Info`, `Escalated`, `Resolved`)
- `priority` (`Urgent`, `High`, `Medium`, `Low`), `sla_target_days` (2 / 4 / 7 / 12), `days_open`, `is_overdue` (1 iff unresolved and `days_open > sla_target_days`)
- `escalation_status`, `escalation_reason`, `policy_id` (`FK -> policies`), `is_repeated_question`, `recommended_next_action`

### 5. `card_transactions`
- `transaction_id` (`TEXT PK`): `TXN-0001` to `TXN-2000`
- `employee_id` (`FK`), `department_id` (`FK`), `transaction_date`, `billing_month` (`YYYY-MM`), `vendor`, `expense_category`
- `amount_cents` (`INTEGER > 0`): Exact integer cents to prevent floating-point drift
- `receipt_status` (`Verified`, `Missing`, `Late`, `Pending Review`), `invoice_id` (`NULL` iff `is_missing_receipt = 1`)
- `reconciliation_status` (`Reconciled`, `Needs Review`, `Exception`, `Pending Documentation`), `approval_status`, `exception_reason`
- Explicit boolean flags: `is_missing_receipt`, `is_suspected_duplicate`, `duplicate_group_id` (`DUP-001`..`DUP-018`), `is_duplicate_excess` (1 only on excess charge in each pair), `is_invoice_mismatch`, `is_threshold_exceeded`, `is_late_documentation`, `requires_manual_review`
- `policy_id` (`FK -> policies`)

### 6. `receipts_invoices`
- `document_id` (`TEXT PK`): `DOC-0001` to `DOC-1843`
- `transaction_id` (`TEXT UNIQUE FK -> card_transactions`)
- `document_type` (`Itemized Receipt`, `Vendor Invoice`, `Lost Receipt Affidavit`), `vendor_on_document`
- `invoice_amount_cents` (`INTEGER > 0`), `document_date`, `submitted_date`, `days_to_submit`
- `verification_status` (`Matched`, `Amount Mismatch`, `Late Submission`, `Pending Verification`), `variance_cents` (`card_transactions.amount_cents - invoice_amount_cents`), `notes`

### 7. `audit_controls`
- `control_id` (`TEXT PK`): `AUD-001` to `AUD-100`
- `quarter` (`2025-Q2`, `2025-Q3`, `2025-Q4`, `2026-Q1` — 25 controls each)
- `control_domain`, `control_title`, `department_id` (`FK`), `policy_id` (`FK`)
- `required_evidence`, `evidence_status` (`Submitted`, `Incomplete`, `Missing`), `evidence_submission_date` (`NULL` iff `Missing`)
- `review_status` (`Passed`, `Passed with Observation`, `Exception Identified`, `Pending Review`), `exception_severity` (`None`, `Low`, `Medium`, `High`), `responsible_team`
- `scope_classification`: Always `Internal Administrative Control (Non-Regulatory)`

### 8. `operational_exceptions`
- `exception_id` (`TEXT PK`): `EXC-001` to `EXC-150`
- Links department, policy, severity, category, `related_record_type` (`Request`, `Transaction`, `Audit Control`, `Process Review`), `related_record_id`, status, and recommended human action.

### 9. `corrective_actions`
- `action_id` (`TEXT PK`): `CAPA-001` to `CAPA-075`
- `control_id` (`FK -> audit_controls`), `department_id` (`FK -> departments`), `action_title`, `action_description`, `owner_team`, `priority`, `created_date`, `due_date`, `completed_date`, `completion_status` (`Completed`, `In Progress`, `Overdue`, `Scheduled`).
