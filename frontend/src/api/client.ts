import type {
  AuditControlDetailResponse,
  AuditDashboardResponse,
  CopilotExample,
  CopilotResponse,
  ExpenseSummaryResponse,
  ExpenseTransactionRow,
  KnowledgeResponse,
  OverviewResponse,
  RequestsResponse,
  TransactionEvidenceResponse,
} from '../types';

const API_BASE = '';

function buildQuery(params: Record<string, string | number | boolean | null | undefined>): string {
  const qs = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '') {
      qs.set(k, String(v));
    }
  });
  const encoded = qs.toString();
  return encoded ? `?${encoded}` : '';
}

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(options?.headers ?? {}),
    },
  });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const errBody = await res.json();
      if (errBody?.detail) {
        detail = typeof errBody.detail === 'string' ? errBody.detail : JSON.stringify(errBody.detail);
      }
    } catch {
      // ignore non-json error bodies
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getOverview(params: { department_id?: string; start_date?: string; end_date?: string } = {}) {
    return fetchJson<OverviewResponse>(`/api/overview${buildQuery(params)}`);
  },

  getCopilotExamples() {
    return fetchJson<{ examples: CopilotExample[] }>('/api/copilot/examples');
  },

  queryCopilot(payload: { question: string; include_superseded?: boolean }) {
    return fetchJson<CopilotResponse>('/api/copilot/query', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  getRequests(params: {
    department_id?: string;
    responsible_department_id?: string;
    category?: string;
    status?: string;
    priority?: string;
    search?: string;
    repeated_only?: boolean;
    overdue_only?: boolean;
    limit?: number;
    offset?: number;
  } = {}) {
    return fetchJson<RequestsResponse>(`/api/requests${buildQuery(params)}`);
  },

  getExpenseSummary(params: { billing_month?: string; department_id?: string } = {}) {
    return fetchJson<ExpenseSummaryResponse>(`/api/expenses/summary${buildQuery(params)}`);
  },

  getExpenseTransactions(params: {
    billing_month?: string;
    department_id?: string;
    exception_type?: string;
    reconciliation_status?: string;
    search?: string;
    limit?: number;
    offset?: number;
  } = {}) {
    return fetchJson<{
      total_matching: number;
      limit: number;
      offset: number;
      transactions: ExpenseTransactionRow[];
    }>(`/api/expenses/transactions${buildQuery(params)}`);
  },

  getTransactionEvidence(transactionId: string) {
    return fetchJson<TransactionEvidenceResponse>(`/api/expenses/transactions/${encodeURIComponent(transactionId)}`);
  },

  expenseReportUrl(params: { billing_month?: string; department_id?: string; format: 'markdown' | 'csv' }) {
    return `${API_BASE}/api/expenses/report${buildQuery(params)}`;
  },

  getAuditDashboard(params: { quarter?: string; department_id?: string } = {}) {
    return fetchJson<AuditDashboardResponse>(`/api/audit${buildQuery(params)}`);
  },

  getAuditControlDetail(controlId: string) {
    return fetchJson<AuditControlDetailResponse>(`/api/audit/controls/${encodeURIComponent(controlId)}`);
  },

  auditReportUrl(params: { quarter?: string; department_id?: string; format: 'markdown' | 'csv' }) {
    return `${API_BASE}/api/audit/report${buildQuery(params)}`;
  },

  getKnowledge() {
    return fetchJson<KnowledgeResponse>('/api/knowledge');
  },
};

export function formatCurrency(amount: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(amount);
}
