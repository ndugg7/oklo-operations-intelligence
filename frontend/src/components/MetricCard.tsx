import React from 'react';

interface MetricCardProps {
  label: string;
  value: string;
  secondary?: string;
  rateText?: string;
  denominator: string;
  definition: string;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  label,
  value,
  secondary,
  rateText,
  denominator,
  definition,
}) => {
  return (
    <div className="metric-card">
      <div>
        <div className="metric-label">
          <span>{label}</span>
          {rateText && <span className="badge badge-neutral">{rateText}</span>}
        </div>
        <div className="metric-value">{value}</div>
        {secondary && <div className="metric-secondary">{secondary}</div>}
      </div>
      <div>
        <div className="metric-denom">Basis: {denominator}</div>
        <div className="metric-def">{definition}</div>
      </div>
    </div>
  );
};
