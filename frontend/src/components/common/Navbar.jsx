import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Menu, Search, Bot, Sun, Moon, Sparkles } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useTheme } from '../../context/ThemeContext';

export const Navbar = ({ onToggleSidebar }) => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const { isDark, toggleTheme } = useTheme();

  return (
    <header className="h-16 border-b border-stone-800/80 bg-[#111311]/90 backdrop-blur-xl sticky top-0 z-30 px-4 sm:px-8 flex items-center justify-between transition-colors">
      {/* Left: Mobile Toggle & Context */}
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onToggleSidebar}
          className="p-2 rounded-lg text-stone-400 hover:text-stone-100 hover:bg-stone-800 lg:hidden transition-colors"
          aria-label="Toggle navigation"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div className="hidden sm:flex items-center gap-2 text-xs font-semibold text-stone-400">
          <span className="w-2 h-2 rounded-full bg-brand-400 animate-pulse"></span>
          <span>Intelligent Career Workspace</span>
          <span className="text-stone-600">•</span>
          <span className="text-stone-400 font-mono text-[11px]">RAG + Agent Multi-Tenant Isolation</span>
        </div>
      </div>

      {/* Right: Quick Search, Light/Dark Mode Switcher & Assistant CTA */}
      <div className="flex items-center gap-2.5 sm:gap-3">
        <button
          onClick={() => navigate('/jobs')}
          className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-stone-900 border border-stone-800 text-stone-400 hover:text-stone-200 text-xs transition-colors"
        >
          <Search className="w-3.5 h-3.5" />
          <span>Search opportunities...</span>
          <kbd className="text-[10px] font-mono bg-stone-800 px-1.5 py-0.5 rounded text-stone-400">⌘K</kbd>
        </button>

        {/* Light / Dark Mode Toggle Button */}
        <button
          onClick={toggleTheme}
          type="button"
          className="p-2 rounded-xl border border-stone-800 bg-stone-900 text-stone-300 hover:text-white hover:border-stone-700 transition-all flex items-center gap-1.5 text-xs font-medium shadow-sm"
          title={isDark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
          aria-label="Toggle theme mode"
        >
          {isDark ? (
            <>
              <Sun className="w-4 h-4 text-amber-400 animate-fadeIn" />
              <span className="hidden lg:inline text-[11px]">Light</span>
            </>
          ) : (
            <>
              <Moon className="w-4 h-4 text-brand-400 animate-fadeIn" />
              <span className="hidden lg:inline text-[11px]">Dark</span>
            </>
          )}
        </button>

        <button
          onClick={() => navigate('/assistant')}
          className="px-3.5 py-1.5 rounded-lg bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm flex items-center gap-1.5 transition-all"
        >
          <Bot className="w-3.5 h-3.5" />
          <span>AI Assistant</span>
        </button>
      </div>
    </header>
  );
};
