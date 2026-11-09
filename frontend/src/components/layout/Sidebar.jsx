import React from 'react';
import {
  LayoutDashboard, Send, Compass, CalendarCheck, ShieldCheck, History, Sparkles,
  Layers, ChevronRight, Activity,
} from 'lucide-react';

const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'submit', label: 'Submit request', icon: Send },
  { id: 'navigation', label: 'Campus navigation', icon: Compass, badge: 'A*' },
  { id: 'booking', label: 'Booking & scheduling', icon: CalendarCheck, badge: 'CSP' },
  { id: 'eligibility', label: 'Eligibility checker', icon: ShieldCheck, badge: 'FOL' },
  { id: 'history', label: 'Request history', icon: History },
  { id: 'insights', label: 'AI insights', icon: Sparkles, badge: 'ANN' },
];

export default function Sidebar({ activeTab, setActiveTab, backendHealthy }) {
  return (
    <aside className="app-sidebar w-64 h-screen text-[var(--text-primary)] flex flex-col shrink-0 border-r border-[var(--border-subtle)] bg-[var(--bg-surface)] select-none">
      <div className="h-[76px] px-5 flex items-center gap-3 border-b border-[var(--border-subtle)]">
        <div className="w-10 h-10 rounded-xl flex items-center justify-center bg-[var(--accent-primary)] text-[var(--accent-fg)] shadow-sm">
          <Layers className="h-5 w-5" />
        </div>
        <div className="min-w-0">
          <h1 className="text-[15px] leading-5 font-bold tracking-tight">CampusAI</h1>
          <p className="text-[10px] mt-0.5 tracking-[0.13em] uppercase text-[var(--text-muted)]">Smart campus suite</p>
        </div>
      </div>

      <nav className="flex-1 px-3 py-6 space-y-1 overflow-y-auto">
        <div className="px-3 pb-3 text-[10px] font-semibold uppercase tracking-[0.16em] text-[var(--text-muted)]">
          Workspace
        </div>
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              aria-current={isActive ? 'page' : undefined}
              className={`group w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-[13px] transition-all duration-150 text-left relative cursor-pointer ${isActive
                ? 'bg-[var(--accent-subtle)] text-[var(--accent-primary)] font-semibold'
                : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-muted)]'
                }`}
            >
              <span className="flex items-center gap-3 min-w-0">
                <Icon className={`h-[18px] w-[18px] shrink-0 ${isActive ? 'text-[var(--accent-primary)]' : 'text-[var(--text-muted)] group-hover:text-[var(--text-primary)]'}`} />
                <span className="truncate">{item.label}</span>
              </span>
              {item.badge ? (
                <span className={`text-[9px] font-bold px-1.5 py-0.5 rounded-md ${isActive ? 'bg-[var(--bg-surface)] text-[var(--accent-primary)]' : 'bg-[var(--bg-muted)] text-[var(--text-muted)]'}`}>
                  {item.badge}
                </span>
              ) : (
                <ChevronRight className={`h-3.5 w-3.5 shrink-0 transition-all ${isActive ? 'opacity-70' : 'opacity-0 -translate-x-1 group-hover:opacity-60 group-hover:translate-x-0'}`} />
              )}
            </button>
          );
        })}
      </nav>

      <div className="p-4 border-t border-[var(--border-subtle)]">
        <div className="flex items-center gap-3 px-3 py-3 rounded-xl bg-[var(--bg-muted)]">
          <span className={`w-9 h-9 rounded-lg flex items-center justify-center ${backendHealthy ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400' : 'bg-rose-500/10 text-rose-600 dark:text-rose-400'}`}>
            <Activity className="h-4 w-4" />
          </span>
          <div className="min-w-0 flex-1">
            <p className="text-[11px] font-semibold text-[var(--text-primary)]">API connection</p>
            <p className="text-[10px] mt-0.5 text-[var(--text-muted)]">{backendHealthy ? 'Services are online' : 'Waiting for server'}</p>
          </div>
          <span className={`w-2 h-2 rounded-full ${backendHealthy ? 'bg-emerald-500' : 'bg-rose-500'}`} />
        </div>
      </div>
    </aside>
  );
}
