import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate, Link } from 'react-router-dom';
import {
  Scale,
  Sparkles,
  CheckCircle2,
  XCircle,
  ArrowRight,
  ChevronLeft,
  Briefcase,
  MapPin,
  DollarSign,
  Plus,
  Trash2,
  ExternalLink,
} from 'lucide-react';
import { jobsAPI } from '../services/api';
import { ScoreBadge } from '../components/common/ScoreBadge';
import { PriorityBadge } from '../components/common/PriorityBadge';
import { SkillPill } from '../components/common/SkillPill';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { EmptyState } from '../components/common/EmptyState';

export const JobComparisonPage = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();

  const [availableJobs, setAvailableJobs] = useState([]);
  const [selectedJobIds, setSelectedJobIds] = useState([]);
  const [comparisonData, setComparisonData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [comparing, setComparing] = useState(false);

  useEffect(() => {
    const fetchCatalog = async () => {
      try {
        const res = await jobsAPI.getJobs({ page_size: 20 });
        if (res.data?.success) {
          const jobsList = res.data.data;
          setAvailableJobs(jobsList);

          // Check if job_ids were passed in URL params
          const paramIds = searchParams.get('job_ids');
          if (paramIds) {
            const ids = paramIds.split(',').filter(Boolean);
            setSelectedJobIds(ids);
          } else if (jobsList.length >= 2) {
            // Default to first 2 jobs
            setSelectedJobIds([jobsList[0].id, jobsList[1].id]);
          }
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    fetchCatalog();
  }, []);

  useEffect(() => {
    const runComparison = async () => {
      if (selectedJobIds.length < 2) {
        setComparisonData(null);
        return;
      }
      setComparing(true);
      try {
        const res = await jobsAPI.compareJobs(selectedJobIds);
        if (res.data?.success) {
          setComparisonData(res.data.data);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setComparing(false);
      }
    };
    if (selectedJobIds.length >= 2) {
      runComparison();
    }
  }, [selectedJobIds]);

  const handleToggleJob = (id) => {
    if (selectedJobIds.includes(id)) {
      setSelectedJobIds(selectedJobIds.filter((jId) => jId !== id));
    } else {
      if (selectedJobIds.length >= 4) {
        alert('You can compare a maximum of 4 jobs simultaneously.');
        return;
      }
      setSelectedJobIds([...selectedJobIds, id]);
    }
  };

  if (loading) return <LoadingSkeleton type="cards" count={3} />;

  return (
    <div className="space-y-8 animate-fadeIn max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card">
        <div>
          <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-brand-500/10 border border-brand-500/30 text-brand-300 text-xs font-semibold mb-2">
            <Scale className="w-3.5 h-3.5" />
            <span>Opportunity Comparison Matrix</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Side-by-Side Job Comparison</h1>
          <p className="text-xs sm:text-sm text-stone-400 mt-1">
            Compare 2 to 4 target positions with deterministic match decomposition, skill overlap matrix, and strategic AI guidance.
          </p>
        </div>

        <Link
          to="/jobs"
          className="text-xs font-bold text-stone-300 hover:text-white px-3 py-2 rounded-lg bg-stone-900 border border-stone-800 transition-colors"
        >
          Browse All Jobs
        </Link>
      </div>

      {/* Job Selector Chips */}
      <div className="p-4 rounded-2xl bg-[#141614] border border-stone-800 space-y-3">
        <div className="flex justify-between items-center text-xs">
          <span className="font-bold text-stone-300 uppercase tracking-wider text-[10px]">
            Select Jobs to Compare ({selectedJobIds.length}/4 selected)
          </span>
          <span className="text-stone-500">Click a job to add/remove from comparison</span>
        </div>

        <div className="flex flex-wrap gap-2">
          {availableJobs.map((j) => {
            const isSelected = selectedJobIds.includes(j.id);
            return (
              <button
                key={j.id}
                type="button"
                onClick={() => handleToggleJob(j.id)}
                className={`px-3 py-1.5 rounded-xl text-xs font-semibold border transition-all flex items-center gap-2 ${
                  isSelected
                    ? 'bg-brand-500/20 text-brand-300 border-brand-500/40 shadow-sm'
                    : 'bg-stone-900 text-stone-400 border-stone-800 hover:border-stone-700 hover:text-stone-200'
                }`}
              >
                <span>{j.company}: {j.title}</span>
                <span className="text-[10px] font-bold font-mono">({j.match_score}%)</span>
                {isSelected ? <span className="text-brand-400">✓</span> : <Plus className="w-3 h-3" />}
              </button>
            );
          })}
        </div>
      </div>

      {/* Comparison Results */}
      {selectedJobIds.length < 2 ? (
        <EmptyState
          icon={Scale}
          title="Select at least 2 jobs to compare"
          description="Click on 2 to 4 job chips above to view an interactive side-by-side comparison matrix and AI strategic recommendation."
        />
      ) : comparing ? (
        <LoadingSkeleton type="cards" count={3} />
      ) : comparisonData ? (
        <div className="space-y-8">
          {/* AI Strategic Verdict Banner */}
          <div className="p-6 rounded-3xl bg-brand-950/40 border border-brand-500/30 space-y-3">
            <div className="flex items-center gap-2 text-brand-400 text-xs font-bold uppercase tracking-wider">
              <Sparkles className="w-4 h-4" />
              <span>Comparative AI Recommendation</span>
            </div>
            <h3 className="text-base sm:text-lg font-bold text-white leading-snug">
              {comparisonData.summary?.recommendation_verdict}
            </h3>
            <div className="space-y-1 pt-1">
              {comparisonData.summary?.analysis_points?.map((pt, idx) => (
                <p key={idx} className="text-xs text-stone-300 leading-relaxed" dangerouslySetInnerHTML={{ __html: pt.replace(/\*\*(.*?)\*\*/g, '<strong class="text-white">$1</strong>') }} />
              ))}
            </div>
          </div>

          {/* Side-by-Side Comparison Cards Grid */}
          <div className={`grid grid-cols-1 md:grid-cols-${Math.min(4, comparisonData.jobs.length)} gap-6`}>
            {comparisonData.jobs.map((job) => (
              <div
                key={job.id}
                className="p-6 rounded-3xl bg-[#141614] border border-stone-800 flex flex-col justify-between space-y-6"
              >
                <div className="space-y-4">
                  <div className="flex justify-between items-start">
                    <span className="text-xs font-bold text-brand-400 bg-brand-500/10 px-2.5 py-0.5 rounded-full border border-brand-500/20">
                      {job.company}
                    </span>
                    <ScoreBadge score={job.match_score} size="md" />
                  </div>

                  <div>
                    <h3 className="text-base font-bold text-white">{job.title}</h3>
                    <p className="text-xs text-stone-400 mt-1 flex items-center gap-1.5">
                      <MapPin className="w-3.5 h-3.5 text-stone-500" /> {job.location} • {job.experience}
                    </p>
                    {job.salary && (
                      <p className="text-xs font-semibold text-stone-300 mt-1">
                        <DollarSign className="w-3.5 h-3.5 text-emerald-400 inline" /> {job.salary}
                      </p>
                    )}
                  </div>

                  {/* 6-Factor Mini Breakdown */}
                  <div className="p-3 rounded-xl bg-stone-900/60 border border-stone-800 text-[11px] space-y-1.5">
                    <div className="flex justify-between text-stone-400">
                      <span>Skills Match (40%):</span>
                      <span className="font-bold text-white font-mono">{Math.round(job.match_breakdown?.scores?.skill_match || 0)}%</span>
                    </div>
                    <div className="flex justify-between text-stone-400">
                      <span>Experience (20%):</span>
                      <span className="font-bold text-white font-mono">{Math.round(job.match_breakdown?.scores?.experience_match || 0)}%</span>
                    </div>
                    <div className="flex justify-between text-stone-400">
                      <span>Role Alignment (15%):</span>
                      <span className="font-bold text-white font-mono">{Math.round(job.match_breakdown?.scores?.role_match || 0)}%</span>
                    </div>
                  </div>

                  {/* Matched vs Missing preview */}
                  <div className="space-y-2 text-xs">
                    <div>
                      <span className="text-[10px] uppercase font-bold text-emerald-400 block mb-1">Matched Skills</span>
                      <div className="flex flex-wrap gap-1">
                        {(job.matched_skills || []).slice(0, 3).map((s) => (
                          <SkillPill key={s} name={s} isMatched={true} size="xs" />
                        ))}
                      </div>
                    </div>

                    <div>
                      <span className="text-[10px] uppercase font-bold text-amber-400 block mb-1">Skill Gaps</span>
                      <div className="flex flex-wrap gap-1">
                        {(job.missing_skills || []).map((s) => (
                          <SkillPill key={s} name={s} isMissing={true} size="xs" />
                        ))}
                        {(!job.missing_skills || job.missing_skills.length === 0) && (
                          <span className="text-[10px] text-stone-500">None</span>
                        )}
                      </div>
                    </div>
                  </div>
                </div>

                <div className="pt-4 border-t border-stone-800 space-y-2">
                  <a
                    href={job.application_url || `https://www.google.com/search?q=${encodeURIComponent(job.company + ' careers ' + job.title)}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="w-full py-2 rounded-xl bg-emerald-500/15 hover:bg-emerald-500/25 text-xs font-bold text-emerald-300 border border-emerald-500/30 flex items-center justify-center gap-1.5 transition-colors"
                  >
                    <span>{job.company} Portal</span>
                    <ExternalLink className="w-3 h-3 text-emerald-400" />
                  </a>

                  <button
                    onClick={() => navigate(`/jobs/${job.id}`)}
                    className="w-full py-2 rounded-xl bg-stone-900 hover:bg-stone-800 text-xs font-bold text-stone-200 border border-stone-800 flex items-center justify-center gap-1.5 transition-colors"
                  >
                    <span>Deep Job Breakdown</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            ))}
          </div>

          {/* Aggregated Skill Overlap Matrix Table */}
          <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-4">
            <div>
              <h3 className="text-base font-bold text-white">Full Skill Overlap Matrix</h3>
              <p className="text-xs text-stone-400">Comprehensive breakdown of all technical requirements across compared jobs</p>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="border-b border-stone-800 text-stone-400">
                    <th className="py-3 px-4 font-bold uppercase tracking-wider text-[10px]">Technical Skill</th>
                    <th className="py-3 px-4 font-bold uppercase tracking-wider text-[10px]">Your Profile</th>
                    {comparisonData.jobs.map((j) => (
                      <th key={j.id} className="py-3 px-4 font-bold uppercase tracking-wider text-[10px]">
                        {j.company}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-stone-800/60">
                  {comparisonData.skill_matrix.map((row, idx) => (
                    <tr key={idx} className="hover:bg-stone-900/40 transition-colors">
                      <td className="py-3 px-4 font-bold text-stone-200">{row.skill}</td>
                      <td className="py-3 px-4">
                        {row.candidate_has ? (
                          <span className="inline-flex items-center gap-1 text-emerald-400 font-semibold text-xs">
                            <CheckCircle2 className="w-4 h-4" /> Verified
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-amber-400 font-semibold text-xs">
                            <XCircle className="w-4 h-4" /> Gap
                          </span>
                        )}
                      </td>
                      {comparisonData.jobs.map((j) => {
                        const isRequired = row.jobs[j.id];
                        return (
                          <td key={j.id} className="py-3 px-4">
                            {isRequired ? (
                              <span className="inline-block px-2 py-0.5 rounded text-[10px] font-bold bg-stone-800 text-stone-200 border border-stone-700">
                                Required
                              </span>
                            ) : (
                              <span className="text-stone-600 text-xs">—</span>
                            )}
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
};
