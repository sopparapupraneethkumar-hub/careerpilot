import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles,
  Bookmark,
  ArrowRight,
  CheckCircle2,
  XCircle,
  FileText,
  MessageSquare,
  Scale,
  ExternalLink,
} from 'lucide-react';
import { recommendationsAPI, jobsAPI } from '../services/api';
import { ScoreBadge } from '../components/common/ScoreBadge';
import { PriorityBadge } from '../components/common/PriorityBadge';
import { SkillPill } from '../components/common/SkillPill';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { EmptyState } from '../components/common/EmptyState';

export const RecommendedJobsPage = () => {
  const navigate = useNavigate();
  const [recommendations, setRecommendations] = useState([]);
  const [activePriority, setActivePriority] = useState('ALL');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchRecs = async () => {
      try {
        const res = await recommendationsAPI.getRecommendations();
        if (res.data?.success) {
          setRecommendations(res.data.data);
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    fetchRecs();
  }, []);

  const handleToggleSave = async (e, jobId, currentSaved) => {
    e.stopPropagation();
    try {
      if (currentSaved) {
        await jobsAPI.unsaveJob(jobId);
      } else {
        await jobsAPI.saveJob(jobId);
      }
      setRecommendations((prev) =>
        prev.map((r) => (r.job.id === jobId ? { ...r, is_saved: !currentSaved } : r))
      );
    } catch (err) {
      alert('Action failed');
    }
  };

  const filteredRecs = recommendations.filter((r) => {
    if (activePriority === 'ALL') return true;
    return r.priority.toUpperCase().includes(activePriority);
  });

  if (loading) return <LoadingSkeleton type="cards" count={6} />;

  return (
    <div className="space-y-8 animate-fadeIn max-w-7xl mx-auto">
      {/* Header */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card">
        <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-brand-500/10 border border-brand-500/30 text-brand-300 text-xs font-semibold mb-2">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Recommendation Agent Telemetry</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Personalized Job Recommendations</h1>
        <p className="text-xs sm:text-sm text-stone-400 mt-1">
          Opportunities ranked by deterministic skill compatibility, career trajectory preferences, and freshness.
        </p>
      </div>

      {/* Priority Filter Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-stone-800 pb-4">
        {['ALL', 'HIGH', 'MEDIUM', 'LOW'].map((p) => (
          <button
            key={p}
            onClick={() => setActivePriority(p)}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
              activePriority === p
                ? 'bg-brand-600 text-white shadow-sm'
                : 'bg-stone-900/60 text-stone-400 border border-stone-800 hover:text-stone-200'
            }`}
          >
            {p === 'ALL' ? 'All Opportunities' : `${p} PRIORITY`}
          </button>
        ))}
      </div>

      {/* Recommendations List */}
      {filteredRecs.length > 0 ? (
        <div className="space-y-4">
          {filteredRecs.map((rec) => (
            <div
              key={rec.job.id}
              onClick={() => navigate(`/jobs/${rec.job.id}`)}
              className="p-6 sm:p-7 rounded-3xl bg-[#141614] border border-stone-800 hover:border-brand-500/50 transition-all cursor-pointer group flex flex-col lg:flex-row justify-between items-start lg:items-center gap-6"
            >
              <div className="space-y-3 flex-1">
                <div className="flex flex-wrap items-center gap-3">
                  <span className="text-xs font-bold text-brand-400 bg-brand-500/10 px-2.5 py-0.5 rounded-md border border-brand-500/20">
                    {rec.job.company}
                  </span>
                  <PriorityBadge priority={rec.priority} />
                  <span className="text-xs text-stone-400">{rec.job.location} • {rec.job.experience}</span>
                </div>

                <h3 className="text-base sm:text-lg font-bold text-white group-hover:text-brand-300 transition-colors">
                  {rec.job.title}
                </h3>

                <p className="text-xs text-stone-300 italic max-w-2xl leading-relaxed">
                  "{rec.recommendation_reason}"
                </p>

                {/* Skills Preview */}
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {(rec.matched_skills || []).slice(0, 4).map((s) => (
                    <SkillPill key={s} name={s} isMatched={true} size="xs" />
                  ))}
                  {(rec.missing_skills || []).slice(0, 2).map((s) => (
                    <SkillPill key={s} name={s} isMissing={true} size="xs" />
                  ))}
                </div>
              </div>

              {/* Right Side: Score & Actions */}
              <div className="flex flex-row lg:flex-col items-center lg:items-end justify-between w-full lg:w-auto gap-4 border-t lg:border-t-0 pt-4 lg:pt-0 border-stone-800">
                <ScoreBadge score={rec.match_score} size="lg" />

                <div className="flex items-center gap-2">
                  {/* Direct Company Career Portal link */}
                  <a
                    href={rec.job.application_url || `https://www.google.com/search?q=${encodeURIComponent(rec.job.company + ' careers ' + rec.job.title)}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    onClick={(e) => e.stopPropagation()}
                    className="p-2 rounded-xl border border-stone-800 bg-stone-900 text-stone-400 hover:text-emerald-300 hover:border-emerald-500/40 transition-colors"
                    title={`Open ${rec.job.company} Career Portal`}
                  >
                    <ExternalLink className="w-4 h-4" />
                  </a>

                  <button
                    onClick={(e) => handleToggleSave(e, rec.job.id, rec.is_saved)}
                    className={`p-2 rounded-xl border transition-colors ${
                      rec.is_saved
                        ? 'bg-amber-500/20 text-amber-300 border-amber-500/40'
                        : 'bg-stone-900 text-stone-400 border-stone-800 hover:text-white'
                    }`}
                  >
                    <Bookmark className="w-4 h-4 fill-current" />
                  </button>

                  <button className="px-4 py-2 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm flex items-center gap-1.5">
                    <span>Full Analysis</span>
                    <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <EmptyState
          title="No recommendations match this filter"
          description="Switch priority tabs or update your profile to receive refreshed matches."
          actionLabel="View All Recommendations"
          onAction={() => setActivePriority('ALL')}
        />
      )}
    </div>
  );
};
