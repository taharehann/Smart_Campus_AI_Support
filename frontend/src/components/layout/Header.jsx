import React from 'react';
import { Shield, Sun, Moon, ChevronDown } from 'lucide-react';

export default function Header({
  activeTabTitle, users = [], selectedUser, setSelectedUser, currentUserObj, theme, toggleTheme,
}) {
  return (
    <header className="app-header min-h-[76px] bg-[var(--bg-surface)]/95 border-b border-[var(--border-subtle)] px-5 sm:px-8 flex items-center justify-between sticky top-0 z-30 transition-colors">
      <div className="min-w-0">
        <div className="text-[10px] font-semibold tracking-[0.14em] uppercase text-[var(--text-muted)]">CampusAI workspace</div>
        <h2 className="text-lg sm:text-xl font-semibold tracking-tight text-[var(--text-primary)] truncate mt-0.5">{activeTabTitle}</h2>
      </div>

      <div className="flex items-center gap-2 sm:gap-3">
        <div className="hidden xl:flex items-center gap-2 px-3 py-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-muted)] text-[11px] font-medium text-[var(--text-secondary)]">
          <Shield className="h-4 w-4 text-[var(--accent-primary)]" />
          <span>Logic gatekeeper active</span>
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 ml-1" />
        </div>

        <label className="user-picker flex items-center gap-2.5 pl-2 pr-2.5 py-1.5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] hover:border-[var(--border-strong)] transition-colors">
          <div className="w-8 h-8 rounded-lg flex items-center justify-center font-bold text-xs bg-[var(--accent-subtle)] text-[var(--accent-primary)]">
            {currentUserObj?.name ? currentUserObj.name.charAt(0) : 'U'}
          </div>
          <span className="hidden sm:block text-left leading-tight">
            <span className="block text-xs font-semibold text-[var(--text-primary)]">{currentUserObj?.name || 'User'}</span>
            <span className="block text-[10px] mt-0.5 capitalize text-[var(--text-muted)]">{currentUserObj?.role || 'student'}</span>
          </span>
          <span className="relative flex items-center">
            <select value={selectedUser} onChange={(e) => setSelectedUser(e.target.value)} aria-label="Select campus user" className="absolute inset-0 w-full opacity-0 cursor-pointer">
              {users.length > 0 ? users.map((u) => <option key={u.user_id} value={u.user_id}>{u.name} ({u.role})</option>) : <option value="u_ali">Ali (student)</option>}
            </select>
            <ChevronDown className="h-4 w-4 text-[var(--text-muted)] pointer-events-none" />
          </span>
        </label>

        <button type="button" onClick={toggleTheme} className="w-10 h-10 flex items-center justify-center rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-secondary)] hover:text-[var(--accent-primary)] hover:border-[var(--border-strong)] transition-all cursor-pointer" title={`Switch to ${theme === 'dark' ? 'Light' : 'Dark'} Mode`} aria-label="Toggle theme">
          {theme === 'dark' ? <Sun className="h-[18px] w-[18px]" /> : <Moon className="h-[18px] w-[18px]" />}
        </button>
      </div>
    </header>
  );
}
