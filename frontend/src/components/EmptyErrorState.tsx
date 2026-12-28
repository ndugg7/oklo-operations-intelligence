import React from 'react';
import { AlertCircle, RefreshCw } from 'lucide-react';

export const LoadingState: React.FC<{ label?: string }> = ({
  label = 'Loading operational analytics… (initial free-tier wake-up may take a few seconds)',
}) => (
  <div className="panel" style={{ padding: '28px 24px', textAlign: 'center', color: 'var(--text-secondary)' }}>
    <div style={{ fontWeight: 600, marginBottom: 4 }}>{label}</div>
    <div style={{ fontSize: 12.5, color: 'var(--text-muted)' }}>
      Calculating metrics directly from the synthetic SQLite dataset.
    </div>
  </div>
);

export const ErrorState: React.FC<{ message: string; onRetry?: () => void }> = ({ message, onRetry }) => (
  <div className="callout callout-danger" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
      <AlertCircle size={18} />
      <span>{message}</span>
    </div>
    {onRetry && (
      <button type="button" className="btn btn-secondary btn-sm" onClick={onRetry}>
        <RefreshCw size={14} /> Retry
      </button>
    )}
  </div>
);
