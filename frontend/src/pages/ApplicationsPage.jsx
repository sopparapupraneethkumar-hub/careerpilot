import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Columns3,
  Plus,
  Trash2,
  Calendar,
  Sparkles,
  CheckCircle2,
  Clock,
  Briefcase,
  ChevronRight,
  MapPin,
  DollarSign,
  AlertCircle,
} from 'lucide-react';
import { applicationsAPI, jobsAPI } from '../services/api';
import { ScoreBadge } from '../components/common/ScoreBadge';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { Modal } from '../components/common/Modal';

export const ApplicationsPage = () => {
  const navigate = useNavigate();

  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [catalogJobs, setCatalogJobs] = useState([]);

  // Create form state
  const [selectedJobId, setSelectedJobId] = useState('');
  const [notes, setNotes] = useState('');
  const [stage, setStage] = useState('APPLIED');
  const [followUpDate, setFollowUpDate] = useState('');

  const stages = [
    { id: 'SAVED', title: 'Bookmarked / To Apply', color: 'border-stone-800' },
    { id: 'APPLIED', title: 'Applied', color: 'border-brand-500/30' },
    { id: 'SCREENING', title: 'Recruiter Screening', color: 'border-teal-500/30' },
    { id: 'INTERVIEW', title: 'Technical Interview', color: 'border-emerald-500/30' },
    { id: 'OFFER', title: 'Offer Received', color: 'border-emerald-400' },
    { id: 'REJECTED', title: 'Archived', color: 'border-stone-800' },
  ];

  const fetchApplications = async () => {
    try {
      const res = await applicationsAPI.getApplications();
      if (res.data?.success) {
        setApplications(res.data.data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchApplications();
    // Load catalog jobs for create modal
    jobsAPI.getJobs({ page_size: 30 }).then((res) => {
      if (res.data?.success) setCatalogJobs(res.data.data);
    });
  }, []);

  const handleUpdateStage = async (appId, newStage) => {
    try {
      await applicationsAPI.updateApplication(appId, { stage: newStage });
      setApplications((prev) =>
        prev.map((a) => (a.id === appId ? { ...a, stage: newStage } : a))
      );
    } catch (e) {
      alert('Failed to update stage');
    }
  };

  const handleDelete = async (appId) => {
    if (!window.confirm('Delete this application entry?')) return;
    try {
      await applicationsAPI.deleteApplication(appId);
      setApplications((prev) => prev.filter((a) => a.id !== appId));
    } catch (e) {
      alert('Delete failed');
    }
  };

  const handleCreateApplication = async (e) => {
    e.preventDefault();
    if (!selectedJobId) return;

    try {
      const res = await applicationsAPI.createApplication({
        job_id: selectedJobId,
        stage,
        notes,
        follow_up_date: followUpDate,
      });
      if (res.data?.success) {
        setCreateModalOpen(false);
        setSelectedJobId('');
        setNotes('');
        await fetchApplications();
      }
    } catch (err) {
      alert(err.response?.data?.error?.message || 'Create failed');
    }
  };

  if (loading) return <LoadingSkeleton type="cards" count={3} />;

  return (
    <div className="space-y-8 animate-fadeIn max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Application Pipeline Kanban</h1>
          <p className="text-xs sm:text-sm text-stone-400 mt-1">
            Track interview rounds, follow-up deadlines, and resume versions submitted per position.
          </p>
        </div>

        <button
          onClick={() => setCreateModalOpen(true)}
          className="px-4 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm flex items-center gap-2 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>Track New Application</span>
        </button>
      </div>

      {/* Kanban Board Container */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4 overflow-x-auto pb-4">
        {stages.map((col) => {
          const colApps = applications.filter((a) => a.stage === col.id);
          return (
            <div
              key={col.id}
              className="rounded-2xl bg-stone-950/60 border border-stone-800/80 p-3 space-y-3 min-w-[240px] flex flex-col justify-between"
            >
              <div>
                <div className="flex justify-between items-center px-1 pb-2 border-b border-stone-800">
                  <span className="text-[11px] font-bold text-stone-300 uppercase tracking-wider">{col.title}</span>
                  <span className="text-[10px] font-mono font-bold bg-stone-900 text-brand-300 px-2 py-0.5 rounded border border-stone-800">
                    {colApps.length}
                  </span>
                </div>

                <div className="space-y-3 mt-3">
                  {colApps.map((app) => (
                    <div
                      key={app.id}
                      className="p-4 rounded-xl bg-[#141614] border border-stone-800 hover:border-brand-500/40 transition-all space-y-3 shadow-sm"
                    >
                      <div className="flex justify-between items-start">
                        <span className="text-[10px] font-bold text-brand-400 bg-brand-500/10 px-2 py-0.5 rounded border border-brand-500/20">
                          {app.job?.company}
                        </span>
                        <ScoreBadge score={app.job?.match_score || 85} size="sm" />
                      </div>

                      <div>
                        <h4
                          onClick={() => navigate(`/jobs/${app.job?.id}`)}
                          className="text-xs font-bold text-white hover:text-brand-300 cursor-pointer transition-colors"
                        >
                          {app.job?.title}
                        </h4>
                        <p className="text-[10px] text-stone-400 mt-0.5">{app.job?.location}</p>
                      </div>

                      {app.notes && (
                        <p className="text-[11px] text-stone-400 line-clamp-2 italic bg-stone-900/60 p-2 rounded-lg border border-stone-800/60">
                          "{app.notes}"
                        </p>
                      )}

                      {/* Stage Selector */}
                      <div className="pt-2 border-t border-stone-800/80 flex justify-between items-center text-[10px]">
                        <select
                          value={app.stage}
                          onChange={(e) => handleUpdateStage(app.id, e.target.value)}
                          className="bg-stone-950 border border-stone-800 rounded px-2 py-1 text-stone-300 focus:outline-none focus:border-brand-500 text-[10px]"
                        >
                          {stages.map((s) => (
                            <option key={s.id} value={s.id}>{s.title}</option>
                          ))}
                        </select>

                        <button
                          onClick={() => handleDelete(app.id)}
                          className="text-stone-500 hover:text-rose-400 p-1"
                        >
                          <Trash2 className="w-3 h-3" />
                        </button>
                      </div>
                    </div>
                  ))}

                  {colApps.length === 0 && (
                    <div className="p-4 text-center text-[11px] text-stone-600 border border-dashed border-stone-800/60 rounded-xl">
                      Empty
                    </div>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Create Application Modal */}
      <Modal
        isOpen={createModalOpen}
        onClose={() => setCreateModalOpen(false)}
        title="Track Application in Pipeline"
      >
        <form onSubmit={handleCreateApplication} className="space-y-4">
          <div>
            <label className="block text-xs font-bold text-stone-300 mb-1.5">Select Catalog Job</label>
            <select
              required
              value={selectedJobId}
              onChange={(e) => setSelectedJobId(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
            >
              <option value="">-- Choose Opportunity --</option>
              {catalogJobs.map((j) => (
                <option key={j.id} value={j.id}>
                  {j.company}: {j.title} ({j.match_score}% Match)
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Initial Stage</label>
              <select
                value={stage}
                onChange={(e) => setStage(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              >
                {stages.map((s) => (
                  <option key={s.id} value={s.id}>{s.title}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Follow-Up Date</label>
              <input
                type="date"
                value={followUpDate}
                onChange={(e) => setFollowUpDate(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold text-stone-300 mb-1.5">Notes & Context</label>
            <textarea
              rows={3}
              placeholder="e.g. Applied via referral, scheduled first screening with Lead Recruiter..."
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
            />
          </div>

          <div className="flex justify-end gap-2 pt-3 border-t border-stone-800">
            <button
              type="button"
              onClick={() => setCreateModalOpen(false)}
              className="px-4 py-2 rounded-xl bg-stone-900 text-xs font-semibold text-stone-400 hover:text-white"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 rounded-xl bg-brand-600 hover:bg-brand-500 text-xs font-bold text-white shadow-sm"
            >
              Save Application
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
