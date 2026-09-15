import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bookmark, ArrowRight, Trash2, MapPin, Briefcase, DollarSign } from 'lucide-react';
import { jobsAPI } from '../services/api';
import { ScoreBadge } from '../components/common/ScoreBadge';
import { SkillPill } from '../components/common/SkillPill';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { EmptyState } from '../components/common/EmptyState';

export const SavedJobsPage = () => {
  const navigate = useNavigate();
  const [savedJobs, setSavedJobs] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchSaved = async () => {
    try {
      const res = await jobsAPI.getJobs({ page_size: 50 });
      if (res.data?.success) {
        setSavedJobs(res.data.data.filter((j) => j.is_saved));
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSaved();
  }, []);

  const handleUnsave = async (jobId) => {
    try {
      await jobsAPI.unsaveJob(jobId);
      setSavedJobs((prev) => prev.filter((j) => j.id !== jobId));
    } catch (e) {
      alert('Unsave failed');
    }
  };

  if (loading) return <LoadingSkeleton type="cards" count={3} />;

  return (
    <div className="space-y-8 animate-fadeIn max-w-7xl mx-auto">
      {/* Header */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card">
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Saved Opportunities</h1>
        <p className="text-xs sm:text-sm text-stone-400 mt-1">
          Positions you have bookmarked for deep ATS customization and interview preparation.
        </p>
      </div>

      {savedJobs.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {savedJobs.map((job) => (
            <div
              key={job.id}
              onClick={() => navigate(`/jobs/${job.id}`)}
              className="p-6 rounded-3xl bg-[#141614] border border-stone-800 hover:border-stone-700 transition-all cursor-pointer group flex flex-col justify-between space-y-4"
            >
              <div>
                <div className="flex justify-between items-start gap-2 mb-3">
                  <span className="text-[11px] font-bold text-brand-400 bg-brand-500/10 px-2.5 py-0.5 rounded-md border border-brand-500/20">
                    {job.company}
                  </span>
                  <div className="flex items-center gap-2">
                    <ScoreBadge score={job.match_score} size="md" />
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        handleUnsave(job.id);
                      }}
                      className="p-1.5 text-stone-500 hover:text-rose-400 rounded-lg hover:bg-stone-900 transition-colors"
                      title="Remove Bookmark"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                <h3 className="text-base font-bold text-white group-hover:text-brand-300 transition-colors">
                  {job.title}
                </h3>
                <p className="text-xs text-stone-400 mt-1 flex items-center gap-1.5">
                  <MapPin className="w-3.5 h-3.5 text-stone-500" /> {job.location} • {job.experience}
                </p>
                {job.salary && (
                  <p className="text-xs font-semibold text-stone-300 mt-1">{job.salary}</p>
                )}

                <div className="mt-4 flex flex-wrap gap-1.5">
                  {(job.required_skills || []).slice(0, 3).map((s) => (
                    <SkillPill key={s} name={s} size="xs" />
                  ))}
                </div>
              </div>

              <div className="pt-4 border-t border-stone-800/80 flex items-center justify-between text-xs font-semibold text-brand-400">
                <span>View Full AI Breakdown</span>
                <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
              </div>
            </div>
          ))}
        </div>
      ) : (
        <EmptyState
          icon={Bookmark}
          title="No saved jobs yet"
          description="Bookmark jobs from Search or Recommendations to track them here."
          actionLabel="Explore Jobs"
          onAction={() => navigate('/jobs')}
        />
      )}
    </div>
  );
};
