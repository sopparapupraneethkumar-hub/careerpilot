import React, { useState, useEffect } from 'react';
import {
  UploadCloud,
  FileText,
  Trash2,
  RefreshCw,
  CheckCircle2,
  AlertTriangle,
  Sparkles,
  Layers,
  ArrowRight,
  Eye,
} from 'lucide-react';
import { resumeAPI } from '../services/api';
import { ScoreBadge } from '../components/common/ScoreBadge';
import { SkillPill } from '../components/common/SkillPill';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { Modal } from '../components/common/Modal';

export const ResumeManagementPage = () => {
  const [resumes, setResumes] = useState([]);
  const [selectedResume, setSelectedResume] = useState(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [previewModalOpen, setPreviewModalOpen] = useState(false);
  const [statusMessage, setStatusMessage] = useState('');

  const fetchResumes = async () => {
    try {
      const res = await resumeAPI.getResumes();
      if (res.data?.success) {
        setResumes(res.data.data);
        if (res.data.data.length > 0 && !selectedResume) {
          setSelectedResume(res.data.data[0]);
        }
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchResumes();
  }, []);

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setUploading(true);
    setStatusMessage('');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await resumeAPI.uploadResume(formData);
      if (res.data?.success) {
        setStatusMessage('Resume uploaded and processed successfully.');
        await fetchResumes();
        setSelectedResume(res.data.data);
      }
    } catch (err) {
      alert(err.response?.data?.error?.message || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  const handleSyncToProfile = async (id) => {
    try {
      await resumeAPI.syncToProfile(id);
      setStatusMessage('Candidate profile synced with verified resume contents.');
    } catch (err) {
      alert('Sync failed');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this resume and associated vector indexes?')) return;
    try {
      await resumeAPI.deleteResume(id);
      const remaining = resumes.filter((r) => r.id !== id);
      setResumes(remaining);
      setSelectedResume(remaining[0] || null);
    } catch (e) {
      alert('Delete failed');
    }
  };

  if (loading) {
    return <LoadingSkeleton type="cards" count={3} />;
  }

  const atsData = selectedResume?.ats_score || { overall_score: 75, breakdown: {}, recommendations: [] };

  return (
    <div className="space-y-8 animate-fadeIn max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Resume & ATS Health Manager</h1>
          <p className="text-xs sm:text-sm text-stone-400 mt-1">
            Manage multiple resume versions, inspect vector chunking, and review ATS keyword scores.
          </p>
        </div>

        <label className="px-4 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm flex items-center gap-2 cursor-pointer transition-all">
          <UploadCloud className="w-4 h-4" />
          <span>{uploading ? 'Processing AI Extraction...' : 'Upload New Resume Version'}</span>
          <input
            type="file"
            accept=".pdf,.docx,.txt"
            onChange={handleUpload}
            disabled={uploading}
            className="hidden"
          />
        </label>
      </div>

      {statusMessage && (
        <div className="p-4 rounded-2xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs font-semibold flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 shrink-0 text-emerald-400" />
          <span>{statusMessage}</span>
        </div>
      )}

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Col: Uploaded Resumes List */}
        <div className="space-y-4">
          <h2 className="text-xs font-bold uppercase tracking-wider text-stone-400">
            Resume Versions ({resumes.length})
          </h2>
          
          <div className="space-y-3">
            {resumes.map((r) => (
              <div
                key={r.id}
                onClick={() => setSelectedResume(r)}
                className={`p-4 rounded-2xl border transition-all cursor-pointer flex items-center justify-between ${
                  selectedResume?.id === r.id
                    ? 'bg-brand-950/20 border-brand-500/60 shadow-sm'
                    : 'bg-[#141614] border-stone-800 hover:border-stone-700'
                }`}
              >
                <div className="flex items-center gap-3 overflow-hidden">
                  <div className="p-2.5 rounded-xl bg-stone-900 text-brand-400 shrink-0 border border-stone-800">
                    <FileText className="w-4 h-4" />
                  </div>
                  <div className="overflow-hidden">
                    <p className="text-xs font-bold text-white truncate">{r.filename}</p>
                    <p className="text-[11px] text-stone-400">
                      ATS: {r.ats_score?.overall_score || 75}% • {(r.file_size / 1024).toFixed(0)} KB
                    </p>
                  </div>
                </div>

                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDelete(r.id);
                  }}
                  className="p-1.5 text-stone-500 hover:text-rose-400 transition-colors"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}

            {resumes.length === 0 && (
              <div className="p-8 text-center rounded-2xl bg-stone-950/40 border border-dashed border-stone-800 text-stone-400 text-xs">
                No resumes uploaded yet. Upload a PDF or DOCX above.
              </div>
            )}
          </div>
        </div>

        {/* Right Col: Selected Resume ATS Analysis */}
        {selectedResume ? (
          <div className="lg:col-span-2 space-y-6">
            <div className="p-6 sm:p-7 rounded-3xl bg-[#141614] border border-stone-800 shadow-card space-y-6">
              <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-6 border-b border-stone-800">
                <div>
                  <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-brand-500/10 text-brand-300 border border-brand-500/20 mb-2">
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>ATS Compatibility Analysis</span>
                  </div>
                  <h3 className="text-lg font-bold text-white">{selectedResume.filename}</h3>
                  <p className="text-xs text-stone-400">Indexed for RAG retrieval in MongoDB Atlas</p>
                </div>

                <div className="flex items-center gap-4">
                  <ScoreBadge score={atsData.overall_score} size="xl" />
                </div>
              </div>

              {/* Breakdown Bars */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                {Object.entries(atsData.breakdown || {}).map(([key, val]) => (
                  <div key={key} className="p-3.5 rounded-xl bg-stone-950 border border-stone-800">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-stone-500 block truncate">
                      {key.replace(/_/g, ' ')}
                    </span>
                    <span className="text-base font-black text-white mt-1 block font-mono">
                      {val.score} / {val.max}
                    </span>
                  </div>
                ))}
              </div>

              {/* ATS Recommendations */}
              {atsData.recommendations?.length > 0 && (
                <div className="space-y-2">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-amber-400 flex items-center gap-1.5">
                    <AlertTriangle className="w-3.5 h-3.5" /> Actionable ATS Improvements
                  </h4>
                  <ul className="space-y-1.5 text-xs text-stone-300">
                    {atsData.recommendations.map((rec, i) => (
                      <li key={i} className="flex items-start gap-2">
                        <span className="text-amber-400 mt-0.5">•</span>
                        <span>{rec}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Extracted Skills */}
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-stone-400 mb-3">
                  Verified Skills from this Version ({selectedResume.extracted_data?.skills?.length || 0})
                </h4>
                <div className="flex flex-wrap gap-1.5">
                  {(selectedResume.extracted_data?.skills || []).map((s) => (
                    <SkillPill key={s} name={s} isMatched={true} />
                  ))}
                </div>
              </div>

              {/* Actions Footer */}
              <div className="flex flex-wrap items-center justify-between gap-3 pt-6 border-t border-stone-800">
                <button
                  onClick={() => setPreviewModalOpen(true)}
                  className="px-4 py-2 rounded-xl bg-stone-900 hover:bg-stone-800 text-xs font-semibold text-stone-200 border border-stone-800 flex items-center gap-1.5"
                >
                  <Eye className="w-3.5 h-3.5" /> View Parsed Text
                </button>

                <button
                  onClick={() => handleSyncToProfile(selectedResume.id)}
                  className="px-4 py-2 rounded-xl bg-brand-600 hover:bg-brand-500 text-white text-xs font-bold shadow-sm flex items-center gap-1.5"
                >
                  <RefreshCw className="w-3.5 h-3.5" /> Sync Resume to Career Profile
                </button>
              </div>
            </div>
          </div>
        ) : (
          <div className="lg:col-span-2 p-12 text-center rounded-3xl bg-stone-950/40 border border-stone-800 text-stone-400 text-xs">
            Select a resume version on the left or upload a new one to inspect ATS metrics.
          </div>
        )}
      </div>

      {/* Raw Text Viewer Modal */}
      <Modal
        isOpen={previewModalOpen}
        onClose={() => setPreviewModalOpen(false)}
        title={`Parsed Resume Content — ${selectedResume?.filename}`}
      >
        <pre className="text-xs font-mono text-stone-300 whitespace-pre-wrap bg-stone-950 p-4 rounded-xl border border-stone-800 leading-relaxed overflow-x-auto">
          {selectedResume?.parsed_text || 'No text extracted.'}
        </pre>
      </Modal>
    </div>
  );
};
