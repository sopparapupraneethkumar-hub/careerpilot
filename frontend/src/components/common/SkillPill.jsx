import React from 'react';
import { Check, X, AlertCircle } from 'lucide-react';

export const SkillPill = ({
  name,
  isMatched = null,
  isMissing = false,
  onRemove = null,
  size = 'sm',
}) => {
  let colorClasses = 'bg-stone-900/90 text-stone-300 border-stone-800 hover:border-stone-700';

  if (isMatched === true) {
    colorClasses = 'bg-brand-500/10 text-brand-300 border-brand-500/30 font-medium';
  } else if (isMatched === false || isMissing) {
    colorClasses = 'bg-amber-500/10 text-amber-300 border-amber-500/30';
  }

  const sizes = {
    xs: 'text-[10px] px-2 py-0.5',
    sm: 'text-[11px] px-2.5 py-1',
    md: 'text-xs px-3 py-1.5',
  };

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-lg border transition-colors ${colorClasses} ${sizes[size]}`}
    >
      {isMatched === true && <Check className="w-3 h-3 text-brand-400 shrink-0" />}
      {(isMatched === false || isMissing) && <AlertCircle className="w-3 h-3 text-amber-400 shrink-0" />}
      <span className="truncate max-w-[150px]">{name}</span>
      {onRemove && (
        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            onRemove(name);
          }}
          className="ml-1 text-stone-400 hover:text-rose-400 focus:outline-none transition-colors"
          title={`Remove ${name}`}
        >
          <X className="w-3 h-3" />
        </button>
      )}
    </span>
  );
};
