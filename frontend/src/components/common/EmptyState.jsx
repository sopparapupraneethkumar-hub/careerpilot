import React from 'react';
import { Sparkles } from 'lucide-react';

export const EmptyState = ({
  icon: Icon = Sparkles,
  title = 'No records found',
  description = 'Try adjusting your search criteria or filters to discover opportunities.',
  actionLabel = null,
  onAction = null,
}) => {
  return (
    <div className="flex flex-col items-center justify-center p-12 text-center rounded-2xl bg-stone-950/60 border border-dashed border-stone-800 my-4">
      <div className="w-12 h-12 rounded-xl bg-stone-900 border border-stone-800 flex items-center justify-center text-brand-400 mb-3.5 shadow-sm">
        <Icon className="w-6 h-6" />
      </div>
      <h3 className="text-base font-bold text-stone-100 mb-1">{title}</h3>
      <p className="text-xs text-stone-400 max-w-sm mb-5 leading-relaxed">{description}</p>
      {actionLabel && onAction && (
        <button
          onClick={onAction}
          className="px-4 py-2 text-xs font-bold rounded-lg bg-brand-600 hover:bg-brand-500 text-white shadow-sm transition-all"
        >
          {actionLabel}
        </button>
      )}
    </div>
  );
};
