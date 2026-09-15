import React, { useState, useEffect } from 'react';
import {
  User,
  Plus,
  Trash2,
  Save,
  CheckCircle2,
  Briefcase,
  GraduationCap,
  Sparkles,
  Layers,
} from 'lucide-react';
import { profileAPI } from '../services/api';
import { SkillPill } from '../components/common/SkillPill';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';

export const ProfilePage = () => {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [status, setStatus] = useState('');

  // Form fields
  const [fullName, setFullName] = useState('');
  const [title, setTitle] = useState('');
  const [bio, setBio] = useState('');
  const [location, setLocation] = useState('');
  const [yearsExp, setYearsExp] = useState(0);
  const [skills, setSkills] = useState([]);
  const [newSkill, setNewSkill] = useState('');

  // Experience array
  const [experiences, setExperiences] = useState([]);

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const res = await profileAPI.getProfile();
        if (res.data?.success) {
          const p = res.data.data;
          setProfile(p);
          setFullName(p.full_name || '');
          setTitle(p.title || '');
          setBio(p.bio || '');
          setLocation(p.location || '');
          setYearsExp(p.years_of_experience || 0);
          setSkills(p.skills || []);
          setExperiences(p.experience || []);
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    fetchProfile();
  }, []);

  const handleAddSkill = (e) => {
    e.preventDefault();
    if (!newSkill.trim() || skills.includes(newSkill.trim())) return;
    setSkills([...skills, newSkill.trim()]);
    setNewSkill('');
  };

  const handleRemoveSkill = (skillToRemove) => {
    setSkills(skills.filter((s) => s !== skillToRemove));
  };

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setSaving(true);
    setStatus('');
    try {
      await profileAPI.updateProfile({
        full_name: fullName,
        title,
        bio,
        location,
        years_of_experience: Number(yearsExp),
        skills,
        experience: experiences,
      });
      setStatus('Profile updated and match compatibility refreshed.');
    } catch (err) {
      alert('Save failed');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <LoadingSkeleton type="details" />;

  return (
    <div className="space-y-8 animate-fadeIn max-w-5xl mx-auto">
      {/* Header */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card">
        <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300 text-xs font-semibold mb-2">
          <User className="w-3.5 h-3.5" />
          <span>Verified Career Profile</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Candidate Career Profile</h1>
        <p className="text-xs sm:text-sm text-stone-400 mt-1">
          Your profile represents verified candidate credentials used for RAG grounding and deterministic matching.
        </p>
      </div>

      {status && (
        <div className="p-4 rounded-2xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs font-semibold flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
          <span>{status}</span>
        </div>
      )}

      <form onSubmit={handleSaveProfile} className="space-y-8">
        {/* Core Personal Details */}
        <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-5 shadow-card">
          <h2 className="text-base font-bold text-white">General Information</h2>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Full Name</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Professional Title</label>
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Location</label>
              <input
                type="text"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-stone-300 mb-1.5">Years of Experience</label>
              <input
                type="number"
                min="0"
                max="50"
                value={yearsExp}
                onChange={(e) => setYearsExp(e.target.value)}
                className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold text-stone-300 mb-1.5">Professional Summary / Bio</label>
            <textarea
              rows={4}
              value={bio}
              onChange={(e) => setBio(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500 leading-relaxed"
            />
          </div>
        </div>

        {/* Skills Management */}
        <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-5 shadow-card">
          <div className="flex justify-between items-center pb-3 border-b border-stone-800">
            <div>
              <h2 className="text-base font-bold text-white">Verified Technical Skills ({skills.length})</h2>
              <p className="text-xs text-stone-400">Used as the ground-truth for matching calculations</p>
            </div>
          </div>

          {/* Add skill input */}
          <div className="flex gap-2">
            <input
              type="text"
              placeholder="Add skill (e.g. FastAPI, PostgreSQL, Terraform)..."
              value={newSkill}
              onChange={(e) => setNewSkill(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  e.preventDefault();
                  handleAddSkill(e);
                }
              }}
              className="flex-1 bg-stone-950 border border-stone-800 rounded-xl px-4 py-2.5 text-xs text-white placeholder:text-stone-500 focus:outline-none focus:border-brand-500"
            />
            <button
              type="button"
              onClick={handleAddSkill}
              className="px-4 py-2.5 rounded-xl bg-stone-900 hover:bg-stone-800 text-stone-200 text-xs font-bold border border-stone-800 flex items-center gap-1"
            >
              <Plus className="w-3.5 h-3.5" /> Add
            </button>
          </div>

          {/* Skills Pills */}
          <div className="flex flex-wrap gap-2 pt-2">
            {skills.map((s) => (
              <SkillPill key={s} name={s} onRemove={handleRemoveSkill} size="md" />
            ))}
          </div>
        </div>

        {/* Save CTA */}
        <div className="flex justify-end">
          <button
            type="submit"
            disabled={saving}
            className="px-8 py-3 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm flex items-center gap-2 transition-all disabled:opacity-50"
          >
            <Save className="w-4 h-4" />
            <span>{saving ? 'Saving Changes...' : 'Save Profile Changes'}</span>
          </button>
        </div>
      </form>
    </div>
  );
};
