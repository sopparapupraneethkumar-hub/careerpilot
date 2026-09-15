import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import {
  Sparkles,
  ArrowRight,
  ShieldCheck,
  CheckCircle2,
  Database,
  Briefcase,
  Target,
  FileText,
  MessageSquare,
  Columns3,
  Layers,
  ChevronRight,
  Play,
  Lock,
  Zap,
} from 'lucide-react';
import { ScoreBadge } from '../components/common/ScoreBadge';
import { PriorityBadge } from '../components/common/PriorityBadge';
import { SkillPill } from '../components/common/SkillPill';
import { useTheme } from '../context/ThemeContext';
import { Sun, Moon } from 'lucide-react';

export const LandingPage = () => {
  const navigate = useNavigate();
  const { isDark, toggleTheme } = useTheme();
  const [activeWorkflowTab, setActiveWorkflowTab] = useState(0);

  const workflowSteps = [
    { title: '1. Resume Ingestion', desc: 'Secure PDF/DOCX parsing, semantic chunking & ATS scoring.' },
    { title: '2. Profile Extraction', desc: 'No-hallucination entity grounding & verified skills taxonomy.' },
    { title: '3. Vector Ingestion', desc: 'MongoDB Atlas $vectorSearch embedding with multi-tenant isolation.' },
    { title: '4. Deterministic Match', desc: '6-factor transparent formula: Skill, Exp, Role, Loc, Sal, Semantic.' },
    { title: '5. Action & Prep', desc: 'Instant tailored cover letters, ATS suggestions & STAR interview kits.' },
  ];

  return (
    <div className="min-h-screen bg-[#0e100f] text-stone-100 font-sans selection:bg-brand-500/30 selection:text-brand-200">
      {/* Top Navigation */}
      <nav className="border-b border-stone-800/80 bg-[#111311]/90 backdrop-blur-xl sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg cp-logo flex items-center justify-center text-white font-black text-sm shadow-sm">
              CP
            </div>
            <div className="flex flex-col">
              <span className="text-sm font-extrabold tracking-tight text-white">CareerPilot</span>
              <span className="text-[10px] text-emerald-500 font-bold tracking-wide">Intelligent Workspace</span>
            </div>
          </div>

          <div className="hidden md:flex items-center gap-8 text-xs font-medium text-stone-400">
            <a href="#how-it-works" className="hover:text-stone-100 transition-colors">How It Works</a>
            <a href="#matching-system" className="hover:text-stone-100 transition-colors">Deterministic Matching</a>
            <a href="#rag-architecture" className="hover:text-stone-100 transition-colors">RAG & Security</a>
            <a href="#scenarios" className="hover:text-stone-100 transition-colors">Human Scenarios</a>
          </div>

          <div className="flex items-center gap-2.5 sm:gap-3">
            <button
              onClick={toggleTheme}
              type="button"
              className="p-2 rounded-xl border border-stone-800 bg-stone-900 text-stone-300 hover:text-white hover:border-stone-700 transition-all flex items-center gap-1.5 text-xs font-medium shadow-sm"
              title={isDark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
            >
              {isDark ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-brand-400" />}
            </button>

            <button
              onClick={() => navigate('/login')}
              className="text-xs font-bold text-stone-300 hover:text-white px-3 py-1.5 transition-colors"
            >
              Sign In
            </button>
            <button
              onClick={() => navigate('/register')}
              className="px-4 py-2 rounded-lg bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm transition-all"
            >
              Get Started
            </button>
          </div>
        </div>
      </nav>

      {/* 1. HERO SECTION */}
      <section className="pt-16 pb-20 px-4 sm:px-8 max-w-7xl mx-auto">
        <div className="text-center max-w-3xl mx-auto space-y-6">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-brand-500/10 border border-brand-500/30 text-brand-300 text-xs font-semibold">
            <Sparkles className="w-3.5 h-3.5 text-brand-400" />
            <span>Agentic AI & RAG Career Optimization</span>
          </div>

          <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-white leading-[1.15]">
            Your AI Career Agent, <br className="hidden sm:inline" />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-brand-400 to-teal-300">
              Working Beyond Job Search.
            </span>
          </h1>

          <p className="text-sm sm:text-base text-stone-400 leading-relaxed max-w-2xl mx-auto font-normal">
            CareerPilot discovers genuine opportunities, computes transparent match breakdowns, identifies critical skill gaps, drafts grounded cover letters, and organizes your end-to-end career pipeline.
          </p>

          <div className="flex flex-wrap items-center justify-center gap-3 pt-2">
            <button
              onClick={() => navigate('/register')}
              className="px-6 py-3 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs sm:text-sm shadow-card flex items-center gap-2 transition-all group"
            >
              <span>Launch Your Career Workspace</span>
              <ArrowRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
            </button>

            <button
              onClick={() => navigate('/login')}
              className="px-6 py-3 rounded-xl bg-stone-900 hover:bg-stone-800 text-stone-200 font-bold text-xs sm:text-sm border border-stone-800 flex items-center gap-2 transition-colors"
            >
              <Play className="w-3.5 h-3.5 text-brand-400 fill-current" />
              <span>Explore Demo Candidate</span>
            </button>
          </div>
        </div>

        {/* Realistic Hero Visual & Live Product Preview */}
        <div className="mt-14 relative rounded-3xl border border-stone-800 overflow-hidden bg-stone-950 shadow-float">
          <div className="grid grid-cols-1 lg:grid-cols-12 items-stretch">
            {/* Left: Realistic Visual Workspace Photo */}
            <div className="lg:col-span-6 relative min-h-[340px] lg:min-h-[460px] overflow-hidden">
              <img
                src="/assets/images/hero_workspace.jpg"
                alt="Professional engineer using CareerPilot intelligent workspace"
                className="absolute inset-0 w-full h-full object-cover"
                loading="eager"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-stone-950 via-transparent to-transparent lg:bg-gradient-to-r lg:from-transparent lg:to-stone-950"></div>
            </div>

            {/* Right: Realistic Career Dashboard Live Preview */}
            <div className="lg:col-span-6 p-6 sm:p-8 bg-stone-950 flex flex-col justify-between space-y-6">
              <div className="flex items-center justify-between border-b border-stone-800 pb-4">
                <div>
                  <span className="text-[10px] uppercase font-bold text-stone-500 tracking-wider">Active Workspace</span>
                  <h3 className="text-base font-bold text-white">Alex Rivera — Lead Python Engineer</h3>
                </div>
                <ScoreBadge score={92} size="lg" />
              </div>

              {/* Top Decision Matrix Mockup */}
              <div className="p-4 rounded-xl bg-stone-900/80 border border-stone-800 space-y-2.5">
                <div className="flex justify-between items-center">
                  <span className="text-xs font-bold text-white">Target Job Fit: NexusScale AI</span>
                  <PriorityBadge priority="HIGH PRIORITY" />
                </div>
                <p className="text-xs text-stone-300 leading-relaxed">
                  "Strong 92% match. Core Python, Django & REST competencies exceed requirements. 1 critical skill gap (AWS) identified with an 8h learning roadmap."
                </p>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  <SkillPill name="Python" isMatched={true} />
                  <SkillPill name="Django" isMatched={true} />
                  <SkillPill name="MongoDB" isMatched={true} />
                  <SkillPill name="AWS" isMissing={true} />
                </div>
              </div>

              {/* Three Quick Questions Preview */}
              <div className="grid grid-cols-3 gap-2 text-center text-xs">
                <div className="p-3 rounded-lg bg-stone-900 border border-stone-800/80">
                  <span className="text-[10px] text-stone-400 uppercase font-bold block">Can I Apply?</span>
                  <span className="font-extrabold text-emerald-400 block mt-0.5">Eligible</span>
                </div>
                <div className="p-3 rounded-lg bg-stone-900 border border-stone-800/80">
                  <span className="text-[10px] text-stone-400 uppercase font-bold block">Should I Apply?</span>
                  <span className="font-extrabold text-brand-400 block mt-0.5">Recommended</span>
                </div>
                <div className="p-3 rounded-lg bg-stone-900 border border-stone-800/80">
                  <span className="text-[10px] text-stone-400 uppercase font-bold block">Action Plan</span>
                  <span className="font-extrabold text-teal-400 block mt-0.5">8h AWS Plan</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 2. HOW CAREERPILOT WORKS (Visual Workflow) */}
      <section id="how-it-works" className="py-20 px-4 sm:px-8 border-t border-stone-800/80 max-w-7xl mx-auto">
        <div className="text-center max-w-2xl mx-auto space-y-3 mb-12">
          <span className="text-xs font-bold uppercase tracking-wider text-brand-400">Agentic Architecture</span>
          <h2 className="text-2xl sm:text-4xl font-extrabold text-white">How CareerPilot Works</h2>
          <p className="text-xs sm:text-sm text-stone-400">
            A controlled multi-agent graph with user-isolated RAG retrieval and deterministic explainability.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
          {workflowSteps.map((s, idx) => (
            <div
              key={idx}
              className={`p-5 rounded-2xl border transition-all ${
                activeWorkflowTab === idx
                  ? 'bg-stone-900 border-brand-500/40 shadow-sm'
                  : 'bg-stone-950/60 border-stone-800/80 hover:border-stone-700'
              }`}
              onClick={() => setActiveWorkflowTab(idx)}
            >
              <span className="w-6 h-6 rounded-md bg-stone-800 text-brand-300 flex items-center justify-center font-bold text-xs mb-3">
                {idx + 1}
              </span>
              <h3 className="text-xs font-bold text-white">{s.title}</h3>
              <p className="text-[11px] text-stone-400 mt-1.5 leading-relaxed">{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* 3. DETERMINISTIC MATCHING SECTION */}
      <section id="matching-system" className="py-20 px-4 sm:px-8 border-t border-stone-800/80 bg-stone-950/40">
        <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-6 space-y-6">
            <span className="text-xs font-bold uppercase tracking-wider text-brand-400">Explainable AI Engine</span>
            <h2 className="text-2xl sm:text-4xl font-extrabold text-white">
              Transparent 6-Factor Compatibility Scoring
            </h2>
            <p className="text-xs sm:text-sm text-stone-300 leading-relaxed">
              Never wonder why an algorithm recommended a position. CareerPilot uses a deterministic mathematical formula combined with vector semantic search:
            </p>

            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 pt-2">
              {[
                { name: 'Skill Overlap', weight: '40%' },
                { name: 'Experience Match', weight: '20%' },
                { name: 'Role Title Fit', weight: '15%' },
                { name: 'Location & Remote', weight: '10%' },
                { name: 'Salary Alignment', weight: '10%' },
                { name: 'Semantic Embedding', weight: '5%' },
              ].map((f, i) => (
                <div key={i} className="p-3 rounded-xl bg-stone-900 border border-stone-800">
                  <span className="text-[10px] uppercase font-bold text-stone-500 block">{f.weight}</span>
                  <span className="text-xs font-bold text-white mt-0.5 block">{f.name}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="lg:col-span-6 p-6 sm:p-8 rounded-3xl bg-stone-900/90 border border-stone-800 space-y-4">
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <Zap className="w-4 h-4 text-brand-400" />
              The Three Core Career Questions
            </h3>

            <div className="space-y-3">
              <div className="p-4 rounded-xl bg-stone-950 border border-stone-800 text-xs">
                <span className="font-bold text-emerald-400 uppercase tracking-wider text-[10px] block mb-1">Question 1</span>
                <span className="font-bold text-white">Can I Apply?</span>
                <p className="text-stone-400 mt-1 text-[11px]">Evaluates strict hard requirements, required credentials, and years of experience.</p>
              </div>

              <div className="p-4 rounded-xl bg-stone-950 border border-stone-800 text-xs">
                <span className="font-bold text-brand-400 uppercase tracking-wider text-[10px] block mb-1">Question 2</span>
                <span className="font-bold text-white">Should I Apply?</span>
                <p className="text-stone-400 mt-1 text-[11px]">Computes strategic value, compensation alignment, and career trajectory fit.</p>
              </div>

              <div className="p-4 rounded-xl bg-stone-950 border border-stone-800 text-xs">
                <span className="font-bold text-teal-400 uppercase tracking-wider text-[10px] block mb-1">Question 3</span>
                <span className="font-bold text-white">How Can I Improve?</span>
                <p className="text-stone-400 mt-1 text-[11px]">Generates targeted ATS keywords, tailored cover letters, and estimated learning roadmaps.</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 4. HUMAN SCENARIOS SECTION */}
      <section id="scenarios" className="py-20 px-4 sm:px-8 border-t border-stone-800/80 max-w-7xl mx-auto">
        <div className="text-center max-w-2xl mx-auto space-y-3 mb-12">
          <span className="text-xs font-bold uppercase tracking-wider text-brand-400">Human-Centered AI</span>
          <h2 className="text-2xl sm:text-4xl font-extrabold text-white">Built for Realistic Career Milestones</h2>
          <p className="text-xs sm:text-sm text-stone-400">
            From technical interview preparation to multi-resume version optimization.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-center">
          <div className="space-y-4">
            <div className="p-5 rounded-2xl bg-stone-900 border border-stone-800 space-y-2">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Target className="w-4 h-4 text-brand-400" />
                1. Discover & Prioritize
              </h3>
              <p className="text-xs text-stone-400 leading-relaxed">
                Filter through active market jobs and focus only on opportunities where your verified technical skills give you a competitive edge.
              </p>
            </div>

            <div className="p-5 rounded-2xl bg-stone-900 border border-stone-800 space-y-2">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <FileText className="w-4 h-4 text-teal-400" />
                2. Optimize & Tailor
              </h3>
              <p className="text-xs text-stone-400 leading-relaxed">
                Generate ATS keyword recommendations and tailored cover letters grounded strictly in your genuine work history without hallucinations.
              </p>
            </div>

            <div className="p-5 rounded-2xl bg-stone-900 border border-stone-800 space-y-2">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <MessageSquare className="w-4 h-4 text-emerald-400" />
                3. Prepare & Succeed
              </h3>
              <p className="text-xs text-stone-400 leading-relaxed">
                Practice role-specific architecture questions and STAR behavioral frameworks with an interactive readiness tracker.
              </p>
            </div>
          </div>

          <div className="relative rounded-3xl border border-stone-800 overflow-hidden shadow-float min-h-[380px]">
            <img
              src="/assets/images/interview_prep.jpg"
              alt="Candidate preparing for an engineering interview using CareerPilot"
              className="absolute inset-0 w-full h-full object-cover"
              loading="lazy"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-stone-950 via-transparent to-transparent"></div>
            <div className="absolute bottom-6 left-6 right-6 p-4 rounded-xl bg-stone-950/80 backdrop-blur-md border border-stone-800 text-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-brand-300 block">Interview Kit</span>
              <p className="text-stone-200 mt-0.5 font-medium">Interactive STAR scenario & technical architecture flashcards customized for your target company.</p>
            </div>
          </div>
        </div>
      </section>

      {/* 5. SECURITY & RAG ISOLATION */}
      <section id="rag-architecture" className="py-16 px-4 sm:px-8 border-t border-stone-800/80 bg-stone-950/40">
        <div className="max-w-4xl mx-auto text-center space-y-6">
          <div className="w-12 h-12 rounded-xl bg-brand-500/10 border border-brand-500/20 flex items-center justify-center text-brand-400 mx-auto">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-white">Enterprise-Grade User Isolation & Privacy</h2>
          <p className="text-xs sm:text-sm text-stone-400 max-w-2xl mx-auto leading-relaxed">
            Every vector search query and document retrieval in MongoDB Atlas is strictly isolated by your authenticated user ID. Your resumes, private notes, and chat conversations are never leaked or mixed.
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-4 text-left">
            <div className="p-4 rounded-xl bg-stone-900 border border-stone-800 text-xs">
              <span className="font-bold text-white block mb-1">Atlas Vector Search</span>
              <p className="text-stone-400 text-[11px]">Native $vectorSearch pipelines with user-filtered indexing.</p>
            </div>
            <div className="p-4 rounded-xl bg-stone-900 border border-stone-800 text-xs">
              <span className="font-bold text-white block mb-1">Zero Hallucination</span>
              <p className="text-stone-400 text-[11px]">Strict grounding against your verified skills and resume chunks.</p>
            </div>
            <div className="p-4 rounded-xl bg-stone-900 border border-stone-800 text-xs">
              <span className="font-bold text-white block mb-1">JWT Bearer Security</span>
              <p className="text-stone-400 text-[11px]">Bcrypt salted hashing and stateless cryptographic token verification.</p>
            </div>
          </div>
        </div>
      </section>

      {/* 6. FINAL CTA & FOOTER */}
      <section className="py-20 px-4 sm:px-8 border-t border-stone-800/80 text-center max-w-4xl mx-auto space-y-6">
        <h2 className="text-3xl sm:text-4xl font-extrabold text-white">Take Control of Your Career Trajectory</h2>
        <p className="text-xs sm:text-sm text-stone-400 max-w-xl mx-auto">
          Start exploring high-compatibility opportunities, optimizing your ATS materials, and practicing role-specific interviews.
        </p>

        <button
          onClick={() => navigate('/register')}
          className="px-8 py-3.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs sm:text-sm shadow-card inline-flex items-center gap-2"
        >
          <span>Get Started Free</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </section>

      <footer className="border-t border-stone-800/80 bg-stone-950 py-8 px-4 sm:px-8 text-xs text-stone-500">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row justify-between items-center gap-4">
          <div className="flex items-center gap-2">
            <span className="font-bold text-stone-300">CareerPilot</span>
            <span>• Agentic AI Job Search & Career Optimization Platform</span>
          </div>
          <div>
            <span>© 2026 CareerPilot. All rights reserved.</span>
          </div>
        </div>
      </footer>
    </div>
  );
};
