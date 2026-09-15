import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { PlusCircle, Link as LinkIcon, FileText, CheckCircle2, ArrowRight, Sparkles } from 'lucide-react';
import { jobsAPI } from '../services/api';

export const JobImportPage = () => {
  const navigate = useNavigate();
  const [mode, setMode] = useState('manual'); // 'manual' or 'url'

  // Manual fields
  const [title, setTitle] = useState('');
  const [company, setCompany] = useState('');
  const [location, setLocation] = useState('Remote');
  const [experience, setExperience] = useState('3-5 years');
  const [salary, setSalary] = useState('');
  const [skills, setSkills] = useState('');
  const [description, setDescription] = useState('');

  // URL field
  const [jobUrl, setJobUrl] = useState('');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleManualSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const skillsArray = skills.split(',').map((s) => s.trim()).filter(Boolean);
      const res = await jobsAPI.importManualJob({
        title,
        company,
        location,
        experience,
        salary,
        required_skills: skillsArray,
        description,
      });

      if (res.data?.success) {
        navigate(`/jobs/${res.data.data.id}`);
      }
    } catch (err) {
      setError(err.response?.data?.error?.message || 'Failed to import job');
    } finally {
      setLoading(false);
    }
  };

  const handleUrlSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const res = await jobsAPI.importUrlJob({ url: jobUrl });
      if (res.data?.success) {
        navigate(`/jobs/${res.data.data.id}`);
      }
    } catch (err) {
      setError(err.response?.data?.error?.message || 'Failed to extract job from URL');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8 animate-fadeIn max-w-4xl mx-auto">
      {/* Header */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card">
        <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300 text-xs font-semibold mb-2">
          <PlusCircle className="w-3.5 h-3.5" />
          <span>Catalog Expansion</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Import / Paste Custom Job</h1>
        <p className="text-xs sm:text-sm text-stone-400 mt-1">
          Paste a target job description or URL to immediately calculate your deterministic match breakdown, skill gaps, and ATS materials.
        </p>
      </div>

      {/* Mode Selector Tabs */}
      <div className="flex gap-2 border-b border-stone-800 pb-4">
        <button
          type="button"
          onClick={() => setMode('manual')}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition-all flex items-center gap-2 ${
            mode === 'manual'
              ? 'bg-brand-600 text-white shadow-sm'
              : 'bg-stone-900/60 text-stone-400 border border-stone-800 hover:text-white'
          }`}
        >
          <FileText className="w-3.5 h-3.5" />
          <span>Paste Job Description</span>
        </button>

        <button
          type="button"
          onClick={() => setMode('url')}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition-all flex items-center gap-2 ${
            mode === 'url'
              ? 'bg-brand-600 text-white shadow-sm'
              : 'bg-stone-900/60 text-stone-400 border border-stone-800 hover:text-white'
          }`}
        >
          <LinkIcon className="w-3.5 h-3.5" />
          <span>Import from Web URL</span>
        </button>
      </div>

      {error && (
        <div className="p-4 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs font-semibold">
          {error}
        </div>
      )}

      {/* Manual Mode Form */}
      {mode === 'manual' ? (
        <form onSubmit={handleManualSubmit} className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-5 shadow-card">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Job Title *</label>
              <input
                required
                type="text"
                placeholder="e.g. Senior Backend Engineer"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Company Name *</label>
              <input
                required
                type="text"
                placeholder="e.g. Stripe, OpenAI, Anthropic"
                value={company}
                onChange={(e) => setCompany(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Location</label>
              <input
                type="text"
                placeholder="e.g. Remote, San Francisco, CA"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Experience Level</label>
              <input
                type="text"
                placeholder="e.g. 3-5 years"
                value={experience}
                onChange={(e) => setExperience(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Salary Range</label>
              <input
                type="text"
                placeholder="e.g. $140,000 - $175,000"
                value={salary}
                onChange={(e) => setSalary(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold text-stone-300 mb-1.5">
              Required Technical Skills (Comma-separated) *
            </label>
            <input
              required
              type="text"
              placeholder="e.g. Python, Django, MongoDB, Docker, AWS, PostgreSQL"
              value={skills}
              onChange={(e) => setSkills(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-stone-300 mb-1.5">Full Job Description *</label>
            <textarea
              required
              rows={8}
              placeholder="Paste the complete job description, requirements, and responsibilities here..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500 leading-relaxed font-mono"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm flex items-center justify-center gap-2 transition-all disabled:opacity-40"
          >
            <Sparkles className="w-4 h-4" />
            <span>{loading ? 'Analyzing Compatibility & Indexing...' : 'Import & Compute 6-Factor Match'}</span>
          </button>
        </form>
      ) : (
        <form onSubmit={handleUrlSubmit} className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-5 shadow-card">
          <div>
            <label className="block text-xs font-bold text-stone-300 mb-1.5">Public Job Posting URL</label>
            <input
              required
              type="url"
              placeholder="https://boards.greenhouse.io/... or https://jobs.lever.co/..."
              value={jobUrl}
              onChange={(e) => setJobUrl(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3.5 text-xs text-white focus:outline-none focus:border-brand-500"
            />
          </div>

          <p className="text-[11px] text-stone-500">
            CareerPilot's Web Extraction Pipeline securely parses semantic HTML and extracts title, company, requirements, and compensation.
          </p>

          <button
            type="submit"
            disabled={loading || !jobUrl.trim()}
            className="w-full py-3.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm flex items-center justify-center gap-2 transition-all disabled:opacity-40"
          >
            <Sparkles className="w-4 h-4" />
            <span>{loading ? 'Extracting Job Information...' : 'Extract & Ingest Opportunity'}</span>
          </button>
        </form>
      )}
    </div>
  );
};
