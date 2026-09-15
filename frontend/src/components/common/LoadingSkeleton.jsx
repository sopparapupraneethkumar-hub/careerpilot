import React from 'react';

export const LoadingSkeleton = ({ type = 'cards', count = 3 }) => {
  if (type === 'cards') {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 animate-pulse">
        {Array.from({ length: count }).map((_, i) => (
          <div key={i} className="p-6 rounded-2xl bg-stone-900/60 border border-stone-800 space-y-4">
            <div className="flex justify-between items-start">
              <div className="h-4 bg-stone-800 rounded w-24"></div>
              <div className="h-6 bg-stone-800 rounded w-12"></div>
            </div>
            <div className="space-y-2">
              <div className="h-5 bg-stone-800 rounded w-3/4"></div>
              <div className="h-3 bg-stone-800/60 rounded w-1/2"></div>
            </div>
            <div className="flex gap-2 pt-2">
              <div className="h-6 bg-stone-800 rounded-md w-16"></div>
              <div className="h-6 bg-stone-800 rounded-md w-16"></div>
            </div>
            <div className="pt-4 border-t border-stone-800/80 flex justify-between">
              <div className="h-3 bg-stone-800 rounded w-20"></div>
              <div className="h-3 bg-stone-800 rounded w-10"></div>
            </div>
          </div>
        ))}
      </div>
    );
  }

  if (type === 'details') {
    return (
      <div className="space-y-6 max-w-4xl mx-auto animate-pulse">
        <div className="h-4 bg-stone-800 rounded w-24 mb-4"></div>
        <div className="p-8 rounded-2xl bg-stone-900/60 border border-stone-800 space-y-4">
          <div className="h-5 bg-stone-800 rounded w-32"></div>
          <div className="h-8 bg-stone-800 rounded w-2/3"></div>
          <div className="h-4 bg-stone-800/60 rounded w-1/3"></div>
          <div className="pt-6 border-t border-stone-800 flex gap-3">
            <div className="h-10 bg-stone-800 rounded-lg w-40"></div>
            <div className="h-10 bg-stone-800 rounded-lg w-32"></div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4 animate-pulse">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="h-16 bg-stone-900/60 border border-stone-800 rounded-xl"></div>
      ))}
    </div>
  );
};
