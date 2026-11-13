import React, { useCallback, useEffect, useState } from 'react';
import { History, CheckCircle2, XCircle, Clock, Filter, RefreshCw, AlertCircle } from 'lucide-react';
import { apiRequest } from '../services/apiClient';

const REQUEST_TYPES = [
  'Navigation_Only',
  'Eligibility_Check',
  'Booking_or_Scheduling',
  'Urgent_Service_Request',
  'Full_Service_Request',
];

function formatType(type = '') {
  return type.replace(/_/g, ' ');
}

function formatLatency(value) {
  return Number.isFinite(value) && value >= 0 && value <= 60_000
    ? `${value} ms`
    : 'Unavailable';
}

export default function RequestHistory({ selectedUserId = 'u_ali' }) {
  const [filterType, setFilterType] = useState('ALL');
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadHistory = useCallback(async () => {
    try {
      const data = await apiRequest('/requests?limit=200', { userId: selectedUserId });
      setRecords(Array.isArray(data) ? data : []);
      setError('');
    } catch (err) {
      setError(err.message || 'Could not load request history.');
    } finally {
      setLoading(false);
    }
  }, [selectedUserId]);

  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  const filtered = filterType === 'ALL'
    ? records
    : records.filter((record) => record.request_type === filterType);

  return (
    <div className="space-y-6 pb-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-[var(--border-subtle)]">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-[var(--text-primary)]">Request History</h2>
          <p className="text-xs text-[var(--text-secondary)] mt-1">Live record of requests processed by the CampusAI pipeline.</p>
        </div>

        <div className="flex items-center gap-2">
          <Filter className="h-4 w-4 text-[var(--text-muted)]" />
          <select
            value={filterType}
            onChange={(event) => setFilterType(event.target.value)}
            aria-label="Filter request history by type"
            className="text-xs font-semibold rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
          >
            <option value="ALL">All request types</option>
            {REQUEST_TYPES.map((type) => <option key={type} value={type}>{formatType(type)}</option>)}
          </select>
          <button
            type="button"
            onClick={() => { setLoading(true); setError(''); loadHistory(); }}
            disabled={loading}
            aria-label="Refresh request history"
            className="p-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-secondary)] hover:text-[var(--accent-primary)] disabled:opacity-50"
          >
            <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {error && (
        <div role="alert" className="flex items-start gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-700 dark:text-rose-200">
          <AlertCircle className="h-4 w-4 mt-0.5 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <div className="bg-[var(--bg-surface)] rounded-xl border border-[var(--border-subtle)] shadow-xs overflow-hidden">
        {loading && records.length === 0 ? (
          <div className="py-16 text-center text-sm text-[var(--text-muted)]">Loading request history…</div>
        ) : !error && filtered.length === 0 ? (
          <div className="py-16 px-6 text-center">
            <History className="h-8 w-8 mx-auto text-[var(--accent-primary)] opacity-70" />
            <p className="mt-3 text-sm font-semibold text-[var(--text-primary)]">No matching requests</p>
            <p className="mt-1 text-xs text-[var(--text-muted)]">Submitted requests will appear here after processing.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px] text-left text-xs">
              <thead className="border-b border-[var(--border-subtle)] bg-[var(--bg-muted)] text-[var(--text-secondary)] uppercase font-semibold tracking-wider text-[10px]">
                <tr>
                  <th className="py-3 px-4">Request ID</th>
                  <th className="py-3 px-4">Type</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4">Latency</th>
                  <th className="py-3 px-4">Summary</th>
                  <th className="py-3 px-4">Modules</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--border-subtle)]">
                {filtered.map((record) => {
                  const isSuccess = ['completed', 'triaged'].includes(String(record.status).toLowerCase());
                  return (
                    <tr key={record.request_id} className="hover:bg-[var(--bg-muted)]/50 transition-colors">
                      <td className="py-3.5 px-4 font-mono font-semibold text-[var(--text-primary)]">{record.request_id}</td>
                      <td className="py-3.5 px-4 text-[var(--text-secondary)]">{formatType(record.request_type)}</td>
                      <td className="py-3.5 px-4">
                        <span className={`inline-flex items-center gap-1 px-2 py-1 rounded-full font-bold text-[10px] border ${isSuccess ? 'bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border-emerald-500/20' : 'bg-rose-500/10 text-rose-700 dark:text-rose-300 border-rose-500/20'}`}>
                          {isSuccess ? <CheckCircle2 className="h-3 w-3" /> : <XCircle className="h-3 w-3" />}
                          {String(record.status || 'unknown').toUpperCase()}
                        </span>
                      </td>
                      <td className="py-3.5 px-4 whitespace-nowrap text-[var(--text-muted)]">
                        <span className="inline-flex items-center gap-1"><Clock className="h-3 w-3" />{formatLatency(record.processing_ms)}</span>
                      </td>
                      <td className="py-3.5 px-4 max-w-sm text-[var(--text-secondary)]">{record.summary || record.explanation}</td>
                      <td className="py-3.5 px-4 text-[var(--text-muted)]">{record.pipeline_executed?.join(' → ') || '—'}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
      <p className="text-[11px] text-[var(--text-muted)] text-right">Showing {filtered.length} of {records.length} requests</p>
    </div>
  );
}
