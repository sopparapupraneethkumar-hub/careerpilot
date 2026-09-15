import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Target,
  Sparkles,
  BookOpen,
  Clock,
  ArrowRight,
  Zap,
  CheckCircle2,
  AlertTriangle,
  Sliders,
  TrendingUp,
  DollarSign,
  Unlock,
  Plus,
  Check,
  RotateCcw
} from 'lucide-react';
import { skillGapsAPI, aiAPI } from '../services/api';
import { SkillPill } from '../components/common/SkillPill';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';

export const SkillGapPage = () => {
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  // What-If Simulator State
  const [simulatedSkills, setSimulatedSkills] = useState(['Docker', 'Kubernetes']);
  const [simResult, setSimResult] = useState(null);
  const [simulating, setSimulating] = useState(false);

  const availableSandboxSkills = [
    'Docker', 'Kubernetes', 'AWS', 'Kafka', 'PyTorch', 'LangGraph',
    'Redis', 'FastAPI', 'TypeScript', 'React', 'C++', 'Java'
  ];

  useEffect(() => {
    const fetchGaps = async () => {
      try {
        const res = await skillGapsAPI.getDashboardSkillGaps();
        if (res.data?.success) {
          setData(res.data.data);
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    fetchGaps();
  }, []);

  // Run simulation whenever simulatedSkills changes
  useEffect(() => {
    const runSimulation = async () => {
      setSimulating(true);
      try {
        const res = await aiAPI.simulateSkills({ added_skills: simulatedSkills });
        if (res.data?.success) {
          setSimResult(res.data.data);
        }
      } catch (err) {
        console.error('Skill simulation error:', err);
      } finally {
        setSimulating(false);
      }
    };
    runSimulation();
  }, [simulatedSkills]);

  const toggleSkill = (skill) => {
    if (simulatedSkills.includes(skill)) {
      setSimulatedSkills(simulatedSkills.filter((s) => s !== skill));
    } else {
      setSimulatedSkills([...simulatedSkills, skill]);
    }
  };

  if (loading) return <LoadingSkeleton type="cards" count={3} />;

  const gaps = data?.gaps || [];

  return (
    <div className="space-y-8 animate-fadeIn max-w-5xl mx-auto">
      {/* Header */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card space-y-4">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <div>
            <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-amber-500/10 border border-amber-500/20 text-amber-300 text-xs font-semibold mb-2">
              <Sparkles className="w-3.5 h-3.5" />
              <span>Market Gap Telemetry & What-If Simulator</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Skill Gaps & Career Progression</h1>
            <p className="text-xs sm:text-sm text-stone-400 mt-1">
              Test skill acquisition in our real-time ML simulator and review structured learning roadmaps to unlock high-tier compensation.
            </p>
          </div>

          <div className="p-4 rounded-2xl bg-stone-900 border border-stone-800 flex items-center gap-3">
            <div>
              <span className="text-[10px] uppercase font-bold text-stone-500 block">Total Investment</span>
              <span className="text-xl font-black text-amber-400 font-mono">
                ~{data?.learning_time_hours || 24} hours
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* 1. INTERACTIVE "WHAT-IF" SKILL SIMULATOR */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card space-y-6">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-stone-800">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl cp-logo flex items-center justify-center text-white">
              <Sliders className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-white">Interactive "What-If" Skill Simulator</h2>
              <p className="text-xs text-stone-400">
                Toggle skills to calculate real-time match gains, unlocked market jobs, and projected compensation lift.
              </p>
            </div>
          </div>

          {simulatedSkills.length > 0 && (
            <button
              onClick={() => setSimulatedSkills([])}
              className="text-xs text-stone-400 hover:text-white flex items-center gap-1.5 transition-colors"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>Reset Sandbox</span>
            </button>
          )}
        </div>

        {/* Skill Toggle Chips */}
        <div className="space-y-2">
          <span className="text-xs font-bold text-stone-300 block">Select Skills to Simulate Learning:</span>
          <div className="flex flex-wrap gap-2">
            {availableSandboxSkills.map((skill) => {
              const active = simulatedSkills.includes(skill);
              return (
                <button
                  key={skill}
                  onClick={() => toggleSkill(skill)}
                  className={`px-3 py-1.5 rounded-xl text-xs font-bold transition-all flex items-center gap-1.5 ${
                    active
                      ? 'btn-brand-primary text-white shadow-sm ring-2 ring-emerald-400/30'
                      : 'bg-stone-900 border border-stone-800 text-stone-400 hover:text-white hover:border-stone-700'
                  }`}
                >
                  {active ? <Check className="w-3.5 h-3.5" /> : <Plus className="w-3.5 h-3.5" />}
                  <span>{skill}</span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Live Simulation Projection Metrics */}
        {simResult && (
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-2">
            <div className="p-4 rounded-2xl bg-stone-950 border border-emerald-500/30 flex items-center justify-between">
              <div>
                <span className="text-[10px] uppercase font-bold text-stone-500 block">Average Match Score</span>
                <div className="flex items-baseline gap-2 mt-1">
                  <span className="text-2xl font-black text-white font-mono">{simResult.simulated_avg_match}%</span>
                  <span className="text-xs font-bold text-emerald-400 font-mono">{simResult.match_score_delta}</span>
                </div>
              </div>
              <TrendingUp className="w-6 h-6 text-emerald-400" />
            </div>

            <div className="p-4 rounded-2xl bg-stone-950 border border-emerald-500/30 flex items-center justify-between">
              <div>
                <span className="text-[10px] uppercase font-bold text-stone-500 block">High-Match Roles Unlocked</span>
                <div className="flex items-baseline gap-2 mt-1">
                  <span className="text-2xl font-black text-white font-mono">{simResult.simulated_unlocked_jobs_count}</span>
                  <span className="text-xs font-bold text-emerald-400 font-mono">+{simResult.newly_unlocked_count} new</span>
                </div>
              </div>
              <Unlock className="w-6 h-6 text-emerald-400" />
            </div>

            <div className="p-4 rounded-2xl bg-stone-950 border border-emerald-500/30 flex items-center justify-between">
              <div>
                <span className="text-[10px] uppercase font-bold text-stone-500 block">Projected Market Lift</span>
                <div className="flex items-baseline gap-2 mt-1">
                  <span className="text-2xl font-black text-emerald-400 font-mono">{simResult.projected_salary_lift}</span>
                </div>
              </div>
              <DollarSign className="w-6 h-6 text-emerald-400" />
            </div>
          </div>
        )}

        {/* Unlocked Jobs Carousel / Grid */}
        {simResult?.newly_unlocked_jobs?.length > 0 && (
          <div className="space-y-3 pt-2">
            <span className="text-xs font-bold text-emerald-400 flex items-center gap-1.5">
              <Unlock className="w-4 h-4" /> Opportunities Unlocked with this Simulated Skill Stack:
            </span>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {simResult.newly_unlocked_jobs.map((job) => (
                <div
                  key={job._id || job.id}
                  onClick={() => navigate(`/jobs/${job._id || job.id}`)}
                  className="p-3.5 rounded-2xl bg-stone-900 border border-stone-800 hover:border-emerald-500/40 cursor-pointer transition-all flex items-center justify-between"
                >
                  <div className="overflow-hidden pr-3">
                    <h3 className="text-xs font-bold text-white truncate">{job.title}</h3>
                    <p className="text-[11px] text-stone-400 truncate">{job.company} • {job.location}</p>
                  </div>
                  <div className="text-right shrink-0">
                    <span className="text-xs font-bold font-mono text-emerald-400">{job.new_match_score}%</span>
                    <span className="text-[10px] text-emerald-500 block font-mono">{job.score_delta}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* 2. STRUCTURED ROADMAPS & LEARNING GUIDES */}
      <div className="space-y-4">
        <h2 className="text-sm font-bold text-white flex items-center gap-2">
          <BookOpen className="w-4 h-4 text-amber-400" />
          <span>Curated Skill Learning Roadmaps</span>
        </h2>

        {gaps.map((gap, i) => (
          <div
            key={i}
            className="p-6 rounded-3xl bg-[#141614] border border-stone-800 hover:border-stone-700 transition-all space-y-4 shadow-card"
          >
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
              <div className="flex items-center gap-3">
                <span className="w-2.5 h-2.5 rounded-full bg-amber-400"></span>
                <h3 className="text-base font-bold text-white">{gap.skill}</h3>
                <span
                  className={`text-[10px] font-bold px-2 py-0.5 rounded-md uppercase font-mono ${
                    gap.criticality === 'Critical'
                      ? 'bg-rose-500/10 text-rose-300 border border-rose-500/20'
                      : 'bg-amber-500/10 text-amber-300 border border-amber-500/20'
                  }`}
                >
                  {gap.criticality} Priority
                </span>
              </div>

              <div className="flex items-center gap-4 text-xs font-mono text-stone-400">
                <span className="flex items-center gap-1">
                  <Clock className="w-3.5 h-3.5 text-stone-500" />
                  <span>~{gap.estimated_hours} hrs</span>
                </span>
                <span className="px-2 py-0.5 rounded bg-stone-900 border border-stone-800 text-[10px]">
                  {gap.difficulty}
                </span>
              </div>
            </div>

            <p className="text-xs text-stone-300 leading-relaxed">{gap.importance}</p>

            <div className="p-4 rounded-2xl bg-stone-950/60 border border-stone-800/80 text-xs space-y-1.5">
              <span className="text-[10px] uppercase font-bold text-stone-500 tracking-wider">
                Actionable 3-Step Milestone
              </span>
              <p className="text-stone-200 leading-relaxed font-mono">{gap.learning_roadmap}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
