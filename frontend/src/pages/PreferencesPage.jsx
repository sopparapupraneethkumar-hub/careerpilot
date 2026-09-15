import React, { useState, useEffect } from 'react';
import { Sliders, Save, CheckCircle2, DollarSign, MapPin, Briefcase } from 'lucide-react';
import { profileAPI } from '../services/api';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';

export const PreferencesPage = () => {
  const [preferences, setPreferences] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [status, setStatus] = useState('');

  // Form states
  const [preferredRoles, setPreferredRoles] = useState('');
  const [preferredLocations, setPreferredLocations] = useState('');
  const [workPreference, setWorkPreference] = useState('Remote');
  const [minSalary, setMinSalary] = useState('');
  const [maxSalary, setMaxSalary] = useState('');

  useEffect(() => {
    const fetchPrefs = async () => {
      try {
        const res = await profileAPI.getPreferences();
        if (res.data?.success) {
          const p = res.data.data;
          setPreferences(p);
          setPreferredRoles((p.preferred_roles || []).join(', '));
          setPreferredLocations((p.preferred_locations || []).join(', '));
          setWorkPreference(p.work_preference || 'Remote');
          setMinSalary(p.min_salary || '');
          setMaxSalary(p.max_salary || '');
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    fetchPrefs();
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setStatus('');
    try {
      const rolesArr = preferredRoles.split(',').map((s) => s.trim()).filter(Boolean);
      const locsArr = preferredLocations.split(',').map((s) => s.trim()).filter(Boolean);

      await profileAPI.updatePreferences({
        preferred_roles: rolesArr,
        preferred_locations: locsArr,
        work_preference: workPreference,
        min_salary: minSalary ? Number(minSalary) : null,
        max_salary: maxSalary ? Number(maxSalary) : null,
      });
      setStatus('Career search preferences updated.');
    } catch (err) {
      alert('Save failed');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <LoadingSkeleton type="details" />;

  return (
    <div className="space-y-8 animate-fadeIn max-w-4xl mx-auto">
      {/* Header */}
      <div className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 shadow-card">
        <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300 text-xs font-semibold mb-2">
          <Sliders className="w-3.5 h-3.5" />
          <span>Recommendation Targeting</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white">Career Search Preferences</h1>
        <p className="text-xs sm:text-sm text-stone-400 mt-1">
          Define target titles, compensation targets, and remote/hybrid criteria for AI recommendation weighting.
        </p>
      </div>

      {status && (
        <div className="p-4 rounded-2xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs font-semibold flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
          <span>{status}</span>
        </div>
      )}

      <form onSubmit={handleSave} className="p-6 sm:p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-6 shadow-card">
        <div>
          <label className="block text-xs font-bold text-stone-300 mb-1.5">
            Target Job Titles (Comma-separated)
          </label>
          <input
            type="text"
            placeholder="e.g. Senior Backend Engineer, Lead Python Engineer, AI Systems Architect"
            value={preferredRoles}
            onChange={(e) => setPreferredRoles(e.target.value)}
            className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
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
              <option value="Any">Flexible / Any</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-bold text-stone-300 mb-1.5">Preferred Locations</label>
            <input
              type="text"
              placeholder="e.g. United States, San Francisco, New York"
              value={preferredLocations}
              onChange={(e) => setPreferredLocations(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-bold text-stone-300 mb-1.5">Minimum Annual Salary ($)</label>
            <input
              type="number"
              placeholder="e.g. 140000"
              value={minSalary}
              onChange={(e) => setMinSalary(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-stone-300 mb-1.5">Target Annual Salary ($)</label>
            <input
              type="number"
              placeholder="e.g. 180000"
              value={maxSalary}
              onChange={(e) => setMaxSalary(e.target.value)}
              className="w-full bg-stone-950 border border-stone-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-brand-500"
            />
          </div>
        </div>

        <div className="flex justify-end pt-4 border-t border-stone-800">
          <button
            type="submit"
            disabled={saving}
            className="px-8 py-3 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm flex items-center gap-2 transition-all disabled:opacity-50"
          >
            <Save className="w-4 h-4" />
            <span>{saving ? 'Saving...' : 'Save Preferences'}</span>
          </button>
        </div>
      </form>
    </div>
  );
};
