import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import {
  Briefcase,
  Bookmark,
  Send,
  Calendar,
  Sparkles,
  ArrowRight,
  TrendingUp,
  Target,
  Bot,
  CheckCircle2,
  AlertCircle,
  Zap,
  Layers,
  Scale,
  Award,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';
import { dashboardAPI, recommendationsAPI, skillGapsAPI } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { ScoreBadge } from '../components/common/ScoreBadge';
import { PriorityBadge } from '../components/common/PriorityBadge';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';

export const DashboardPage = () => {
  const navigate = useNavigate();
  const { user } = useAuth();

  const [stats, setStats] = useState(null);
  const [briefing, setBriefing] = useState(null);
  const [readiness, setReadiness] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const [statsRes, briefRes, readRes, recsRes] = await Promise.allSettled([
          dashboardAPI.getStats(),
          dashboardAPI.getDailyBriefing(),
          dashboardAPI.getCareerReadiness(),
          recommendationsAPI.getRecommendations(),
        ]);

        if (statsRes.status === 'fulfilled' && statsRes.value.data?.success) {
          setStats(statsRes.value.data.data);
        }
        if (briefRes.status === 'fulfilled' && briefRes.value.data?.success) {
          setBriefing(briefRes.value.data.data);
        }
        if (readRes.status === 'fulfilled' && readRes.value.data?.success) {
          setReadiness(readRes.value.data.data);
        }
        if (recsRes.status === 'fulfilled' && recsRes.value.data?.success) {
          setRecommendations(recsRes.value.data.data.slice(0, 3));
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    fetchDashboardData();
  }, []);

  if (loading) {
    return <LoadingSkeleton type="cards" count={3} />;
  }

  const kpis = [
    {
      title: 'Active Opportunities',
      value: stats?.kpi?.total_jobs_found || 0,
      icon: Briefcase,
      to: '/jobs',
    },
    {
      title: 'Avg Match Score',
      value: `${stats?.kpi?.average_match_score || 0}%`,
      icon: Sparkles,
      to: '/recommendations',
    },
    {
      title: 'Active Pipeline',
      value: stats?.kpi?.applications_active || 0,
      icon: Send,
      to: '/applications',
    },
    {
      title: 'Interviews Scheduled',
      value: stats?.kpi?.interviews_scheduled || 0,
      icon: Calendar,
      to: '/applications',
    },
  ];

  const funnelColors = ['#1D9A74', '#0F766E', '#0284C7', '#6366F1', '#10B981', '#E11D48'];

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Header Greeting Banner */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card">
        <div>
          <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-brand-500/10 border border-brand-500/30 text-brand-300 text-xs font-semibold mb-2">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Personal Career Command Center</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white">
            Good day, {user?.name?.split(' ')[0] || 'Candidate'}
          </h1>
          <p className="text-xs sm:text-sm text-stone-400 mt-1">
            Your career workspace is active. Grounded in your verified resume and MongoDB Atlas Vector Search telemetry.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate('/jobs/compare')}
            className="px-4 py-2.5 rounded-xl bg-stone-900 hover:bg-stone-800 text-stone-300 text-xs font-bold border border-stone-800 flex items-center gap-2 transition-colors"
          >
            <Scale className="w-4 h-4 text-brand-400" />
            <span>Compare Jobs</span>
          </button>

          <button
            onClick={() => navigate('/assistant')}
            className="px-4 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm flex items-center gap-2 transition-all"
          >
            <Bot className="w-4 h-4" />
            <span>Ask Career Assistant</span>
          </button>
        </div>
      </div>

      {/* Row 1: Daily Career Briefing & Career Readiness Index */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Daily Career Briefing Card (7 cols) */}
        <div className="lg:col-span-7 p-6 sm:p-7 rounded-3xl bg-[#141614] border border-stone-800 flex flex-col justify-between space-y-5">
          <div>
            <div className="flex items-center justify-between pb-4 border-b border-stone-800/80">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-lg bg-brand-500/10 border border-brand-500/20 flex items-center justify-center text-brand-400">
                  <Zap className="w-4 h-4" />
                </div>
                <div>
                  <h2 className="text-sm font-bold text-white">Today's Career Brief</h2>
                  <span className="text-[11px] text-stone-500">{briefing?.briefing_date || 'Current telemetry'}</span>
                </div>
              </div>

              <span className="text-xs font-mono font-bold text-brand-400 bg-brand-500/10 px-2.5 py-1 rounded-md border border-brand-500/20">
                {briefing?.high_match_count || 0} Strong Matches
              </span>
            </div>

            <div className="mt-4 space-y-3">
              <div className="p-3.5 rounded-xl bg-stone-900/60 border border-stone-800/80 text-xs space-y-1">
                <span className="text-[10px] uppercase font-bold text-brand-400 tracking-wider">Recommended Action:</span>
                <p className="text-stone-200 font-medium leading-relaxed">
                  {briefing?.recommended_action}
                </p>
              </div>

              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="p-3 rounded-xl bg-stone-900/40 border border-stone-800/60">
                  <span className="text-[10px] uppercase font-bold text-stone-500 block">Strongest Domain</span>
                  <span className="font-bold text-stone-200 block mt-0.5 truncate">{briefing?.strongest_area}</span>
                </div>
                <div className="p-3 rounded-xl bg-stone-900/40 border border-stone-800/60">
                  <span className="text-[10px] uppercase font-bold text-stone-500 block">Top Skill Gap</span>
                  <span className="font-bold text-amber-300 block mt-0.5 truncate">{briefing?.primary_gap}</span>
                </div>
              </div>
            </div>
          </div>

          <div className="pt-2 flex justify-between items-center text-xs">
            <Link to="/recommendations" className="font-bold text-brand-400 hover:text-brand-300 flex items-center gap-1">
              Explore High-Match Recommendations <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>

        {/* Career Readiness Index Card (5 cols) */}
        <div className="lg:col-span-5 p-6 sm:p-7 rounded-3xl bg-[#141614] border border-stone-800 flex flex-col justify-between space-y-4">
          <div>
            <div className="flex items-center justify-between pb-4 border-b border-stone-800/80">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-lg bg-teal-500/10 border border-teal-500/20 flex items-center justify-center text-teal-400">
                  <Award className="w-4 h-4" />
                </div>
                <div>
                  <h2 className="text-sm font-bold text-white">Career Readiness</h2>
                  <span className="text-[11px] text-stone-500">Calculated from profile, ATS & market</span>
                </div>
              </div>

              <span className="text-xl font-black font-mono text-emerald-400">
                {readiness?.readiness_score || 82}<span className="text-xs text-stone-500">/100</span>
              </span>
            </div>

            <div className="mt-4 space-y-3">
              <span className="text-xs font-bold text-stone-200 block">{readiness?.verdict}</span>
              <p className="text-[11px] text-stone-400 leading-relaxed">
                {readiness?.summary}
              </p>

              {readiness?.improvements?.length > 0 && (
                <div className="space-y-1.5 pt-1">
                  <span className="text-[10px] uppercase font-bold text-stone-500 tracking-wider block">Priority Focus:</span>
                  {readiness.improvements.map((imp, idx) => (
                    <div key={idx} className="flex items-center gap-2 text-[11px] text-stone-300">
                      <span className="w-1.5 h-1.5 rounded-full bg-brand-400 shrink-0"></span>
                      <span className="truncate">{imp}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          <div className="pt-2 flex justify-between items-center text-xs">
            <Link to="/resumes" className="font-bold text-brand-400 hover:text-brand-300 flex items-center gap-1">
              Optimize Resume & Profile <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </div>

      {/* Row 2: KPI Strips */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map((k, i) => {
          const Icon = k.icon;
          return (
            <Link
              key={i}
              to={k.to}
              className="p-5 rounded-2xl bg-[#141614] border border-stone-800 hover:border-stone-700 transition-all group flex flex-col justify-between"
            >
              <div className="flex justify-between items-start">
                <span className="text-xs font-semibold text-stone-400">{k.title}</span>
                <div className="p-2 rounded-lg bg-stone-900 text-brand-400 border border-stone-800">
                  <Icon className="w-4 h-4" />
                </div>
              </div>
              <div className="mt-3">
                <span className="text-2xl font-black text-white font-mono">{k.value}</span>
              </div>
            </Link>
          );
        })}
      </div>

      {/* Row 3: Analytics Recharts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Application Pipeline Funnel */}
        <div className="p-6 rounded-3xl bg-[#141614] border border-stone-800 flex flex-col justify-between">
          <div className="flex justify-between items-center mb-4 pb-3 border-b border-stone-800/80">
            <div>
              <h3 className="text-sm font-bold text-white">Application Pipeline Stages</h3>
              <p className="text-xs text-stone-500">Live counts across Kanban lifecycle</p>
            </div>
            <Link to="/applications" className="text-xs font-bold text-brand-400 hover:text-brand-300">
              Kanban Board →
            </Link>
          </div>

          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stats?.charts?.application_funnel || []}>
                <XAxis dataKey="stage" stroke="#71756E" fontSize={11} />
                <YAxis stroke="#71756E" fontSize={11} allowDecimals={false} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#141614', borderColor: '#282B27', borderRadius: '12px', fontSize: '12px' }}
                />
                <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                  {(stats?.charts?.application_funnel || []).map((_, index) => (
                    <Cell key={`cell-${index}`} fill={funnelColors[index % funnelColors.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Top Missing Market Skills */}
        <div className="p-6 rounded-3xl bg-[#141614] border border-stone-800 flex flex-col justify-between">
          <div className="flex justify-between items-center mb-4 pb-3 border-b border-stone-800/80">
            <div>
              <h3 className="text-sm font-bold text-white">Top Missing Market Skills</h3>
              <p className="text-xs text-stone-500">Aggregated across active catalog positions</p>
            </div>
            <Link to="/skill-gaps" className="text-xs font-bold text-brand-400 hover:text-brand-300">
              Learning Roadmap →
            </Link>
          </div>

          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart layout="vertical" data={stats?.charts?.top_missing_skills || []} margin={{ left: 10 }}>
                <XAxis type="number" stroke="#71756E" fontSize={11} />
                <YAxis dataKey="skill" type="category" stroke="#A2A4A0" fontSize={11} width={80} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#141614', borderColor: '#282B27', borderRadius: '12px', fontSize: '12px' }}
                />
                <Bar dataKey="count" fill="#3FB891" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Row 4: Top Recommended Opportunities Preview */}
      <div className="space-y-4">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-lg font-bold text-white">Priority Recommendations</h2>
            <p className="text-xs text-stone-400">Ranked by deterministic 6-factor algorithm and verified skills</p>
          </div>
          <Link to="/recommendations" className="text-xs font-bold text-brand-400 hover:text-brand-300 flex items-center gap-1">
            View All ({stats?.kpi?.total_jobs_found || 0}) <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          {recommendations.map((rec) => (
            <div
              key={rec.job.id}
              onClick={() => navigate(`/jobs/${rec.job.id}`)}
              className="p-6 rounded-3xl bg-[#141614] border border-stone-800 hover:border-brand-500/50 transition-all cursor-pointer group flex flex-col justify-between space-y-4"
            >
              <div>
                <div className="flex justify-between items-start gap-2 mb-3">
                  <PriorityBadge priority={rec.priority} />
                  <ScoreBadge score={rec.match_score} size="md" />
                </div>
                <h3 className="text-sm font-bold text-white group-hover:text-brand-300 transition-colors">
                  {rec.job.title}
                </h3>
                <p className="text-xs text-stone-400 mt-1">{rec.job.company} • {rec.job.location}</p>
                {rec.job.salary && (
                  <p className="text-xs font-semibold text-stone-300 mt-1">{rec.job.salary}</p>
                )}
              </div>

              <div>
                <p className="text-xs text-stone-400 line-clamp-2 italic mb-3">
                  "{rec.recommendation_reason}"
                </p>
                <div className="flex items-center justify-between pt-3 border-t border-stone-800 text-xs font-semibold text-brand-400">
                  <span>Deep AI Breakdown</span>
                  <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
