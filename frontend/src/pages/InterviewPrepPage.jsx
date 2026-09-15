import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  MessageSquare,
  ChevronLeft,
  ChevronDown,
  ChevronUp,
  Sparkles,
  BookOpen,
  CheckCircle2,
  HelpCircle,
  FolderGit2,
  Award,
  Zap,
  Check,
  Bot,
  Send,
  Sliders,
  TrendingUp,
  RotateCcw,
  Target
} from 'lucide-react';
import { interviewsAPI, aiAPI } from '../services/api';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';

export const InterviewPrepPage = () => {
  const { jobId } = useParams();
  const navigate = useNavigate();

  const [prep, setPrep] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('simulator'); // 'simulator' | 'guide'
  const [expandedTechIdx, setExpandedTechIdx] = useState(0);
  const [practicedIndexes, setPracticedIndexes] = useState([]);

  // Mock Simulator State
  const [selectedQuestion, setSelectedQuestion] = useState('');
  const [userAnswer, setUserAnswer] = useState('');
  const [evaluating, setEvaluating] = useState(false);
  const [evaluationResult, setEvaluationResult] = useState(null);

  useEffect(() => {
    const fetchPrep = async () => {
      try {
        const res = await interviewsAPI.getInterviewPrep(jobId);
        if (res.data?.success) {
          const data = res.data.data;
          setPrep(data);
          setPracticedIndexes(data.practiced_indexes || []);
          if (data.technical_questions?.length > 0) {
            setSelectedQuestion(data.technical_questions[0].question);
          }
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    fetchPrep();
  }, [jobId]);

  const handleTogglePractice = async (idx) => {
    const isPracticed = practicedIndexes.includes(idx);
    const updated = isPracticed
      ? practicedIndexes.filter((i) => i !== idx)
      : [...practicedIndexes, idx];

    setPracticedIndexes(updated);
    const totalCount = (prep?.technical_questions || []).length + (prep?.behavioral_questions || []).length;
    try {
      await interviewsAPI.updatePracticeProgress(jobId, updated, totalCount);
    } catch (err) {
      console.error(err);
    }
  };

  const handleEvaluateAnswer = async (e) => {
    e.preventDefault();
    if (!userAnswer.trim() || evaluating) return;

    setEvaluating(true);
    setEvaluationResult(null);

    try {
      const res = await aiAPI.evaluateMockInterview({
        job_id: jobId,
        question: selectedQuestion,
        answer: userAnswer,
        question_type: 'technical',
      });

      if (res.data?.success) {
        setEvaluationResult(res.data.data);
      }
    } catch (err) {
      console.error('Mock interview evaluation error:', err);
    } finally {
      setEvaluating(false);
    }
  };

  if (loading) return <LoadingSkeleton type="cards" count={3} />;
  if (!prep) return <div className="p-8 text-center text-stone-400">Interview preparation kit not found.</div>;

  const totalQuestions = (prep.technical_questions || []).length + (prep.behavioral_questions || []).length;
  const readinessPct = totalQuestions > 0 ? Math.round((practicedIndexes.length / totalQuestions) * 100) : 0;

  return (
    <div className="space-y-8 animate-fadeIn max-w-5xl mx-auto">
      <button
        onClick={() => navigate(-1)}
        className="inline-flex items-center gap-1.5 text-xs font-semibold text-stone-400 hover:text-white transition-colors"
      >
        <ChevronLeft className="w-4 h-4" /> Back to Job Details
      </button>

      {/* Header & Readiness Gauge */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card space-y-4">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <div>
            <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-md bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-bold mb-2">
              <Sparkles className="w-3.5 h-3.5" />
              <span>Grounded Interview Preparation Kit & Live Simulator</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white">
              Interview Prep for {prep.job?.title || 'Engineer'}
            </h1>
            <p className="text-xs sm:text-sm text-stone-400 mt-1">
              Customized technical concepts, live AI mock evaluation, and STAR behavioral responses for {prep.job?.company || 'Employer'}.
            </p>
          </div>

          <div className="p-4 rounded-2xl bg-stone-900 border border-stone-800 flex items-center gap-4 shrink-0">
            <div>
              <span className="text-[10px] uppercase font-bold text-stone-500 block">Interview Readiness</span>
              <span className="text-2xl font-black text-emerald-400 font-mono">{readinessPct}%</span>
            </div>
            <span className="text-xs text-stone-400 font-mono">
              {practicedIndexes.length} / {totalQuestions} practiced
            </span>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex items-center gap-3 pt-2 border-t border-stone-800">
          <button
            onClick={() => setActiveTab('simulator')}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition-all flex items-center gap-2 ${
              activeTab === 'simulator'
                ? 'btn-brand-primary text-white shadow-sm'
                : 'bg-stone-900 border border-stone-800 text-stone-400 hover:text-white'
            }`}
          >
            <Bot className="w-3.5 h-3.5" />
            <span>Interactive AI Mock Simulator</span>
          </button>

          <button
            onClick={() => setActiveTab('guide')}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition-all flex items-center gap-2 ${
              activeTab === 'guide'
                ? 'btn-brand-primary text-white shadow-sm'
                : 'bg-stone-900 border border-stone-800 text-stone-400 hover:text-white'
            }`}
          >
            <BookOpen className="w-3.5 h-3.5" />
            <span>Preparation Questions & Concepts ({totalQuestions})</span>
          </button>
        </div>
      </div>

      {/* VIEW 1: LIVE AI MOCK SIMULATOR */}
      {activeTab === 'simulator' && (
        <div className="space-y-6">
          <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-stone-800">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-xl cp-logo flex items-center justify-center text-white">
                  <Bot className="w-5 h-5" />
                </div>
                <div>
                  <h2 className="text-base font-bold text-white">AI Mock Interview Simulator</h2>
                  <p className="text-xs text-stone-400">
                    Submit your answers to receive instant multi-dimensional scoring and personalized feedback.
                  </p>
                </div>
              </div>
            </div>

            {/* Question Selector */}
            <div className="space-y-2">
              <label className="block text-xs font-bold text-stone-300">Select Practice Question</label>
              <select
                value={selectedQuestion}
                onChange={(e) => setSelectedQuestion(e.target.value)}
                className="w-full p-3 rounded-xl bg-stone-950 border border-stone-800 text-xs text-stone-200 focus:outline-none focus:border-emerald-500 font-medium"
              >
                {(prep.technical_questions || []).map((q, idx) => (
                  <option key={`tech-${idx}`} value={q.question}>
                    [Technical] {q.question}
                  </option>
                ))}
                {(prep.behavioral_questions || []).map((q, idx) => (
                  <option key={`beh-${idx}`} value={q.question}>
                    [STAR Behavioral] {q.question}
                  </option>
                ))}
                {(prep.project_deep_dive_questions || []).map((q, idx) => (
                  <option key={`proj-${idx}`} value={q.question}>
                    [Project Deep Dive] {q.question}
                  </option>
                ))}
              </select>
            </div>

            {/* Response Input */}
            <form onSubmit={handleEvaluateAnswer} className="space-y-4">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-xs font-bold text-stone-300">Your Structured Answer</label>
                  <span className="text-[11px] text-stone-500 font-mono">
                    {userAnswer.split(/\s+/).filter(Boolean).length} words
                  </span>
                </div>
                <textarea
                  required
                  rows={6}
                  value={userAnswer}
                  onChange={(e) => setUserAnswer(e.target.value)}
                  placeholder="Type your response here. For behavioral questions, structure with Situation, Task, Action, and Result. For technical questions, mention core architectural trade-offs, caching, indexing, or concurrency..."
                  className="w-full p-4 rounded-2xl bg-stone-950 border border-stone-800 text-xs sm:text-sm text-stone-200 placeholder-stone-600 focus:outline-none focus:border-emerald-500 font-mono transition-colors leading-relaxed"
                />
              </div>

              <div className="flex items-center justify-between">
                <button
                  type="button"
                  onClick={() => {
                    setUserAnswer(
                      "In my recent project, we encountered significant database bottlenecks under peak traffic. My responsibility was to optimize API throughput and eliminate latency spikes. I architected an asynchronous Celery task queue, integrated Redis caching with TTL invalidation, and optimized database indexing on our PostgreSQL tables. As a result, we reduced p99 response latency by 45% and scaled throughput to 50k requests per minute with 99.9% uptime."
                    );
                  }}
                  className="text-xs font-semibold text-emerald-400 hover:text-emerald-300 transition-colors"
                >
                  💡 Paste Example STAR Response
                </button>

                <button
                  type="submit"
                  disabled={evaluating || !userAnswer.trim()}
                  className="px-6 py-3 rounded-xl btn-brand-primary text-white font-bold text-xs shadow-sm flex items-center gap-2 transition-all disabled:opacity-40"
                >
                  {evaluating ? (
                    <>
                      <Sparkles className="w-4 h-4 animate-spin" />
                      <span>Evaluating with AI Agent...</span>
                    </>
                  ) : (
                    <>
                      <Send className="w-4 h-4" />
                      <span>Evaluate Response & Score</span>
                    </>
                  )}
                </button>
              </div>
            </form>

            {/* Evaluation Result Feedback Card */}
            {evaluationResult && (
              <div className="p-6 rounded-3xl bg-stone-950 border border-emerald-500/30 space-y-6 animate-fadeIn">
                <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-stone-800">
                  <div className="flex items-center gap-3">
                    <div className="w-12 h-12 rounded-2xl bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center font-black text-xl text-emerald-400 font-mono">
                      {evaluationResult.overall_score}
                    </div>
                    <div>
                      <span className="text-[10px] uppercase font-bold text-stone-500 block">Overall AI Evaluation</span>
                      <h3 className="text-sm font-bold text-white">{evaluationResult.feedback?.summary}</h3>
                    </div>
                  </div>

                  <span className="px-3 py-1 rounded-full text-xs font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                    Targeted for {evaluationResult.target_company}
                  </span>
                </div>

                {/* Score Breakdown Progress Bars */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
                  {Object.entries(evaluationResult.score_breakdown || {}).map(([key, val]) => (
                    <div key={key} className="p-3 rounded-xl bg-stone-900 border border-stone-800 space-y-1.5">
                      <div className="flex justify-between items-center text-[10px] font-bold text-stone-400 uppercase">
                        <span>{key.replace('_', ' ')}</span>
                        <span className="text-emerald-400 font-mono">{val}%</span>
                      </div>
                      <div className="w-full h-1.5 rounded-full bg-stone-800 overflow-hidden">
                        <div
                          className="h-full bg-gradient-to-r from-emerald-500 to-emerald-400 rounded-full transition-all"
                          style={{ width: `${val}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>

                {/* Feedback Strengths & Improvements */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="p-4 rounded-2xl bg-stone-900/60 border border-emerald-500/20 space-y-2">
                    <span className="text-xs font-bold text-emerald-400 flex items-center gap-1.5">
                      <CheckCircle2 className="w-4 h-4" /> Strong Elements
                    </span>
                    <ul className="space-y-1.5 text-xs text-stone-300">
                      {evaluationResult.feedback?.strengths?.map((s, idx) => (
                        <li key={idx} className="flex items-start gap-2">
                          <span className="text-emerald-400">•</span>
                          <span>{s}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div className="p-4 rounded-2xl bg-stone-900/60 border border-amber-500/20 space-y-2">
                    <span className="text-xs font-bold text-amber-400 flex items-center gap-1.5">
                      <TrendingUp className="w-4 h-4" /> Actionable Improvements
                    </span>
                    <ul className="space-y-1.5 text-xs text-stone-300">
                      {evaluationResult.feedback?.areas_to_improve?.map((imp, idx) => (
                        <li key={idx} className="flex items-start gap-2">
                          <span className="text-amber-400">•</span>
                          <span>{imp}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>

                {/* Exemplar Model Answer */}
                <div className="p-4 rounded-2xl bg-emerald-950/20 border border-emerald-500/30 space-y-2">
                  <span className="text-xs font-bold text-emerald-400 flex items-center gap-1.5">
                    <Sparkles className="w-4 h-4" /> Exemplar Model Answer
                  </span>
                  <p className="text-xs text-stone-200 leading-relaxed font-mono">
                    "{evaluationResult.feedback?.exemplar_answer}"
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* VIEW 2: CURATED QUESTIONS & STUDY KIT */}
      {activeTab === 'guide' && (
        <div className="space-y-6">
          {/* Priorities & Roadmap */}
          <div className="p-6 rounded-3xl bg-[#141614] border border-stone-800 shadow-card space-y-3">
            <h2 className="text-sm font-bold text-white flex items-center gap-2">
              <Zap className="w-4 h-4 text-amber-400" />
              <span>Recommended Preparation Priorities</span>
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3 pt-2">
              {(prep.preparation_priorities || []).map((p, idx) => (
                <div key={idx} className="p-3.5 rounded-xl bg-stone-900/60 border border-stone-800 text-xs text-stone-300 flex items-start gap-2.5">
                  <span className="w-5 h-5 rounded-md bg-amber-500/10 border border-amber-500/30 text-amber-400 flex items-center justify-center font-mono font-bold text-[11px] shrink-0">
                    {idx + 1}
                  </span>
                  <p className="leading-relaxed">{p}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Technical Questions */}
          <div className="p-6 rounded-3xl bg-[#141614] border border-stone-800 shadow-card space-y-4">
            <h2 className="text-sm font-bold text-white flex items-center gap-2">
              <HelpCircle className="w-4 h-4 text-emerald-400" />
              <span>Technical & System Concepts</span>
            </h2>

            <div className="space-y-3">
              {(prep.technical_questions || []).map((q, idx) => (
                <div
                  key={idx}
                  className="rounded-2xl bg-stone-900/40 border border-stone-800 overflow-hidden transition-all"
                >
                  <div
                    onClick={() => setExpandedTechIdx(expandedTechIdx === idx ? -1 : idx)}
                    className="p-4 flex items-center justify-between cursor-pointer hover:bg-stone-900/80 transition-colors"
                  >
                    <div className="flex items-center gap-3 pr-4">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleTogglePractice(idx);
                        }}
                        className={`w-6 h-6 rounded-lg flex items-center justify-center transition-all ${
                          practicedIndexes.includes(idx)
                            ? 'bg-emerald-500 text-white'
                            : 'border border-stone-700 text-transparent hover:border-emerald-500'
                        }`}
                        title="Mark as practiced"
                      >
                        <Check className="w-3.5 h-3.5" />
                      </button>

                      <div>
                        <span className="text-[10px] uppercase font-bold text-emerald-400 tracking-wider">
                          {q.concept}
                        </span>
                        <h3 className="text-xs sm:text-sm font-bold text-white mt-0.5">{q.question}</h3>
                      </div>
                    </div>

                    <div className="flex items-center gap-3 shrink-0">
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-stone-800 text-stone-400">
                        {q.difficulty}
                      </span>
                      {expandedTechIdx === idx ? (
                        <ChevronUp className="w-4 h-4 text-stone-400" />
                      ) : (
                        <ChevronDown className="w-4 h-4 text-stone-400" />
                      )}
                    </div>
                  </div>

                  {expandedTechIdx === idx && (
                    <div className="p-4 pt-0 border-t border-stone-800/60 bg-stone-950/40 text-xs space-y-2 mt-2">
                      <span className="text-[10px] uppercase font-bold text-stone-500 block pt-3">Exemplar Talking Points</span>
                      <p className="text-stone-300 leading-relaxed font-mono">{q.model_answer}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
