import React from 'react';

const RISK_CONFIG = {
  CRITICAL: { bg: 'bg-red-600', text: 'text-white', label: 'CRITICAL', icon: '●' },
  HIGH: { bg: 'bg-orange-500', text: 'text-white', label: 'HIGH', icon: '●' },
  MEDIUM: { bg: 'bg-amber-500', text: 'text-white', label: 'MEDIUM', icon: '●' },
  LOW: { bg: 'bg-green-600', text: 'text-white', label: 'LOW', icon: '●' },
  MISSING: { bg: 'bg-purple-600', text: 'text-white', label: 'MISSING', icon: '●' },
};

// Softer/outline variant for missing clause severity badges
const SEVERITY_CONFIG = {
  CRITICAL: { bg: 'bg-red-500/15', text: 'text-red-400', border: 'border border-red-500/30', label: 'CRITICAL' },
  HIGH: { bg: 'bg-orange-500/15', text: 'text-orange-400', border: 'border border-orange-500/30', label: 'HIGH' },
  MEDIUM: { bg: 'bg-amber-500/15', text: 'text-amber-400', border: 'border border-amber-500/30', label: 'MEDIUM' },
  LOW: { bg: 'bg-green-500/15', text: 'text-green-400', border: 'border border-green-500/30', label: 'LOW' },
};

export default function RiskBadge({ level, size = 'sm' }) {
  const config = RISK_CONFIG[level] || RISK_CONFIG.LOW;
  const sizeClasses = size === 'lg'
    ? 'px-4 py-1.5 text-sm font-bold'
    : size === 'md'
    ? 'px-3 py-1 text-xs font-semibold'
    : 'px-2.5 py-0.5 text-xs font-semibold';

  return (
    <span className={`inline-flex items-center gap-1 rounded-full ${config.bg} ${config.text} ${sizeClasses} tracking-wide uppercase`}>
      {config.label}
    </span>
  );
}

// Severity badge for missing clauses (outline style)
export function SeverityBadge({ severity, size = 'sm' }) {
  const config = SEVERITY_CONFIG[severity] || SEVERITY_CONFIG.MEDIUM;
  const sizeClasses = size === 'lg'
    ? 'px-3 py-1 text-xs font-bold'
    : 'px-2 py-0.5 text-[10px] font-semibold';

  return (
    <span className={`inline-flex items-center rounded-full ${config.bg} ${config.text} ${config.border} ${sizeClasses} tracking-wide uppercase`}>
      {config.label}
    </span>
  );
}

// Confidence badge for contract type detection
export function ConfidenceBadge({ confidence }) {
  const pct = Math.round(confidence * 100);
  let colorClasses;
  if (pct > 70) {
    colorClasses = 'bg-green-500/15 text-green-400 border-green-500/30';
  } else if (pct >= 40) {
    colorClasses = 'bg-amber-500/15 text-amber-400 border-amber-500/30';
  } else {
    colorClasses = 'bg-red-500/15 text-red-400 border-red-500/30';
  }

  return (
    <span className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[10px] font-semibold ${colorClasses} relative overflow-hidden`}>
      <span className="confidence-shimmer absolute inset-0" />
      <span className="relative">{pct}% confidence</span>
    </span>
  );
}

// Contradiction severity badge
export function ContradictionBadge({ severity }) {
  const config = {
    CRITICAL: { bg: 'bg-red-500/15', text: 'text-red-400', border: 'border-red-500/30' },
    HIGH: { bg: 'bg-orange-500/15', text: 'text-orange-400', border: 'border-orange-500/30' },
    MEDIUM: { bg: 'bg-amber-500/15', text: 'text-amber-400', border: 'border-amber-500/30' },
  }[severity] || { bg: 'bg-amber-500/15', text: 'text-amber-400', border: 'border-amber-500/30' };

  return (
    <span className={`inline-flex items-center rounded-full border px-2 py-0.5 text-[10px] font-bold tracking-wide uppercase ${config.bg} ${config.text} ${config.border}`}>
      {severity}
    </span>
  );
}
