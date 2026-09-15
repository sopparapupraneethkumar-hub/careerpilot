import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  Sparkles,
  Bot,
  Search,
  Scale,
  Bookmark,
  PlusCircle,
  FileText,
  User,
  Target,
  Sliders,
  Columns3,
  Settings,
  LogOut,
  ChevronRight,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

export const Sidebar = ({ isOpen, onClose }) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const navGroups = [
    {
      label: 'Workspace',
      items: [
        { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
        { name: 'AI Career Assistant', path: '/assistant', icon: Bot, badge: 'Agentic' },
        { name: 'Top Recommendations', path: '/recommendations', icon: Sparkles },
      ],
    },
    {
      label: 'Job Discovery',
      items: [
        { name: 'Search & Explore', path: '/jobs', icon: Search },
        { name: 'Compare Jobs', path: '/jobs/compare', icon: Scale },
        { name: 'Saved Opportunities', path: '/saved-jobs', icon: Bookmark },
        { name: 'Import / Paste Job', path: '/jobs/import', icon: PlusCircle },
      ],
    },
    {
      label: 'Career Assets',
      items: [
        { name: 'Resume & ATS Health', path: '/resumes', icon: FileText },
        { name: 'Candidate Profile', path: '/profile', icon: User },
        { name: 'Skill Gaps & Roadmap', path: '/skill-gaps', icon: Target },
        { name: 'Search Preferences', path: '/preferences', icon: Sliders },
      ],
    },
    {
      label: 'Pipeline',
      items: [
        { name: 'Application Kanban', path: '/applications', icon: Columns3 },
        { name: 'Platform Settings', path: '/settings', icon: Settings },
      ],
    },
  ];

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && (
        <div
          onClick={onClose}
          className="fixed inset-0 bg-black/60 z-40 lg:hidden backdrop-blur-sm transition-opacity"
        />
      )}

      {/* Sidebar Container */}
      <aside
        className={`fixed top-0 left-0 bottom-0 w-64 bg-[#111311] border-r border-stone-800/80 z-50 flex flex-col justify-between transition-transform duration-200 ease-in-out lg:translate-x-0 ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {/* Brand Header */}
        <div>
          <div className="h-16 px-6 flex items-center justify-between border-b border-stone-800/80">
            <NavLink to="/dashboard" className="flex items-center gap-2.5 group">
              <div className="w-8 h-8 rounded-lg cp-logo flex items-center justify-center text-white font-black text-sm shadow-sm transition-transform group-hover:scale-105">
                CP
              </div>
              <div className="flex flex-col">
                <span className="text-sm font-extrabold tracking-tight text-white">CareerPilot</span>
                <span className="text-[10px] text-emerald-500 font-bold tracking-wide">Intelligent Workspace</span>
              </div>
            </NavLink>
          </div>

          {/* Navigation Links */}
          <div className="px-3 py-4 space-y-6 overflow-y-auto max-h-[calc(100vh-140px)] custom-scrollbar">
            {navGroups.map((group, gIdx) => (
              <div key={gIdx} className="space-y-1">
                <span className="px-3 text-[10px] font-bold uppercase tracking-wider text-stone-500 block mb-1.5">
                  {group.label}
                </span>
                {group.items.map((item, iIdx) => {
                  const Icon = item.icon;
                  return (
                    <NavLink
                      key={iIdx}
                      to={item.path}
                      onClick={() => onClose && onClose()}
                      className={({ isActive }) =>
                        `flex items-center justify-between px-3 py-2 rounded-lg text-xs font-medium transition-all ${
                          isActive
                            ? 'bg-brand-500/15 text-brand-300 border border-brand-500/20 shadow-sm'
                            : 'text-stone-400 hover:text-stone-200 hover:bg-stone-900/60'
                        }`
                      }
                    >
                      <div className="flex items-center gap-2.5">
                        <Icon className="w-4 h-4 shrink-0" />
                        <span>{item.name}</span>
                      </div>
                      {item.badge && (
                        <span className="text-[9px] font-bold px-1.5 py-0.5 rounded bg-brand-500/20 text-brand-300 border border-brand-500/30">
                          {item.badge}
                        </span>
                      )}
                    </NavLink>
                  );
                })}
              </div>
            ))}
          </div>
        </div>

        {/* User Footer Card */}
        <div className="p-3 border-t border-stone-800/80 bg-stone-950/40">
          <div className="p-2.5 rounded-xl bg-stone-900/70 border border-stone-800 flex items-center justify-between">
            <div className="flex items-center gap-2.5 overflow-hidden">
              <div className="w-7 h-7 rounded-lg bg-stone-800 border border-stone-700 flex items-center justify-center font-bold text-xs text-brand-300 shrink-0">
                {user?.name?.[0] || 'U'}
              </div>
              <div className="overflow-hidden">
                <p className="text-xs font-bold text-white truncate">{user?.name || 'Candidate'}</p>
                <p className="text-[10px] text-stone-400 truncate">{user?.email}</p>
              </div>
            </div>

            <button
              onClick={handleLogout}
              className="p-1.5 text-stone-400 hover:text-rose-400 transition-colors"
              title="Sign Out"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </aside>
    </>
  );
};
