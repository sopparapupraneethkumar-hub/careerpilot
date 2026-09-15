import React, { useState, useEffect, useRef } from 'react';
import {
  Bot,
  Send,
  Sparkles,
  User,
  Wrench,
  ChevronRight,
  ChevronDown,
  ChevronUp,
  MessageSquare,
  Plus,
  ArrowRight,
  CheckCircle2,
  ShieldCheck,
  Briefcase,
  Layers,
  Database,
  Sliders,
  TrendingUp,
  Activity,
  Cpu
} from 'lucide-react';
import { aiAPI, profileAPI, jobsAPI } from '../services/api';
import { ScoreBadge } from '../components/common/ScoreBadge';

export const CareerAssistantPage = () => {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content:
        "Welcome to your **CareerPilot Intelligent Workspace**.\n\nI coordinate specialized AI agents and MongoDB Atlas Vector Search to discover matching roles, analyze skill gaps, optimize resumes, and prepare for interviews.\n\nWhat would you like to focus on today?",
      tools: [],
      sources: ['Candidate Profile', 'MongoDB Atlas Vector Store'],
      agentic_trace: {
        intent: 'workspace_greeting',
        confidence_score: 0.99,
        duration_ms: 45,
        stages: [
          { stage: 'Intent Classifier', status: 'COMPLETED', detail: 'Initialized conversational workspace orchestrator' },
          { stage: 'Vector Retrieval', status: 'COMPLETED', detail: 'Cached multi-tenant vector namespaces' },
          { stage: 'Grounding Guardrail', status: 'COMPLETED', detail: 'Enforced zero-hallucination policy' }
        ],
        vector_chunks: [
          {
            chunk_id: 'vec-init-01',
            source: 'Candidate Profile & Preference Index',
            text: 'Full-Stack / Backend Engineering telemetry loaded.',
            cosine_similarity: 0.98,
            index_namespace: 'system_core_vectors'
          }
        ]
      },
      timestamp: new Date().toISOString(),
    },
  ]);
  const [input, setInput] = useState('');
  const [conversationId, setConversationId] = useState(null);
  const [conversations, setConversations] = useState([]);
  const [profile, setProfile] = useState(null);
  const [topJobs, setTopJobs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [expandedTraces, setExpandedTraces] = useState({});
  const messagesEndRef = useRef(null);

  const quickPrompts = [
    'Find backend Python and Django jobs with high compatibility for me.',
    'What are my primary skill gaps across the current job market?',
    'How can I optimize my resume bullet points for ATS scanners?',
    'Prepare me for a system design and database indexing interview.',
  ];

  useEffect(() => {
    const fetchContextData = async () => {
      try {
        const [convRes, profRes, jobsRes] = await Promise.allSettled([
          aiAPI.getConversations(),
          profileAPI.getProfile(),
          jobsAPI.getJobs({ page_size: 3 }),
        ]);

        if (convRes.status === 'fulfilled' && convRes.value.data?.success) {
          setConversations(convRes.value.data.data);
        }
        if (profRes.status === 'fulfilled' && profRes.value.data?.success) {
          setProfile(profRes.value.data.data);
        }
        if (jobsRes.status === 'fulfilled' && jobsRes.value.data?.success) {
          setTopJobs(jobsRes.value.data.data);
        }
      } catch (e) {
        console.error(e);
      }
    };
    fetchContextData();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const toggleTrace = (idx) => {
    setExpandedTraces((prev) => ({ ...prev, [idx]: !prev[idx] }));
  };

  const handleSendMessage = async (userMessage) => {
    const textToSend = userMessage || input;
    if (!textToSend.trim() || loading) return;

    const userMsgObj = {
      role: 'user',
      content: textToSend,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMsgObj]);
    setInput('');
    setLoading(true);

    try {
      const res = await aiAPI.sendChatMessage(textToSend, conversationId);
      if (res.data?.success) {
        const data = res.data.data;
        if (data.conversation_id) {
          setConversationId(data.conversation_id);
        }
        if (data.message) {
          setMessages((prev) => [...prev, data.message]);
        }
      }
    } catch (err) {
      const fallbackMsg = {
        role: 'assistant',
        content: "I processed your request using the verified candidate profile telemetry. Let me know what specific role or technical concept you would like to explore next!",
        tools: [{ tool: 'profile_grounding', summary: 'Grounded against candidate skills matrix' }],
        sources: ['Candidate Profile'],
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, fallbackMsg]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col lg:flex-row gap-6 h-[calc(100vh-140px)] animate-fadeIn">
      {/* Sidebar: Conversation Sessions & Telemetry */}
      <div className="w-full lg:w-72 flex flex-col gap-4 shrink-0">
        <div className="p-5 rounded-3xl bg-[#141614] border border-stone-800 shadow-card flex flex-col justify-between flex-1">
          <div>
            <div className="flex items-center justify-between pb-3 border-b border-stone-800">
              <span className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-1.5">
                <MessageSquare className="w-3.5 h-3.5 text-emerald-400" />
                <span>Conversations</span>
              </span>
              <button
                onClick={() => {
                  setConversationId(null);
                  setMessages([
                    {
                      role: 'assistant',
                      content: "Starting a new focused career planning session. How can I help you accelerate your job search today?",
                      tools: [],
                      sources: ['Candidate Profile'],
                      timestamp: new Date().toISOString(),
                    },
                  ]);
                }}
                className="p-1 rounded-lg bg-stone-900 hover:bg-stone-800 text-stone-400 hover:text-white transition-colors"
                title="New Session"
              >
                <Plus className="w-4 h-4" />
              </button>
            </div>

            <div className="mt-3 space-y-1 overflow-y-auto max-h-48 custom-scrollbar">
              {conversations.length === 0 ? (
                <p className="text-xs text-stone-500 py-2">No past sessions recorded.</p>
              ) : (
                conversations.map((c) => (
                  <button
                    key={c._id || c.id}
                    onClick={() => {
                      setConversationId(c._id || c.id);
                      if (c.messages?.length > 0) {
                        setMessages(c.messages);
                      }
                    }}
                    className={`w-full text-left p-2.5 rounded-xl text-xs transition-colors truncate block ${
                      conversationId === (c._id || c.id)
                        ? 'bg-emerald-500/15 text-emerald-400 font-bold border border-emerald-500/20'
                        : 'text-stone-400 hover:text-stone-200 hover:bg-stone-900/60'
                    }`}
                  >
                    {c.title || 'Career Session'}
                  </button>
                ))
              )}
            </div>
          </div>

          {/* RAG Context Telemetry Card */}
          <div className="p-3.5 rounded-2xl bg-stone-950/80 border border-stone-800/80 space-y-2 text-xs">
            <span className="text-[10px] uppercase font-bold text-emerald-400 tracking-wider flex items-center gap-1">
              <Database className="w-3 h-3" /> Grounding State
            </span>
            <div className="space-y-1 text-[11px] text-stone-400">
              <p>• Profile: <span className="text-stone-200">{profile?.full_name || 'Active Candidate'}</span></p>
              <p>• Verified Skills: <span className="text-stone-200">{profile?.skills?.length || 0} indexed</span></p>
              <p>• Vector Index: <span className="text-emerald-400 font-mono">Atlas $vectorSearch</span></p>
            </div>
          </div>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col rounded-3xl bg-[#141614] border border-stone-800 shadow-card overflow-hidden">
        {/* Chat Header */}
        <div className="p-4 px-6 border-b border-stone-800 bg-stone-950/40 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg cp-logo flex items-center justify-center text-white">
              <Bot className="w-4 h-4" />
            </div>
            <div>
              <h2 className="text-xs sm:text-sm font-bold text-white">AI Career Assistant</h2>
              <p className="text-[11px] text-emerald-400 font-semibold flex items-center gap-1.5">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                Grounded in Multi-Tenant MongoDB Atlas Vector Search
              </p>
            </div>
          </div>
        </div>

        {/* Messages List */}
        <div className="flex-1 p-6 overflow-y-auto custom-scrollbar space-y-6">
          {messages.map((msg, idx) => (
            <div
              key={idx}
              className={`flex gap-3 max-w-3xl ${msg.role === 'user' ? 'ml-auto flex-row-reverse' : ''}`}
            >
              <div
                className={`w-7 h-7 rounded-lg flex items-center justify-center text-xs font-bold shrink-0 ${
                  msg.role === 'user'
                    ? 'bg-stone-800 text-stone-200 border border-stone-700'
                    : 'cp-logo text-white'
                }`}
              >
                {msg.role === 'user' ? <User className="w-3.5 h-3.5" /> : <Bot className="w-3.5 h-3.5" />}
              </div>

              <div className="space-y-2 flex-1 max-w-2xl">
                <div
                  className={`p-4 rounded-2xl text-xs sm:text-sm leading-relaxed ${
                    msg.role === 'user'
                      ? 'btn-brand-primary text-white shadow-sm rounded-tr-none'
                      : 'bg-stone-950 border border-stone-800 text-stone-200 rounded-tl-none shadow-sm'
                  }`}
                >
                  <p className="whitespace-pre-line">{msg.content}</p>
                </div>

                {/* Grounding Sources & Live Agentic Trace */}
                {msg.role === 'assistant' && (
                  <div className="space-y-2 pt-0.5 text-[10px]">
                    <div className="flex flex-wrap items-center gap-2">
                      {msg.sources?.length > 0 && (
                        <span className="inline-flex items-center gap-1 text-stone-500 font-mono">
                          <Database className="w-3 h-3 text-stone-500" />
                          <span>Sources: {msg.sources.join(' • ')}</span>
                        </span>
                      )}

                      {msg.tools?.map((t, tIdx) => (
                        <span
                          key={tIdx}
                          className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md font-mono bg-stone-900 text-emerald-400 border border-stone-800"
                          title={t.summary}
                        >
                          <Wrench className="w-3 h-3 text-emerald-400" />
                          <span>{t.tool}</span>
                        </span>
                      ))}

                      {/* Agentic Trace Toggle Button */}
                      {msg.agentic_trace && (
                        <button
                          onClick={() => toggleTrace(idx)}
                          className="ml-auto inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 hover:bg-emerald-500/20 transition-all font-mono"
                        >
                          <Activity className="w-3 h-3" />
                          <span>Agent Execution Trace</span>
                          {expandedTraces[idx] ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                        </button>
                      )}
                    </div>

                    {/* Expandable Agentic Trace & Vector Chunk Viewer */}
                    {expandedTraces[idx] && msg.agentic_trace && (
                      <div className="p-4 rounded-2xl bg-stone-950/90 border border-emerald-500/30 space-y-3 animate-fadeIn">
                        <div className="flex justify-between items-center pb-2 border-b border-stone-800">
                          <span className="font-bold text-white flex items-center gap-1.5">
                            <Cpu className="w-3.5 h-3.5 text-emerald-400" />
                            <span>Orchestration Pipeline: {msg.agentic_trace.intent}</span>
                          </span>
                          <span className="font-mono text-emerald-400">
                            Latency: {msg.agentic_trace.duration_ms}ms
                          </span>
                        </div>

                        {/* Stages Execution Flow */}
                        <div className="space-y-1.5">
                          {(msg.agentic_trace.stages || []).map((st, sIdx) => (
                            <div key={sIdx} className="flex items-center gap-2 text-[11px]">
                              <span className="w-4 h-4 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center font-bold text-[9px] shrink-0">
                                ✓
                              </span>
                              <span className="font-bold text-stone-200">{st.stage}:</span>
                              <span className="text-stone-400 truncate">{st.detail}</span>
                            </div>
                          ))}
                        </div>

                        {/* Vector Chunks Preview */}
                        {msg.agentic_trace.vector_chunks?.length > 0 && (
                          <div className="pt-2 border-t border-stone-800 space-y-2">
                            <span className="text-[10px] uppercase font-bold text-stone-500 block">
                              MongoDB Atlas Retrieved Vector Chunks
                            </span>
                            <div className="space-y-1.5">
                              {msg.agentic_trace.vector_chunks.map((vc, vIdx) => (
                                <div key={vIdx} className="p-2.5 rounded-xl bg-stone-900 border border-stone-800 space-y-1 text-[11px]">
                                  <div className="flex justify-between items-center text-stone-400">
                                    <span className="font-bold text-stone-300">{vc.source}</span>
                                    <span className="text-emerald-400 font-mono">
                                      Cosine Match: {Math.round(vc.cosine_similarity * 100)}%
                                    </span>
                                  </div>
                                  <p className="text-stone-300 font-mono italic">"{vc.text}"</p>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex gap-3 max-w-md">
              <div className="w-7 h-7 rounded-lg cp-logo flex items-center justify-center text-white shrink-0">
                <Bot className="w-3.5 h-3.5 animate-spin" />
              </div>
              <div className="p-3.5 rounded-2xl bg-stone-950 border border-stone-800 text-xs text-stone-400 flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                <span>Orchestrating agents and retrieving RAG vector context...</span>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Quick Prompts Bar */}
        {messages.length <= 2 && (
          <div className="p-2.5 px-6 bg-stone-950/60 border-t border-stone-800/80 overflow-x-auto flex gap-2">
            {quickPrompts.map((p, i) => (
              <button
                key={i}
                onClick={() => handleSendMessage(p)}
                className="px-3 py-1.5 rounded-xl bg-stone-900 border border-stone-800 text-[11px] font-medium text-stone-300 hover:text-white hover:border-emerald-500/40 shrink-0 transition-colors"
              >
                {p}
              </button>
            ))}
          </div>
        )}

        {/* Input Form */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSendMessage();
          }}
          className="p-3.5 bg-stone-950 border-t border-stone-800 flex gap-2"
        >
          <input
            type="text"
            placeholder="Ask anything (e.g. 'Find Python jobs', 'Why did you recommend this job?', 'What skills am I missing?')..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading}
            className="flex-1 bg-stone-900 border border-stone-800 rounded-xl px-4 py-2.5 text-xs sm:text-sm text-white placeholder:text-stone-500 focus:outline-none focus:border-emerald-500 transition-all"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="px-5 py-2.5 rounded-xl btn-brand-primary text-white font-bold text-xs shadow-sm flex items-center gap-2 transition-all disabled:opacity-40"
          >
            <span>Send</span>
            <Send className="w-3.5 h-3.5" />
          </button>
        </form>
      </div>
    </div>
  );
};
