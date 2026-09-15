import React from 'react';

export const ScoreBadge = ({ score = 0, size = 'md', showLabel = true }) => {
  const rounded = Math.round(Number(score) || 0);

  let colorClasses = {
    bg: 'bg-brand-500/10 border-brand-500/30 text-brand-400',
    ring: 'text-brand-400',
    label: 'High Match',
  };

  if (rounded >= 85) {
    colorClasses = {
      bg: 'bg-emerald-500/10 border-emerald-500/30 text-emerald-300',
      ring: 'text-emerald-400',
      label: 'Strong Match',
    };
  } else if (rounded >= 70) {
    colorClasses = {
      bg: 'bg-teal-500/10 border-teal-500/30 text-teal-300',
      ring: 'text-teal-400',
      label: 'Good Match',
    };
  } else if (rounded >= 55) {
    colorClasses = {
      bg: 'bg-amber-500/10 border-amber-500/30 text-amber-300',
      ring: 'text-amber-400',
      label: 'Moderate',
    };
  } else {
    colorClasses = {
      bg: 'bg-stone-500/10 border-stone-600/30 text-stone-400',
      ring: 'text-stone-400',
      label: 'Stretch Role',
    };
  }

  const sizes = {
    sm: 'text-xs px-2 py-0.5 font-bold',
    md: 'text-xs px-2.5 py-1 font-extrabold',
    lg: 'text-sm px-3.5 py-1.5 font-black',
    xl: 'text-xl px-5 py-2.5 font-black tracking-tight',
  };

  return (
    <div className="inline-flex items-center gap-1.5">
      <span
        className={`inline-flex items-center rounded-lg border font-mono tracking-tight transition-all ${colorClasses.bg} ${sizes[size]}`}
      >
        <span>{rounded}%</span>
      </span>
      {showLabel && size === 'xl' && (
        <span className="text-xs font-bold uppercase tracking-wider text-stone-400">
          {colorClasses.label}
        </span>
      )}
    </div>
  );
};
