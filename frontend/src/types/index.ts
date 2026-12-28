export interface Department {
  department_id: string;
  name: string;
  cost_center: string;
  functional_lead_role: string;
  description: string;
}

export interface KpiItem {
  id: string;
  label: string;
  value: number;
  display_value: string;
  secondary_text?: string;
  rate_pct?: number;
  definition: string;
  denominator_label: string;
}

export interface OverviewResponse {
  as_of_date: string;
  period_start: string;
  period_end: string;
  department_filter: string | null;
  departments: Department[];
  kpis: KpiItem[];
  summary_stats: {
    total_requests: number;
    open_requests: number;
    overdue_requests: number;
    escalated_requests: number;
    escalation_rate_pct: number;
    median_resolution_days: number;
    avg_resolution_days: number;
    total_spend_cents: number;
    unreconciled_spend_cents: number;
    overdue_capas: number;
    upcoming_30d_capas: number;
  };
  monthly_trends: Array<{
    month: string;
    total_requests: number;
    open_requests: number;
    overdue_requests: number;
    repeated_questions: number;
    escalated_requests: number;
  }>;
  department_bottlenecks: Array<{
    department_id: string;
    department_name: string;
    assigned_requests: number;
    open_backlog: number;
    overdue_requests: number;
    avg_resolution_days: number | null;
    unreconciled_txns: number;
    overdue_capas: number;
  }>;
  prioritized_issues: Array<{
    issue_id: string;
    module: string;
    route: string;
    severity: string;
    department: string;
    title: string;
    evidence: string;
    recommended_action: string;
  }>;
}

export interface CopilotExample {
  label: string;
  category: string;
  question: string;
}

export interface CopilotCitation {
  doc_id: string;
  doc_type: string;
  title: string;
  section: string;
  version: string;
  effective_date: string;
  status: string;
  department: string;
  excerpt: string;
  relevance_score: number;
}

export interface CopilotResponse {
  question: string;
  query_category: string;
  abstained: boolean;
  abstention_reason: string | null;
  engine_mode: 'deterministic_hybrid_rag' | 'gemini_assisted_synthesis';
  engine_disclosure: string;
  concise_answer: string;
  policy_requirements: string[];
  applicable_exceptions: string[];
  citations: CopilotCitation[];
  policy_version_info: {
    primary_policy_id: string | null;
    version: string | null;
    effective_date: string | null;
    status: string | null;
    superseded_versions_excluded: Array<{
      policy_id: string;
      title: string;
      version: string;
      superseded_by: string;
    }>;
  };
  recommended_next_action: string;
  escalation_guidance: {
    requires_human_review: boolean;
    target_department: string;
    reason: string;
  };
  analytical_evidence: Record<string, unknown> | null;
  disclaimer: string;
}

export interface RequestsResponse {
  total_matching: number;
  limit: number;
  offset: number;
  categories: string[];
  departments: Department[];
  requests: Array<{
    request_id: string;
    employee_id: string;
    employee_name: string;
    requester_department: string;
    responsible_department_id: string;
    responsible_department: string;
    category: string;
    question_topic: string;
    subject: string;
    description: string;
    submitted_date: string;
    resolved_date: string | null;
    status: string;
    priority: string;
    sla_target_days: number;
    days_open: number;
    is_overdue: number;
    escalation_status: string;
    escalation_reason: string | null;
    policy_id: string;
    policy_title: string;
    policy_version: string;
    is_repeated_question: number;
    recommended_next_action: string;
  }>;
  analytics: {
    total_in_scope: number;
    unresolved_in_scope: number;
    overdue_in_scope: number;
    repeated_in_scope: number;
    resolution_by_category: Array<{
      category: string;
      total_requests: number;
      open_requests: number;
      overdue_requests: number;
      escalated_requests: number;
      escalation_rate_pct: number;
      repeated_questions: number;
      median_resolution_days: number;
      avg_resolution_days: number;
    }>;
    repeated_question_opportunities: Array<{
      question_topic: string;
      category: string;
      policy_id: string;
      policy_title: string;
      policy_version: string;
      responsible_department: string;
      inquiry_count: number;
      still_open: number;
      escalated_count: number;
      share_of_all_requests_pct: number;
      documentation_recommendation: string;
    }>;
    backlog_by_department: Array<{
      department_id: string;
      department_name: string;
      total_assigned: number;
      unresolved_count: number;
      overdue_count: number;
      escalated_count: number;
    }>;
    escalation_reasons: Array<{
      reason: string;
      count: number;
      open_count: number;
    }>;
  };
}

export interface ExpenseSummaryResponse {
  billing_month: string;
  department_filter: string | null;
  months_available: string[];
  departments: Department[];
  metrics: {
    total_transactions: number;
    total_spend_cents: number;
    total_spend_dollars: number;
    reconciled_count: number;
    reconciled_spend_cents: number;
    reconciliation_completion_pct: number;
    unreconciled_count: number;
    unreconciled_spend_cents: number;
    unreconciled_spend_dollars: number;
    documentation_completion_pct: number;
    missing_receipt_count: number;
    missing_receipt_spend_cents: number;
    missing_receipt_spend_dollars: number;
    suspected_duplicate_groups: number;
    suspected_duplicate_txns: number;
    suspected_duplicate_exposure_cents: number;
    suspected_duplicate_exposure_dollars: number;
    invoice_mismatch_count: number;
    invoice_mismatch_variance_cents: number;
    invoice_mismatch_variance_dollars: number;
    threshold_exceeded_count: number;
    threshold_exceeded_spend_cents: number;
    threshold_exceeded_spend_dollars: number;
    late_documentation_count: number;
    late_documentation_spend_cents: number;
    overlapping_exception_count: number;
    overlapping_exception_spend_cents: number;
    missing_and_duplicate_overlap_cents: number;
    overlap_disclosure: string;
  };
  monthly_series: Array<{
    billing_month: string;
    transaction_count: number;
    total_spend_dollars: number;
    unreconciled_spend_dollars: number;
    reconciled_count: number;
    exception_count: number;
    reconciliation_pct: number;
  }>;
  category_breakdown: Array<{
    category: string;
    transaction_count: number;
    total_spend_dollars: number;
    exception_count: number;
    unreconciled_spend_dollars: number;
  }>;
  department_breakdown: Array<{
    department_id: string;
    department_name: string;
    transaction_count: number;
    total_spend_dollars: number;
    exception_count: number;
    missing_receipt_count: number;
    unreconciled_spend_dollars: number;
  }>;
  recommendations: Array<{
    priority: string;
    area: string;
    action: string;
  }>;
}

export interface ExpenseTransactionRow {
  transaction_id: string;
  employee_id: string;
  employee_name: string;
  department_id: string;
  department_name: string;
  transaction_date: string;
  billing_month: string;
  vendor: string;
  amount_dollars: number;
  invoice_amount_dollars: number | null;
  variance_dollars: number | null;
  expense_category: string;
  receipt_status: string;
  invoice_id: string | null;
  reconciliation_status: string;
  approval_status: string;
  exception_reason: string | null;
  duplicate_group_id: string | null;
  exception_flags: string[];
  policy_id: string;
}

export interface TransactionEvidenceResponse {
  transaction: Record<string, unknown> & {
    transaction_id: string;
    employee_name: string;
    department_name: string;
    vendor: string;
    amount_dollars: number;
    transaction_date: string;
    expense_category: string;
    reconciliation_status: string;
    approval_status: string;
    receipt_status: string;
    exception_reason: string | null;
    duplicate_group_id: string | null;
    policy_id: string;
    policy_title: string;
    policy_version: string;
    approval_requirements: string;
  };
  supporting_document: {
    document_id: string;
    document_type: string;
    vendor_on_document: string;
    invoice_amount_dollars: number;
    variance_dollars: number;
    submitted_date: string;
    days_to_submit: number;
    verification_status: string;
    notes: string;
  } | null;
  related_duplicate_transactions: Array<{
    transaction_id: string;
    transaction_date: string;
    vendor: string;
    amount_dollars: number;
    receipt_status: string;
    reconciliation_status: string;
    is_duplicate_excess: number;
  }>;
  human_review_checklist: string[];
  governance_note: string;
}

export interface AuditDashboardResponse {
  as_of_date: string;
  quarter: string;
  department_filter: string | null;
  quarters_available: string[];
  departments: Department[];
  scope_disclaimer: string;
  metrics: {
    total_controls: number;
    controls_reviewed: number;
    controls_reviewed_pct: number;
    evidence_submitted: number;
    evidence_completion_pct: number;
    outstanding_evidence: number;
    passed_controls: number;
    control_pass_pct: number;
    outstanding_exceptions: number;
    total_capas: number;
    open_capas: number;
    overdue_capas: number;
    completed_capas: number;
    capa_completion_pct: number;
  };
  department_readiness: Array<{
    department_id: string;
    department_name: string;
    total_controls: number;
    evidence_submitted: number;
    outstanding_evidence: number;
    passed_controls: number;
    exceptions: number;
    overdue_capas: number;
    evidence_completion_pct: number;
    control_pass_pct: number;
    readiness_score_pct: number;
  }>;
  exceptions_by_domain: Array<{
    domain: string;
    total_controls: number;
    exceptions: number;
    outstanding_evidence: number;
  }>;
  quarterly_review_status: Array<{
    quarter: string;
    total_controls: number;
    evidence_submitted: number;
    passed_controls: number;
    exceptions: number;
    pending_review: number;
    evidence_completion_pct: number;
    control_pass_pct: number;
  }>;
  remediation_sequence: Array<{
    step: number;
    priority: string;
    focus: string;
    detail: string;
    recommended_action: string;
  }>;
  controls: Array<{
    control_id: string;
    quarter: string;
    control_domain: string;
    control_title: string;
    department_id: string;
    department_name: string;
    policy_id: string;
    policy_title: string;
    policy_version: string;
    required_evidence: string;
    evidence_status: string;
    evidence_submission_date: string | null;
    review_status: string;
    exception_severity: string;
    responsible_team: string;
    scope_classification: string;
    findings_summary: string;
    capa_count: number;
    overdue_capa_count: number;
  }>;
  corrective_actions: Array<{
    action_id: string;
    control_id: string;
    quarter: string;
    department_name: string;
    control_title: string;
    action_title: string;
    action_description: string;
    owner_team: string;
    priority: string;
    created_date: string;
    due_date: string;
    completed_date: string | null;
    completion_status: string;
    days_past_due: number;
  }>;
}

export interface AuditControlDetailResponse {
  control: {
    control_id: string;
    quarter: string;
    control_domain: string;
    control_title: string;
    department_name: string;
    policy_id: string;
    policy_title: string;
    policy_version: string;
    policy_effective_date: string;
    policy_summary: string;
    required_evidence: string;
    evidence_status: string;
    evidence_submission_date: string | null;
    review_status: string;
    exception_severity: string;
    responsible_team: string;
    scope_classification: string;
    findings_summary: string;
    escalation_procedures: string;
  };
  corrective_actions: Array<{
    action_id: string;
    action_title: string;
    action_description: string;
    owner_team: string;
    priority: string;
    due_date: string;
    completion_status: string;
  }>;
  related_exceptions: Array<{
    exception_id: string;
    title: string;
    severity: string;
    status: string;
  }>;
}

export interface KnowledgeResponse {
  provenance: {
    seed: number;
    reporting_period: string;
    statement: string;
  };
  public_sources: Array<{
    title: string;
    url: string;
    usage: string;
  }>;
  validation_summary: {
    as_of_date: string;
    all_passed: boolean;
    total_checks: number;
    passed_checks: number;
    table_counts: Record<string, number>;
    checks: Array<{
      check: string;
      status: string;
      detail: string;
    }>;
  };
  data_dictionary: Array<{
    table: string;
    records: number;
    purpose: string;
  }>;
  analytical_formulas: Array<{
    metric: string;
    formula: string;
    denominator: string;
  }>;
  retrieval_architecture: {
    indexed_chunks: number;
    methods: string[];
    gemini_synthesis_enabled: boolean;
  };
  implemented_vs_production_scope: {
    implemented_in_prototype: string[];
    requires_authorized_enterprise_systems: string[];
  };
  human_approval_requirements: string[];
  policies: Array<{
    policy_id: string;
    title: string;
    category: string;
    version: string;
    status: string;
    superseded_by: string | null;
    effective_date: string;
    responsible_department: string;
    summary: string;
    approval_requirements: string;
    escalation_procedures: string;
    sections: Array<{ heading: string; body: string }>;
    exceptions: string[];
  }>;
}
