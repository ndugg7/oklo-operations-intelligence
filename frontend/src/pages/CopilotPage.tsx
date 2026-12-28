import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { AlertTriangle, CheckCircle2, FileText, Send, ShieldAlert } from 'lucide-react';
import { api } from '../api/client';
import { ErrorState } from '../components/EmptyErrorState';
import { StatusBadge } from '../components/StatusBadge';
import type { CopilotExample, CopilotResponse } from '../types';

export const CopilotPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const initialQuery = searchParams.get('q') ?? '';

  const [examples, setExamples] = useState<CopilotExample[]>([]);
  const [question, setQuestion] = useState(
    initialQuery || 'What documentation do I need to submit after business travel?'
  );
  const [includeSuperseded, setIncludeSuperseded] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<CopilotResponse | null>(null);

  const runQuery = async (qText: string, includeHist = includeSuperseded) => {
    const trimmed = qText.trim();
    if (trimmed.length < 3) return;
    setLoading(true);
    setError(null);
    try {
      const res = await api.queryCopilot({
        question: trimmed,
        include_superseded: includeHist,
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to query Employee Operations Copilot.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    api
      .getCopilotExamples()
      .then((res) => setExamples(res.examples))
      .catch(() => {});
    // Auto-run Scenario 1 or deep-linked query immediately for clean UX
    runQuery(initialQuery || 'What documentation do I need to submit after business travel?', false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    runQuery(question);
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Employee Operations Copilot</h1>
          <p className="page-subtitle">
            Version-aware hybrid retrieval (BM25 + TF-IDF cosine) combined with predefined read-only analytical tools
            over 25 fictional internal policies. Abstains cleanly when evidence is insufficient or out of scope.
          </p>
        </div>
      </div>

      <div className="panel" style={{ marginBottom: 18 }}>
        <form onSubmit={handleSubmit}>
          <label htmlFor="copilot-input" className="filter-label" style={{ display: 'block', marginBottom: 6 }}>
            Ask an internal business operations or policy question
          </label>
          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
            <input
              id="copilot-input"
              type="text"
              className="input"
              style={{ flex: 1, minWidth: 260, height: 40, fontSize: 14 }}
              placeholder="e.g., What documentation do I need to submit after business travel?"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
            />
            <button type="submit" className="btn btn-primary" style={{ height: 40 }} disabled={loading}>
              <Send size={15} /> {loading ? 'Retrieving…' : 'Ask Copilot'}
            </button>
          </div>

          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginTop: 10,
              flexWrap: 'wrap',
              gap: 8,
            }}
          >
            <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, fontSize: 12.5, color: 'var(--text-secondary)', cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={includeSuperseded}
                onChange={(e) => setIncludeSuperseded(e.target.checked)}
              />
              Include superseded historical policy versions (off by default for active compliance)
            </label>
            <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>
              Deterministic hybrid RAG engine — no external LLM required
            </span>
          </div>
        </form>

        <div style={{ marginTop: 14, paddingTop: 12, borderTop: '1px solid var(--bg-subtle)' }}>
          <div className="filter-label" style={{ marginBottom: 8 }}>
            Tested Demonstration Prompts (Click to Run)
          </div>
          <div className="chip-row">
            {examples.map((ex) => (
              <button
                key={ex.label}
                type="button"
                className={`chip ${question === ex.question ? 'active' : ''}`}
                onClick={() => {
                  setQuestion(ex.question);
                  runQuery(ex.question, false);
                }}
              >
                <div style={{ fontWeight: 600, fontSize: 12 }}>{ex.label}</div>
                <div style={{ fontSize: 11, opacity: 0.85 }}>{ex.category}</div>
              </button>
            ))}
          </div>
        </div>
      </div>

      {error && <ErrorState message={error} onRetry={() => runQuery(question)} />}

      {result && (
        <div className="grid-main-side">
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            <div className="panel">
              <div className="panel-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                  {result.abstained ? (
                    <ShieldAlert size={19} color="#8c2222" />
                  ) : (
                    <CheckCircle2 size={19} color="#15533a" />
                  )}
                  <h2 className="panel-title">
                    {result.abstained ? 'Abstention — Insufficient Policy Evidence' : '1. Concise Grounded Answer'}
                  </h2>
                </div>
                <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                  <StatusBadge label={result.query_category} tone="info" />
                  <StatusBadge
                    label={
                      result.engine_mode === 'deterministic_hybrid_rag'
                        ? 'Deterministic Hybrid RAG'
                        : 'Gemini-Assisted Synthesis'
                    }
                    tone="neutral"
                  />
                </div>
              </div>

              <p style={{ margin: '0 0 12px', fontSize: 14.5, lineHeight: 1.65, color: 'var(--text-primary)' }}>
                {result.concise_answer}
              </p>

              <div
                style={{
                  fontSize: 12,
                  color: 'var(--text-muted)',
                  paddingTop: 10,
                  borderTop: '1px solid var(--bg-subtle)',
                }}
              >
                <strong>Engine Disclosure:</strong> {result.engine_disclosure}
              </div>
            </div>

            {result.analytical_evidence && (
              <div className="panel">
                <div className="panel-header">
                  <h3 className="panel-title">Structured Analytical Tool Output</h3>
                  <span className="mono badge badge-info">
                    {String(result.analytical_evidence.tool_used ?? 'read_only_tool')}
                  </span>
                </div>
                <pre
                  className="mono"
                  style={{
                    margin: 0,
                    background: '#f5f8f6',
                    border: '1px solid var(--border-light)',
                    borderRadius: 6,
                    padding: 12,
                    fontSize: 12,
                    overflowX: 'auto',
                  }}
                >
                  {JSON.stringify(result.analytical_evidence, null, 2)}
                </pre>
              </div>
            )}

            <div className="panel">
              <h3 className="panel-title" style={{ marginBottom: 10 }}>
                2. Relevant Policy Requirements
              </h3>
              <ul style={{ margin: 0, paddingLeft: 18, display: 'flex', flexDirection: 'column', gap: 8 }}>
                {result.policy_requirements.map((req, idx) => (
                  <li key={idx} style={{ fontSize: 13.5, color: 'var(--text-secondary)' }}>
                    {req}
                  </li>
                ))}
              </ul>

              {result.applicable_exceptions.length > 0 && (
                <div style={{ marginTop: 16, paddingTop: 14, borderTop: '1px solid var(--bg-subtle)' }}>
                  <h3 className="panel-title" style={{ marginBottom: 8 }}>
                    3. Applicable Policy Exceptions &amp; Caveats
                  </h3>
                  <ul style={{ margin: 0, paddingLeft: 18, display: 'flex', flexDirection: 'column', gap: 6 }}>
                    {result.applicable_exceptions.map((ex, idx) => (
                      <li key={idx} style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
                        {ex}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            <div className="panel">
              <div className="panel-header">
                <h3 className="panel-title">4. Source Citations ({result.citations.length})</h3>
                <span className="panel-meta">Ranked by hybrid BM25 + TF-IDF score</span>
              </div>
              {result.citations.length === 0 ? (
                <p style={{ margin: 0, fontSize: 13, color: 'var(--text-muted)' }}>
                  No policy documents met the evidence threshold; therefore no citations were attached.
                </p>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                  {result.citations.map((cit, idx) => (
                    <div
                      key={`${cit.doc_id}-${idx}`}
                      style={{
                        border: '1px solid var(--border-light)',
                        borderRadius: 6,
                        padding: '10px 12px',
                        background: '#fafcfb',
                      }}
                    >
                      <div
                        style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          gap: 8,
                          flexWrap: 'wrap',
                          marginBottom: 4,
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: 6, flexWrap: 'wrap' }}>
                          <FileText size={14} color="#1f5143" />
                          <span className="mono" style={{ fontWeight: 600, fontSize: 12.5 }}>
                            {cit.doc_id}
                          </span>
                          <strong style={{ fontSize: 13 }}>{cit.title}</strong>
                        </div>
                        <div style={{ display: 'flex', gap: 6 }}>
                          <StatusBadge label={`v${cit.version} (${cit.status})`} />
                          <span className="badge badge-neutral mono">score {cit.relevance_score.toFixed(2)}</span>
                        </div>
                      </div>
                      <div style={{ fontSize: 11.5, color: 'var(--text-muted)', marginBottom: 4 }}>
                        Section: {cit.section} · Owner: {cit.department} · Effective: {cit.effective_date}
                      </div>
                      <div style={{ fontSize: 12.5, color: 'var(--text-secondary)' }}>{cit.excerpt}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            <div className="panel">
              <h3 className="panel-title" style={{ marginBottom: 10 }}>
                5. Policy Version &amp; Governance
              </h3>
              {result.policy_version_info.primary_policy_id ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 6, fontSize: 13 }}>
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>Primary Policy: </span>
                    <strong className="mono">{result.policy_version_info.primary_policy_id}</strong>
                  </div>
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>Version: </span>
                    <strong className="mono">v{result.policy_version_info.version}</strong>{' '}
                    <StatusBadge label={result.policy_version_info.status ?? 'active'} />
                  </div>
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>Effective Date: </span>
                    <span className="mono">{result.policy_version_info.effective_date}</span>
                  </div>
                </div>
              ) : (
                <p style={{ margin: 0, fontSize: 13, color: 'var(--text-muted)' }}>
                  No single active policy applied to this query.
                </p>
              )}

              {result.policy_version_info.superseded_versions_excluded.length > 0 && (
                <div className="callout callout-info" style={{ marginTop: 12, marginBottom: 0 }}>
                  <div style={{ fontWeight: 600, fontSize: 12.5, marginBottom: 4 }}>
                    Version-Aware Filtering Active
                  </div>
                  <div style={{ fontSize: 12 }}>
                    Excluded superseded policy version(s) from active guidance:
                  </div>
                  <ul style={{ margin: '6px 0 0', paddingLeft: 16, fontSize: 12 }}>
                    {result.policy_version_info.superseded_versions_excluded.map((s) => (
                      <li key={s.policy_id}>
                        <span className="mono">{s.policy_id}</span> (v{s.version}) — superseded by{' '}
                        <span className="mono">{s.superseded_by}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            <div className="panel">
              <h3 className="panel-title" style={{ marginBottom: 8 }}>
                6. Recommended Next Action
              </h3>
              <p style={{ margin: 0, fontSize: 13.5, color: 'var(--text-secondary)' }}>
                {result.recommended_next_action}
              </p>
            </div>

            <div className="panel">
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
                {result.escalation_guidance.requires_human_review && <AlertTriangle size={16} color="#7c4d08" />}
                <h3 className="panel-title">7. Escalation &amp; Human Review</h3>
              </div>
              <div style={{ marginBottom: 8 }}>
                <StatusBadge
                  label={
                    result.escalation_guidance.requires_human_review
                      ? 'Human Review / Escalation Required'
                      : 'Standard Policy Guidance'
                  }
                  tone={result.escalation_guidance.requires_human_review ? 'warn' : 'ok'}
                />
              </div>
              <div style={{ fontSize: 13, marginBottom: 6 }}>
                <strong>Target Team:</strong> {result.escalation_guidance.target_department}
              </div>
              <div style={{ fontSize: 12.5, color: 'var(--text-secondary)' }}>
                {result.escalation_guidance.reason}
              </div>
            </div>

            <div className="callout" style={{ fontSize: 12, marginBottom: 0 }}>
              {result.disclaimer}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
