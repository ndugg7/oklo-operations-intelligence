import React, { useEffect, useState } from 'react';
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
import { Lightbulb } from 'lucide-react';
import { api } from '../api/client';
import { ErrorState, LoadingState } from '../components/EmptyErrorState';
import { StatusBadge } from '../components/StatusBadge';
import type { RequestsResponse } from '../types';

export const RequestsPage: React.FC = () => {
  const [data, setData] = useState<RequestsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [responsibleDept, setResponsibleDept] = useState('');
  const [category, setCategory] = useState('');
  const [status, setStatus] = useState('');
  const [priority, setPriority] = useState('');
  const [search, setSearch] = useState('');
  const [repeatedOnly, setRepeatedOnly] = useState(false);
  const [overdueOnly, setOverdueOnly] = useState(false);
  const [offset, setOffset] = useState(0);
  const limit = 25;

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getRequests({
        responsible_department_id: responsibleDept || undefined,
        category: category || undefined,
        status: status || undefined,
        priority: priority || undefined,
        search: search.trim() || undefined,
        repeated_only: repeatedOnly || undefined,
        overdue_only: overdueOnly || undefined,
        limit,
        offset,
      });
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load Operations Request Center.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [responsibleDept, category, status, priority, repeatedOnly, overdueOnly, offset]);

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Operations Request Center</h1>
          <p className="page-subtitle">
            Searchable register of 1,500 synthetic employee inquiries, SLA resolution analytics by category,
            department backlog visibility, and repeated-question detection to identify confusing policies.
          </p>
        </div>
      </div>

      {error && <ErrorState message={error} onRetry={load} />}
      {loading && !data ? (
        <LoadingState />
      ) : (
        data && (
          <>
            <div className="grid-2">
              <div className="panel">
                <div className="panel-header">
                  <div>
                    <h2 className="panel-title">Resolution Time &amp; Volume by Category</h2>
                    <div className="panel-meta">
                      Median and mean calendar days to close across resolved inquiries
                    </div>
                  </div>
                </div>
                <div style={{ width: '100%', height: 250 }}>
                  <ResponsiveContainer>
                    <BarChart
                      data={data.analytics.resolution_by_category}
                      layout="vertical"
                      margin={{ top: 4, right: 20, left: 10, bottom: 4 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" stroke="#e4eae7" />
                      <XAxis type="number" tick={{ fontSize: 11, fill: '#44504c' }} />
                      <YAxis
                        type="category"
                        dataKey="category"
                        width={165}
                        tick={{ fontSize: 11, fill: '#18211e' }}
                      />
                      <Tooltip />
                      <Legend wrapperStyle={{ fontSize: 12 }} />
                      <Bar dataKey="median_resolution_days" name="Median Days" fill="#1f5143" radius={[0, 3, 3, 0]} />
                      <Bar dataKey="avg_resolution_days" name="Mean Days" fill="#6b9e8f" radius={[0, 3, 3, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="panel">
                <div className="panel-header">
                  <div>
                    <h2 className="panel-title">Department Backlog &amp; Escalation Reasons</h2>
                    <div className="panel-meta">
                      {data.analytics.unresolved_in_scope} unresolved · {data.analytics.overdue_in_scope} overdue across{' '}
                      {data.analytics.total_in_scope.toLocaleString()} requests
                    </div>
                  </div>
                </div>
                <div className="table-wrap" style={{ marginBottom: 14 }}>
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Responsible Dept</th>
                        <th className="text-right">Assigned</th>
                        <th className="text-right">Unresolved</th>
                        <th className="text-right">Overdue</th>
                        <th className="text-right">Escalated</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.analytics.backlog_by_department.map((b) => (
                        <tr key={b.department_id}>
                          <td>
                            <strong>{b.department_name}</strong>
                          </td>
                          <td className="text-right mono">{b.total_assigned}</td>
                          <td className="text-right mono">{b.unresolved_count}</td>
                          <td className="text-right mono">
                            <StatusBadge label={String(b.overdue_count)} tone={b.overdue_count > 0 ? 'danger' : 'ok'} />
                          </td>
                          <td className="text-right mono">{b.escalated_count}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 6 }}>
                  Top Escalation Reasons
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 5 }}>
                  {data.analytics.escalation_reasons.slice(0, 4).map((er) => (
                    <div
                      key={er.reason}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        gap: 8,
                        fontSize: 12.5,
                        padding: '5px 8px',
                        background: '#f7faf8',
                        borderRadius: 4,
                      }}
                    >
                      <span>{er.reason}</span>
                      <span className="mono" style={{ whiteSpace: 'nowrap', fontWeight: 600 }}>
                        {er.count} ({er.open_count} open)
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            <div className="panel" style={{ marginBottom: 20 }}>
              <div className="panel-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <Lightbulb size={18} color="#1f5143" />
                  <div>
                    <h2 className="panel-title">
                      Policy Documentation Improvement Opportunities (Repeated Employee Questions)
                    </h2>
                    <div className="panel-meta">
                      High-volume repeated topics signal policies that warrant clearer FAQ callouts, checklists, or version-change notes
                    </div>
                  </div>
                </div>
                <span className="badge badge-info">{data.analytics.repeated_in_scope} repeated inquiries</span>
              </div>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Repeated Topic</th>
                      <th>Policy</th>
                      <th className="text-right">Inquiries</th>
                      <th className="text-right">Share</th>
                      <th>Documentation Recommendation (Human-Reviewed)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.analytics.repeated_question_opportunities.map((opp) => (
                      <tr key={`${opp.policy_id}-${opp.question_topic}`}>
                        <td>
                          <strong>{opp.question_topic}</strong>
                          <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>{opp.responsible_department}</div>
                        </td>
                        <td className="mono nowrap">
                          {opp.policy_id} v{opp.policy_version}
                        </td>
                        <td className="text-right mono">{opp.inquiry_count}</td>
                        <td className="text-right mono">{opp.share_of_all_requests_pct.toFixed(1)}%</td>
                        <td style={{ fontSize: 12.5, color: 'var(--text-secondary)' }}>
                          {opp.documentation_recommendation}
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
                  <h2 className="panel-title">Operational Request Register</h2>
                  <div className="panel-meta">
                    Showing {data.requests.length} of {data.total_matching.toLocaleString()} matching requests
                  </div>
                </div>
              </div>

              <div className="filter-bar" style={{ padding: '10px 12px', marginBottom: 14 }}>
                <div className="filter-group" style={{ flex: 1, minWidth: 180 }}>
                  <label className="filter-label" htmlFor="req-search">
                    Search ID, Subject, Employee
                  </label>
                  <input
                    id="req-search"
                    className="input"
                    placeholder="Search requests..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        setOffset(0);
                        load();
                      }
                    }}
                  />
                </div>
                <div className="filter-group">
                  <label className="filter-label" htmlFor="req-dept">
                    Responsible Dept
                  </label>
                  <select
                    id="req-dept"
                    className="select"
                    value={responsibleDept}
                    onChange={(e) => {
                      setResponsibleDept(e.target.value);
                      setOffset(0);
                    }}
                  >
                    <option value="">All Teams</option>
                    {data.departments.map((d) => (
                      <option key={d.department_id} value={d.department_id}>
                        {d.name}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="filter-group">
                  <label className="filter-label" htmlFor="req-cat">
                    Category
                  </label>
                  <select
                    id="req-cat"
                    className="select"
                    value={category}
                    onChange={(e) => {
                      setCategory(e.target.value);
                      setOffset(0);
                    }}
                  >
                    <option value="">All Categories</option>
                    {data.categories.map((c) => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="filter-group">
                  <label className="filter-label" htmlFor="req-status">
                    Status
                  </label>
                  <select
                    id="req-status"
                    className="select"
                    value={status}
                    onChange={(e) => {
                      setStatus(e.target.value);
                      setOffset(0);
                    }}
                  >
                    <option value="">All Statuses</option>
                    {['Open', 'In Progress', 'Pending Employee Info', 'Escalated', 'Resolved'].map((s) => (
                      <option key={s} value={s}>
                        {s}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="filter-group">
                  <label className="filter-label" htmlFor="req-prio">
                    Priority
                  </label>
                  <select
                    id="req-prio"
                    className="select"
                    value={priority}
                    onChange={(e) => {
                      setPriority(e.target.value);
                      setOffset(0);
                    }}
                  >
                    <option value="">All</option>
                    {['Urgent', 'High', 'Medium', 'Low'].map((p) => (
                      <option key={p} value={p}>
                        {p}
                      </option>
                    ))}
                  </select>
                </div>
                <div style={{ display: 'flex', gap: 10, alignItems: 'center', alignSelf: 'flex-end', height: 34 }}>
                  <label style={{ fontSize: 12, display: 'inline-flex', gap: 4, alignItems: 'center' }}>
                    <input
                      type="checkbox"
                      checked={overdueOnly}
                      onChange={(e) => {
                        setOverdueOnly(e.target.checked);
                        setOffset(0);
                      }}
                    />
                    Overdue only
                  </label>
                  <label style={{ fontSize: 12, display: 'inline-flex', gap: 4, alignItems: 'center' }}>
                    <input
                      type="checkbox"
                      checked={repeatedOnly}
                      onChange={(e) => {
                        setRepeatedOnly(e.target.checked);
                        setOffset(0);
                      }}
                    />
                    Repeated only
                  </label>
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    onClick={() => {
                      setOffset(0);
                      load();
                    }}
                  >
                    Apply
                  </button>
                </div>
              </div>

              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Request ID</th>
                      <th>Category &amp; Subject</th>
                      <th>Owner Dept</th>
                      <th>Submitted</th>
                      <th>Status / Priority</th>
                      <th className="text-right">Days Open</th>
                      <th>Policy</th>
                      <th>Recommended Next Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.requests.map((r) => (
                      <tr key={r.request_id}>
                        <td className="mono">
                          <strong>{r.request_id}</strong>
                          <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{r.employee_name}</div>
                        </td>
                        <td>
                          <div style={{ fontWeight: 600 }}>{r.subject}</div>
                          <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>
                            {r.category}
                            {r.is_repeated_question === 1 ? ' · Repeated Topic' : ''}
                          </div>
                        </td>
                        <td>{r.responsible_department}</td>
                        <td className="mono nowrap">{r.submitted_date}</td>
                        <td>
                          <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap' }}>
                            <StatusBadge label={r.status} />
                            <StatusBadge label={r.priority} />
                            {r.is_overdue === 1 && <StatusBadge label="Overdue" tone="danger" />}
                          </div>
                          {r.escalation_status !== 'None' && (
                            <div style={{ fontSize: 11, color: '#7c4d08', marginTop: 3 }}>{r.escalation_status}</div>
                          )}
                        </td>
                        <td className="text-right mono">
                          {r.days_open}d
                          <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>SLA {r.sla_target_days}d</div>
                        </td>
                        <td className="mono nowrap">{r.policy_id}</td>
                        <td style={{ fontSize: 12, color: 'var(--text-secondary)', maxWidth: 240 }}>
                          {r.recommended_next_action}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 12 }}>
                <span style={{ fontSize: 12.5, color: 'var(--text-muted)' }}>
                  Page {Math.floor(offset / limit) + 1} of {Math.max(1, Math.ceil(data.total_matching / limit))}
                </span>
                <div style={{ display: 'flex', gap: 8 }}>
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    disabled={offset === 0}
                    onClick={() => setOffset(Math.max(0, offset - limit))}
                  >
                    Previous
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    disabled={offset + limit >= data.total_matching}
                    onClick={() => setOffset(offset + limit)}
                  >
                    Next
                  </button>
                </div>
              </div>
            </div>
          </>
        )
      )}
    </div>
  );
};
