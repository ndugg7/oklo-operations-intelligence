import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Bar,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ArrowUpRight } from 'lucide-react';
import { api } from '../api/client';
import { ErrorState, LoadingState } from '../components/EmptyErrorState';
import { MetricCard } from '../components/MetricCard';
import { StatusBadge } from '../components/StatusBadge';
import type { OverviewResponse } from '../types';

export const OverviewPage: React.FC = () => {
  const [data, setData] = useState<OverviewResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [departmentId, setDepartmentId] = useState('');
  const [startDate, setStartDate] = useState('2025-04-01');
  const [endDate, setEndDate] = useState('2026-03-31');

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getOverview({
        department_id: departmentId || undefined,
        start_date: startDate || undefined,
        end_date: endDate || undefined,
      });
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load Executive Overview.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [departmentId, startDate, endDate]);

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Executive Overview</h1>
          <p className="page-subtitle">
            Cross-functional business operations summary calculated directly from underlying synthetic records
            (as of <span className="mono">{data?.as_of_date ?? '2026-03-31'}</span>). Every metric specifies its
            definition and denominator.
          </p>
        </div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <Link to="/expenses?month=2026-03" className="btn btn-secondary btn-sm">
            March Reconciliation
          </Link>
          <Link to="/audit?quarter=2026-Q1" className="btn btn-primary btn-sm">
            Q1 Audit Readiness
          </Link>
        </div>
      </div>

      <div className="filter-bar">
        <div className="filter-group">
          <label className="filter-label" htmlFor="ov-dept">
            Department
          </label>
          <select
            id="ov-dept"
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

        <div className="filter-group">
          <label className="filter-label" htmlFor="ov-start">
            Start Date
          </label>
          <input
            id="ov-start"
            type="date"
            className="input"
            min="2025-04-01"
            max="2026-03-31"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
          />
        </div>

        <div className="filter-group">
          <label className="filter-label" htmlFor="ov-end">
            End Date
          </label>
          <input
            id="ov-end"
            type="date"
            className="input"
            min="2025-04-01"
            max="2026-03-31"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
          />
        </div>

        <div className="filter-group" style={{ alignSelf: 'flex-end' }}>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={() => {
              setDepartmentId('');
              setStartDate('2025-04-01');
              setEndDate('2026-03-31');
            }}
          >
            Reset Filters
          </button>
        </div>
      </div>

      {error && <ErrorState message={error} onRetry={load} />}
      {loading && !data ? (
        <LoadingState />
      ) : (
        data && (
          <>
            <div className="kpi-grid">
              {data.kpis.map((k) => (
                <MetricCard
                  key={k.id}
                  label={k.label}
                  value={k.display_value}
                  secondary={k.secondary_text}
                  rateText={k.rate_pct !== undefined ? `${k.rate_pct.toFixed(1)}%` : undefined}
                  denominator={k.denominator_label}
                  definition={k.definition}
                />
              ))}
            </div>

            <div className="grid-2">
              <div className="panel">
                <div className="panel-header">
                  <div>
                    <h2 className="panel-title">Monthly Employee Request &amp; Repeated Inquiry Trend</h2>
                    <div className="panel-meta">
                      Notice repeated inquiry uptick following July 2025 Travel v2.1 &amp; August 2025 Benefits v2.0 updates
                    </div>
                  </div>
                </div>
                <div style={{ width: '100%', height: 270 }}>
                  <ResponsiveContainer>
                    <ComposedChart data={data.monthly_trends} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e4eae7" />
                      <XAxis dataKey="month" tick={{ fontSize: 11, fill: '#44504c' }} />
                      <YAxis tick={{ fontSize: 11, fill: '#44504c' }} />
                      <Tooltip />
                      <Legend wrapperStyle={{ fontSize: 12 }} />
                      <Bar dataKey="total_requests" name="Total Requests" fill="#1f5143" radius={[3, 3, 0, 0]} />
                      <Bar dataKey="repeated_questions" name="Repeated Policy Questions" fill="#6b9e8f" radius={[3, 3, 0, 0]} />
                      <Line
                        type="monotone"
                        dataKey="escalated_requests"
                        name="Escalated"
                        stroke="#a3481f"
                        strokeWidth={2}
                        dot={{ r: 3 }}
                      />
                    </ComposedChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="panel">
                <div className="panel-header">
                  <div>
                    <h2 className="panel-title">Department-Level Operational Bottlenecks</h2>
                    <div className="panel-meta">
                      Assigned request backlog, unreconciled txns &amp; overdue CAPAs (matches Department filter scope)
                    </div>
                  </div>
                </div>
                <div className="table-wrap">
                  <table className="data-table compact">
                    <thead>
                      <tr>
                        <th>Department</th>
                        <th className="text-right">Open</th>
                        <th className="text-right">Overdue</th>
                        <th className="text-right">Avg (d)</th>
                        <th className="text-right">Unrec.</th>
                        <th className="text-right">CAPAs</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.department_bottlenecks.map((d) => (
                        <tr key={d.department_id}>
                          <td>
                            <strong>{d.department_name}</strong>
                          </td>
                          <td className="text-right mono">{d.open_backlog}</td>
                          <td className="text-right mono">
                            {d.overdue_requests > 0 ? (
                              <StatusBadge label={String(d.overdue_requests)} tone="danger" />
                            ) : (
                              '0'
                            )}
                          </td>
                          <td className="text-right mono">{d.avg_resolution_days ?? '—'}</td>
                          <td className="text-right mono">{d.unreconciled_txns}</td>
                          <td className="text-right mono">
                            {d.overdue_capas > 0 ? (
                              <StatusBadge label={String(d.overdue_capas)} tone="warn" />
                            ) : (
                              '0'
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>

            <div className="panel">
              <div className="panel-header">
                <div>
                  <h2 className="panel-title">Prioritized Issues Requiring Human Attention</h2>
                  <div className="panel-meta">
                    Synthesized across overdue corrective actions, unreconciled corporate card exceptions, and overdue escalated requests
                  </div>
                </div>
              </div>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Module</th>
                      <th>Severity</th>
                      <th>Department</th>
                      <th>Issue &amp; Supporting Evidence</th>
                      <th>Recommended Human Action</th>
                      <th></th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.prioritized_issues.map((issue) => (
                      <tr key={`${issue.module}-${issue.issue_id}`}>
                        <td className="mono">{issue.issue_id}</td>
                        <td>
                          <StatusBadge label={issue.module} tone="neutral" />
                        </td>
                        <td>
                          <StatusBadge label={issue.severity} />
                        </td>
                        <td>{issue.department}</td>
                        <td>
                          <div style={{ fontWeight: 600 }}>{issue.title}</div>
                          <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 2 }}>{issue.evidence}</div>
                        </td>
                        <td style={{ fontSize: 12.5, color: 'var(--text-secondary)' }}>{issue.recommended_action}</td>
                        <td>
                          <Link to={issue.route} className="btn btn-secondary btn-sm">
                            Inspect <ArrowUpRight size={13} />
                          </Link>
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
