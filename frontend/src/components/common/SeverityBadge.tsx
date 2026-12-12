import React from 'react';

interface SeverityBadgeProps {
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW' | string;
  size?: 'sm' | 'md' | 'lg';
}

export const SeverityBadge: React.FC<SeverityBadgeProps> = ({ severity, size = 'md' }) => {
  const sevUpper = severity?.toUpperCase() || 'LOW';

  let colorClasses = 'bg-slate-800 text-slate-300 border-slate-700';
  if (sevUpper === 'CRITICAL') {
    colorClasses = 'bg-red-950/80 text-red-400 border-red-800/80 shadow-sm shadow-red-950/50';
  } else if (sevUpper === 'HIGH') {
    colorClasses = 'bg-orange-950/80 text-orange-400 border-orange-800/80';
  } else if (sevUpper === 'MEDIUM') {
    colorClasses = 'bg-amber-950/80 text-amber-300 border-amber-800/80';
  } else if (sevUpper === 'LOW') {
    colorClasses = 'bg-emerald-950/80 text-emerald-300 border-emerald-800/80';
  }

  const sizeClasses = {
    sm: 'text-xs px-2 py-0.5',
    md: 'text-xs font-medium px-2.5 py-1',
    lg: 'text-sm font-semibold px-3 py-1.5',
  }[size];

  return (
    <span className={`inline-flex items-center rounded-md border ${colorClasses} ${sizeClasses} uppercase tracking-wider`}>
      {sevUpper}
    </span>
  );
};

export default SeverityBadge;
