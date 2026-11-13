import React, { useEffect, useState } from 'react';
import { ShieldCheck, CheckCircle2, XCircle, FileCode, ArrowRight, AlertCircle, LoaderCircle } from 'lucide-react';
import { apiRequest } from '../services/apiClient';

const ACTIONS = [
  { value: 'enroll_course', label: 'Check course eligibility', subject: 'AI' },
  { value: 'use_lab', label: 'Check lab access', subject: 'Lab1' },
  { value: 'book', label: 'Check resource booking', subject: 'Lab1' },
];

export default function EligibilityChecker({ selectedUserId = 'u_ali' }) {
  const [kb, setKb] = useState(null);
  const [kbError, setKbError] = useState('');
  const [action, setAction] = useState(ACTIONS[0].value);
  const [subject, setSubject] = useState(ACTIONS[0].subject);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loadingKb, setLoadingKb] = useState(true);
  const [checking, setChecking] = useState(false);

  useEffect(() => {
    let active = true;
    apiRequest('/kb', { userId: selectedUserId })
      .then((data) => { if (active) setKb(data); })
      .catch((err) => { if (active) setKbError(err.message || 'Knowledge base could not be loaded.'); })
      .finally(() => { if (active) setLoadingKb(false); });
    return () => { active = false; };
  }, [selectedUserId]);

  const onActionChange = (event) => {
    const nextAction = event.target.value;
    setAction(nextAction);
    setSubject(ACTIONS.find((item) => item.value === nextAction)?.subject || '');
    setResult(null);
  };

  const checkEligibility = async (event) => {
    event.preventDefault();
    setChecking(true);
    setError('');
    setResult(null);
    try {
      const response = await apiRequest('/eligibility/check', {
        method: 'POST',
        body: { action, subject: subject.trim() },
        userId: selectedUserId,
      });
      setResult(response.validation || null);
      if (!response.validation) setError('The response did not include a Logic/KB validation result.');
    } catch (err) {
      setError(err.message || 'Eligibility check failed.');
    } finally {
      setChecking(false);
    }
  };

  const rules = Array.isArray(kb?.rules) ? kb.rules : [];
  const facts = Array.isArray(kb?.facts) ? kb.facts : [];

  return (
    <div className="space-y-6 pb-8">
      <div className="pb-4 border-b border-[var(--border-subtle)]">
        <h2 className="text-xl sm:text-2xl font-bold text-[var(--text-primary)]">Logic / Knowledge Base Reasoner</h2>
        <p className="text-xs text-[var(--text-secondary)] mt-1">Run a live entailment check through the authoritative Logic/KB gatekeeper.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 space-y-4">
          <form onSubmit={checkEligibility} className="bg-[var(--bg-surface)] p-5 sm:p-6 rounded-xl border border-[var(--border-subtle)] shadow-xs">
            <h3 className="text-sm font-bold text-[var(--text-primary)] mb-4 flex items-center gap-2"><ShieldCheck className="h-4 w-4 text-[var(--accent-secondary)]" />Query the knowledge base</h3>
            <div className="space-y-4">
              <div>
                <label htmlFor="eligibility-user" className="block text-xs font-semibold text-[var(--text-primary)] mb-1">Active campus user</label>
                <input id="eligibility-user" value={selectedUserId} readOnly className="w-full text-sm rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-muted)] text-[var(--text-secondary)] px-3 py-2" />
              </div>
              <div>
                <label htmlFor="eligibility-action" className="block text-xs font-semibold text-[var(--text-primary)] mb-1">Decision to check</label>
                <select id="eligibility-action" value={action} onChange={onActionChange} className="w-full text-sm rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-muted)] text-[var(--text-primary)] px-3 py-2">
                  {ACTIONS.map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}
                </select>
              </div>
              <div>
                <label htmlFor="eligibility-subject" className="block text-xs font-semibold text-[var(--text-primary)] mb-1">Course or resource ID</label>
                <input id="eligibility-subject" value={subject} onChange={(event) => { setSubject(event.target.value); setResult(null); }} required className="w-full text-sm rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-muted)] text-[var(--text-primary)] px-3 py-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none" />
              </div>
              <button type="submit" disabled={checking || !subject.trim()} className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-[var(--accent-primary)] px-4 py-2.5 text-sm font-bold text-[var(--accent-fg)] hover:bg-[var(--accent-hover)] disabled:opacity-50">
                {checking ? <><LoaderCircle className="h-4 w-4 animate-spin" />Checking rules…</> : <><ShieldCheck className="h-4 w-4" />Check eligibility</>}
              </button>
            </div>
          </form>

          {error && <div role="alert" className="flex gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-sm text-rose-700 dark:text-rose-200"><AlertCircle className="h-4 w-4 mt-0.5 shrink-0" />{error}</div>}

          {result && (
            <section aria-live="polite" className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] shadow-xs">
              <div className="flex items-center justify-between gap-3 mb-3">
                <div className="flex items-center gap-2">{result.allowed ? <CheckCircle2 className="h-5 w-5 text-emerald-600 dark:text-emerald-300" /> : <XCircle className="h-5 w-5 text-rose-600 dark:text-rose-300" />}<h3 className="text-sm font-bold text-[var(--text-primary)]">{result.allowed ? 'Allowed by the knowledge base' : 'Not allowed by the knowledge base'}</h3></div>
                <span className="text-[10px] font-bold uppercase px-2 py-1 rounded-full bg-[var(--badge-bg)] text-[var(--badge-text)]">{result.entailed ? 'Entailed' : 'Not entailed'}</span>
              </div>
              <p className="font-mono text-xs text-[var(--text-primary)] bg-[var(--bg-muted)] rounded-lg px-3 py-2">Goal: {result.goal}</p>
              <p className="text-xs text-[var(--text-secondary)] mt-3 leading-relaxed">{result.explanation}</p>
              {result.proof_trace?.length > 0 && <div className="mt-4"><h4 className="text-xs font-semibold text-[var(--text-primary)] mb-2">Proof trace</h4><ol className="space-y-1.5">{result.proof_trace.map((step, index) => <li key={`${index}-${step}`} className="text-xs text-[var(--text-secondary)] flex gap-2"><span className="font-mono text-[var(--accent-primary)]">{String(index + 1).padStart(2, '0')}</span><span>{step}</span></li>)}</ol></div>}
              {result.missing_premises?.length > 0 && <div className="mt-4"><h4 className="text-xs font-semibold text-[var(--text-primary)] mb-2">Unproven premises</h4><ul className="space-y-1">{result.missing_premises.map((premise, index) => <li key={`${index}-${premise}`} className="text-xs text-rose-700 dark:text-rose-200">• {premise}</li>)}</ul></div>}
            </section>
          )}

          <section className="bg-[var(--bg-surface)] p-5 rounded-xl border border-[var(--border-subtle)] shadow-xs">
            <h3 className="text-xs font-bold text-[var(--text-primary)] uppercase tracking-wider mb-3">Knowledge base facts {loadingKb && '· loading'}</h3>
            {kbError ? <p role="alert" className="text-xs text-rose-700 dark:text-rose-200">{kbError}</p> : <div className="space-y-1.5 font-mono text-xs">{facts.map((fact, index) => <div key={`${index}-${fact}`} className="px-3 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-muted)] text-[var(--text-primary)]">{fact}</div>)}</div>}
          </section>
        </div>

        <section className="lg:col-span-7 bg-[var(--bg-surface)] p-5 sm:p-6 rounded-xl border border-[var(--border-subtle)] shadow-xs">
          <div className="flex items-center gap-2 mb-1"><FileCode className="h-4 w-4 text-[var(--accent-primary)]" /><h3 className="text-sm font-bold text-[var(--text-primary)]">Active Horn-clause rules</h3></div>
          <p className="text-xs text-[var(--text-secondary)] mb-4">Rules loaded from the backend knowledge base used by live eligibility decisions.</p>
          {kbError ? <p role="alert" className="text-xs text-rose-700 dark:text-rose-200">{kbError}</p> : loadingKb ? <p className="text-xs text-[var(--text-muted)] py-8 text-center">Loading active rules…</p> : (
            <div className="space-y-2">
              {rules.map((rule) => (
                <div key={rule.id} className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-muted)] flex items-center gap-3">
                  <span className="shrink-0 text-xs font-mono font-bold px-2 py-1 rounded bg-[var(--bg-surface)] text-[var(--text-primary)] border border-[var(--border-subtle)]">{rule.id}</span>
                  <span className="min-w-0 flex-1 font-mono text-xs text-[var(--text-secondary)] break-words">{(rule.if || []).join(' ∧ ') || 'true'}</span>
                  <ArrowRight className="h-3.5 w-3.5 text-[var(--text-muted)] shrink-0" />
                  <span className="min-w-0 font-mono text-xs font-semibold text-[var(--accent-primary)] break-words">{rule.then}</span>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
