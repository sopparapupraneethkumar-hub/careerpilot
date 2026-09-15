import React, { useState, useEffect } from 'react';
import { Settings, ShieldCheck, Database, Key, CheckCircle2, Bot, Bell } from 'lucide-react';
import { aiAPI, authAPI } from '../services/api';
import { useAuth } from '../context/AuthContext';

export const SettingsPage = () => {
  const { user } = useAuth();
  const [logs, setLogs] = useState([]);
  const [loadingLogs, setLoadingLogs] = useState(true);

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const res = await aiAPI.getAuditLogs();
        if (res.data?.success) {
          setLogs(res.data.data);
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoadingLogs(false);
      }
    };
    fetchLogs();
  }, []);

  return (
    <div className="space-y-8 animate-fadeIn max-w-4xl mx-auto">
      {/* Header */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card">
        <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300 text-xs font-semibold mb-2">
          <Settings className="w-3.5 h-3.5" />
          <span>Platform Settings & Audit</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Security & AI Audit Telemetry</h1>
        <p className="text-xs sm:text-sm text-stone-400 mt-1">
          Inspect multi-tenant isolation tokens, vector search cluster settings, and agent activity history.
        </p>
      </div>

      {/* Account & Security Summary */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-6 shadow-card">
        <h2 className="text-base font-bold text-white flex items-center gap-2">
          <ShieldCheck className="w-5 h-5 text-brand-400" />
          Account & Security Status
        </h2>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
          <div className="p-4 rounded-2xl bg-stone-950 border border-stone-800 space-y-1">
            <span className="text-[10px] uppercase font-bold text-stone-500 block">Authenticated User</span>
            <span className="font-bold text-white block">{user?.name}</span>
            <span className="text-stone-400 block text-[11px]">{user?.email}</span>
          </div>

          <div className="p-4 rounded-2xl bg-stone-950 border border-stone-800 space-y-1">
            <span className="text-[10px] uppercase font-bold text-stone-500 block">User ID / Tenant Key</span>
            <span className="font-mono text-brand-300 block text-[11px] truncate">{user?.id || 'demo_alex_rivera'}</span>
            <span className="text-emerald-400 block text-[10px] font-bold">✓ Multi-Tenant Isolation Active</span>
          </div>
        </div>
      </div>

      {/* Agent Activity Audit Log */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-4 shadow-card">
        <div className="flex justify-between items-center pb-3 border-b border-stone-800">
          <div>
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <Bot className="w-5 h-5 text-brand-400" />
              Agent Audit Logs
            </h2>
            <p className="text-xs text-stone-400">Chronological history of agent execution and tool grounding</p>
          </div>
          <span className="text-xs font-mono font-bold text-stone-500">{logs.length} logged events</span>
        </div>

        <div className="space-y-2 max-h-96 overflow-y-auto custom-scrollbar">
          {logs.map((log, i) => (
            <div
              key={i}
              className="p-3 rounded-xl bg-stone-950 border border-stone-800/80 text-xs flex justify-between items-center gap-4"
            >
              <div className="space-y-0.5 overflow-hidden">
                <span className="font-bold text-brand-400 font-mono text-[11px]">{log.action || 'AGENT_INVOCATION'}</span>
                <p className="text-stone-300 truncate text-[11px]">{log.details || log.message || 'Processed user request.'}</p>
              </div>
              <span className="text-[10px] text-stone-500 font-mono shrink-0">
                {log.created_at ? new Date(log.created_at).toLocaleTimeString() : 'Recent'}
              </span>
            </div>
          ))}

          {logs.length === 0 && !loadingLogs && (
            <div className="p-6 text-center text-stone-500 text-xs">
              No audit logs captured in this session.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
