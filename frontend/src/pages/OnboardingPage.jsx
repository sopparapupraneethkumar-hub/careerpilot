import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { UploadCloud, CheckCircle2, ArrowRight, Sparkles, User, Sliders } from 'lucide-react';
import { resumeAPI, profileAPI } from '../services/api';

export const OnboardingPage = () => {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);

  // Resume upload state
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);

  // Quick profile state
  const [title, setTitle] = useState('Senior Backend Engineer');
  const [experience, setExperience] = useState('5');
  const [preferredRole, setPreferredRole] = useState('Senior Backend Engineer, Python Engineer');
  const [workPreference, setWorkPreference] = useState('Remote');

  const handleFileUpload = async (e) => {
    const uploadedFile = e.target.files[0];
    if (!uploadedFile) return;
    setFile(uploadedFile);
    setUploading(true);

    const formData = new FormData();
    formData.append('file', uploadedFile);

    try {
      const res = await resumeAPI.uploadResume(formData);
      if (res.data?.success) {
        if (res.data.data?.id) {
          await resumeAPI.syncToProfile(res.data.data.id);
        }
        setStep(2);
      }
    } catch (err) {
      alert('Upload processing failed. Proceeding with manual input.');
      setStep(2);
    } finally {
      setUploading(false);
    }
  };

  const handleFinishOnboarding = async (e) => {
    e.preventDefault();
    try {
      await profileAPI.updateProfile({
        title,
        years_of_experience: Number(experience),
      });
      await profileAPI.updatePreferences({
        preferred_roles: preferredRole.split(',').map((s) => s.trim()).filter(Boolean),
        work_preference: workPreference,
      });
      navigate('/dashboard');
    } catch (err) {
      navigate('/dashboard');
    }
  };

  return (
    <div className="min-h-screen bg-[#0e100f] text-stone-100 flex flex-col items-center justify-center p-4">
      <div className="max-w-xl w-full space-y-8 animate-fadeIn">
        {/* Brand Header */}
        <div className="text-center space-y-2">
          <div className="w-10 h-10 rounded-xl bg-brand-600 flex items-center justify-center text-white font-black text-base mx-auto shadow-sm">
            CP
          </div>
          <h1 className="text-2xl font-extrabold text-white">Welcome to CareerPilot</h1>
          <p className="text-xs text-stone-400">Let's set up your Intelligent Career Workspace in 2 quick steps.</p>
        </div>

        {/* Step Indicator */}
        <div className="flex items-center justify-center gap-3 text-xs">
          <span className={`px-3 py-1 rounded-full font-bold ${step === 1 ? 'bg-brand-600 text-white' : 'bg-stone-900 text-stone-400'}`}>
            1. Ingest Resume
          </span>
          <span className="text-stone-600">→</span>
          <span className={`px-3 py-1 rounded-full font-bold ${step === 2 ? 'bg-brand-600 text-white' : 'bg-stone-900 text-stone-400'}`}>
            2. Career Preferences
          </span>
        </div>

        {/* Step 1: Upload Resume */}
        {step === 1 && (
          <div className="p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-6 shadow-card text-center">
            <div className="space-y-2">
              <h2 className="text-lg font-bold text-white">Upload Your Existing Resume</h2>
              <p className="text-xs text-stone-400 max-w-md mx-auto">
                CareerPilot extracts your verified technical skills, career timeline, and generates an initial ATS baseline.
              </p>
            </div>

            <label className="border-2 border-dashed border-stone-800 hover:border-brand-500/60 rounded-2xl p-8 flex flex-col items-center justify-center cursor-pointer transition-colors block bg-stone-950/60">
              <UploadCloud className="w-10 h-10 text-brand-400 mb-3" />
              <span className="text-xs font-bold text-white">
                {uploading ? 'Parsing PDF & Extracting Entities...' : 'Click or drop PDF / DOCX resume here'}
              </span>
              <span className="text-[10px] text-stone-500 mt-1">Supports PDF, DOCX, and TXT up to 5MB</span>
              <input
                type="file"
                accept=".pdf,.docx,.txt"
                onChange={handleFileUpload}
                disabled={uploading}
                className="hidden"
              />
            </label>

            <button
              type="button"
              onClick={() => setStep(2)}
              className="text-xs text-stone-400 hover:text-stone-200 transition-colors"
            >
              Skip and enter profile details manually →
            </button>
          </div>
        )}

        {/* Step 2: Preferences */}
        {step === 2 && (
          <form onSubmit={handleFinishOnboarding} className="p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-5 shadow-card">
            <div className="space-y-1">
              <h2 className="text-lg font-bold text-white">Target Roles & Work Style</h2>
              <p className="text-xs text-stone-400">Guide the recommendation agent's ranking model.</p>
            </div>

            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Target Professional Title</label>
              <input
                required
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-bold text-stone-300 mb-1.5">Years of Experience</label>
                <input
                  type="number"
                  value={experience}
                  onChange={(e) => setExperience(e.target.value)}
                  className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-stone-300 mb-1.5">Work Arrangement</label>
                <select
                  value={workPreference}
                  onChange={(e) => setWorkPreference(e.target.value)}
                  className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
                >
                  <option value="Remote">Remote Only</option>
                  <option value="Hybrid">Hybrid</option>
                  <option value="On-site">On-site</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Preferred Roles (Comma-separated)</label>
              <input
                type="text"
                value={preferredRole}
                onChange={(e) => setPreferredRole(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>

            <button
              type="submit"
              className="w-full py-3.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm flex items-center justify-center gap-2 transition-all mt-4"
            >
              <span>Launch Workspace</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>
        )}
      </div>
    </div>
  );
};
