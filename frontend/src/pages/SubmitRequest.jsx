import React, { useState } from 'react';
import {
  Send,
  CheckCircle2,
  AlertCircle,
  Clock,
  Layers,
  ArrowRight,
  Shield,
  Activity,
  Compass,
  Calendar,
  Brain,
  Eye,
  MapPin,
  ExternalLink,
} from 'lucide-react';
import { apiRequest } from '../services/apiClient';
import CampusGraphMap from '../components/campus/CampusGraphMap';

const REQUEST_TYPES = [
  {
    id: 'Navigation_Only',
    label: 'Navigation Only',
    desc: 'Runs Search directly (BFS / UCS / A*). Skips ANN, Logic, and CSP.',
    modules: ['Search'],
  },
  {
    id: 'Eligibility_Check',
    label: 'Eligibility Check',
    desc: 'Runs Logic / KB to prove eligibility or explain rejection. Skips ANN, CSP, Search.',
    modules: ['Logic / KB'],
  },
  {
    id: 'Booking_or_Scheduling',
    label: 'Booking or Scheduling',
    desc: 'Runs Logic / KB for room authorization, then CSP for conflict-free slot allocation.',
    modules: ['Logic / KB', 'CSP Scheduler'],
  },
  {
    id: 'Urgent_Service_Request',
    label: 'Urgent Service Request',
    desc: 'Runs ANN Priority Predictor (Perceptron & MLP) to estimate priority advisory.',
    modules: ['ANN Priority'],
  },
  {
    id: 'Full_Service_Request',
    label: 'Full Service Request',
    desc: 'Executes ANN → Logic/KB (gatekeeper) → CSP → Search.',
    modules: ['ANN Priority', 'Logic / KB', 'CSP Scheduler', 'Search'],
  },
];

const CAMPUS_LOCATIONS = [
  'Main_Gate',
  'Parking',
  'Admin_Block',
  'Student_Services',
  'Exam_Hall',
  'Seminar_Room',
  'Library',
  'AI_Lab',
  'Science_Block',
  'Cafeteria',
  'Bus_Stop',
  'Medical_Center',
  'Hostel',
];

export default function SubmitRequest({
  selectedUserId,
  currentUserObj,
  setActiveTab,
  onUpdateNavigation,
  onOpenNavigationStudio,
}) {
  const [requestType, setRequestType] = useState('Full_Service_Request');
  const [origin, setOrigin] = useState('Hostel');
  const [destination, setDestination] = useState('Library');
  const [graphMode, setGraphMode] = useState('weighted');
  const [algorithm, setAlgorithm] = useState('A*');

  // Eligibility fields
  const [course, setCourse] = useState('AI');
  const [resource, setResource] = useState('Lab1');

  // Booking fields
  const [resourceType, setResourceType] = useState('lab');
  const [preferredSlot, setPreferredSlot] = useState('Mon-10');
  const [attendees, setAttendees] = useState(25);

  // Urgent fields
  const [severity, setSeverity] = useState(4);
  const [timeSensitivity, setTimeSensitivity] = useState(4);
  const [crowdLevel, setCrowdLevel] = useState(3);
  const [description, setDescription] = useState('Urgent lab access needed for course project.');

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [activeModuleFocus, setActiveModuleFocus] = useState(null);
  const [showMapPreview, setShowMapPreview] = useState(false);
  const [routePreview, setRoutePreview] = useState(null);
  const [routePreviewLoading, setRoutePreviewLoading] = useState(false);
  const [routePreviewError, setRoutePreviewError] = useState('');

  const handleOriginChange = (newOrigin) => {
    setOrigin(newOrigin);
    setResult(null);
    if (onUpdateNavigation) {
      onUpdateNavigation({
        origin: newOrigin,
        destination,
        graphMode,
        routeResult: null,
      });
    }
  };

  const handleDestinationChange = (newDest) => {
    setDestination(newDest);
    setResult(null);
    if (onUpdateNavigation) {
      onUpdateNavigation({
        origin,
        destination: newDest,
        graphMode,
        routeResult: null,
      });
    }
  };

  const handleGraphModeChange = (newMode) => {
    setGraphMode(newMode);
    setResult(null);
    if (onUpdateNavigation) {
      onUpdateNavigation({
        origin,
        destination,
        graphMode: newMode,
        routeResult: null,
      });
    }
  };

  const handleRoutePreview = async () => {
    setRoutePreviewLoading(true);
    setRoutePreviewError('');
    try {
      const response = await apiRequest('/navigation/route', {
        method: 'POST',
        body: { origin, destination, graph_mode: graphMode },
        userId: selectedUserId,
      });
      if (!response?.route?.found) {
        throw new Error(response?.route?.reason || 'No route was found between these locations.');
      }
      setRoutePreview(response.route);
      setShowMapPreview(true);
      onUpdateNavigation?.({
        origin: response.route.path?.[0] || origin,
        destination: response.route.path?.[response.route.path.length - 1] || destination,
        graphMode,
        routeResult: response.route,
      });
    } catch (err) {
      setRoutePreviewError(err.message || 'Could not load the route preview.');
    } finally {
      setRoutePreviewLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);
    setRoutePreview(null);
    setRoutePreviewError('');
    setShowMapPreview(false);

    const payload = {
      request_type: requestType,
      origin: origin,
      destination: destination,
      graph_mode: graphMode,
      description: description,
    };

    if (requestType === 'Eligibility_Check' || requestType === 'Full_Service_Request') {
      payload.query = {
        action: 'enroll_course',
        subject: course,
      };
    }

    if (requestType === 'Booking_or_Scheduling' || requestType === 'Full_Service_Request') {
      payload.booking = {
        resource_type: resourceType,
        preferred_slots: [preferredSlot],
        attendees: parseInt(attendees, 10),
      };
    }

    if (requestType === 'Urgent_Service_Request' || requestType === 'Full_Service_Request') {
      payload.urgent = {
        severity: parseInt(severity, 10),
        time_sensitivity: parseInt(timeSensitivity, 10),
        crowd_level: parseInt(crowdLevel, 10),
        location: origin,
      };
    }

    try {
      const response = await apiRequest('/requests', {
        method: 'POST',
        body: payload,
        userId: selectedUserId,
      });
      setResult(response);
      if (response && response.route && onUpdateNavigation) {
        onUpdateNavigation({
          origin: response.route.path?.[0] || origin,
          destination: response.route.path?.[response.route.path.length - 1] || destination,
          graphMode: graphMode,
          routeResult: response.route,
        });
      }
    } catch (err) {
      setError(err.message || 'Request failed to execute');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 pb-8">
      {/* Form Column */}
      <div className="lg:col-span-7 space-y-5">
        <div className="bg-[var(--bg-surface)] p-5 sm:p-6 rounded-xl border border-[var(--border-subtle)] shadow-xs">
          <div className="mb-5">
            <h2 className="text-base sm:text-lg font-bold text-[var(--text-primary)]">
              Submit Structured Campus Request
            </h2>
            <p className="text-xs text-[var(--text-secondary)] mt-1">
              Select one of the 5 canonical request types. Input fields dynamically adjust to the chosen pipeline.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Request Type Selector */}
            <div>
              <label className="block text-xs font-bold uppercase tracking-wider text-[var(--text-secondary)] mb-2">
                1. Select Canonical Request Type
              </label>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {REQUEST_TYPES.map((t) => {
                  const isSelected = requestType === t.id;
                  return (
                    <div
                      key={t.id}
                      onClick={() => setRequestType(t.id)}
                      className={`p-3 rounded-xl border cursor-pointer transition-all ${isSelected
                        ? 'border-[var(--accent-primary)] bg-[var(--bg-muted)] shadow-xs ring-1 ring-[var(--accent-primary)]'
                        : 'border-[var(--border-subtle)] hover:border-[var(--border-strong)] bg-[var(--bg-surface)]'
                        }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-[var(--text-primary)]">
                          {t.label}
                        </span>
                        {isSelected && (
                          <CheckCircle2 className="h-4 w-4 text-[var(--accent-primary)] dark:text-[var(--accent-secondary)]" />
                        )}
                      </div>
                      <p className="text-[11px] text-[var(--text-secondary)] mt-1 line-clamp-2">
                        {t.desc}
                      </p>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Dynamic Fields Section */}
            <div className="space-y-4 pt-4 border-t border-[var(--border-subtle)]">
              <label className="block text-xs font-bold uppercase tracking-wider text-[var(--text-secondary)]">
                2. Parameters for {requestType.replace(/_/g, ' ')}
              </label>

              {/* Navigation fields (for Navigation, Full_Service, Urgent) */}
              {(requestType === 'Navigation_Only' ||
                requestType === 'Full_Service_Request' ||
                requestType === 'Urgent_Service_Request') && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 p-4 rounded-xl bg-[var(--bg-muted)] border border-[var(--border-subtle)]">
                  <div>
                    <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                      Origin Location
                    </label>
                    <select
                      value={origin}
                      onChange={(e) => handleOriginChange(e.target.value)}
                      className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                    >
                      {CAMPUS_LOCATIONS.map((loc) => (
                        <option key={loc} value={loc} className="bg-[var(--bg-surface)] text-[var(--text-primary)]">
                          {loc.replace(/_/g, ' ')}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                      Destination Location
                    </label>
                    <select
                      value={destination}
                      onChange={(e) => setDestination(e.target.value)}
                      className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                    >
                      {CAMPUS_LOCATIONS.map((loc) => (
                        <option key={loc} value={loc} className="bg-[var(--bg-surface)] text-[var(--text-primary)]">
                          {loc.replace(/_/g, ' ')}
                        </option>
                      ))}
                    </select>
                  </div>

                  {requestType !== 'Urgent_Service_Request' && (
                    <>
                      <div>
                        <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                          Graph Mode
                        </label>
                        <select
                          value={graphMode}
                          onChange={(e) => handleGraphModeChange(e.target.value)}
                          className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                        >
                          <option value="weighted" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Weighted Graph (A* / UCS)</option>
                          <option value="unweighted" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Unweighted Graph (BFS)</option>
                        </select>
                      </div>

                      <div>
                        <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                          Algorithm Preference
                        </label>
                        <select
                          value={algorithm}
                          onChange={(e) => setAlgorithm(e.target.value)}
                          className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                        >
                          <option value="A*" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">A* (Scaled Euclidean Heuristic)</option>
                          <option value="UCS" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Uniform Cost Search (UCS)</option>
                          <option value="BFS" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Breadth-First Search (BFS)</option>
                        </select>
                      </div>
                    </>
                  )}
                </div>
              )}

              {/* Eligibility fields */}
              {(requestType === 'Eligibility_Check' ||
                requestType === 'Full_Service_Request') && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 p-4 rounded-xl bg-[var(--bg-muted)] border border-[var(--border-subtle)]">
                  <div>
                    <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                      Course to Check
                    </label>
                    <select
                      value={course}
                      onChange={(e) => setCourse(e.target.value)}
                      className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                    >
                      <option value="AI" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">AI (Requires ProgrammingFundamentals)</option>
                      <option value="ProgrammingFundamentals" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">ProgrammingFundamentals</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                      Target Lab / Room
                    </label>
                    <input
                      type="text"
                      value={resource}
                      onChange={(e) => setResource(e.target.value)}
                      className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                      placeholder="e.g. Lab1"
                    />
                  </div>
                </div>
              )}

              {/* Booking & Scheduling fields */}
              {(requestType === 'Booking_or_Scheduling' ||
                requestType === 'Full_Service_Request') && (
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3.5 p-4 rounded-xl bg-[var(--bg-muted)] border border-[var(--border-subtle)]">
                  <div>
                    <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                      Resource Type
                    </label>
                    <select
                      value={resourceType}
                      onChange={(e) => setResourceType(e.target.value)}
                      className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                    >
                      <option value="lab" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Computer Lab</option>
                      <option value="classroom" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Lecture Room</option>
                      <option value="hall" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Auditorium / Hall</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                      Preferred Slot
                    </label>
                    <select
                      value={preferredSlot}
                      onChange={(e) => setPreferredSlot(e.target.value)}
                      className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                    >
                      <option value="Mon-10" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Mon-10 (Monday 10:00 AM)</option>
                      <option value="Tue-14" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Tue-14 (Tuesday 2:00 PM)</option>
                      <option value="Wed-11" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Wed-11 (Wednesday 11:00 AM)</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                      Attendees
                    </label>
                    <input
                      type="number"
                      min="1"
                      max="200"
                      value={attendees}
                      onChange={(e) => setAttendees(parseInt(e.target.value) || 1)}
                      className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                    />
                  </div>
                </div>
              )}

              {/* Urgent Priority fields */}
              {(requestType === 'Urgent_Service_Request' ||
                requestType === 'Full_Service_Request') && (
                <div className="space-y-3.5 p-4 rounded-xl bg-[var(--bg-muted)] border border-[var(--border-subtle)]">
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3.5">
                    <div>
                      <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                        Severity (1-5): {severity}
                      </label>
                      <input
                        type="range"
                        min="1"
                        max="5"
                        value={severity}
                        onChange={(e) => setSeverity(e.target.value)}
                        className="w-full accent-[var(--accent-primary)]"
                      />
                    </div>

                    <div>
                      <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                        Time Sensitivity (1-5): {timeSensitivity}
                      </label>
                      <input
                        type="range"
                        min="1"
                        max="5"
                        value={timeSensitivity}
                        onChange={(e) => setTimeSensitivity(e.target.value)}
                        className="w-full accent-[var(--accent-primary)]"
                      />
                    </div>

                    <div>
                      <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                        Crowd Level (1-5): {crowdLevel}
                      </label>
                      <input
                        type="range"
                        min="1"
                        max="5"
                        value={crowdLevel}
                        onChange={(e) => setCrowdLevel(e.target.value)}
                        className="w-full accent-[var(--accent-primary)]"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                      Problem Description
                    </label>
                    <input
                      type="text"
                      value={description}
                      onChange={(e) => setDescription(e.target.value)}
                      className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                      placeholder="Describe the urgent maintenance or support issue..."
                    />
                  </div>
                </div>
              )}
            </div>

            {/* Submit Button */}
                    <button
                      type="submit"
                      disabled={loading}
                      className="w-full py-3 px-6 rounded-xl font-bold text-xs bg-[var(--accent-primary)] text-[var(--accent-fg)] hover:bg-[var(--accent-hover)] shadow-xs flex items-center justify-center space-x-2 transition active:scale-99 disabled:opacity-50"
                    >
                      {loading ? (
                        <>
                          <div className="animate-spin rounded-full h-4 w-4 border-2 border-current border-t-transparent" />
                          <span>Executing Pipeline...</span>
                        </>
                      ) : (
                        <>
                          <Send className="h-4 w-4" />
                          <span>Submit Request to FastAPI Backend</span>
                        </>
                      )}
                    </button>
                  </form>
        </div>
        </div>

        {/* Response Column */}
        <div className="lg:col-span-5 space-y-5">
          <div className="bg-[var(--bg-surface)] p-5 sm:p-6 rounded-xl border border-[var(--border-subtle)] shadow-xs min-h-[500px] flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between pb-3 border-b border-[var(--border-subtle)]">
                <h3 className="text-sm font-bold text-[var(--text-primary)]">
                  Pipeline Execution Response
                </h3>
                {result && (
                  <span
                    className={`text-[10px] font-mono font-bold uppercase px-2 py-0.5 rounded border ${result.status === 'success' || result.status === 'completed'
                      ? 'bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border-emerald-500/30'
                      : 'bg-amber-500/10 text-amber-700 dark:text-amber-400 border-amber-500/30'
                      }`}
                  >
                    {result.status}
                  </span>
                )}
              </div>

              {/* Error Message */}
              {error && (
                <div className="mt-4 p-3.5 rounded-xl border border-rose-300/60 bg-rose-500/10 text-rose-900 dark:text-rose-200 text-xs flex items-start space-x-2">
                  <AlertCircle className="h-4 w-4 text-rose-600 dark:text-rose-400 shrink-0 mt-0.5" />
                  <div>
                    <h4 className="font-bold">Execution Failed</h4>
                    <p className="mt-0.5 leading-relaxed">{error}</p>
                  </div>
                </div>
              )}

              {/* Initial Placeholder State */}
              {!result && !loading && !error && (
                <div className="py-20 flex flex-col items-center justify-center text-center text-[var(--text-muted)] space-y-3">
                  <div className="p-3.5 rounded-xl bg-[var(--bg-muted)] border border-[var(--border-subtle)] text-[var(--text-secondary)]">
                    <Layers className="h-8 w-8" />
                  </div>
                  <div>
                    <h4 className="text-sm font-bold text-[var(--text-primary)]">Awaiting Input Parameters</h4>
                    <p className="text-xs text-[var(--text-secondary)] max-w-xs mt-1">
                      Select a pipeline request type and click Submit to trace execution across ANN, FOL Logic, CSP, and Search.
                    </p>
                  </div>
                </div>
              )}

              {/* Execution Loading Animation */}
              {loading && (
                <div className="py-24 flex flex-col items-center justify-center space-y-4">
                  <div className="animate-spin rounded-full h-10 w-10 border-2 border-[var(--accent-primary)] border-t-transparent" />
                  <div className="text-center">
                    <p className="text-xs font-bold text-[var(--text-primary)]">Processing Pipeline</p>
                    <p className="text-[11px] text-[var(--text-secondary)] mt-0.5">
                      Coordinating neural inference, logic proof deduction, and CSP constraints...
                    </p>
                  </div>
                </div>
              )}

              {/* Pipeline Execution Details */}
              {result && (
                <div className="mt-4 space-y-4">
                  {/* Executed Stages Strip */}
                  <div>
                    <div className="flex items-center justify-between text-[11px] font-bold uppercase tracking-wider text-[var(--text-muted)] mb-2">
                      <span>Executed Pipeline (Click stage to inspect)</span>
                      {activeModuleFocus && (
                        <button
                          type="button"
                          onClick={() => setActiveModuleFocus(null)}
                          className="text-[10px] text-[var(--accent-secondary)] hover:text-[var(--text-primary)] font-semibold"
                        >
                          Clear Focus
                        </button>
                      )}
                    </div>
                    <div className="flex flex-wrap gap-1.5">
                      {result.pipeline_executed?.map((mod, idx) => {
                        const isFocused = activeModuleFocus === mod;
                        return (
                          <button
                            key={`exec-${idx}`}
                            type="button"
                            onClick={() => {
                              setActiveModuleFocus(mod);
                              if (mod === 'search') {
                                setShowMapPreview((prev) => !prev);
                              }
                            }}
                            className={`text-xs font-bold px-3 py-1.5 rounded-lg border flex items-center space-x-1.5 transition-all shadow-xs cursor-pointer ${isFocused
                              ? 'bg-[var(--accent-primary)] text-[var(--accent-fg)] border-[var(--accent-primary)]'
                              : 'bg-[var(--bg-muted)] text-[var(--text-primary)] border-[var(--border-subtle)] hover:border-[var(--border-strong)]'
                              }`}
                            title={`Click to inspect ${mod} details and map`}
                          >
                            {mod === 'search' && <Compass className="h-3.5 w-3.5" />}
                            {mod === 'ann' && <Brain className="h-3.5 w-3.5" />}
                            {mod === 'logic_kb' && <Shield className="h-3.5 w-3.5" />}
                            {mod === 'csp' && <Calendar className="h-3.5 w-3.5" />}
                            <span className="capitalize">{mod.replace('_', ' ')}</span>
                            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-500" />
                          </button>
                        );
                      })}
                      {result.pipeline_skipped?.map((mod, idx) => (
                        <span
                          key={`skip-${idx}`}
                          className="text-[11px] font-semibold px-2.5 py-1.5 rounded-lg border bg-[var(--bg-muted)] text-[var(--text-muted)] border-[var(--border-subtle)] line-through flex items-center space-x-1"
                          title="Skipped by Router or Gatekeeper"
                        >
                          <span>{mod.replace('_', ' ')}</span>
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Summary Box */}
                  <div className="p-3.5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-muted)] text-xs">
                    <span className="font-bold text-[var(--text-primary)]">Summary: </span>
                    <span className="text-[var(--text-secondary)]">{result.summary}</span>
                  </div>

                  {/* Module Results */}
                  {result.priority && (
                    <div
                      className={`p-3.5 rounded-xl border transition-all ${activeModuleFocus === 'ann'
                        ? 'border-[var(--accent-primary)] bg-[var(--bg-muted)] shadow-xs ring-1 ring-[var(--accent-primary)]'
                        : 'border-[var(--border-subtle)] bg-[var(--bg-muted)]'
                        }`}
                    >
                      <div className="flex items-center justify-between text-xs">
                        <div className="flex items-center space-x-2">
                          <Brain className="h-4 w-4 text-[var(--accent-secondary)]" />
                          <span className="font-bold text-[var(--text-primary)]">ANN Priority</span>
                        </div>
                        <span className="font-bold px-2 py-0.5 rounded text-[10px] bg-[var(--bg-surface)] text-[var(--text-primary)] border border-[var(--border-subtle)]">
                          {result.priority.priority}
                        </span>
                      </div>
                      <p className="text-[11px] text-[var(--text-secondary)] mt-1">
                        Model: {result.priority.model} · Advisory Only: Yes
                      </p>
                      {setActiveTab && (
                        <button
                          type="button"
                          onClick={() => setActiveTab('insights')}
                          className="mt-2 text-[11px] font-semibold text-[var(--accent-secondary)] hover:text-[var(--text-primary)] flex items-center space-x-1"
                        >
                          <span>View Model Weights & Insights</span>
                          <ArrowRight className="h-3 w-3" />
                        </button>
                      )}
                    </div>
                  )}

                  {result.validation && (
                    <div
                      className={`p-3.5 rounded-xl border transition-all ${activeModuleFocus === 'logic_kb'
                        ? 'border-[var(--accent-primary)] bg-[var(--bg-muted)] shadow-xs ring-1 ring-[var(--accent-primary)]'
                        : 'border-[var(--border-subtle)] bg-[var(--bg-muted)]'
                        }`}
                    >
                      <div className="flex items-center justify-between text-xs">
                        <div className="flex items-center space-x-2">
                          <Shield className="h-4 w-4 text-[var(--accent-secondary)]" />
                          <span className="font-bold text-[var(--text-primary)]">Logic / KB Validation</span>
                        </div>
                        <span
                          className={`font-bold px-2 py-0.5 rounded text-[10px] ${result.validation.allowed
                            ? 'bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-500/20'
                            : 'bg-rose-500/10 text-rose-700 dark:text-rose-400 border border-rose-500/20'
                            }`}
                        >
                          {result.validation.allowed ? 'ALLOWED' : 'DENIED'}
                        </span>
                      </div>
                      <p className="text-[11px] text-[var(--text-secondary)] mt-1">
                        {result.validation.explanation}
                      </p>
                      {setActiveTab && (
                        <button
                          type="button"
                          onClick={() => setActiveTab('eligibility')}
                          className="mt-2 text-[11px] font-semibold text-[var(--accent-secondary)] hover:text-[var(--text-primary)] flex items-center space-x-1"
                        >
                          <span>Inspect KB Rules & Proof Trace</span>
                          <ArrowRight className="h-3 w-3" />
                        </button>
                      )}
                    </div>
                  )}

                  {result.assignment && (
                    <div
                      className={`p-3.5 rounded-xl border transition-all ${activeModuleFocus === 'csp'
                        ? 'border-[var(--accent-primary)] bg-[var(--bg-muted)] shadow-xs ring-1 ring-[var(--accent-primary)]'
                        : 'border-[var(--border-subtle)] bg-[var(--bg-muted)]'
                        }`}
                    >
                      <div className="flex items-center justify-between text-xs">
                        <div className="flex items-center space-x-2">
                          <Calendar className="h-4 w-4 text-[var(--accent-secondary)]" />
                          <span className="font-bold text-[var(--text-primary)]">CSP Slot Allocation</span>
                        </div>
                        <span className="font-bold text-[var(--accent-primary)] dark:text-[var(--accent-secondary)] text-[10px]">
                          {result.assignment.found ? 'Allocated' : 'No Slot'}
                        </span>
                      </div>
                      <span className="font-bold text-[var(--accent-primary)] dark:text-[var(--text-primary)] text-[10px]">
                        {result.assignment.found ? 'Allocated' : 'No Slot'}
                      </span>
                    </div>
                  )}

                  {/* Navigation Route Section */}
                  {!result.route && ['Urgent_Service_Request', 'Full_Service_Request'].includes(requestType) && (
                    <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-muted)] space-y-3">
                      <div className="flex items-center gap-2 text-xs font-bold text-[var(--text-primary)]">
                        <Compass className="h-4 w-4 text-[var(--accent-secondary)]" />
                        <span>Navigation Map Preview</span>
                      </div>
                      <p className="text-xs text-[var(--text-secondary)]">
                        Route planning is separate from this request pipeline. Previewing a route does not change its authorization result.
                      </p>
                      {routePreviewError && <p role="alert" className="text-xs text-rose-600 dark:text-rose-300">{routePreviewError}</p>}
                      {!routePreview && (
                        <button
                          type="button"
                          onClick={handleRoutePreview}
                          disabled={routePreviewLoading}
                          className="py-2 px-3 rounded-lg text-xs font-bold border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] hover:border-[var(--border-strong)] disabled:opacity-60 transition"
                        >
                          {routePreviewLoading ? 'Calculating route…' : 'Calculate route & show 3D map'}
                        </button>
                      )}
                      {routePreview && (
                        <>
                          <p className="text-xs font-mono text-[var(--text-primary)]">{routePreview.path?.join(' → ')}</p>
                          <button
                            type="button"
                            onClick={() => setShowMapPreview((prev) => !prev)}
                            className="py-1.5 px-3 rounded-lg text-xs font-bold border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] hover:border-[var(--border-strong)] transition"
                          >
                            {showMapPreview ? 'Hide 3D Map' : 'View on 3D Map'}
                          </button>
                          {setActiveTab && (
                            <button
                              type="button"
                              onClick={() => {
                                const navData = {
                                  origin: routePreview.path?.[0] || origin,
                                  destination: routePreview.path?.[routePreview.path.length - 1] || destination,
                                  graphMode,
                                  routeResult: routePreview,
                                };
                                if (onOpenNavigationStudio) {
                                  onOpenNavigationStudio(navData);
                                } else {
                                  setActiveTab('navigation');
                                }
                              }}
                              className="py-1.5 px-3 rounded-lg text-xs font-bold border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] hover:border-[var(--border-strong)] transition inline-flex items-center gap-1.5"
                            >
                              <ExternalLink className="h-3.5 w-3.5 text-[var(--accent-secondary)]" />
                              <span>Full Navigation Studio</span>
                            </button>
                          )}
                          {showMapPreview && (
                            <CampusGraphMap
                              origin={routePreview.path?.[0]}
                              destination={routePreview.path?.[routePreview.path.length - 1]}
                              activePath={routePreview.path || []}
                            />
                          )}
                        </>
                      )}
                    </div>
                  )}
                  {result.route && (
                    <div
                      className={`p-4 rounded-xl border transition-all space-y-3 ${activeModuleFocus === 'search' || showMapPreview
                        ? 'border-[var(--accent-primary)] bg-[var(--bg-muted)] shadow-xs ring-1 ring-[var(--accent-primary)]'
                        : 'border-[var(--border-subtle)] bg-[var(--bg-muted)]'
                        }`}
                    >
                      <div className="flex items-center justify-between text-xs">
                        <div className="flex items-center space-x-2">
                          <Compass className="h-4 w-4 text-[var(--accent-secondary)]" />
                          <span className="font-bold text-[var(--text-primary)]">Navigation Route</span>
                        </div>
                        <span className="font-bold px-2 py-0.5 rounded text-[10px] bg-[var(--bg-surface)] text-[var(--text-primary)] border border-[var(--border-subtle)]">
                          {result.route.algorithm_used} (Cost: {result.route.total_cost})
                        </span>
                      </div>

                      <div className="p-2.5 rounded-lg bg-[var(--bg-surface)] border border-[var(--border-subtle)] font-mono text-xs text-[var(--text-primary)] flex flex-wrap items-center gap-1.5">
                        {result.route.path?.map((step, sIdx) => (
                          <React.Fragment key={sIdx}>
                            <span className="font-bold text-[var(--accent-primary)] dark:text-[var(--text-primary)]">{step}</span>
                            {sIdx < result.route.path.length - 1 && (
                              <ArrowRight className="h-3 w-3 text-[var(--text-muted)]" />
                            )}
                          </React.Fragment>
                        ))}
                      </div>

                      {/* Action Buttons */}
                      <div className="flex flex-wrap items-center gap-2 pt-1">
                        <button
                          type="button"
                          onClick={() => setShowMapPreview((prev) => !prev)}
                          className="py-1.5 px-3 rounded-lg text-xs font-bold border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] hover:border-[var(--border-strong)] transition flex items-center space-x-1.5 shadow-2xs"
                        >
                          <Eye className="h-3.5 w-3.5 text-[var(--accent-secondary)]" />
                          <span>{showMapPreview ? 'Hide 3D Map' : 'View on 3D Map'}</span>
                        </button>

                        {setActiveTab && (
                          <button
                            type="button"
                            onClick={() => {
                              const isMatchingRoute =
                                result?.route?.path &&
                                result.route.path[0] === origin &&
                                result.route.path[result.route.path.length - 1] === destination;

                              const navData = {
                                origin: origin,
                                destination: destination,
                                graphMode: graphMode,
                                routeResult: isMatchingRoute ? result.route : null,
                              };
                              if (onOpenNavigationStudio) {
                                onOpenNavigationStudio(navData);
                              } else {
                                setActiveTab('navigation');
                              }
                            }}
                            className="py-1.5 px-3 rounded-lg text-xs font-bold border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-primary)] hover:border-[var(--border-strong)] transition flex items-center space-x-1.5 shadow-2xs cursor-pointer"
                          >
                            <ExternalLink className="h-3.5 w-3.5 text-[var(--accent-secondary)]" />
                            <span>Full Navigation Studio</span>
                          </button>
                        )}
                      </div>

                      {/* Inline Interactive 3D Campus Map */}
                      {showMapPreview && (
                        <div className="mt-3 pt-3 border-t border-[var(--border-subtle)]">
                          <CampusGraphMap
                            origin={result.route.path?.[0]}
                            destination={result.route.path?.[result.route.path.length - 1]}
                            activePath={result.route.path || []}
                          />
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>

            {result && (
              <div className="pt-3 border-t border-[var(--border-subtle)] text-[11px] text-[var(--text-muted)] flex items-center justify-between">
                <span>Request ID: {result.request_id}</span>
                <span>Latency: {result.processing_ms} ms</span>
              </div>
            )}
          </div>
        </div>
      </div>
      );
}
