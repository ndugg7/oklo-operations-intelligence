import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Download, FileSearch, Info } from 'lucide-react';
import { api, formatCurrency } from '../api/client';
import { ErrorState, LoadingState } from '../components/EmptyErrorState';
import { MetricCard } from '../components/MetricCard';
import { StatusBadge } from '../components/StatusBadge';
import type {
  ExpenseSummaryResponse,
  ExpenseTransactionRow,
  TransactionEvidenceResponse,
} from '../types';

const EXCEPTION_TABS = [
  { key: 'any_exception', label: 'All Exceptions' },
  { key: 'missing_receipt', label: 'Missing Receipts' },
  { key: 'suspected_duplicate', label: 'Suspected Duplicates' },
  { key: 'invoice_mismatch', label: 'Invoice Mismatches' },
  { key: 'threshold_exceeded', label: 'Threshold Exceeded' },
  { key: 'late_documentation', label: 'Late Docs' },
  { key: 'overlapping', label: 'Overlapping Flags' },
  { key: '', label: 'All Transactions' },
];

export const ExpensesPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [billingMonth, setBillingMonth] = useState(searchParams.get('month') || '2026-03');
  const [departmentId, setDepartmentId] = useState('');
  const [exceptionType, setExceptionType] = useState('any_exception');
  const [search, setSearch] = useState('');

  const [summary, setSummary] = useState<ExpenseSummaryResponse | null>(null);
  const [txns, setTxns] = useState<ExpenseTransactionRow[]>([]);
  const [totalTxns, setTotalTxns] = useState(0);
  const [selectedTxnId, setSelectedTxnId] = useState<string | null>(null);
  const [evidence, setEvidence] = useState<TransactionEvidenceResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadingEvidence, setLoadingEvidence] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadAll = async () => {
    setLoading(true);
    setError(null);
    try {
      const [sumRes, txnRes] = await Promise.all([
        api.getExpenseSummary({
          billing_month: billingMonth,
          department_id: departmentId || undefined,
        }),
        api.getExpenseTransactions({
          billing_month: billingMonth,
          department_id: departmentId || undefined,
          exception_type: exceptionType || undefined,
          search: search.trim() || undefined,
          limit: 60,
        }),
      ]);
      setSummary(sumRes);
      setTxns(txnRes.transactions);
      setTotalTxns(txnRes.total_matching);
      if (txnRes.transactions.length > 0) {
        const firstId = txnRes.transactions[0].transaction_id;
        setSelectedTxnId(firstId);
        loadEvidence(firstId);
      } else {
        setSelectedTxnId(null);
        setEvidence(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load Expense Intelligence.');
    } finally {
      setLoading(false);
    }
  };

  const loadEvidence = async (txnId: string) => {
    setLoadingEvidence(true);
    try {
      const ev = await api.getTransactionEvidence(txnId);
      setEvidence(ev);
    } catch {
      setEvidence(null);
    } finally {
      setLoadingEvidence(false);
    }
  };

  useEffect(() => {
    loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [billingMonth, departmentId, exceptionType]);

  const m = summary?.metrics;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Expense Intelligence</h1>
          <p className="page-subtitle">
            Monthly corporate card reconciliation workspace. Inspect missing receipts, suspected duplicate pairs,
            invoice discrepancies, and threshold exceptions using integer-cent precision. Read-only decision support —
            never auto-approves expenses or labels duplicates as fraud.
          </p>
        </div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <a
            href={api.expenseReportUrl({
              billing_month: billingMonth,
              department_id: departmentId || undefined,
              format: 'markdown',
            })}
            className="btn btn-primary btn-sm"
            download
          >
            <Download size={14} /> Monthly Report (.md)
          </a>
          <a
            href={api.expenseReportUrl({
              billing_month: billingMonth,
              department_id: departmentId || undefined,
              format: 'csv',
            })}
            className="btn btn-secondary btn-sm"
            download
          >
            <Download size={14} /> Exceptions (.csv)
          </a>
        </div>
      </div>

      <div className="filter-bar">
        <div className="filter-group">
          <label className="filter-label" htmlFor="exp-month">
            Billing Month (Scenario 2 Default: 2026-03)
          </label>
          <select
            id="exp-month"
            className="select"
            value={billingMonth}
            onChange={(e) => setBillingMonth(e.target.value)}
          >
            <option value="ALL">All 12 Months (Apr 2025 – Mar 2026)</option>
            {(summary?.months_available ?? ['2026-03']).map((mo) => (
              <option key={mo} value={mo}>
                {mo}
              </option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label" htmlFor="exp-dept">
            Department
          </label>
          <select
            id="exp-dept"
            className="select"
            value={departmentId}
            onChange={(e) => setDepartmentId(e.target.value)}
          >
            <option value="">All 8 Departments</option>
            {summary?.departments.map((d) => (
              <option key={d.department_id} value={d.department_id}>
                {d.name}
              </option>
            ))}
          </select>
        </div>

        <div className="filter-group" style={{ flex: 1, minWidth: 190 }}>
          <label className="filter-label" htmlFor="exp-search">
            Search Vendor / Employee / TXN / DUP ID
          </label>
          <div style={{ display: 'flex', gap: 6 }}>
            <input
              id="exp-search"
              className="input"
              style={{ flex: 1 }}
              placeholder="e.g. TXN-, DUP-, vendor..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && loadAll()}
            />
            <button type="button" className="btn btn-secondary btn-sm" onClick={loadAll}>
              Search
            </button>
          </div>
        </div>
      </div>

      {error && <ErrorState message={error} onRetry={loadAll} />}
      {loading && !summary ? (
        <LoadingState />
      ) : (
        summary &&
        m && (
          <>
            <div className="kpi-grid">
              <MetricCard
                label="Total Card Spend"
                value={formatCurrency(m.total_spend_dollars)}
                rateText={`${m.reconciliation_completion_pct.toFixed(1)}% reconciled`}
                denominator={`${m.total_transactions.toLocaleString()} transactions (${summary.billing_month})`}
                definition="Exact sum of settled corporate card transactions in integer cents for selected month/department."
              />
              <MetricCard
                label="Unreconciled Spend (Union)"
                value={formatCurrency(m.unreconciled_spend_dollars)}
                secondary={`${m.unreconciled_count} distinct unreconciled txns`}
                denominator={`${m.total_transactions.toLocaleString()} total transactions`}
                definition="Deduplicated union across all exception categories so multi-flag records are never double-counted."
              />
              <MetricCard
                label="Missing Receipts"
                value={formatCurrency(m.missing_receipt_spend_dollars)}
                secondary={`${m.missing_receipt_count} transactions`}
                rateText={`${m.documentation_completion_pct.toFixed(1)}% documented`}
                denominator={`${m.total_transactions.toLocaleString()} total transactions`}
                definition="Spend lacking an uploaded itemized receipt or vendor invoice."
              />
              <MetricCard
                label="Suspected Duplicate Exposure"
                value={formatCurrency(m.suspected_duplicate_exposure_dollars)}
                secondary={`${m.suspected_duplicate_groups} pair(s) (${m.suspected_duplicate_txns} txns)`}
                denominator="1x excess duplicate amount only (unverified)"
                definition="Counts only the excess duplicate charge per flagged pair; requires human verification (never auto-fraud)."
              />
              <MetricCard
                label="Invoice Mismatch Variance"
                value={formatCurrency(m.invoice_mismatch_variance_dollars)}
                secondary={`${m.invoice_mismatch_count} mismatched invoices`}
                denominator="Absolute variance > $5.00 tolerance"
                definition="Sum of |card charge - vendor invoice| for transactions exceeding the $5.00 matching tolerance."
              />
              <MetricCard
                label="Threshold Exceptions"
                value={formatCurrency(m.threshold_exceeded_spend_dollars)}
                secondary={`${m.threshold_exceeded_count} charges · ${m.late_documentation_count} late docs`}
                denominator="POL-CRD-003 v1.4 ($500 / $2,500 tiers)"
                definition="Charges exceeding fictional pre-approval thresholds without attached written pre-approval."
              />
            </div>

            <div className="callout callout-info" style={{ display: 'flex', gap: 10, alignItems: 'flex-start' }}>
              <Info size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>Non-Double-Counting Disclosure ({m.overlapping_exception_count} multi-flag transaction(s)):</strong>{' '}
                {m.overlap_disclosure}
                {m.missing_and_duplicate_overlap_cents > 0 && (
                  <span>
                    {' '}
                    In this slice,{' '}
                    <strong className="mono">{formatCurrency(m.missing_and_duplicate_overlap_cents / 100)}</strong>{' '}
                    overlaps between Missing Receipts and Suspected Duplicate Excess.
                  </span>
                )}
              </div>
            </div>

            <div className="grid-2">
              <div className="panel">
                <div className="panel-header">
                  <div>
                    <h2 className="panel-title">12-Month Corporate Card Spend vs. Unreconciled Spend</h2>
                    <div className="panel-meta">Calculated directly from integer-cent transaction ledger</div>
                  </div>
                </div>
                <div style={{ width: '100%', height: 245 }}>
                  <ResponsiveContainer>
                    <BarChart data={summary.monthly_series} margin={{ top: 6, right: 12, left: 4, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e4eae7" />
                      <XAxis dataKey="billing_month" tick={{ fontSize: 11, fill: '#44504c' }} />
                      <YAxis
                        tick={{ fontSize: 11, fill: '#44504c' }}
                        tickFormatter={(v) => `$${Math.round(v / 1000)}k`}
                      />
                      <Tooltip formatter={(val: number) => formatCurrency(val)} />
                      <Legend wrapperStyle={{ fontSize: 12 }} />
                      <Bar dataKey="total_spend_dollars" name="Total Spend ($)" fill="#1f5143" radius={[3, 3, 0, 0]} />
                      <Bar
                        dataKey="unreconciled_spend_dollars"
                        name="Unreconciled ($)"
                        fill="#b86b24"
                        radius={[3, 3, 0, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="panel">
                <div className="panel-header">
                  <div>
                    <h2 className="panel-title">Spend &amp; Exceptions by Department ({summary.billing_month})</h2>
                    <div className="panel-meta">Includes Finance follow-up recommendations</div>
                  </div>
                </div>
                <div className="table-wrap" style={{ marginBottom: 12 }}>
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Department</th>
                        <th className="text-right">Txns</th>
                        <th className="text-right">Total Spend</th>
                        <th className="text-right">Exceptions</th>
                        <th className="text-right">Unreconciled</th>
                      </tr>
                    </thead>
                    <tbody>
                      {summary.department_breakdown.map((d) => (
                        <tr key={d.department_id}>
                          <td>
                            <strong>{d.department_name}</strong>
                          </td>
                          <td className="text-right mono">{d.transaction_count}</td>
                          <td className="text-right mono">{formatCurrency(d.total_spend_dollars)}</td>
                          <td className="text-right mono">{d.exception_count}</td>
                          <td className="text-right mono">{formatCurrency(d.unreconciled_spend_dollars)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                {summary.recommendations.length > 0 && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                    {summary.recommendations.map((rec) => (
                      <div
                        key={rec.area}
                        style={{
                          fontSize: 12,
                          padding: '7px 10px',
                          background: '#f7faf8',
                          borderLeft: '3px solid var(--accent-primary)',
                          borderRadius: '0 4px 4px 0',
                        }}
                      >
                        <strong>
                          [{rec.priority}] {rec.area}:
                        </strong>{' '}
                        {rec.action}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            <div className="grid-main-side">
              <div className="panel">
                <div className="panel-header">
                  <div>
                    <h2 className="panel-title">Reconciliation Queue &amp; Transaction Matching</h2>
                    <div className="panel-meta">
                      Select any row to inspect receipt/invoice evidence and duplicate links ({totalTxns} matching)
                    </div>
                  </div>
                </div>

                <div className="chip-row" style={{ marginBottom: 14 }}>
                  {EXCEPTION_TABS.map((tab) => (
                    <button
                      key={tab.key || 'all'}
                      type="button"
                      className={`chip ${exceptionType === tab.key ? 'active' : ''}`}
                      onClick={() => setExceptionType(tab.key)}
                    >
                      {tab.label}
                    </button>
                  ))}
                </div>

                <div className="table-wrap">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>TXN ID / Date</th>
                        <th>Employee &amp; Dept</th>
                        <th>Vendor &amp; Category</th>
                        <th className="text-right">Card Amt</th>
                        <th>Status &amp; Flags</th>
                      </tr>
                    </thead>
                    <tbody>
                      {txns.map((t) => (
                        <tr
                          key={t.transaction_id}
                          className={`row-clickable ${selectedTxnId === t.transaction_id ? 'row-selected' : ''}`}
                          onClick={() => {
                            setSelectedTxnId(t.transaction_id);
                            loadEvidence(t.transaction_id);
                          }}
                        >
                          <td className="mono">
                            <strong>{t.transaction_id}</strong>
                            <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{t.transaction_date}</div>
                          </td>
                          <td>
                            <div>{t.employee_name}</div>
                            <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>{t.department_name}</div>
                          </td>
                          <td>
                            <div style={{ fontWeight: 500 }}>{t.vendor}</div>
                            <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>{t.expense_category}</div>
                          </td>
                          <td className="text-right mono">
                            <strong>{formatCurrency(t.amount_dollars)}</strong>
                            {t.variance_dollars !== null && t.variance_dollars !== 0 && (
                              <div style={{ fontSize: 11, color: '#8c2222' }}>
                                var {formatCurrency(Math.abs(t.variance_dollars))}
                              </div>
                            )}
                          </td>
                          <td>
                            <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap' }}>
                              <StatusBadge label={t.reconciliation_status} />
                              {t.exception_flags.map((fl) => (
                                <StatusBadge key={fl} label={fl} />
                              ))}
                            </div>
                          </td>
                        </tr>
                      ))}
                      {txns.length === 0 && (
                        <tr>
                          <td colSpan={5} style={{ textAlign: 'center', color: 'var(--text-muted)', padding: 20 }}>
                            No transactions match the selected filter.
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="panel" style={{ position: 'sticky', top: 18 }}>
                <div className="panel-header">
                  <div style={{ display: 'flex', alignItems: 'center', gap: 7 }}>
                    <FileSearch size={17} color="#1f5143" />
                    <h2 className="panel-title">Supporting Evidence Inspector</h2>
                  </div>
                  {selectedTxnId && <span className="mono badge badge-neutral">{selectedTxnId}</span>}
                </div>

                {loadingEvidence ? (
                  <div style={{ fontSize: 13, color: 'var(--text-muted)' }}>Loading transaction evidence…</div>
                ) : !evidence ? (
                  <div style={{ fontSize: 13, color: 'var(--text-muted)' }}>
                    Select a transaction from the table to inspect its supporting receipt/invoice, duplicate pair links,
                    and Finance review checklist.
                  </div>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 12, fontSize: 13 }}>
                    <div style={{ padding: 12, background: '#f7faf8', borderRadius: 6, border: '1px solid var(--border-light)' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 }}>
                        <strong>{evidence.transaction.vendor}</strong>
                        <strong className="mono" style={{ fontSize: 15 }}>
                          {formatCurrency(evidence.transaction.amount_dollars)}
                        </strong>
                      </div>
                      <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                        {evidence.transaction.employee_name} ({evidence.transaction.department_name}) ·{' '}
                        {evidence.transaction.transaction_date}
                      </div>
                      <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginTop: 8 }}>
                        <StatusBadge label={`Recon: ${evidence.transaction.reconciliation_status}`} />
                        <StatusBadge label={`Receipt: ${evidence.transaction.receipt_status}`} />
                        <StatusBadge label={`Approval: ${evidence.transaction.approval_status}`} />
                      </div>
                      {evidence.transaction.exception_reason && (
                        <div style={{ marginTop: 8, fontSize: 12, color: '#7c4d08', fontWeight: 500 }}>
                          Flag: {evidence.transaction.exception_reason}
                        </div>
                      )}
                    </div>

                    <div>
                      <div style={{ fontWeight: 600, fontSize: 12.5, marginBottom: 6 }}>Receipt / Vendor Invoice Record</div>
                      {evidence.supporting_document ? (
                        <div style={{ border: '1px solid var(--border-light)', borderRadius: 6, padding: 10, fontSize: 12.5 }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                            <span className="mono" style={{ fontWeight: 600 }}>
                              {evidence.supporting_document.document_id}
                            </span>
                            <StatusBadge label={evidence.supporting_document.verification_status} />
                          </div>
                          <div>Type: {evidence.supporting_document.document_type}</div>
                          <div>
                            Document Amount:{' '}
                            <strong className="mono">
                              {formatCurrency(evidence.supporting_document.invoice_amount_dollars)}
                            </strong>
                            {evidence.supporting_document.variance_dollars !== 0 && (
                              <span style={{ color: '#8c2222', marginLeft: 6 }}>
                                (Variance: {formatCurrency(evidence.supporting_document.variance_dollars)})
                              </span>
                            )}
                          </div>
                          <div>
                            Submitted: <span className="mono">{evidence.supporting_document.submitted_date}</span> (
                            {evidence.supporting_document.days_to_submit} days after charge)
                          </div>
                          <div style={{ marginTop: 6, color: 'var(--text-secondary)' }}>
                            {evidence.supporting_document.notes}
                          </div>
                        </div>
                      ) : (
                        <div className="callout callout-danger" style={{ marginBottom: 0, fontSize: 12.5 }}>
                          No receipt or invoice document uploaded in <span className="mono">receipts_invoices</span>.
                        </div>
                      )}
                    </div>

                    {evidence.related_duplicate_transactions.length > 0 && (
                      <div>
                        <div style={{ fontWeight: 600, fontSize: 12.5, marginBottom: 6 }}>
                          Linked Suspected Duplicate Pair ({evidence.transaction.duplicate_group_id})
                        </div>
                        {evidence.related_duplicate_transactions.map((dup) => (
                          <div
                            key={dup.transaction_id}
                            style={{
                              border: '1px solid #ecd6a5',
                              background: '#fdf8ec',
                              borderRadius: 6,
                              padding: 9,
                              fontSize: 12,
                            }}
                          >
                            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                              <strong className="mono">{dup.transaction_id}</strong>
                              <strong className="mono">{formatCurrency(dup.amount_dollars)}</strong>
                            </div>
                            <div>
                              Date: {dup.transaction_date} · Receipt: {dup.receipt_status} ·{' '}
                              {dup.is_duplicate_excess ? 'Excess Duplicate Candidate' : 'Primary Charge Candidate'}
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    <div>
                      <div style={{ fontWeight: 600, fontSize: 12.5, marginBottom: 4 }}>
                        Governing Fictional Policy ({evidence.transaction.policy_id} v{evidence.transaction.policy_version})
                      </div>
                      <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                        {evidence.transaction.policy_title} — {evidence.transaction.approval_requirements}
                      </div>
                    </div>

                    <div>
                      <div style={{ fontWeight: 600, fontSize: 12.5, marginBottom: 4 }}>Human Review Checklist</div>
                      <ul style={{ margin: 0, paddingLeft: 16, fontSize: 12, color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: 4 }}>
                        {evidence.human_review_checklist.map((c, idx) => (
                          <li key={idx}>{c}</li>
                        ))}
                      </ul>
                    </div>

                    <div style={{ fontSize: 11.5, color: 'var(--text-muted)', borderTop: '1px solid var(--bg-subtle)', paddingTop: 8 }}>
                      {evidence.governance_note}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </>
        )
      )}
    </div>
  );
};
