import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  Briefcase,
  MapPin,
  DollarSign,
  Calendar,
  Sparkles,
  CheckCircle2,
  XCircle,
  FileText,
  MessageSquare,
  Bot,
  Bookmark,
  ExternalLink,
  ChevronLeft,
  Copy,
  Check,
  Zap,
  Layers,
  Scale,
  ShieldCheck,
  Send,
  Sliders,
  TrendingUp,
  Award,
  Users
} from 'lucide-react';
import { jobsAPI, aiAPI, resumeAPI } from '../services/api';
import { ScoreBadge } from '../components/common/ScoreBadge';
import { PriorityBadge } from '../components/common/PriorityBadge';
import { SkillPill } from '../components/common/SkillPill';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { Modal } from '../components/common/Modal';

export const JobDetailsPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();

  const [job, setJob] = useState(null);
  const [resumeFits, setResumeFits] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isSaved, setIsSaved] = useState(false);

  // Modals state
  const [coverLetterModal, setCoverLetterModal] = useState(false);
  const [coverLetterText, setCoverLetterText] = useState('');
  const [loadingCoverLetter, setLoadingCoverLetter] = useState(false);
  const [copiedLetter, setCopiedLetter] = useState(false);

  const [resumeOptModal, setResumeOptModal] = useState(false);
  const [resumeOptData, setResumeOptData] = useState(null);
  const [loadingResumeOpt, setLoadingResumeOpt] = useState(false);

  // Flagship Feature 1: AI Resume Tailoring Diff
  const [tailorModal, setTailorModal] = useState(false);
  const [tailorData, setTailorData] = useState(null);
  const [loadingTailor, setLoadingTailor] = useState(false);
  const [copiedTailor, setCopiedTailor] = useState(false);

  // Flagship Feature 2: Multi-Channel Outreach Generator
  const [outreachModal, setOutreachModal] = useState(false);
  const [outreachData, setOutreachData] = useState(null);
  const [loadingOutreach, setLoadingOutreach] = useState(false);
  const [selectedOutreachTab, setSelectedOutreachTab] = useState('recruiter_inmail');
  const [copiedOutreach, setCopiedOutreach] = useState(false);

  useEffect(() => {
    const fetchJob = async () => {
      try {
        const [jobRes, fitRes] = await Promise.allSettled([
          jobsAPI.getJobDetail(id),
          resumeAPI.getJobFitAnalysis(id),
        ]);

        if (jobRes.status === 'fulfilled' && jobRes.value.data?.success) {
          setJob(jobRes.value.data.data);
          setIsSaved(jobRes.value.data.data.is_saved || false);
        }

        if (fitRes.status === 'fulfilled' && fitRes.value.data?.success) {
          setResumeFits(fitRes.value.data.data.fit_versions || []);
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    fetchJob();
  }, [id]);

  const handleToggleSave = async () => {
    try {
      if (isSaved) {
        await jobsAPI.unsaveJob(id);
        setIsSaved(false);
      } else {
        await jobsAPI.saveJob(id);
        setIsSaved(true);
      }
    } catch (e) {
      alert('Action failed');
    }
  };

  const handleGenerateCoverLetter = async () => {
    setCoverLetterModal(true);
    setLoadingCoverLetter(true);
    try {
      const res = await aiAPI.generateCoverLetter(id);
      if (res.data?.success) {
        setCoverLetterText(res.data.data.cover_letter);
      }
    } catch (e) {
      setCoverLetterText('Failed to generate cover letter. Please try again.');
    } finally {
      setLoadingCoverLetter(false);
    }
  };

  const handleGenerateResumeOpt = async () => {
    setResumeOptModal(true);
    setLoadingResumeOpt(true);
    try {
      const res = await aiAPI.optimizeResume(id);
      if (res.data?.success) {
        setResumeOptData(res.data.data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingResumeOpt(false);
    }
  };

  const handleTailorResume = async () => {
    setTailorModal(true);
    setLoadingTailor(true);
    try {
      const res = await aiAPI.tailorResume({ job_id: id });
      if (res.data?.success) {
        setTailorData(res.data.data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingTailor(false);
    }
  };

  const handleGenerateOutreach = async () => {
    setOutreachModal(true);
    setLoadingOutreach(true);
    try {
      const res = await aiAPI.generateOutreach({ job_id: id });
      if (res.data?.success) {
        setOutreachData(res.data.data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingOutreach(false);
    }
  };

  const handleCopyCoverLetter = () => {
    navigator.clipboard.writeText(coverLetterText);
    setCopiedLetter(true);
    setTimeout(() => setCopiedLetter(false), 2000);
  };

  const handleCopyTailoredResume = () => {
    if (tailorData?.tailored_resume_text) {
      navigator.clipboard.writeText(tailorData.tailored_resume_text);
      setCopiedTailor(true);
      setTimeout(() => setCopiedTailor(false), 2000);
    }
  };

  const handleCopyOutreach = (text) => {
    navigator.clipboard.writeText(text);
    setCopiedOutreach(true);
    setTimeout(() => setCopiedOutreach(false), 2000);
  };

  if (loading) return <LoadingSkeleton type="details" />;
  if (!job) return <div className="p-8 text-center text-stone-400">Job not found.</div>;

  const match = job.match_analysis || {
    overall_score: job.match_score || 80,
    scores: {},
    matched_skills: [],
    missing_skills: [],
    why_match: '',
    why_not_match: '',
    can_i_apply: { verdict: 'Eligible' },
    should_i_apply: { verdict: 'Recommended' },
    how_to_improve: [],
  };

  const companyPortalUrl =
    job.application_url ||
    job.url ||
    `https://www.google.com/search?q=${encodeURIComponent(`${job.company} ${job.title} careers portal apply`)}`;

  return (
    <div className="space-y-8 animate-fadeIn max-w-5xl mx-auto">
      {/* Back Link */}
      <button
        onClick={() => navigate(-1)}
        className="inline-flex items-center gap-1.5 text-xs font-semibold text-stone-400 hover:text-white transition-colors"
      >
        <ChevronLeft className="w-4 h-4" /> Back to listings
      </button>

      {/* Header Banner */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card space-y-6">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <div>
            <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-md bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-bold mb-2">
              {job.company}
            </div>
            <h1 className="text-2xl sm:text-4xl font-extrabold text-white">{job.title}</h1>
            <p className="text-xs sm:text-sm text-stone-400 mt-2 flex flex-wrap items-center gap-4">
              <span className="flex items-center gap-1"><MapPin className="w-3.5 h-3.5 text-stone-500" /> {job.location}</span>
              <span className="flex items-center gap-1"><Briefcase className="w-3.5 h-3.5 text-stone-500" /> {job.experience}</span>
              {job.salary && (
                <span className="flex items-center gap-1 font-semibold text-stone-200">
                  <DollarSign className="w-3.5 h-3.5 text-emerald-400" /> {job.salary}
                </span>
              )}
            </p>
          </div>

          <div className="flex flex-col sm:items-end gap-2">
            <ScoreBadge score={match.overall_score} size="xl" />
            <PriorityBadge priority={match.priority || 'HIGH PRIORITY'} />
          </div>
        </div>

        {/* Action Button Bar */}
        <div className="flex flex-wrap items-center gap-3 pt-6 border-t border-stone-800">
          <button
            onClick={handleTailorResume}
            className="px-4 py-2.5 rounded-xl btn-brand-primary text-white font-bold text-xs shadow-sm flex items-center gap-2 transition-all"
          >
            <Sparkles className="w-4 h-4" />
            <span>AI Resume Tailor & Diff</span>
          </button>

          <button
            onClick={handleGenerateOutreach}
            className="px-4 py-2.5 rounded-xl bg-stone-900 hover:bg-stone-800 text-emerald-400 font-bold text-xs border border-emerald-500/30 flex items-center gap-2 transition-all"
          >
            <Send className="w-4 h-4" />
            <span>Recruiter Outreach & InMail</span>
          </button>

          <button
            onClick={() => navigate(`/interview-prep/${job._id || job.id}`)}
            className="px-4 py-2.5 rounded-xl bg-stone-900 hover:bg-stone-800 text-stone-300 font-bold text-xs border border-stone-800 flex items-center gap-2 transition-all"
          >
            <Bot className="w-4 h-4 text-emerald-400" />
            <span>Mock Interview Simulator</span>
          </button>

          <button
            onClick={handleGenerateCoverLetter}
            className="px-4 py-2.5 rounded-xl bg-stone-900 hover:bg-stone-800 text-stone-300 font-bold text-xs border border-stone-800 flex items-center gap-2 transition-all"
          >
            <FileText className="w-4 h-4 text-stone-400" />
            <span>Tailored Cover Letter</span>
          </button>

          <button
            onClick={handleToggleSave}
            className={`p-2.5 rounded-xl border transition-all ${
              isSaved
                ? 'bg-amber-500/20 text-amber-300 border-amber-500/40'
                : 'bg-stone-900 border-stone-800 text-stone-400 hover:text-white'
            }`}
            title={isSaved ? 'Remove from Saved' : 'Save Job'}
          >
            <Bookmark className="w-4 h-4" />
          </button>

          <a
            href={companyPortalUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="ml-auto px-5 py-2.5 rounded-xl btn-brand-primary text-white font-bold text-xs shadow-sm flex items-center gap-2 transition-all"
          >
            <span>Company Career Portal</span>
            <ExternalLink className="w-4 h-4" />
          </a>
        </div>
      </div>

      {/* 6-Factor Deterministic Match Grid */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-6">
        <div className="flex items-center justify-between pb-4 border-b border-stone-800">
          <div className="flex items-center gap-2">
            <Scale className="w-5 h-5 text-emerald-400" />
            <h2 className="text-base font-bold text-white">6-Factor Transparent Match Telemetry</h2>
          </div>
          <span className="text-xs font-mono text-stone-400">Total: {match.overall_score}%</span>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-3">
          {[
            { label: 'Skills Alignment', val: match.scores?.skills || 85, weight: '30%' },
            { label: 'Experience Depth', val: match.scores?.experience || 80, weight: '20%' },
            { label: 'Role Alignment', val: match.scores?.role || 90, weight: '15%' },
            { label: 'Location Fit', val: match.scores?.location || 95, weight: '10%' },
            { label: 'Compensation', val: match.scores?.salary || 85, weight: '10%' },
            { label: 'RAG Semantic Fit', val: match.scores?.semantic || 88, weight: '15%' },
          ].map((item, idx) => (
            <div key={idx} className="p-3.5 rounded-2xl bg-stone-900 border border-stone-800 text-center space-y-1">
              <span className="text-[10px] text-stone-400 block truncate font-medium">{item.label}</span>
              <span className="text-lg font-black text-white font-mono">{Math.round(item.val)}%</span>
              <span className="text-[9px] text-stone-500 font-mono block">Weight: {item.weight}</span>
            </div>
          ))}
        </div>

        {/* Matched vs Missing Skills */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-4 border-t border-stone-800">
          <div>
            <h3 className="text-xs font-bold text-emerald-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4" /> Verified Skills Match ({match.matched_skills?.length || 0})
            </h3>
            <div className="flex flex-wrap gap-1.5">
              {(match.matched_skills || []).map((s) => (
                <SkillPill key={s} name={s} />
              ))}
            </div>
          </div>

          <div>
            <h3 className="text-xs font-bold text-amber-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
              <XCircle className="w-4 h-4" /> Missing Keywords & Gaps ({match.missing_skills?.length || 0})
            </h3>
            <div className="flex flex-wrap gap-1.5">
              {(match.missing_skills || []).map((s) => (
                <SkillPill key={s} name={s} isMissing={true} />
              ))}
              {(!match.missing_skills || match.missing_skills.length === 0) && (
                <span className="text-xs text-stone-500">No missing skills detected. Perfect match!</span>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Description & Responsibilities */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-6">
        <h2 className="text-base font-bold text-white">Full Job Description & Role Context</h2>
        <div className="text-xs sm:text-sm text-stone-300 leading-relaxed whitespace-pre-line">
          {job.description}
        </div>

        {job.responsibilities?.length > 0 && (
          <div className="space-y-3 pt-4 border-t border-stone-800">
            <h3 className="text-xs font-bold text-white uppercase tracking-wider">Key Responsibilities</h3>
            <ul className="space-y-2 text-xs text-stone-300">
              {job.responsibilities.map((r, i) => (
                <li key={i} className="flex items-start gap-2">
                  <span className="text-emerald-400">•</span>
                  <span>{r}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* MODAL 1: AI RESUME TAILORING WITH VISUAL DIFF */}
      <Modal
        isOpen={tailorModal}
        onClose={() => setTailorModal(false)}
        title={`AI Resume Tailoring & Diff — ${job.company}`}
      >
        {loadingTailor ? (
          <div className="py-12 text-center text-stone-400 space-y-3">
            <Sparkles className="w-8 h-8 mx-auto text-emerald-400 animate-spin" />
            <p className="text-xs">RAG Resume Agent generating grounded bullet optimizations and calculating ATS delta...</p>
          </div>
        ) : (
          <div className="space-y-6 max-h-[70vh] overflow-y-auto custom-scrollbar pr-2">
            {/* ATS Score Delta Header */}
            <div className="p-4 rounded-2xl bg-stone-950 border border-emerald-500/30 flex items-center justify-between">
              <div>
                <span className="text-[10px] uppercase font-bold text-stone-500 block">Projected ATS Match Uplift</span>
                <div className="flex items-baseline gap-2 mt-0.5">
                  <span className="text-2xl font-black text-emerald-400 font-mono">{tailorData?.tailored_ats_score}%</span>
                  <span className="text-xs font-bold text-emerald-500 font-mono">({tailorData?.ats_score_delta})</span>
                </div>
              </div>
              <div className="text-right">
                <span className="text-[10px] uppercase font-bold text-stone-500 block">Keywords Grounded</span>
                <span className="text-xs font-bold text-stone-200">
                  {tailorData?.missing_keywords_added?.join(', ')}
                </span>
              </div>
            </div>

            {/* Side-by-Side Visual Diff Matrix */}
            <div className="space-y-4">
              <h4 className="text-xs font-bold uppercase tracking-wider text-stone-400">
                Side-by-Side Section Optimizations
              </h4>

              {(tailorData?.diff_matrix || []).map((diff, idx) => (
                <div key={idx} className="p-4 rounded-2xl bg-stone-950 border border-stone-800 space-y-3">
                  <div className="flex justify-between items-center text-xs">
                    <span className="font-bold text-white">{diff.section}</span>
                    <span className="text-[10px] font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                      {diff.impact_tag} • {diff.ats_boost}
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                    <div className="p-3 rounded-xl bg-stone-900 border border-stone-800 space-y-1">
                      <span className="text-[10px] font-bold uppercase text-stone-500 block">Original</span>
                      <p className="text-stone-400 line-through leading-relaxed">{diff.original}</p>
                    </div>

                    <div className="p-3 rounded-xl bg-emerald-950/20 border border-emerald-500/30 space-y-1">
                      <span className="text-[10px] font-bold uppercase text-emerald-400 block">Grounded AI Tailored</span>
                      <p className="text-emerald-200 font-medium leading-relaxed">{diff.tailored}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* Complete Markdown Resume Preview */}
            <div className="space-y-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-stone-400">
                Complete Tailored Resume Draft
              </h4>
              <textarea
                rows={8}
                readOnly
                value={tailorData?.tailored_resume_text || ''}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs font-mono text-stone-300 focus:outline-none"
              />
            </div>

            {/* Modal Actions */}
            <div className="flex justify-between items-center pt-2">
              <span className="text-[11px] text-stone-500">Grounded strictly in genuine accomplishments.</span>
              <button
                onClick={handleCopyTailoredResume}
                className="px-4 py-2 rounded-xl btn-brand-primary text-white font-bold text-xs shadow-sm flex items-center gap-1.5"
              >
                {copiedTailor ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
                <span>{copiedTailor ? 'Copied Full Tailored Resume' : 'Copy Tailored Resume'}</span>
              </button>
            </div>
          </div>
        )}
      </Modal>

      {/* MODAL 2: MULTI-CHANNEL RECRUITER OUTREACH */}
      <Modal
        isOpen={outreachModal}
        onClose={() => setOutreachModal(false)}
        title={`Recruiter Outreach & InMail Generator — ${job.company}`}
      >
        {loadingOutreach ? (
          <div className="py-12 text-center text-stone-400 space-y-3">
            <Send className="w-8 h-8 mx-auto text-emerald-400 animate-spin" />
            <p className="text-xs">Generating personalized recruiter outreach messages...</p>
          </div>
        ) : (
          <div className="space-y-5">
            {/* Outreach Channel Tabs */}
            <div className="flex flex-wrap gap-2 pb-2 border-b border-stone-800">
              {[
                { id: 'recruiter_inmail', label: 'LinkedIn InMail' },
                { id: 'hiring_manager_pitch', label: 'Hiring Manager Pitch' },
                { id: 'referral_request', label: 'Peer Referral Request' },
                { id: 'post_interview_thank_you', label: 'Thank You & Follow-up' },
              ].map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setSelectedOutreachTab(tab.id)}
                  className={`px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
                    selectedOutreachTab === tab.id
                      ? 'btn-brand-primary text-white shadow-sm'
                      : 'bg-stone-900 border border-stone-800 text-stone-400 hover:text-white'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            {/* Active Message Preview */}
            {outreachData?.messages?.[selectedOutreachTab] && (
              <div className="space-y-3">
                <div className="flex justify-between items-center text-xs">
                  <span className="font-bold text-white">
                    {outreachData.messages[selectedOutreachTab].channel}
                  </span>
                  <span className="text-[10px] font-mono text-stone-500">
                    Target: {outreachData.messages[selectedOutreachTab].character_count_target}
                  </span>
                </div>

                <div className="p-3.5 rounded-xl bg-stone-950 border border-stone-800 text-xs space-y-1">
                  <span className="text-[10px] uppercase font-bold text-stone-500 block">Subject Line:</span>
                  <p className="font-bold text-stone-200">{outreachData.messages[selectedOutreachTab].subject}</p>
                </div>

                <textarea
                  rows={8}
                  readOnly
                  value={outreachData.messages[selectedOutreachTab].body}
                  className="w-full bg-stone-950 border border-stone-800 rounded-xl p-4 text-xs font-mono text-stone-200 focus:outline-none leading-relaxed"
                />

                <div className="flex justify-between items-center pt-2">
                  <span className="text-[11px] text-stone-500">Ready to personalize and send via LinkedIn or Email.</span>
                  <button
                    onClick={() => handleCopyOutreach(outreachData.messages[selectedOutreachTab].body)}
                    className="px-4 py-2 rounded-xl btn-brand-primary text-white font-bold text-xs shadow-sm flex items-center gap-1.5"
                  >
                    {copiedOutreach ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
                    <span>{copiedOutreach ? 'Copied Outreach Note' : 'Copy Outreach Message'}</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </Modal>

      {/* MODAL 3: TAILORED COVER LETTER */}
      <Modal
        isOpen={coverLetterModal}
        onClose={() => setCoverLetterModal(false)}
        title={`Tailored Cover Letter — ${job.company}`}
      >
        {loadingCoverLetter ? (
          <div className="py-12 text-center text-stone-400 space-y-3">
            <Sparkles className="w-8 h-8 mx-auto text-emerald-400 animate-spin" />
            <p className="text-xs">Cover Letter Agent grounding candidate achievements with job mission...</p>
          </div>
        ) : (
          <div className="space-y-4">
            <textarea
              rows={12}
              value={coverLetterText}
              onChange={(e) => setCoverLetterText(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl p-4 text-xs font-mono text-stone-200 focus:outline-none focus:border-emerald-500 leading-relaxed"
            />
            <div className="flex justify-between items-center pt-2">
              <span className="text-[11px] text-stone-500">Fully editable text. Grounded strictly in your genuine profile.</span>
              <button
                onClick={handleCopyCoverLetter}
                className="px-4 py-2 rounded-xl btn-brand-primary text-white font-bold text-xs shadow-sm flex items-center gap-1.5"
              >
                {copiedLetter ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
                <span>{copiedLetter ? 'Copied to Clipboard' : 'Copy Cover Letter'}</span>
              </button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
};
