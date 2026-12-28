PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS corrective_actions;
DROP TABLE IF EXISTS operational_exceptions;
DROP TABLE IF EXISTS audit_controls;
DROP TABLE IF EXISTS receipts_invoices;
DROP TABLE IF EXISTS card_transactions;
DROP TABLE IF EXISTS operational_requests;
DROP TABLE IF EXISTS policies;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS dataset_metadata;

CREATE TABLE dataset_metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE departments (
    department_id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    cost_center TEXT NOT NULL UNIQUE,
    functional_lead_role TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE employees (
    employee_id TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    department_id TEXT NOT NULL,
    employment_status TEXT NOT NULL CHECK (employment_status IN ('Active', 'On Leave', 'Separated')),
    work_arrangement TEXT NOT NULL CHECK (work_arrangement IN ('HQ - Santa Clara', 'Remote (Quarterly HQ Travel)', 'Hybrid')),
    onboarding_date TEXT NOT NULL,
    is_synthetic INTEGER NOT NULL DEFAULT 1 CHECK (is_synthetic = 1),
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

CREATE TABLE policies (
    policy_id TEXT PRIMARY KEY,
    policy_family_id TEXT NOT NULL,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    version TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('active', 'superseded')),
    superseded_by TEXT,
    effective_date TEXT NOT NULL,
    superseded_date TEXT,
    responsible_department_id TEXT NOT NULL,
    summary TEXT NOT NULL,
    sections_json TEXT NOT NULL,
    exceptions_json TEXT NOT NULL,
    approval_requirements TEXT NOT NULL,
    escalation_procedures TEXT NOT NULL,
    disclaimer TEXT NOT NULL,
    FOREIGN KEY (responsible_department_id) REFERENCES departments(department_id)
);

CREATE TABLE operational_requests (
    request_id TEXT PRIMARY KEY,
    employee_id TEXT NOT NULL,
    department_id TEXT NOT NULL,
    responsible_department_id TEXT NOT NULL,
    category TEXT NOT NULL,
    question_topic TEXT NOT NULL,
    subject TEXT NOT NULL,
    description TEXT NOT NULL,
    submitted_date TEXT NOT NULL,
    resolved_date TEXT,
    status TEXT NOT NULL CHECK (status IN ('Open', 'In Progress', 'Pending Employee Info', 'Escalated', 'Resolved')),
    priority TEXT NOT NULL CHECK (priority IN ('Urgent', 'High', 'Medium', 'Low')),
    sla_target_days INTEGER NOT NULL CHECK (sla_target_days > 0),
    days_open INTEGER NOT NULL CHECK (days_open >= 0),
    is_overdue INTEGER NOT NULL CHECK (is_overdue IN (0, 1)),
    escalation_status TEXT NOT NULL CHECK (escalation_status IN ('None', 'Escalated to Specialist', 'Escalated to Department Lead', 'Escalated to Legal/Finance')),
    escalation_reason TEXT,
    policy_id TEXT NOT NULL,
    is_repeated_question INTEGER NOT NULL CHECK (is_repeated_question IN (0, 1)),
    recommended_next_action TEXT NOT NULL,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id),
    FOREIGN KEY (department_id) REFERENCES departments(department_id),
    FOREIGN KEY (responsible_department_id) REFERENCES departments(department_id),
    FOREIGN KEY (policy_id) REFERENCES policies(policy_id)
);

CREATE TABLE card_transactions (
    transaction_id TEXT PRIMARY KEY,
    employee_id TEXT NOT NULL,
    department_id TEXT NOT NULL,
    transaction_date TEXT NOT NULL,
    billing_month TEXT NOT NULL,
    vendor TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    expense_category TEXT NOT NULL,
    receipt_status TEXT NOT NULL CHECK (receipt_status IN ('Verified', 'Missing', 'Late', 'Pending Review')),
    invoice_id TEXT,
    reconciliation_status TEXT NOT NULL CHECK (reconciliation_status IN ('Reconciled', 'Needs Review', 'Exception', 'Pending Documentation')),
    approval_status TEXT NOT NULL CHECK (approval_status IN ('Approved', 'Pending Manager Review', 'Pending Escalation', 'Flagged')),
    exception_reason TEXT,
    is_missing_receipt INTEGER NOT NULL CHECK (is_missing_receipt IN (0, 1)),
    is_suspected_duplicate INTEGER NOT NULL CHECK (is_suspected_duplicate IN (0, 1)),
    duplicate_group_id TEXT,
    is_duplicate_excess INTEGER NOT NULL CHECK (is_duplicate_excess IN (0, 1)),
    is_invoice_mismatch INTEGER NOT NULL CHECK (is_invoice_mismatch IN (0, 1)),
    is_threshold_exceeded INTEGER NOT NULL CHECK (is_threshold_exceeded IN (0, 1)),
    is_late_documentation INTEGER NOT NULL CHECK (is_late_documentation IN (0, 1)),
    requires_manual_review INTEGER NOT NULL CHECK (requires_manual_review IN (0, 1)),
    policy_id TEXT NOT NULL,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id),
    FOREIGN KEY (department_id) REFERENCES departments(department_id),
    FOREIGN KEY (policy_id) REFERENCES policies(policy_id)
);

CREATE TABLE receipts_invoices (
    document_id TEXT PRIMARY KEY,
    transaction_id TEXT NOT NULL UNIQUE,
    document_type TEXT NOT NULL CHECK (document_type IN ('Itemized Receipt', 'Vendor Invoice', 'Lost Receipt Affidavit')),
    vendor_on_document TEXT NOT NULL,
    invoice_amount_cents INTEGER NOT NULL CHECK (invoice_amount_cents > 0),
    document_date TEXT NOT NULL,
    submitted_date TEXT NOT NULL,
    days_to_submit INTEGER NOT NULL CHECK (days_to_submit >= 0),
    verification_status TEXT NOT NULL CHECK (verification_status IN ('Matched', 'Amount Mismatch', 'Late Submission', 'Pending Verification')),
    variance_cents INTEGER NOT NULL,
    notes TEXT NOT NULL,
    FOREIGN KEY (transaction_id) REFERENCES card_transactions(transaction_id)
);

CREATE TABLE audit_controls (
    control_id TEXT PRIMARY KEY,
    quarter TEXT NOT NULL CHECK (quarter IN ('2025-Q2', '2025-Q3', '2025-Q4', '2026-Q1')),
    control_domain TEXT NOT NULL,
    control_title TEXT NOT NULL,
    department_id TEXT NOT NULL,
    policy_id TEXT NOT NULL,
    required_evidence TEXT NOT NULL,
    evidence_status TEXT NOT NULL CHECK (evidence_status IN ('Submitted', 'Incomplete', 'Missing')),
    evidence_submission_date TEXT,
    review_status TEXT NOT NULL CHECK (review_status IN ('Passed', 'Passed with Observation', 'Exception Identified', 'Pending Review')),
    exception_severity TEXT NOT NULL CHECK (exception_severity IN ('None', 'Low', 'Medium', 'High')),
    responsible_team TEXT NOT NULL,
    scope_classification TEXT NOT NULL DEFAULT 'Internal Administrative Control (Non-Regulatory)',
    findings_summary TEXT NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(department_id),
    FOREIGN KEY (policy_id) REFERENCES policies(policy_id)
);

CREATE TABLE operational_exceptions (
    exception_id TEXT PRIMARY KEY,
    report_date TEXT NOT NULL,
    reporting_month TEXT NOT NULL,
    department_id TEXT NOT NULL,
    policy_id TEXT NOT NULL,
    category TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('Low', 'Medium', 'High')),
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    related_record_type TEXT NOT NULL CHECK (related_record_type IN ('Request', 'Transaction', 'Audit Control', 'Process Review')),
    related_record_id TEXT,
    status TEXT NOT NULL CHECK (status IN ('Open', 'Under Review', 'Resolved')),
    recommended_action TEXT NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(department_id),
    FOREIGN KEY (policy_id) REFERENCES policies(policy_id)
);

CREATE TABLE corrective_actions (
    action_id TEXT PRIMARY KEY,
    control_id TEXT NOT NULL,
    department_id TEXT NOT NULL,
    action_title TEXT NOT NULL,
    action_description TEXT NOT NULL,
    owner_team TEXT NOT NULL,
    priority TEXT NOT NULL CHECK (priority IN ('High', 'Medium', 'Low')),
    created_date TEXT NOT NULL,
    due_date TEXT NOT NULL,
    completed_date TEXT,
    completion_status TEXT NOT NULL CHECK (completion_status IN ('Completed', 'In Progress', 'Overdue', 'Scheduled')),
    FOREIGN KEY (control_id) REFERENCES audit_controls(control_id),
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

CREATE INDEX idx_employees_dept ON employees(department_id);
CREATE INDEX idx_requests_dept ON operational_requests(department_id);
CREATE INDEX idx_requests_resp_dept ON operational_requests(responsible_department_id);
CREATE INDEX idx_requests_status ON operational_requests(status);
CREATE INDEX idx_requests_submitted ON operational_requests(submitted_date);
CREATE INDEX idx_requests_category ON operational_requests(category);
CREATE INDEX idx_txn_month ON card_transactions(billing_month);
CREATE INDEX idx_txn_dept ON card_transactions(department_id);
CREATE INDEX idx_txn_recon ON card_transactions(reconciliation_status);
CREATE INDEX idx_txn_dup ON card_transactions(duplicate_group_id);
CREATE INDEX idx_audit_quarter ON audit_controls(quarter);
CREATE INDEX idx_audit_dept ON audit_controls(department_id);
CREATE INDEX idx_capa_control ON corrective_actions(control_id);
CREATE INDEX idx_capa_status ON corrective_actions(completion_status);
CREATE INDEX idx_capa_due ON corrective_actions(due_date);
