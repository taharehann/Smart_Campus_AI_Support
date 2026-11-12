import React, { useState, useEffect } from 'react';
import { Compass, Navigation, ArrowRight, CheckCircle2, RotateCcw } from 'lucide-react';
import { apiRequest } from '../services/apiClient';
import CampusGraphMap from '../components/campus/CampusGraphMap';

const CAMPUS_NODES = [
  { id: 'Main_Gate', name: 'Main Gate' },
  { id: 'Parking', name: 'Parking Lot' },
  { id: 'Admin_Block', name: 'Admin Block' },
  { id: 'Student_Services', name: 'Student Services' },
  { id: 'Exam_Hall', name: 'Exam Hall' },
  { id: 'Seminar_Room', name: 'Seminar Room' },
  { id: 'Library', name: 'Central Library' },
  { id: 'AI_Lab', name: 'AI & Robotics Lab' },
  { id: 'Science_Block', name: 'Science Block' },
  { id: 'Cafeteria', name: 'Campus Cafeteria' },
  { id: 'Bus_Stop', name: 'Campus Bus Stop' },
  { id: 'Medical_Center', name: 'Medical Center' },
  { id: 'Hostel', name: 'Student Hostel' },
];

export default function CampusNavigation({
  selectedUserId,
  navigationParams,
  setNavigationParams,
}) {
  const [origin, setOrigin] = useState(navigationParams?.origin || 'Hostel');
  const [destination, setDestination] = useState(navigationParams?.destination || 'Library');
  const [graphMode, setGraphMode] = useState(navigationParams?.graphMode || 'weighted');
  const [loading, setLoading] = useState(false);
  const [routeResult, setRouteResult] = useState(navigationParams?.routeResult || null);
  const [error, setError] = useState(null);

  const handleComputeRoute = async (e, customOrigin, customDest, customMode) => {
    if (e && e.preventDefault) e.preventDefault();
    const queryOrigin = customOrigin || origin;
    const queryDest = customDest || destination;
    const queryMode = customMode || graphMode;

    if (!queryOrigin || !queryDest) return;
    if (queryOrigin === queryDest) {
      setError('Origin and Destination cannot be the same campus location');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await apiRequest('/requests', {
        method: 'POST',
        body: {
          request_type: 'Navigation_Only',
          origin: queryOrigin,
          destination: queryDest,
          graph_mode: queryMode,
        },
        userId: selectedUserId,
      });

      if (response && response.route) {
        setRouteResult(response.route);
        if (setNavigationParams) {
          setNavigationParams((prev) => ({
            ...prev,
            origin: queryOrigin,
            destination: queryDest,
            graphMode: queryMode,
            routeResult: response.route,
          }));
        }
      }
    } catch (err) {
      setError(err.message || 'Failed to compute route');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (navigationParams) {
      if (navigationParams.origin) setOrigin(navigationParams.origin);
      if (navigationParams.destination) setDestination(navigationParams.destination);
      if (navigationParams.graphMode) setGraphMode(navigationParams.graphMode);
      if (navigationParams.routeResult) setRouteResult(navigationParams.routeResult);
    }
  }, [navigationParams]);

  useEffect(() => {
    if (origin && destination && origin !== destination && !routeResult) {
      handleComputeRoute(null, origin, destination, graphMode);
    }
  }, []);

  const handleNodeClick = (nodeId) => {
    if (!origin || (origin && destination)) {
      setOrigin(nodeId);
      setDestination('');
      setRouteResult(null);
    } else if (origin && !destination) {
      if (nodeId === origin) return;
      setDestination(nodeId);
      handleComputeRoute(null, origin, nodeId, graphMode);
    }
  };

  const handleSwap = () => {
    const tempOrigin = origin;
    const tempDest = destination;
    setOrigin(tempDest);
    setDestination(tempOrigin);
    handleComputeRoute(null, tempDest, tempOrigin, graphMode);
  };

  return (
    <div className="space-y-6 pb-8">
      {/* Title & Stats */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-3 border-b border-[var(--border-subtle)]">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-[var(--text-primary)]">
            Campus Navigation & Heuristic Search
          </h2>
          <p className="text-xs text-[var(--text-secondary)] mt-1">
            Pathfinding on the verified 13-node campus graph using BFS (unweighted) or A* with scaled Euclidean heuristic (weighted).
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <span className="text-xs font-semibold px-3 py-1 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-muted)] text-[var(--text-primary)] font-mono">
            13 Nodes · 19 Weighted Edges
          </span>
        </div>
      </div>

      {/* Main Interactive Map Section */}
      <div className="w-full">
        <CampusGraphMap
          origin={origin}
          destination={destination}
          activePath={routeResult?.path || []}
          onSelectNode={handleNodeClick}
          onSelectOrigin={(id) => {
            setOrigin(id);
            if (id !== destination) {
              handleComputeRoute(null, id, destination, graphMode);
            }
          }}
          onSelectDestination={(id) => {
            setDestination(id);
            if (id !== origin) {
              handleComputeRoute(null, origin, id, graphMode);
            }
          }}
        />
      </div>

      {/* Query Controls & Path Details Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Route Planner Form */}
        <div className="lg:col-span-5 space-y-4">
          <div className="bg-[var(--bg-surface)] p-5 rounded-xl border border-[var(--border-subtle)] shadow-xs">
            <h3 className="text-sm font-bold text-[var(--text-primary)] mb-3 flex items-center justify-between">
              <span className="flex items-center space-x-2">
                <Compass className="h-4 w-4 text-[var(--accent-secondary)]" />
                <span>Configure Pathfinding Query</span>
              </span>
              <button
                type="button"
                onClick={handleSwap}
                className="text-[11px] font-semibold text-[var(--accent-secondary)] hover:text-[var(--text-primary)] flex items-center space-x-1"
                title="Swap Origin and Destination"
              >
                <RotateCcw className="h-3.5 w-3.5" />
                <span>Swap</span>
              </button>
            </h3>

            <form onSubmit={handleComputeRoute} className="space-y-3.5">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                    Origin (Start)
                  </label>
                  <select
                    value={origin}
                    onChange={(e) => {
                      const val = e.target.value;
                      setOrigin(val);
                      if (val !== destination) {
                        handleComputeRoute(null, val, destination, graphMode);
                      }
                    }}
                    className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-muted)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                  >
                    {CAMPUS_NODES.map((node) => (
                      <option key={node.id} value={node.id} className="bg-[var(--bg-surface)] text-[var(--text-primary)]">
                        {node.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                    Destination (Goal)
                  </label>
                  <select
                    value={destination}
                    onChange={(e) => {
                      const val = e.target.value;
                      setDestination(val);
                      if (val !== origin) {
                        handleComputeRoute(null, origin, val, graphMode);
                      }
                    }}
                    className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-muted)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                  >
                    {CAMPUS_NODES.map((node) => (
                      <option key={node.id} value={node.id} className="bg-[var(--bg-surface)] text-[var(--text-primary)]">
                        {node.name}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[var(--text-primary)] mb-1">
                  Graph Mode & Search Algorithm
                </label>
                <select
                  value={graphMode}
                  onChange={(e) => {
                    const val = e.target.value;
                    setGraphMode(val);
                    handleComputeRoute(null, origin, destination, val);
                  }}
                  className="w-full text-xs font-medium rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-muted)] text-[var(--text-primary)] p-2 focus:ring-1 focus:ring-[var(--accent-primary)] focus:outline-none"
                >
                  <option value="weighted" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Weighted Graph (A* with Scaled Heuristic)</option>
                  <option value="unweighted" className="bg-[var(--bg-surface)] text-[var(--text-primary)]">Unweighted Graph (Breadth-First Search)</option>
                </select>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-2.5 px-4 rounded-xl text-xs font-bold bg-[var(--accent-primary)] text-[var(--accent-fg)] hover:bg-[var(--accent-hover)] shadow-xs flex items-center justify-center space-x-2 transition active:scale-99 disabled:opacity-50"
              >
                {loading ? (
                  <span>Executing Shortest Path Search...</span>
                ) : (
                  <>
                    <Navigation className="h-4 w-4" />
                    <span>Find Shortest Path</span>
                  </>
                )}
              </button>
            </form>
          </div>

          {error && (
            <div className="p-3.5 rounded-xl border border-rose-300/60 bg-rose-500/10 text-rose-900 dark:text-rose-200 text-xs">
              <strong>Navigation Error:</strong> {error}
            </div>
          )}
        </div>

        {/* Path Results Column */}
        <div className="lg:col-span-7">
          <div className="bg-[var(--bg-surface)] p-5 rounded-xl border border-[var(--border-subtle)] shadow-xs h-full flex flex-col justify-between">
            {routeResult ? (
              <div className="space-y-4">
                <div className="flex items-center justify-between pb-3 border-b border-[var(--border-subtle)]">
                  <h4 className="text-xs font-bold text-[var(--text-primary)] uppercase tracking-wider">
                    Optimal Search Trajectory
                  </h4>
                  <span className="text-[10px] font-mono font-bold px-2.5 py-0.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-muted)] text-[var(--text-primary)]">
                    {routeResult.algorithm_used} Algorithm
                  </span>
                </div>

                <div className="grid grid-cols-3 gap-3 text-center">
                  <div className="p-3 rounded-xl bg-[var(--bg-muted)] border border-[var(--border-subtle)]">
                    <span className="text-[10px] text-[var(--text-secondary)] uppercase font-bold">Total Cost</span>
                    <p className="text-lg font-black font-mono text-[var(--accent-primary)] dark:text-[var(--text-primary)]">
                      {routeResult.total_cost}
                    </p>
                  </div>
                  <div className="p-3 rounded-xl bg-[var(--bg-muted)] border border-[var(--border-subtle)]">
                    <span className="text-[10px] text-[var(--text-secondary)] uppercase font-bold">Hop Count</span>
                    <p className="text-lg font-black font-mono text-[var(--accent-primary)] dark:text-[var(--text-primary)]">
                      {routeResult.hops}
                    </p>
                  </div>
                  <div className="p-3 rounded-xl bg-[var(--bg-muted)] border border-[var(--border-subtle)]">
                    <span className="text-[10px] text-[var(--text-secondary)] uppercase font-bold">Expanded</span>
                    <p className="text-lg font-black font-mono text-[var(--accent-primary)] dark:text-[var(--text-primary)]">
                      {routeResult.nodes_expanded}
                    </p>
                  </div>
                </div>

                <div>
                  <span className="text-[11px] font-bold text-[var(--text-secondary)]">Path Traversal Sequence:</span>
                  <div className="mt-2.5 flex flex-wrap items-center gap-1.5 font-mono text-xs">
                    {routeResult.path?.map((step, idx) => (
                      <React.Fragment key={idx}>
                        <span
                          className={`px-3 py-1 rounded-lg border font-bold text-xs shadow-xs ${idx === 0
                            ? 'bg-[var(--accent-primary)] text-[var(--accent-fg)] border-[var(--accent-primary)]'
                            : idx === routeResult.path.length - 1
                              ? 'bg-[var(--brand-brown)] text-[var(--accent-fg)] border-[var(--brand-brown)]'
                              : 'bg-[var(--bg-muted)] text-[var(--text-primary)] border-[var(--border-subtle)]'
                            }`}
                        >
                          {step}
                        </span>
                        {idx < routeResult.path.length - 1 && (
                          <ArrowRight className="h-4 w-4 text-[var(--text-muted)] shrink-0" />
                        )}
                      </React.Fragment>
                    ))}
                  </div>
                </div>

                {routeResult.reason && (
                  <p className="text-[11px] text-[var(--text-secondary)] bg-[var(--bg-muted)] p-3 rounded-xl border border-[var(--border-subtle)] leading-relaxed">
                    <strong>Selection Rationale:</strong> {routeResult.reason}
                  </p>
                )}
              </div>
            ) : (
              <div className="py-12 text-center text-[var(--text-muted)] flex flex-col items-center justify-center h-full">
                <Compass className="h-10 w-10 text-[var(--text-muted)] stroke-1 mb-2" />
                <p className="text-xs font-semibold text-[var(--text-primary)]">No route computed yet</p>
                <p className="text-[11px] text-[var(--text-secondary)] mt-1 max-w-xs">
                  Select start and goal locations on the map or dropdowns above and click "Find Shortest Path".
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
