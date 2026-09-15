import React from 'react';

export const PriorityBadge = ({ priority = 'MEDIUM PRIORITY' }) => {
  const p = (priority || '').toUpperCase();

  let styles = 'bg-stone-800/60 text-stone-400 border-stone-700/60';
  let dotColor = 'bg-stone-400';
  let text = 'Low Priority';

  if (p.includes('HIGH')) {
    styles = 'bg-brand-500/10 text-brand-300 border-brand-500/30';
    dotColor = 'bg-brand-400';
    text = 'High Priority';
  } else if (p.includes('MEDIUM')) {
    styles = 'bg-teal-500/10 text-teal-300 border-teal-500/30';
    dotColor = 'bg-teal-400';
    text = 'Medium Priority';
  }

  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md text-[11px] font-semibold border ${styles}`}>
      <span className={`w-1.5 h-1.5 rounded-full ${dotColor}`} />
      <span>{text}</span>
    </span>
  );
};
