import React from 'react';

type Tone = 'ok' | 'warn' | 'danger' | 'info' | 'neutral';

function inferTone(label: string): Tone {
  const s = label.toLowerCase();
  if (
    s.includes('reconciled') ||
    s.includes('resolved') ||
    s.includes('passed') ||
    s.includes('completed') ||
    s.includes('submitted') ||
    s.includes('verified') ||
    s.includes('active') ||
    s === 'pass' ||
    s === 'matched' ||
    s === 'approved' ||
    s === 'none'
  ) {
    return 'ok';
  }
  if (
    s.includes('overdue') ||
    s.includes('exception') ||
    s.includes('high') ||
    s.includes('urgent') ||
    s.includes('missing') ||
    s.includes('mismatch') ||
    s.includes('flagged') ||
    s.includes('escalated') ||
    s.includes('superseded')
  ) {
    return 'danger';
  }
  if (
    s.includes('needs review') ||
    s.includes('pending') ||
    s.includes('incomplete') ||
    s.includes('late') ||
    s.includes('duplicate') ||
    s.includes('medium') ||
    s.includes('observation')
  ) {
    return 'warn';
  }
  if (s.includes('in progress') || s.includes('scheduled') || s.includes('open')) {
    return 'info';
  }
  return 'neutral';
}

export const StatusBadge: React.FC<{ label: string; tone?: Tone }> = ({ label, tone }) => {
  const resolved = tone ?? inferTone(label);
  return <span className={`badge badge-${resolved}`}>{label}</span>;
};
