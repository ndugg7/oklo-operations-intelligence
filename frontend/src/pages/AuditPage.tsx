import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Download, ShieldAlert, ShieldCheck } from 'lucide-react';
import { api } from '../api/client';
import { ErrorState, LoadingState } from '../components/EmptyErrorState';
import { MetricCard } from '../components/MetricCard';
import { StatusBadge } from '../components/StatusBadge';
import type { AuditControlDetailResponse, AuditDashboardResponse } from '../types';

export const AuditPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [quarter, setQuarter] = useState(searchParams.get('quarter') || '2026-Q1');
  const [departmentId, setDepartmentId] = useState('');

  const [data, setData] = useState<AuditDashboardResponse | null>(null);
  const [selectedControlId, setSelectedControlId] = useState<string | null>(null);
  const [controlDetail, setControlDetail] = useState<AuditControlDetailResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getAuditDashboard({
        quarter,
        department_id: departmentId || undefined,
      });
      setData(res);
      if (res.controls.length > 0) {
        const firstId = res.controls[0].control_id;
        setSelectedControlId(firstId);
        loadDetail(firstId);
      } else {
        setSelectedControlId(null);
        setControlDetail(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load Audit & Compliance dashboard.');
    } finally {
      setLoading(false);
    }
  };

  const loadDetail = async (cid: string) => {
    try {
      const res = await api.getAuditControlDetail(cid);
      setControlDetail(res);
    } catch {
      setControlDetail(null);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [quarter, departmentId]);

  const m = data?.metrics;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Internal Audit &amp; Compliance Readiness</h1>
          <p className="page-subtitle">
            Quarterly internal administrative control tracking across expense documentation, HR/onboarding checklists,
            IT access revocation, and vendor governance. Strictly internal business operations — non-regulatory.
          </p>
        </div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <a
            href={api.auditReportUrl({
              quarter,
              department_id: departmentId || undefined,
              format: 'markdown',
            })}
            className="btn btn-primary btn-sm"
            download
          >
            <Download size={14} /> Quarterly Report (.md)
          </a>
          <a
            href={api.auditReportUrl({
              quarter,
              department_id: departmentId || undefined,
              format: 'csv',
            })}
            className="btn btn-secondary btn-sm"
            download
          >
            <Download size={14} /> Control Register (.csv)
          </a>
        </div>
      </div>

      <div className="callout callout-warn" style={{ display: 'flex', gap: 10, alignItems: 'flex-start' }}>
        <ShieldAlert size={18} style={{ flexShrink: 0, marginTop: 2 }} />
        <div>
          <strong>Administrative Scope Boundary:</strong>{' '}
          {data?.scope_disclaimer ??
            'Tracks internal administrative control documentation only. Does not establish legal, GAAP/SOX, or NRC nuclear regulatory compliance.'}
        </div>
      </div>

      <div className="filter-bar">
        <div className="filter-group">
          <label className="filter-label" htmlFor="aud-q">
            Audit Quarter (Scenario 3 Default: 2026-Q1)
          </label>
          <select id="aud-q" className="select" value={quarter} onChange={(e) => setQuarter(e.target.value)}>
            <option value="ALL">All 4 Quarters (100 Controls)</option>
            {(data?.quarters_available ?? ['2026-Q1']).map((q) => (
              <option key={q} value={q}>
                {q}
              </option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label" htmlFor="aud-dept">
            Department
          </label>
          <select
            id="aud-dept"
            className="select"
            value={departmentId}
            onChange={(e) => setDepartmentId(e.target.value)}
          >
            <option value="">All 8 Departments</option>
            {data?.departments.map((d) => (
              <option key={d.department_id} value={d.department_id}>
                {d.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {error && <ErrorState message={error} onRetry={load} />}
      {loading && !data ? (
        <LoadingState />
      ) : (
        data &&
        m && (
          <>
            <div className="kpi-grid">
              <MetricCard
                label="Controls Reviewed"
                value={`${m.controls_reviewed} / ${m.total_controls}`}
                rateText={`${m.controls_reviewed_pct.toFixed(1)}%`}
                denominator={`${m.total_controls} internal controls (${data.quarter})`}
                definition="Internal administrative controls that have moved past Pending Review status."
              />
              <MetricCard
                label="Evidence Completion"
                value={`${m.evidence_completion_pct.toFixed(1)}%`}
                secondary={`${m.outstanding_evidence} missing or incomplete`}
                denominator={`${m.evidence_submitted} / ${m.total_controls} controls submitted`}
                definition="Percentage of internal controls with required evidence uploaded (does not equal regulatory compliance)."
              />
              <MetricCard
                label="Outstanding Exceptions"
                value={String(m.outstanding_exceptions)}
                rateText={`${m.control_pass_pct.toFixed(1)}% passed`}
                denominator={`${m.total_controls} controls in scope`}
                definition="Controls rated Exception Identified requiring documented corrective action."
              />
              <MetricCard
                label="Overdue Corrective Actions"
                value={String(m.overdue_capas)}
                secondary={`${m.open_capas} open · ${m.completed_capas} completed`}
                rateText={`${m.capa_completion_pct.toFixed(1)}% closed`}
                denominator={`${m.total_capas} linked CAPA records`}
                definition={`Open corrective actions past due date as of ${data.as_of_date}.`}
              />
            </div>

            {data.remediation_sequence.length > 0 && (
              <div className="panel" style={{ marginBottom: 20 }}>
                <div className="panel-header">
                  <div>
                    <h2 className="panel-title">Recommended Remediation Sequence (Human-Reviewed)</h2>
                    <div className="panel-meta">
                      Ordered by severity, overdue status, and missing evidence blockers for quarterly close
                    </div>
                  </div>
                </div>
                <div className="grid-3" style={{ marginBottom: 0 }}>
                  {data.remediation_sequence.map((step) => (
                    <div
                      key={step.step}
                      style={{
                        border: '1px solid var(--border-light)',
                        borderRadius: 8,
                        padding: 13,
                        background: '#fafcfb',
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                        <span className="mono" style={{ fontSize: 12, fontWeight: 700, color: 'var(--accent-primary)' }}>
                          PRIORITY {step.step}
                        </span>
                        <StatusBadge label={step.priority} tone={step.step === 1 ? 'danger' : step.step === 2 ? 'warn' : 'info'} />
                      </div>
                      <div style={{ fontWeight: 600, fontSize: 13.5, marginBottom: 4 }}>{step.focus}</div>
                      <div className="mono" style={{ fontSize: 11.5, color: 'var(--text-muted)', marginBottom: 6 }}>
                        {step.detail}
                      </div>
                      <div style={{ fontSize: 12.5, color: 'var(--text-secondary)' }}>{step.recommended_action}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="grid-2">
              <div className="panel">
                <div className="panel-header">
                  <div>
                    <h2 className="panel-title">Department Internal Audit Readiness ({data.quarter})</h2>
                    <div className="panel-meta">
                      Sorted lowest readiness first · Internal documentation readiness only
                    </div>
                  </div>
                </div>
                <div className="table-wrap">
                  <table className="data-table compact">
                    <thead>
                      <tr>
                        <th>Department</th>
                        <th className="text-right">Ctrls</th>
                        <th className="text-right">Evid. %</th>
                        <th className="text-right">Excep.</th>
                        <th className="text-right">CAPAs</th>
                        <th className="text-right">Score</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.department_readiness.map((d) => (
                        <tr key={d.department_id}>
                          <td>
                            <strong>{d.department_name}</strong>
                          </td>
                          <td className="text-right mono">{d.total_controls}</td>
                          <td className="text-right mono">{d.evidence_completion_pct.toFixed(0)}%</td>
                          <td className="text-right mono">{d.exceptions}</td>
                          <td className="text-right mono">
                            <StatusBadge label={String(d.overdue_capas)} tone={d.overdue_capas > 0 ? 'danger' : 'ok'} />
                          </td>
                          <td className="text-right mono">
                            <strong>{d.readiness_score_pct.toFixed(1)}%</strong>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="panel">
                <div className="panel-header">
                  <div>
                    <h2 className="panel-title">Quarterly Evidence &amp; Control Pass Trend</h2>
                    <div className="panel-meta">25 internal controls reviewed each quarter across FY2025–2026</div>
                  </div>
                </div>
                <div style={{ width: '100%', height: 245 }}>
                  <ResponsiveContainer>
                    <BarChart data={data.quarterly_review_status} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e4eae7" />
                      <XAxis dataKey="quarter" tick={{ fontSize: 12, fill: '#44504c' }} />
                      <YAxis domain={[0, 100]} tickFormatter={(v) => `${v}%`} tick={{ fontSize: 11, fill: '#44504c' }} />
                      <Tooltip formatter={(val: number) => `${val}%`} />
                      <Bar dataKey="evidence_completion_pct" name="Evidence Submitted %" fill="#1f5143" radius={[3, 3, 0, 0]} />
                      <Bar dataKey="control_pass_pct" name="Controls Passed %" fill="#6b9e8f" radius={[3, 3, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            <div className="grid-main-side" style={{ marginBottom: 20 }}>
              <div className="panel">
                <div className="panel-header">
                  <div>
                    <h2 className="panel-title">Internal Audit Control Register ({data.controls.length})</h2>
                    <div className="panel-meta">Click any control to inspect its governing policy, required evidence, and linked CAPAs</div>
                  </div>
                </div>
                <div className="table-wrap">
                  <table className="data-table compact">
                    <thead>
                      <tr>
                        <th>Control</th>
                        <th>Title &amp; Policy</th>
                        <th>Dept</th>
                        <th>Evidence</th>
                        <th>Status / Sev</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.controls.map((c) => (
                        <tr
                          key={c.control_id}
                          className={`row-clickable ${selectedControlId === c.control_id ? 'row-selected' : ''}`}
                          onClick={() => {
                            setSelectedControlId(c.control_id);
                            loadDetail(c.control_id);
                          }}
                        >
                          <td className="mono nowrap">
                            <strong>{c.control_id}</strong>
                            <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{c.quarter}</div>
                          </td>
                          <td>
                            <div style={{ fontWeight: 500 }}>{c.control_title}</div>
                            <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>
                              {c.control_domain} · <span className="mono nowrap">{c.policy_id}</span>
                            </div>
                          </td>
                          <td>{c.department_name}</td>
                          <td>
                            <StatusBadge label={c.evidence_status} />
                          </td>
                          <td>
                            <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap' }}>
                              <StatusBadge label={c.review_status} />
                              {c.exception_severity !== 'None' && <StatusBadge label={c.exception_severity} />}
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="panel" style={{ position: 'sticky', top: 18 }}>
                <div className="panel-header">
                  <div style={{ display: 'flex', alignItems: 'center', gap: 7 }}>
                    <ShieldCheck size={17} color="#1f5143" />
                    <h2 className="panel-title">Control Evidence Inspector</h2>
                  </div>
                  {selectedControlId && <span className="mono badge badge-neutral">{selectedControlId}</span>}
                </div>

                {!controlDetail ? (
                  <div style={{ fontSize: 13, color: 'var(--text-muted)' }}>
                    Select a control to view required evidence and corrective actions.
                  </div>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 12, fontSize: 13 }}>
                    <div>
                      <div style={{ fontWeight: 700, fontSize: 14 }}>{controlDetail.control.control_title}</div>
                      <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 2 }}>
                        {controlDetail.control.department_name} · Owner: {controlDetail.control.responsible_team}
                      </div>
                      <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginTop: 8 }}>
                        <StatusBadge label={controlDetail.control.review_status} />
                        <StatusBadge label={`Evidence: ${controlDetail.control.evidence_status}`} />
                        <StatusBadge label={`Severity: ${controlDetail.control.exception_severity}`} />
                      </div>
                    </div>

                    <div style={{ background: '#f7faf8', padding: 10, borderRadius: 6, border: '1px solid var(--border-light)' }}>
                      <div style={{ fontWeight: 600, fontSize: 12, marginBottom: 4 }}>Required Evidence</div>
                      <div style={{ fontSize: 12.5 }}>{controlDetail.control.required_evidence}</div>
                      <div style={{ fontSize: 11.5, color: 'var(--text-muted)', marginTop: 4 }}>
                        Submission Date: <span className="mono">{controlDetail.control.evidence_submission_date ?? 'Not yet submitted'}</span>
                      </div>
                    </div>

                    <div>
                      <div style={{ fontWeight: 600, fontSize: 12.5, marginBottom: 4 }}>Findings Summary</div>
                      <div style={{ fontSize: 12.5, color: 'var(--text-secondary)' }}>
                        {controlDetail.control.findings_summary}
                      </div>
                    </div>

                    <div>
                      <div style={{ fontWeight: 600, fontSize: 12.5, marginBottom: 4 }}>
                        Associated Fictional Policy ({controlDetail.control.policy_id} v{controlDetail.control.policy_version})
                      </div>
                      <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                        <strong>{controlDetail.control.policy_title}:</strong> {controlDetail.control.policy_summary}
                      </div>
                    </div>

                    <div>
                      <div style={{ fontWeight: 600, fontSize: 12.5, marginBottom: 6 }}>
                        Linked Corrective Actions ({controlDetail.corrective_actions.length})
                      </div>
                      {controlDetail.corrective_actions.length === 0 ? (
                        <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>No corrective actions required.</div>
                      ) : (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                          {controlDetail.corrective_actions.map((ca) => (
                            <div
                              key={ca.action_id}
                              style={{ border: '1px solid var(--border-light)', borderRadius: 6, padding: 9, fontSize: 12 }}
                            >
                              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                                <strong className="mono">{ca.action_id}</strong>
                                <StatusBadge label={ca.completion_status} />
                              </div>
                              <div style={{ fontWeight: 600 }}>{ca.action_title}</div>
                              <div style={{ color: 'var(--text-secondary)', marginTop: 2 }}>{ca.action_description}</div>
                              <div style={{ color: 'var(--text-muted)', marginTop: 4 }}>
                                Due: <span className="mono">{ca.due_date}</span> · Priority: {ca.priority}
                              </div>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div className="panel">
              <div className="panel-header">
                <div>
                  <h2 className="panel-title">Corrective Action Register (CAPA — {data.corrective_actions.length} records)</h2>
                  <div className="panel-meta">Sorted with Overdue and High-priority items first</div>
                </div>
              </div>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>CAPA ID</th>
                      <th>Control</th>
                      <th>Department / Owner</th>
                      <th>Action</th>
                      <th>Priority</th>
                      <th>Due Date</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.corrective_actions.map((a) => (
                      <tr key={a.action_id}>
                        <td className="mono">
                          <strong>{a.action_id}</strong>
                        </td>
                        <td className="mono">{a.control_id}</td>
                        <td>
                          <div>{a.department_name}</div>
                          <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>{a.owner_team}</div>
                        </td>
                        <td>
                          <div style={{ fontWeight: 500 }}>{a.action_title}</div>
                          <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>{a.action_description}</div>
                        </td>
                        <td>
                          <StatusBadge label={a.priority} />
                        </td>
                        <td className="mono">
                          {a.due_date}
                          {a.days_past_due > 0 && (
                            <div style={{ fontSize: 11, color: '#8c2222' }}>{a.days_past_due}d overdue</div>
                          )}
                        </td>
                        <td>
                          <StatusBadge label={a.completion_status} />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )
      )}
    </div>
  );
};
