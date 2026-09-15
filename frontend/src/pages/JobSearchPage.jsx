import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  Search,
  MapPin,
  Bookmark,
  Sparkles,
  ArrowRight,
  PlusCircle,
  Scale,
  Check,
  ChevronLeft,
  ChevronRight,
  Filter,
  ExternalLink,
} from 'lucide-react';
import { jobsAPI } from '../services/api';
import { ScoreBadge } from '../components/common/ScoreBadge';
import { SkillPill } from '../components/common/SkillPill';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { EmptyState } from '../components/common/EmptyState';

export const JobSearchPage = () => {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();

  const [jobs, setJobs] = useState([]);
  const [meta, setMeta] = useState({ total: 0, page: 1, total_pages: 1 });
  const [loading, setLoading] = useState(true);

  // Filters State
  const [query, setQuery] = useState(searchParams.get('q') || '');
  const [location, setLocation] = useState(searchParams.get('location') || '');
  const [minMatch, setMinMatch] = useState(Number(searchParams.get('min_match') || 0));
  const [sortBy, setSortBy] = useState(searchParams.get('sort') || 'match_score');
  const [page, setPage] = useState(Number(searchParams.get('page') || 1));

  // Compare selection
  const [selectedForCompare, setSelectedForCompare] = useState([]);

  const fetchJobs = async () => {
    setLoading(true);
    try {
      const res = await jobsAPI.getJobs({
        q: query,
        location,
        min_match_score: minMatch,
        sort: sortBy,
        page,
        page_size: 9,
      });
      if (res.data?.success) {
        setJobs(res.data.data);
        if (res.data.meta) setMeta(res.data.meta);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchJobs();
  }, [page, sortBy]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    fetchJobs();
  };

  const handleToggleSave = async (e, jobId, currentSaved) => {
    e.stopPropagation();
    try {
      if (currentSaved) {
        await jobsAPI.unsaveJob(jobId);
      } else {
        await jobsAPI.saveJob(jobId);
      }
      setJobs((prev) =>
        prev.map((j) => (j.id === jobId ? { ...j, is_saved: !currentSaved } : j))
      );
    } catch (err) {
      alert('Action failed');
    }
  };

  const handleToggleCompare = (e, jobId) => {
    e.stopPropagation();
    if (selectedForCompare.includes(jobId)) {
      setSelectedForCompare(selectedForCompare.filter((id) => id !== jobId));
    } else {
      if (selectedForCompare.length >= 4) {
        alert('You can select a maximum of 4 jobs to compare.');
        return;
      }
      setSelectedForCompare([...selectedForCompare, jobId]);
    }
  };

  const handleLaunchCompare = () => {
    if (selectedForCompare.length < 2) {
      alert('Select at least 2 jobs to compare.');
      return;
    }
    navigate(`/jobs/compare?job_ids=${selectedForCompare.join(',')}`);
  };

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Job Discovery & Exploration</h1>
          <p className="text-xs sm:text-sm text-stone-400 mt-1">
            Discover opportunities ranked with deterministic compatibility scores and skill gap telemetry.
          </p>
        </div>

        <div className="flex items-center gap-3">
          {selectedForCompare.length >= 2 && (
            <button
              onClick={handleLaunchCompare}
              className="px-4 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm flex items-center gap-2 transition-all animate-fadeIn"
            >
              <Scale className="w-4 h-4" />
              <span>Compare Selected ({selectedForCompare.length})</span>
            </button>
          )}

          <button
            onClick={() => navigate('/jobs/import')}
            className="px-4 py-2.5 rounded-xl bg-stone-900 hover:bg-stone-800 text-stone-200 font-bold text-xs border border-stone-800 flex items-center gap-2 transition-colors"
          >
            <PlusCircle className="w-4 h-4 text-brand-400" />
            <span>Import / Paste Job</span>
          </button>
        </div>
      </div>

      {/* Search & Filters Bar */}
      <form onSubmit={handleSearchSubmit} className="p-5 rounded-2xl bg-[#141614] border border-stone-800 space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          <div className="relative">
            <Search className="w-4 h-4 text-stone-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Job title, skill, or keywords (e.g. Python, React)..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl pl-10 pr-4 py-2.5 text-xs text-white placeholder:text-stone-500 focus:outline-none focus:border-brand-500"
            />
          </div>

          <div className="relative">
            <MapPin className="w-4 h-4 text-stone-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Location (e.g. Remote, San Francisco)..."
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl pl-10 pr-4 py-2.5 text-xs text-white placeholder:text-stone-500 focus:outline-none focus:border-brand-500"
            />
          </div>

          <div className="flex gap-2">
            <button
              type="submit"
              className="flex-1 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white text-xs font-bold shadow-sm"
            >
              Filter Opportunities
            </button>
            <button
              type="button"
              onClick={() => {
                setQuery('');
                setLocation('');
                setMinMatch(0);
                setPage(1);
                fetchJobs();
              }}
              className="px-4 py-2.5 rounded-xl bg-stone-900 hover:bg-stone-800 text-stone-300 text-xs font-semibold border border-stone-800"
            >
              Reset
            </button>
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-4 pt-4 border-t border-stone-800/80 text-xs text-stone-400">
          <div className="flex items-center gap-4">
            <span className="font-semibold text-stone-300">Min Match Score:</span>
            <input
              type="range"
              min="0"
              max="95"
              step="5"
              value={minMatch}
              onChange={(e) => setMinMatch(Number(e.target.value))}
              className="w-32 accent-brand-500 cursor-pointer"
            />
            <span className="font-bold text-brand-400 font-mono">{minMatch}%</span>
          </div>

          <div className="flex items-center gap-2">
            <span className="font-semibold text-stone-300">Sort by:</span>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="bg-stone-950 border border-stone-800 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-brand-500"
            >
              <option value="match_score">Highest Match Score</option>
              <option value="latest">Recently Posted</option>
            </select>
          </div>
        </div>
      </form>

      {/* Jobs Grid */}
      {loading ? (
        <LoadingSkeleton type="cards" count={6} />
      ) : jobs.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {jobs.map((job) => {
            const isComparing = selectedForCompare.includes(job.id);
            return (
              <div
                key={job.id}
                onClick={() => navigate(`/jobs/${job.id}`)}
                className={`p-6 rounded-3xl bg-[#141614] border transition-all cursor-pointer group flex flex-col justify-between space-y-4 ${
                  isComparing
                    ? 'border-brand-500/80 bg-brand-950/20 shadow-md'
                    : 'border-stone-800 hover:border-stone-700'
                }`}
              >
                <div>
                  <div className="flex justify-between items-start gap-2 mb-3">
                    <span className="text-[11px] font-bold text-brand-400 bg-brand-500/10 px-2.5 py-0.5 rounded-md border border-brand-500/20">
                      {job.company}
                    </span>

                    <div className="flex items-center gap-1.5">
                      <ScoreBadge score={job.match_score} size="md" />
                      
                      {/* Direct Company Career Portal link */}
                      <a
                        href={job.application_url || `https://www.google.com/search?q=${encodeURIComponent(job.company + ' careers ' + job.title)}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        onClick={(e) => e.stopPropagation()}
                        className="p-1.5 rounded-lg border border-stone-800 bg-stone-900 text-stone-400 hover:text-emerald-300 hover:border-emerald-500/40 transition-colors"
                        title={`Open ${job.company} Career Portal`}
                      >
                        <ExternalLink className="w-3.5 h-3.5" />
                      </a>

                      {/* Compare toggle button */}
                      <button
                        onClick={(e) => handleToggleCompare(e, job.id)}
                        className={`p-1.5 rounded-lg border transition-colors ${
                          isComparing
                            ? 'bg-brand-600 text-white border-brand-500'
                            : 'bg-stone-900 text-stone-400 border-stone-800 hover:text-white'
                        }`}
                        title={isComparing ? 'Remove from compare' : 'Add to compare'}
                      >
                        <Scale className="w-3.5 h-3.5" />
                      </button>

                      {/* Bookmark toggle */}
                      <button
                        onClick={(e) => handleToggleSave(e, job.id, job.is_saved)}
                        className={`p-1.5 rounded-lg border transition-colors ${
                          job.is_saved
                            ? 'bg-amber-500/20 text-amber-300 border-amber-500/40'
                            : 'bg-stone-900 text-stone-400 border-stone-800 hover:text-white'
                        }`}
                      >
                        <Bookmark className="w-3.5 h-3.5 fill-current" />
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
                    {(job.required_skills || []).slice(0, 4).map((s) => (
                      <SkillPill key={s} name={s} size="xs" />
                    ))}
                    {(job.required_skills || []).length > 4 && (
                      <span className="text-[10px] text-stone-500 self-center">
                        +{job.required_skills.length - 4} more
                      </span>
                    )}
                  </div>
                </div>

                <div className="pt-4 border-t border-stone-800/80 flex items-center justify-between text-xs font-semibold text-brand-400">
                  <span>View Full AI Breakdown</span>
                  <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        <EmptyState
          title="No matching job postings found"
          description="Try broadening your search keywords or lowering the match score slider."
          actionLabel="Reset Filters"
          onAction={() => {
            setQuery('');
            setLocation('');
            setMinMatch(0);
            fetchJobs();
          }}
        />
      )}

      {/* Pagination */}
      {meta.total_pages > 1 && (
        <div className="flex items-center justify-center gap-3 pt-6">
          <button
            disabled={page <= 1}
            onClick={() => setPage((p) => p - 1)}
            className="p-2 rounded-xl bg-stone-900 border border-stone-800 text-stone-300 hover:bg-stone-800 disabled:opacity-30"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <span className="text-xs font-semibold text-stone-400">
            Page {meta.page} of {meta.total_pages} ({meta.total} opportunities)
          </span>
          <button
            disabled={page >= meta.total_pages}
            onClick={() => setPage((p) => p + 1)}
            className="p-2 rounded-xl bg-stone-900 border border-stone-800 text-stone-300 hover:bg-stone-800 disabled:opacity-30"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      )}
    </div>
  );
};
