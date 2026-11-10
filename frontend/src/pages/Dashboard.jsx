import React, { useState } from 'react';
import {
  Brain,
  ShieldCheck,
  Calendar,
  Compass,
  ArrowRight,
  Layers,
  CheckCircle2,
  Activity,
  Cpu,
  GitBranch,
  ChevronRight,
  Database,
  Terminal,
} from 'lucide-react';

const PIPELINE_MODULES = [
  {
    id: 'preprocessing',
    number: '01',
    name: 'Input Normalizer',
    role: 'Schema Validation & Featurizer',
    type: 'Pre-computation',
    invariant: 'INVAR-1: Strict Schema Typing',
    desc: 'Normalizes synonyms, validates coordinates, and extracts 7-feature ANN numeric vectors.',
    icon: Database,
    status: 'Active',
    metrics: '< 1ms Latency',
  },
  {
    id: 'router',
    number: '02',
    name: 'Request Router',
    role: 'Canonical 5-Way Dispatcher',
    type: 'Routing Engine',
    invariant: 'INVAR-2: Gatekeeper Precedence',
    desc: 'Maps requests to 5 canonical paths. Ensures Logic/KB runs before CSP slot allocation.',
    icon: GitBranch,
    status: 'Enforced',
    metrics: '5 Pipelines',
  },
  {
    id: 'ann',
    number: '03',
    name: 'ANN Priority',
    role: 'Pure NumPy Inference',
    type: 'Neural Network',
    invariant: 'FR-ANN-3: Advisory Only',
    desc: 'Binary Perceptron baseline and 7-4-3-4 multiclass MLP. Outputs priority flags; cannot override logic.',
    icon: Brain,
    status: 'Advisory',
    metrics: '93.7% Accuracy',
  },
  {
    id: 'logic_kb',
    number: '04',
    name: 'FOL Logic KB',
    role: 'Horn Clause Forward Chaining',
    type: 'Deductive Reasoner',
    invariant: 'FR-LOGIC-1: Proof Explanations',
    desc: 'First-Order Logic resolution over rules R1-R8. Authoritative decision gatekeeper.',
    icon: ShieldCheck,
    status: 'Authoritative',
    metrics: '8 Rules (R1-R8)',
  },
  {
    id: 'csp',
    number: '05',
    name: 'CSP Scheduler',
    role: 'Backtracking + MRV / LCV',
    type: 'Constraint Solver',
    invariant: 'FR-CSP-2: Zero Overlap',
    desc: 'Allocates conflict-free lab and room slots across resources and attendees.',
    icon: Calendar,
    status: 'Enforced',
    metrics: 'G1-G6 Constraints',
  },
  {
    id: 'search',
    number: '06',
    name: 'Search & Routing',
    role: 'A* / UCS / BFS Spatial Graph',
    type: 'Heuristic Search',
    invariant: 'FR-SEARCH-1: Scaled Euclidean',
    desc: 'Calculates optimal paths across 13 nodes and 19 edges with dynamic cost evaluation.',
    icon: Compass,
    status: 'Optimal',
    metrics: '13 Nodes / 19 Edges',
  },
  {
    id: 'response',
    number: '07',
    name: 'Unified Envelope',
    role: 'Response Aggregation',
    type: 'Envelope Layer',
    invariant: 'INVAR-5: Error Isolation',
    desc: 'Assembles execution trace, step telemetry, explainable deductions, and error isolation.',
    icon: Terminal,
    status: 'Ready',
    metrics: 'Unified JSON',
  },
];

export default function Dashboard({
  health,
  backendHealthy,
  setActiveTab,
  currentUserObj,
}) {
  const [selectedModule, setSelectedModule] = useState(PIPELINE_MODULES[3]); // Default to Logic KB

  return (
    <div className="space-y-5 pb-8 select-none">
      {/* 1. Sleek Command Header */}
      <div className="ai-hero flex flex-col sm:flex-row sm:items-center justify-between gap-5 p-6 sm:p-8 rounded-2xl">
        <div className="relative z-10 max-w-2xl">
          <div className="ai-kicker flex items-center gap-2 text-[10px] font-bold uppercase mb-3">
            <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent-primary)] shadow-[0_0_10px_var(--accent-primary)]" />
            AI-powered campus assistant
          </div>
          <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight text-[var(--text-primary)]">
            Your campus, <span className="text-[var(--accent-primary)]">in sync.</span>
          </h1>
          <p className="text-sm text-[var(--text-secondary)] mt-2 max-w-xl leading-relaxed">
            Get help with campus services, eligibility, room bookings, and routes from one intelligent workspace.
          </p>
          <div className="flex flex-wrap gap-2 mt-5">
            {[
              { label: 'Check eligibility', tab: 'eligibility' },
              { label: 'Find a room', tab: 'booking' },
              { label: 'Plan a route', tab: 'navigation' },
            ].map((suggestion) => (
              <button
                key={suggestion.tab}
                type="button"
                onClick={() => setActiveTab(suggestion.tab)}
                className="ai-suggestion rounded-full px-3 py-1.5 text-[11px] font-medium text-[var(--text-secondary)] cursor-pointer"
              >
                {suggestion.label}
              </button>
            ))}
          </div>
        </div>

        {/* Quick Launch Buttons */}
        <div className="relative z-10 flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setActiveTab('submit')}
            className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl text-xs font-bold bg-[var(--accent-primary)] text-[var(--accent-fg)] hover:bg-[var(--accent-hover)] transition-colors shadow-md cursor-pointer"
          >
            <Brain className="h-4 w-4" />
            <span>Ask CampusAI</span>
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('navigation')}
            className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl text-xs font-semibold border border-[var(--border-strong)] bg-[var(--bg-surface)]/75 text-[var(--text-primary)] hover:bg-[var(--bg-muted)] transition-colors cursor-pointer"
          >
            <Compass className="h-3.5 w-3.5 text-[var(--accent-primary)]" />
            <span>3D Spatial Map</span>
          </button>
        </div>
      </div>

      {/* 2. Integrated Telemetry Ticker Strip (Linear Ticker Style) */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-2.5">
        <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] flex items-center justify-between">
          <div>
            <span className="text-[10px] font-mono uppercase text-[var(--text-muted)] tracking-wider block">AI Engine</span>
            <span className="text-sm font-bold font-mono text-[var(--text-primary)]">7 Pipelines</span>
          </div>
          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[var(--bg-muted)] text-[var(--accent-primary)] font-bold">
            Classical + ANN
          </span>
        </div>

        <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] flex items-center justify-between">
          <div>
            <span className="text-[10px] font-mono uppercase text-[var(--text-muted)] tracking-wider block">Spatial Graph</span>
            <span className="text-sm font-bold font-mono text-[var(--text-primary)]">13 Nodes · 19 Edges</span>
          </div>
          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[var(--bg-muted)] text-[var(--text-secondary)] font-semibold">
            BFS / UCS / A*
          </span>
        </div>

        <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] flex items-center justify-between">
          <div>
            <span className="text-[10px] font-mono uppercase text-[var(--text-muted)] tracking-wider block">Logic KB</span>
            <span className="text-sm font-bold font-mono text-[var(--text-primary)]">Horn Clauses</span>
          </div>
          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[var(--bg-muted)] text-emerald-500 font-bold">
            Rules R1-R8
          </span>
        </div>

        <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] flex items-center justify-between">
          <div>
            <span className="text-[10px] font-mono uppercase text-[var(--text-muted)] tracking-wider block">FastAPI Server</span>
            <div className="flex items-center space-x-1.5 mt-0.5">
              <span className={`w-2 h-2 rounded-full ${backendHealthy ? 'bg-emerald-500 animate-pulse' : 'bg-rose-500'}`} />
              <span className="text-sm font-bold font-mono text-[var(--text-primary)]">
                {backendHealthy ? 'Connected' : 'Offline'}
              </span>
            </div>
          </div>
          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[var(--bg-muted)] text-[var(--text-secondary)]">
            :8000 CORS
          </span>
        </div>
      </div>

      {/* 3. Interactive Architectural Pipeline DAG */}
      <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4 sm:p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-[var(--border-subtle)]">
          <div>
            <h2 className="text-sm font-bold tracking-tight text-[var(--text-primary)] uppercase font-mono">
              Architectural Pipeline Flow (DAG)
            </h2>
            <p className="text-xs text-[var(--text-muted)]">
              Click any stage in the flow sequence to inspect its formal specification, invariance checks, and guarantees.
            </p>
          </div>
          <span className="text-[10px] font-mono px-2 py-0.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 text-emerald-400 font-bold self-start sm:self-auto">
            100% Deterministic Gatekeeper
          </span>
        </div>

        {/* Pipeline Sequence Nodes Bar */}
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2">
          {PIPELINE_MODULES.map((m) => {
            const Icon = m.icon;
            const isSelected = selectedModule.id === m.id;
            return (
              <button
                key={m.id}
                type="button"
                onClick={() => setSelectedModule(m)}
                className={`p-3 rounded-lg border text-left transition-all duration-150 cursor-pointer relative ${isSelected
                  ? 'bg-[var(--accent-subtle)] border-[var(--accent-primary)] ring-1 ring-[var(--accent-primary)] shadow-xs'
                  : 'bg-[var(--bg-muted)] border-[var(--border-subtle)] hover:border-[var(--border-strong)]'
                  }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="font-mono text-[10px] font-bold text-[var(--text-muted)]">
                    {m.number}
                  </span>
                  <Icon className={`h-3.5 w-3.5 ${isSelected ? 'text-[var(--accent-primary)]' : 'text-[var(--text-muted)]'}`} />
                </div>
                <h3 className="text-xs font-bold text-[var(--text-primary)] truncate">
                  {m.name}
                </h3>
                <span className="text-[10px] font-mono text-[var(--text-muted)] truncate block mt-0.5">
                  {m.status}
                </span>
              </button>
            );
          })}
        </div>

        {/* Selected Module Detail Inspector Card */}
        {selectedModule && (
          <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-muted)]/70 flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div className="space-y-1.5 max-w-2xl">
              <div className="flex items-center space-x-2">
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[var(--bg-surface)] text-[var(--accent-primary)] border border-[var(--border-subtle)] font-bold">
                  Module {selectedModule.number} · {selectedModule.type}
                </span>
                <span className="text-xs font-bold text-[var(--text-primary)]">
                  {selectedModule.name}
                </span>
              </div>
              <p className="text-xs text-[var(--text-secondary)] leading-relaxed">
                {selectedModule.desc}
              </p>
              <div className="text-[11px] font-mono text-emerald-400 font-medium">
                {selectedModule.invariant}
              </div>
            </div>

            <div className="flex items-center space-x-3 shrink-0">
              <div className="text-right">
                <span className="text-[10px] font-mono text-[var(--text-muted)] block">Operational Spec</span>
                <span className="text-xs font-mono font-bold text-[var(--text-primary)]">
                  {selectedModule.metrics}
                </span>
              </div>

              {selectedModule.id === 'search' && (
                <button
                  type="button"
                  onClick={() => setActiveTab('navigation')}
                  className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-[var(--accent-primary)] text-[var(--accent-fg)] hover:opacity-90 transition-opacity cursor-pointer flex items-center space-x-1"
                >
                  <span>Open 3D Map</span>
                  <ChevronRight className="h-3.5 w-3.5" />
                </button>
              )}

              {selectedModule.id === 'ann' && (
                <button
                  type="button"
                  onClick={() => setActiveTab('insights')}
                  className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-[var(--accent-primary)] text-[var(--accent-fg)] hover:opacity-90 transition-opacity cursor-pointer flex items-center space-x-1"
                >
                  <span>Weights</span>
                  <ChevronRight className="h-3.5 w-3.5" />
                </button>
              )}

              {selectedModule.id === 'logic_kb' && (
                <button
                  type="button"
                  onClick={() => setActiveTab('eligibility')}
                  className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-[var(--accent-primary)] text-[var(--accent-fg)] hover:opacity-90 transition-opacity cursor-pointer flex items-center space-x-1"
                >
                  <span>Proof Trace</span>
                  <ChevronRight className="h-3.5 w-3.5" />
                </button>
              )}

              {selectedModule.id === 'csp' && (
                <button
                  type="button"
                  onClick={() => setActiveTab('booking')}
                  className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-[var(--accent-primary)] text-[var(--accent-fg)] hover:opacity-90 transition-opacity cursor-pointer flex items-center space-x-1"
                >
                  <span>CSP Solver</span>
                  <ChevronRight className="h-3.5 w-3.5" />
                </button>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
