import React, { useCallback, useEffect, useState } from 'react';
import { CalendarCheck, Shield, CheckCircle2, Clock, RefreshCw, AlertCircle, ArrowRight, LoaderCircle } from 'lucide-react';
import { apiRequest } from '../services/apiClient';

export default function BookingScheduling({ selectedUserId = 'u_ali', setActiveTab }) {
  const [benchmark, setBenchmark] = useState(null);
  const [bookings, setBookings] = useState([]);
  const [loadingBenchmark, setLoadingBenchmark] = useState(true);
  const [loadingBookings, setLoadingBookings] = useState(true);
  const [error, setError] = useState('');

  const loadBookings = useCallback(async () => {
    setLoadingBookings(true);
    try {
      const data = await apiRequest('/bookings', { userId: selectedUserId });
      setBookings(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message || 'Confirmed bookings could not be loaded.');
    } finally {
      setLoadingBookings(false);
    }
  }, [selectedUserId]);

  const runBenchmark = useCallback(async () => {
    setLoadingBenchmark(true);
    setError('');
    try {
      const data = await apiRequest('/csp/demo/exam-groups', { userId: selectedUserId });
      setBenchmark(data);
    } catch (err) {
      setError(err.message || 'CSP benchmark could not be solved.');
    } finally {
      setLoadingBenchmark(false);
    }
  }, [selectedUserId]);

  useEffect(() => {
    let active = true;
    apiRequest('/bookings', { userId: selectedUserId })
      .then((data) => { if (active) setBookings(Array.isArray(data) ? data : []); })
      .catch((err) => { if (active) setError(err.message || 'Confirmed bookings could not be loaded.'); })
      .finally(() => { if (active) setLoadingBookings(false); });
    return () => { active = false; };
  }, [selectedUserId]);

  useEffect(() => {
    let active = true;
    apiRequest('/csp/demo/exam-groups', { userId: selectedUserId })
      .then((data) => { if (active) setBenchmark(data); })
      .catch((err) => { if (active) setError(err.message || 'CSP benchmark could not be solved.'); })
      .finally(() => { if (active) setLoadingBenchmark(false); });
    return () => { active = false; };
  }, [selectedUserId]);

  return (
    <div className="space-y-6 pb-8">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3 pb-4 border-b border-[var(--border-subtle)]">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-[var(--text-primary)]">CSP Scheduler & Resource Allocation</h2>
          <p className="text-xs text-[var(--text-secondary)] mt-1">Live conflict-free assignments and the canonical G1–G6 constraint benchmark.</p>
        </div>
        {setActiveTab && <button type="button" onClick={() => setActiveTab('submit')} className="inline-flex items-center gap-2 rounded-xl bg-[var(--accent-primary)] px-4 py-2.5 text-xs font-bold text-[var(--accent-fg)] hover:bg-[var(--accent-hover)]">Create booking request <ArrowRight className="h-3.5 w-3.5" /></button>}
      </div>

      {error && <div role="alert" className="flex items-start gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-700 dark:text-rose-200"><AlertCircle className="h-4 w-4 mt-0.5 shrink-0" />{error}</div>}

      <section className="bg-[var(--bg-surface)] p-5 sm:p-6 rounded-xl border border-[var(--border-subtle)] shadow-xs">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-[var(--border-subtle)] mb-5">
          <div>
            <div className="flex items-center gap-2"><CalendarCheck className="h-4 w-4 text-[var(--accent-primary)]" /><h3 className="text-sm font-bold text-[var(--text-primary)]">G1–G6 exam scheduling benchmark</h3></div>
            <p className="text-xs text-[var(--text-secondary)] mt-1">Computed by the backend with MRV, LCV, forward checking, and the specified clash constraints.</p>
          </div>
          <button type="button" onClick={runBenchmark} disabled={loadingBenchmark} className="inline-flex items-center justify-center gap-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-muted)] px-3 py-2 text-xs font-semibold text-[var(--text-primary)] hover:border-[var(--border-strong)] disabled:opacity-50">
            {loadingBenchmark ? <LoaderCircle className="h-3.5 w-3.5 animate-spin" /> : <RefreshCw className="h-3.5 w-3.5" />}
            Run solver
          </button>
        </div>

        {!benchmark && loadingBenchmark ? <p className="py-12 text-center text-sm text-[var(--text-muted)]">Solving constraints…</p> : benchmark?.found ? (
          <>
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
              {Object.entries(benchmark.assignment || {}).map(([group, slot]) => (
                <div key={group} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-muted)] p-4 text-center">
                  <p className="text-[10px] uppercase tracking-wider text-[var(--text-muted)]">{group}</p>
                  <p className="mt-1 text-sm font-bold text-[var(--text-primary)]">{slot}</p>
                </div>
              ))}
            </div>
            <div className="mt-4 flex flex-wrap gap-x-5 gap-y-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-muted)] p-3 text-xs text-[var(--text-secondary)]">
              <span className="inline-flex items-center gap-1.5"><CheckCircle2 className="h-3.5 w-3.5 text-emerald-600 dark:text-emerald-300" />Conflict-free solution</span>
              <span>Constraints checked: <strong className="text-[var(--text-primary)]">{benchmark.constraints_checked}</strong></span>
              <span>Backtracks: <strong className="text-[var(--text-primary)]">{benchmark.backtracks}</strong></span>
              <span>Heuristics: {benchmark.heuristics_used?.join(' · ')}</span>
            </div>
          </>
        ) : <p className="py-10 text-center text-sm text-[var(--text-muted)]">{benchmark ? 'No valid assignment was found.' : 'Solver has not run yet.'}</p>}
      </section>

      <section className="bg-[var(--bg-surface)] rounded-xl border border-[var(--border-subtle)] shadow-xs overflow-hidden">
        <div className="flex items-center justify-between gap-3 p-5 border-b border-[var(--border-subtle)]">
          <div><h3 className="text-sm font-bold text-[var(--text-primary)]">Confirmed campus bookings</h3><p className="text-xs text-[var(--text-secondary)] mt-1">Reservations currently blocking rooms and slots in the CSP scheduler.</p></div>
          <button type="button" onClick={loadBookings} disabled={loadingBookings} aria-label="Refresh confirmed bookings" className="p-2 rounded-lg border border-[var(--border-subtle)] text-[var(--text-secondary)] hover:text-[var(--accent-primary)] disabled:opacity-50"><RefreshCw className={`h-4 w-4 ${loadingBookings ? 'animate-spin' : ''}`} /></button>
        </div>
        {loadingBookings && bookings.length === 0 ? <p className="p-8 text-center text-sm text-[var(--text-muted)]">Loading reservations…</p> : bookings.length === 0 ? <p className="p-8 text-center text-sm text-[var(--text-muted)]">No reservations are recorded yet.</p> : (
          <div className="overflow-x-auto"><table className="w-full min-w-[620px] text-left text-xs"><thead className="bg-[var(--bg-muted)] text-[var(--text-muted)] uppercase text-[10px] tracking-wider"><tr><th className="px-4 py-3">Booking</th><th className="px-4 py-3">Resource</th><th className="px-4 py-3">Slot</th><th className="px-4 py-3">Owner</th><th className="px-4 py-3">Attendees</th><th className="px-4 py-3">Confirmed</th></tr></thead><tbody className="divide-y divide-[var(--border-subtle)]">{bookings.map((booking) => <tr key={booking.booking_id}><td className="px-4 py-3 font-mono text-[var(--text-primary)]">{booking.booking_id}</td><td className="px-4 py-3 font-semibold text-[var(--text-primary)]">{booking.resource_id}</td><td className="px-4 py-3"><span className="inline-flex items-center gap-1"><Clock className="h-3 w-3 text-[var(--accent-primary)]" />{booking.slot}</span></td><td className="px-4 py-3 text-[var(--text-secondary)]">{booking.user_id}</td><td className="px-4 py-3 text-[var(--text-secondary)]">{booking.attendees}</td><td className="px-4 py-3 text-[var(--text-muted)]">{booking.confirmed_at ? new Date(booking.confirmed_at).toLocaleString() : '—'}</td></tr>)}</tbody></table></div>
        )}
      </section>

      <div className="flex items-start gap-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-muted)] p-4 text-xs text-[var(--text-secondary)]"><Shield className="h-4 w-4 shrink-0 text-[var(--accent-primary)]" /><p><strong className="text-[var(--text-primary)]">Authorization order:</strong> real bookings are checked by Logic/KB before the CSP solver attempts an assignment. The benchmark above demonstrates the solver independently.</p></div>
    </div>
  );
}
