import React, { useCallback, useEffect, useState } from 'react';
import { Sparkles, Brain, ShieldAlert, Cpu, RefreshCw, AlertCircle, Activity } from 'lucide-react';
import { apiRequest } from '../services/apiClient';

const CLASS_LABELS = ['Low', 'Normal', 'High', 'Urgent'];

function percent(value) {
  return Number.isFinite(value) ? `${(value * 100).toFixed(2)}%` : '—';
}

function Metric({ label, value }) {
  return (
    <div className="flex justify-between gap-3 text-xs">
      <span className="text-[var(--text-muted)] font-medium">{label}</span>
      <span className="font-semibold font-mono text-[var(--text-primary)]">{value ?? '—'}</span>
    </div>
  );
}

export default function AIInsights() {
  const [annData, setAnnData] = useState(null);
  const [summary, setSummary] = useState(null);
  const [metricsError, setMetricsError] = useState('');
  const [summaryError, setSummaryError] = useState('');
  const [loading, setLoading] = useState(true);

  const loadInsights = useCallback(async () => {
    const [metricsResult, summaryResult] = await Promise.allSettled([
      apiRequest('/ann/metrics'),
      apiRequest('/insights/summary'),
    ]);
    if (metricsResult.status === 'fulfilled') setAnnData(metricsResult.value);
    else setMetricsError(metricsResult.reason?.message || 'Model metrics could not be loaded.');
    if (summaryResult.status === 'fulfilled') setSummary(summaryResult.value);
    else setSummaryError(summaryResult.reason?.message || 'Request analytics could not be loaded.');
    setLoading(false);
  }, []);

  useEffect(() => { loadInsights(); }, [loadInsights]);

  const refreshInsights = () => {
    setLoading(true);
    setMetricsError('');
    setSummaryError('');
    loadInsights();
  };

  const comparison = annData?.metrics?.test_comparison;
  const perceptron = comparison?.perceptron_baseline;
  const mlp = comparison?.mlp_multiclass;
  const classes = annData?.metadata?.classes || CLASS_LABELS;
  const confusionMatrix = mlp?.confusion_matrix || [];

  return (
    <div className="space-y-6 pb-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-[var(--border-subtle)]">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-[var(--text-primary)]">AI Insights & Model Evaluation</h2>
          <p className="text-xs text-[var(--text-secondary)] mt-1">Evaluation metrics and request analytics loaded from the active backend data.</p>
        </div>
        <button type="button" onClick={refreshInsights} disabled={loading} className="inline-flex items-center justify-center gap-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-2 text-xs font-semibold text-[var(--text-secondary)] hover:text-[var(--accent-primary)] disabled:opacity-50">
          <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh data
        </button>
      </div>

      {(metricsError || summaryError) && (
        <div role="alert" className="flex items-start gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-700 dark:text-rose-200">
          <AlertCircle className="h-4 w-4 mt-0.5 shrink-0" />
          <div className="space-y-1">{metricsError && <p>Model metrics: {metricsError}</p>}{summaryError && <p>Request analytics: {summaryError}</p>}</div>
        </div>
      )}

      <section aria-label="ANN model results" className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <article className="bg-[var(--bg-surface)] p-5 rounded-xl border border-[var(--border-subtle)] shadow-xs">
          <div className="flex items-center justify-between mb-3"><span className="text-[10px] font-bold px-2 py-1 rounded-full bg-[var(--badge-bg)] text-[var(--badge-text)]">Binary baseline</span><Cpu className="h-4 w-4 text-[var(--accent-secondary)]" /></div>
          <h3 className="text-sm font-bold text-[var(--text-primary)]">Perceptron</h3>
          <p className="text-xs text-[var(--text-secondary)] mt-1">Urgent vs non-urgent classification</p>
          <div className="mt-4 pt-3 border-t border-[var(--border-subtle)] space-y-2.5">
            <Metric label="Test accuracy" value={percent(perceptron?.accuracy)} />
            <Metric label="Urgent F1 score" value={perceptron?.f1_score?.toFixed(4) ?? '—'} />
            <Metric label="Urgent recall" value={percent(perceptron?.recall)} />
          </div>
        </article>

        <article className="bg-[var(--bg-surface)] p-5 rounded-xl border border-[var(--border-subtle)] shadow-xs">
          <div className="flex items-center justify-between mb-3"><span className="text-[10px] font-bold px-2 py-1 rounded-full bg-[var(--badge-bg)] text-[var(--badge-text)]">Multiclass model</span><Brain className="h-4 w-4 text-[var(--accent-secondary)]" /></div>
          <h3 className="text-sm font-bold text-[var(--text-primary)]">MLP ({annData?.metadata?.architecture?.mlp?.layer_sizes?.join(' → ') || mlp?.architecture || '7-4-3-4'})</h3>
          <p className="text-xs text-[var(--text-secondary)] mt-1">Priority classes: {classes.join(', ')}</p>
          <div className="mt-4 pt-3 border-t border-[var(--border-subtle)] space-y-2.5">
            <Metric label="Test accuracy" value={percent(mlp?.accuracy)} />
            <Metric label="Macro F1 score" value={mlp?.macro_f1?.toFixed(4) ?? '—'} />
            <Metric label="Weighted F1 score" value={mlp?.weighted_f1?.toFixed(4) ?? '—'} />
          </div>
        </article>

        <article className="bg-[var(--bg-surface)] p-5 rounded-xl border border-[var(--border-subtle)] shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3"><span className="text-[10px] font-bold px-2 py-1 rounded-full bg-[var(--badge-bg)] text-[var(--badge-text)]">Safety invariant</span><ShieldAlert className="h-4 w-4 text-[var(--accent-secondary)]" /></div>
            <h3 className="text-sm font-bold text-[var(--text-primary)]">Advisory role only</h3>
            <p className="text-xs text-[var(--text-secondary)] mt-2 leading-relaxed">ANN predicts priority. Logic / KB remains responsible for permission and authorization decisions.</p>
          </div>
          <div className="mt-4 pt-3 border-t border-[var(--border-subtle)] text-[11px] font-semibold text-emerald-700 dark:text-emerald-300">Enforced in the request pipeline</div>
        </article>
      </section>

      <section aria-label="Request analytics" className="bg-[var(--bg-surface)] p-5 rounded-xl border border-[var(--border-subtle)] shadow-xs">
        <div className="flex items-center gap-2 mb-4"><Activity className="h-4 w-4 text-[var(--accent-primary)]" /><h3 className="text-sm font-bold text-[var(--text-primary)]">Processed request analytics</h3></div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div><p className="text-[10px] uppercase tracking-wider text-[var(--text-muted)]">Total requests</p><p className="mt-1 text-xl font-bold text-[var(--text-primary)]">{summary?.total_requests ?? (loading ? '…' : '0')}</p></div>
          <div><p className="text-[10px] uppercase tracking-wider text-[var(--text-muted)]">Average latency</p><p className="mt-1 text-xl font-bold text-[var(--text-primary)]">{summary ? `${summary.average_processing_ms} ms` : (loading ? '…' : '—')}</p></div>
          {Object.entries(summary?.by_status || {}).map(([status, count]) => <div key={status}><p className="text-[10px] uppercase tracking-wider text-[var(--text-muted)]">{status}</p><p className="mt-1 text-xl font-bold text-[var(--text-primary)]">{count}</p></div>)}
        </div>
      </section>

      <section className="bg-[var(--bg-surface)] p-5 sm:p-6 rounded-xl border border-[var(--border-subtle)] shadow-xs">
        <h3 className="text-sm font-bold text-[var(--text-primary)] mb-1">MLP test set confusion matrix</h3>
        <p className="text-xs text-[var(--text-secondary)] mb-5">Rows are actual classes; columns are predicted classes. Values come directly from the model evaluation artifact.</p>
        {!confusionMatrix.length ? (
          <p className="text-sm text-[var(--text-muted)] py-8 text-center">{loading ? 'Loading model metrics…' : 'Confusion matrix is unavailable.'}</p>
        ) : (
          <div className="max-w-xl mx-auto overflow-x-auto">
            <table className="w-full text-center text-xs border border-[var(--border-subtle)] rounded-lg overflow-hidden">
              <thead><tr className="bg-[var(--bg-muted)] text-[var(--text-primary)] border-b border-[var(--border-subtle)]"><th className="p-2.5 font-semibold">Actual / Pred.</th>{classes.map((label) => <th key={label} className="p-2.5 font-semibold">{label}</th>)}</tr></thead>
              <tbody className="divide-y divide-[var(--border-subtle)]">
                {confusionMatrix.map((row, rowIndex) => <tr key={classes[rowIndex] || rowIndex}><th className="p-2.5 font-semibold text-[var(--text-primary)] bg-[var(--bg-muted)] text-left pl-3">{classes[rowIndex] || `Class ${rowIndex + 1}`}</th>{row.map((value, columnIndex) => <td key={columnIndex} className={`p-2.5 font-mono ${rowIndex === columnIndex ? 'bg-emerald-500/10 text-emerald-800 dark:text-emerald-300 font-bold' : value > 0 ? 'bg-rose-500/10 text-rose-800 dark:text-rose-300' : 'text-[var(--text-muted)]'}`}>{value}</td>)}</tr>)}
              </tbody>
            </table>
          </div>
        )}
      </section>
      <p className="flex items-center justify-center gap-1.5 text-[10px] text-[var(--text-muted)]"><Sparkles className="h-3 w-3 text-[var(--accent-primary)]" />Metrics reflect the current ANN evaluation files.</p>
    </div>
  );
}
