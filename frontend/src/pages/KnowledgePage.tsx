import React, { useEffect, useState } from 'react';
import { CheckCircle2, ExternalLink } from 'lucide-react';
import { api } from '../api/client';
import { ErrorState, LoadingState } from '../components/EmptyErrorState';
import { StatusBadge } from '../components/StatusBadge';
import type { KnowledgeResponse } from '../types';

export const KnowledgePage: React.FC = () => {
  const [data, setData] = useState<KnowledgeResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [policyFilter, setPolicyFilter] = useState<'all' | 'active' | 'superseded'>('all');

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getKnowledge();
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load Knowledge & Methodology.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const filteredPolicies =
    data?.policies.filter((p) => (policyFilter === 'all' ? true : p.status === policyFilter)) ?? [];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Knowledge, Methodology &amp; Governance</h1>
          <p className="page-subtitle">
            Transparent provenance, automated data validation results, data dictionary, analytical formulas, hybrid
            retrieval architecture, AI limitations, and human-approval boundaries.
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
                <h2 className="panel-title" style={{ marginBottom: 8 }}>
                  Synthetic Dataset Provenance
                </h2>
                <div style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 10 }}>
                  {data.provenance.statement}
                </div>
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                  <span className="badge badge-info mono">Seed: {data.provenance.seed}</span>
                  <span className="badge badge-neutral mono">{data.provenance.reporting_period}</span>
                </div>
              </div>

              <div className="panel">
                <h2 className="panel-title" style={{ marginBottom: 8 }}>
                  Public Information Sources
                </h2>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                  {data.public_sources.map((src) => (
                    <div key={src.url} style={{ fontSize: 13 }}>
                      <a href={src.url} target="_blank" rel="noreferrer" style={{ fontWeight: 600, display: 'inline-flex', alignItems: 'center', gap: 5 }}>
                        {src.title} <ExternalLink size={13} />
                      </a>
                      <div style={{ fontSize: 12.5, color: 'var(--text-secondary)', marginTop: 2 }}>{src.usage}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            <div className="panel" style={{ marginBottom: 20 }}>
              <div className="panel-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <CheckCircle2 size={18} color="#15533a" />
                  <h2 className="panel-title">
                    Automated Dataset Validation Report ({data.validation_summary.passed_checks}/
                    {data.validation_summary.total_checks} Passed)
                  </h2>
                </div>
                <StatusBadge
                  label={data.validation_summary.all_passed ? 'ALL CHECKS PASS' : 'VALIDATION ISSUES'}
                  tone={data.validation_summary.all_passed ? 'ok' : 'danger'}
                />
              </div>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Validation Check</th>
                      <th>Status</th>
                      <th>Observed Result</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.validation_summary.checks.map((c) => (
                      <tr key={c.check}>
                        <td>
                          <strong>{c.check}</strong>
                        </td>
                        <td>
                          <StatusBadge label={c.status} />
                        </td>
                        <td style={{ fontSize: 12.5, color: 'var(--text-secondary)' }}>{c.detail}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="grid-2">
              <div className="panel">
                <h2 className="panel-title" style={{ marginBottom: 10 }}>
                  Data Dictionary (9 Normalized SQLite Tables)
                </h2>
                <div className="table-wrap">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Table</th>
                        <th className="text-right">Rows</th>
                        <th>Purpose</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.data_dictionary.map((t) => (
                        <tr key={t.table}>
                          <td className="mono">
                            <strong>{t.table}</strong>
                          </td>
                          <td className="text-right mono">{t.records.toLocaleString()}</td>
                          <td style={{ fontSize: 12.5, color: 'var(--text-secondary)' }}>{t.purpose}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="panel">
                <h2 className="panel-title" style={{ marginBottom: 10 }}>
                  Analytical Formulas &amp; Explicit Denominators
                </h2>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                  {data.analytical_formulas.map((f) => (
                    <div
                      key={f.metric}
                      style={{
                        border: '1px solid var(--border-light)',
                        borderRadius: 6,
                        padding: '9px 11px',
                        background: '#fafcfb',
                      }}
                    >
                      <div style={{ fontWeight: 600, fontSize: 13 }}>{f.metric}</div>
                      <div className="mono" style={{ fontSize: 11.5, color: 'var(--accent-primary)', marginTop: 3 }}>
                        {f.formula}
                      </div>
                      <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 3 }}>
                        Denominator / Basis: {f.denominator}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            <div className="grid-2">
              <div className="panel">
                <div className="panel-header">
                  <h2 className="panel-title">Hybrid RAG &amp; AI Architecture</h2>
                  <span className="mono badge badge-info">{data.retrieval_architecture.indexed_chunks} chunks indexed</span>
                </div>
                <ul style={{ margin: '0 0 12px', paddingLeft: 18, fontSize: 13, color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: 6 }}>
                  {data.retrieval_architecture.methods.map((m) => (
                    <li key={m}>{m}</li>
                  ))}
                </ul>
                <div className="callout callout-info" style={{ marginBottom: 0, fontSize: 12.5 }}>
                  <strong>Live Generative AI Status:</strong>{' '}
                  {data.retrieval_architecture.gemini_synthesis_enabled
                    ? 'Optional server-side Gemini synthesis enabled via project-local key.'
                    : 'Running in 100% deterministic hybrid retrieval + analytical tool mode (no external API key required, zero fabricated LLM output).'}
                </div>
              </div>

              <div className="panel">
                <h2 className="panel-title" style={{ marginBottom: 10 }}>
                  Human Approval Guardrails &amp; Prototype vs. Production Scope
                </h2>
                <div style={{ marginBottom: 12 }}>
                  <div style={{ fontWeight: 600, fontSize: 12.5, marginBottom: 4 }}>Mandatory Human-in-the-Loop Rules</div>
                  <ul style={{ margin: 0, paddingLeft: 18, fontSize: 12.5, color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: 4 }}>
                    {data.human_approval_requirements.map((h) => (
                      <li key={h}>{h}</li>
                    ))}
                  </ul>
                </div>
                <div className="grid-2" style={{ marginBottom: 0, gap: 10 }}>
                  <div style={{ background: '#f2f8f5', padding: 10, borderRadius: 6, fontSize: 12 }}>
                    <strong>Implemented in Prototype</strong>
                    <ul style={{ margin: '6px 0 0', paddingLeft: 16, display: 'flex', flexDirection: 'column', gap: 4 }}>
                      {data.implemented_vs_production_scope.implemented_in_prototype.map((i) => (
                        <li key={i}>{i}</li>
                      ))}
                    </ul>
                  </div>
                  <div style={{ background: '#f8f8f6', padding: 10, borderRadius: 6, fontSize: 12 }}>
                    <strong>Requires Authorized Enterprise Systems</strong>
                    <ul style={{ margin: '6px 0 0', paddingLeft: 16, display: 'flex', flexDirection: 'column', gap: 4 }}>
                      {data.implemented_vs_production_scope.requires_authorized_enterprise_systems.map((i) => (
                        <li key={i}>{i}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            </div>

            <div className="panel">
              <div className="panel-header">
                <div>
                  <h2 className="panel-title">Fictional Policy Corpus Directory ({filteredPolicies.length} documents)</h2>
                  <div className="panel-meta">
                    Includes 21 active fictional policies and 4 retired superseded versions used to verify version-aware retrieval
                  </div>
                </div>
                <div className="chip-row">
                  {(['all', 'active', 'superseded'] as const).map((f) => (
                    <button
                      key={f}
                      type="button"
                      className={`chip ${policyFilter === f ? 'active' : ''}`}
                      onClick={() => setPolicyFilter(f)}
                    >
                      {f === 'all' ? 'All (25)' : f === 'active' ? 'Active (21)' : 'Superseded (4)'}
                    </button>
                  ))}
                </div>
              </div>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Policy ID</th>
                      <th>Title &amp; Summary</th>
                      <th>Category</th>
                      <th>Version / Status</th>
                      <th>Effective</th>
                      <th>Owner Dept</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredPolicies.map((p) => (
                      <tr key={p.policy_id}>
                        <td className="mono">
                          <strong>{p.policy_id}</strong>
                        </td>
                        <td>
                          <div style={{ fontWeight: 600 }}>{p.title}</div>
                          <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 2 }}>{p.summary}</div>
                          {p.superseded_by && (
                            <div style={{ fontSize: 11.5, color: '#8c2222', marginTop: 2 }}>
                              Superseded by <span className="mono">{p.superseded_by}</span>
                            </div>
                          )}
                        </td>
                        <td>{p.category}</td>
                        <td>
                          <span className="mono" style={{ marginRight: 6 }}>
                            v{p.version}
                          </span>
                          <StatusBadge label={p.status} />
                        </td>
                        <td className="mono">{p.effective_date}</td>
                        <td>{p.responsible_department}</td>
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
