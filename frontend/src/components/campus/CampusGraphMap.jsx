import React, { useState, useMemo, useRef, useEffect } from 'react';
import {
  Compass,
  Layers,
  Sparkles,
  Maximize2,
  Minimize2,
  RotateCcw,
  Navigation,
  Eye,
  Info,
  MapPin,
  Sliders,
  CheckCircle2,
  ArrowRight,
  ShieldAlert,
  Zap,
} from 'lucide-react';

/**
 * 13 Verified Ground-Truth Campus Nodes (PDF Table & Coordinates)
 * Layout coordinates: x in [0..10], y in [0..5]
 * Each node is assigned a non-colliding label placement quadrant and 3D architectural profile.
 */
export const CAMPUS_NODES_CONFIG = {
  Main_Gate: {
    id: 'Main_Gate',
    name: 'Main Gate',
    code: 'MG-01',
    x: 0,
    y: 4,
    category: 'Transit & Entry',
    buildingHeight: 28,
    // Label quadrant: Far left-top, clearing Parking to the right
    labelPos: { dx: -78, dy: -28, anchor: 'end' },
    iconType: 'gate',
  },
  Bus_Stop: {
    id: 'Bus_Stop',
    name: 'Bus Stop',
    code: 'BS-02',
    x: 0,
    y: 1,
    category: 'Public Transit',
    buildingHeight: 22,
    // Label quadrant: Far left-bottom, clearing Medical Center to the right
    labelPos: { dx: -78, dy: 16, anchor: 'end' },
    iconType: 'bus',
  },
  Parking: {
    id: 'Parking',
    name: 'Parking Lot',
    code: 'PK-03',
    x: 2,
    y: 4,
    category: 'Facility',
    buildingHeight: 18,
    // Label quadrant: Top-center
    labelPos: { dx: 0, dy: -32, anchor: 'middle' },
    iconType: 'parking',
  },
  Medical_Center: {
    id: 'Medical_Center',
    name: 'Medical Center',
    code: 'MC-04',
    x: 1,
    y: 1,
    category: 'Healthcare Clinic',
    buildingHeight: 26,
    // Label quadrant: Bottom-right, leaving left for Bus Stop & bottom for Hostel
    labelPos: { dx: 18, dy: 34, anchor: 'start' },
    iconType: 'medical',
  },
  Hostel: {
    id: 'Hostel',
    name: 'Student Hostel',
    code: 'SH-05',
    x: 2,
    y: 0,
    category: 'Residential Complex',
    buildingHeight: 34,
    // Label quadrant: Bottom-center
    labelPos: { dx: 0, dy: 34, anchor: 'middle' },
    iconType: 'residential',
  },
  Admin_Block: {
    id: 'Admin_Block',
    name: 'Admin Block',
    code: 'AD-06',
    x: 3,
    y: 5,
    category: 'Central Governance',
    buildingHeight: 38,
    // Label quadrant: Top-left
    labelPos: { dx: -24, dy: -34, anchor: 'middle' },
    iconType: 'admin',
  },
  Cafeteria: {
    id: 'Cafeteria',
    name: 'Campus Cafeteria',
    code: 'CF-07',
    x: 4,
    y: 1,
    category: 'Dining & Social',
    buildingHeight: 24,
    // Label quadrant: Bottom-center
    labelPos: { dx: 0, dy: 34, anchor: 'middle' },
    iconType: 'dining',
  },
  Student_Services: {
    id: 'Student_Services',
    name: 'Student Services',
    code: 'SS-08',
    x: 6,
    y: 5,
    category: 'Student Affairs',
    buildingHeight: 30,
    // Label quadrant: Placed BELOW the node to avoid Admin->Exam arc above!
    labelPos: { dx: 0, dy: 34, anchor: 'middle' },
    iconType: 'services',
  },
  Library: {
    id: 'Library',
    name: 'Central Library',
    code: 'CL-09',
    x: 6,
    y: 2,
    category: 'Academic Knowledge Hub',
    buildingHeight: 42,
    // Label quadrant: Top-left
    labelPos: { dx: -42, dy: -30, anchor: 'end' },
    iconType: 'library',
  },
  Science_Block: {
    id: 'Science_Block',
    name: 'Science Block',
    code: 'SB-10',
    x: 7,
    y: 1,
    category: 'Faculty of Science',
    buildingHeight: 36,
    // Label quadrant: Bottom-center
    labelPos: { dx: 0, dy: 34, anchor: 'middle' },
    iconType: 'science',
  },
  Exam_Hall: {
    id: 'Exam_Hall',
    name: 'Exam Hall',
    code: 'EH-11',
    x: 8,
    y: 5,
    category: 'Examination Center',
    buildingHeight: 28,
    // Label quadrant: Top-right
    labelPos: { dx: 24, dy: -34, anchor: 'middle' },
    iconType: 'exam',
  },
  AI_Lab: {
    id: 'AI_Lab',
    name: 'AI & Robotics Lab',
    code: 'AL-12',
    x: 9,
    y: 2,
    category: 'Advanced Research Lab',
    buildingHeight: 38,
    // Label quadrant: Bottom-right
    labelPos: { dx: 36, dy: 24, anchor: 'start' },
    iconType: 'lab',
  },
  Seminar_Room: {
    id: 'Seminar_Room',
    name: 'Seminar Room',
    code: 'SR-13',
    x: 10,
    y: 4,
    category: 'Auditorium & Events',
    buildingHeight: 30,
    // Label quadrant: Top-right
    labelPos: { dx: 34, dy: -24, anchor: 'start' },
    iconType: 'seminar',
  },
};

/**
 * 19 Ground-Truth Undirected Edges with collision-free Bezier curvature
 * and pre-calculated badge coordinates guaranteed not to overlap any nodes,
 * labels, or crossing paths.
 */
export const CAMPUS_EDGES_CONFIG = [
  // Short local links
  {
    from: 'Main_Gate',
    to: 'Parking',
    weight: 2.0,
    curveType: 'straight',
    badgeOffset: { x: 0, y: -20 },
  },
  {
    from: 'Main_Gate',
    to: 'Bus_Stop',
    weight: 1.0,
    curveType: 'straight',
    badgeOffset: { x: -22, y: 0 },
  },
  {
    from: 'Bus_Stop',
    to: 'Medical_Center',
    weight: 2.0,
    curveType: 'straight',
    // Positioned safely ABOVE the line where there is ample empty space
    badgeOffset: { x: 0, y: -22 },
  },
  {
    from: 'Medical_Center',
    to: 'Hostel',
    weight: 3.0,
    curveType: 'straight',
    badgeOffset: { x: 18, y: -10 },
  },
  {
    from: 'Hostel',
    to: 'Cafeteria',
    weight: 2.0,
    curveType: 'straight',
    badgeOffset: { x: 0, y: 20 },
  },
  {
    from: 'Cafeteria',
    to: 'Library',
    weight: 2.0,
    curveType: 'straight',
    badgeOffset: { x: -20, y: -14 },
  },
  {
    from: 'Cafeteria',
    to: 'Science_Block',
    weight: 3.0,
    curveType: 'arc_down',
    bend: 36,
    badgeOffset: { x: 0, y: 22 },
  },
  {
    from: 'Library',
    to: 'AI_Lab',
    weight: 3.0,
    curveType: 'arc_up',
    bend: -32,
    badgeOffset: { x: 0, y: -20 },
  },
  {
    from: 'Science_Block',
    to: 'AI_Lab',
    weight: 1.0,
    curveType: 'straight',
    badgeOffset: { x: 20, y: 14 },
  },
  {
    from: 'Admin_Block',
    to: 'Student_Services',
    weight: 1.0,
    curveType: 'straight',
    badgeOffset: { x: 0, y: -20 },
  },
  {
    from: 'Student_Services',
    to: 'Library',
    weight: 2.0,
    curveType: 'straight',
    badgeOffset: { x: 22, y: 0 },
  },
  {
    from: 'Exam_Hall',
    to: 'Seminar_Room',
    weight: 1.0,
    curveType: 'straight',
    badgeOffset: { x: 16, y: -16 },
  },
  {
    from: 'Exam_Hall',
    to: 'Science_Block',
    weight: 3.0,
    curveType: 'arc_left',
    bend: -44,
    // Anchor closer to Exam Hall (t=0.3) away from central line crossings
    tBadge: 0.3,
    badgeOffset: { x: -16, y: 0 },
  },
  {
    from: 'Seminar_Room',
    to: 'Science_Block',
    weight: 2.0,
    curveType: 'arc_right',
    bend: 55,
    // Anchor closer to Seminar Room (t=0.35) safely right of Library-AI_Lab line
    tBadge: 0.35,
    badgeOffset: { x: 20, y: 0 },
  },
  {
    from: 'Parking',
    to: 'Bus_Stop',
    weight: 2.0,
    curveType: 'arc_left',
    bend: -35,
    badgeOffset: { x: -16, y: 0 },
  },

  // Long clearance bypass trajectories
  {
    from: 'Main_Gate',
    to: 'Hostel',
    weight: 5.0,
    curveType: 'arc_far_left',
    bend: -80,
    // Outer orbit around Bus_Stop and Medical_Center into free space
    tBadge: 0.5,
    badgeOffset: { x: -18, y: 0 },
  },
  {
    from: 'Main_Gate',
    to: 'Admin_Block',
    weight: 4.0,
    curveType: 'arc_up',
    bend: -30,
    badgeOffset: { x: 0, y: -18 },
  },
  {
    from: 'Admin_Block',
    to: 'Exam_Hall',
    weight: 2.0,
    curveType: 'arc_high_above',
    bend: -46,
    // Arches cleanly over Student Services
    badgeOffset: { x: 0, y: -20 },
  },
  {
    from: 'Parking',
    to: 'Science_Block',
    weight: 3.0,
    curveType: 'arc_down',
    bend: 38,
    // Sweeps gently below Library and through the central valley
    badgeOffset: { x: 0, y: 22 },
  },
];

export const CANONICAL_NODE_ID_MAP = {
  'Main Gate': 'Main_Gate',
  'Main_Gate': 'Main_Gate',
  'Bus Stop': 'Bus_Stop',
  'Bus_Stop': 'Bus_Stop',
  'Campus Bus Stop': 'Bus_Stop',
  'Parking Lot': 'Parking',
  'Parking': 'Parking',
  'Medical Center': 'Medical_Center',
  'Medical_Center': 'Medical_Center',
  'Student Hostel': 'Hostel',
  'Hostel': 'Hostel',
  'Admin Block': 'Admin_Block',
  'Admin_Block': 'Admin_Block',
  'Campus Cafeteria': 'Cafeteria',
  'Cafeteria': 'Cafeteria',
  'Student Services': 'Student_Services',
  'Student_Services': 'Student_Services',
  'Central Library': 'Library',
  'Library': 'Library',
  'Science Block': 'Science_Block',
  'Science_Block': 'Science_Block',
  'Exam Hall': 'Exam_Hall',
  'Exam_Hall': 'Exam_Hall',
  'AI & Robotics Lab': 'AI_Lab',
  'AI Lab': 'AI_Lab',
  'AI_Lab': 'AI_Lab',
  'Seminar Room': 'Seminar_Room',
  'Seminar_Room': 'Seminar_Room',
};

export default function CampusGraphMap({
  origin,
  destination,
  activePath = [],
  onSelectNode,
  onSelectOrigin,
  onSelectDestination,
}) {
  // Normalize canonical node keys defensively for 100% path matching
  const normOrigin = CANONICAL_NODE_ID_MAP[origin] || origin;
  const normDestination = CANONICAL_NODE_ID_MAP[destination] || destination;
  const normalizedPath = useMemo(() => {
    if (!Array.isArray(activePath)) return [];
    return activePath.map((node) => CANONICAL_NODE_ID_MAP[node] || node);
  }, [activePath]);

  // Interactive View Controls
  const [viewAngle, setViewAngle] = useState('isometric'); // 'isometric', 'tactical', 'topdown'
  const [zoomLevel, setZoomLevel] = useState(1.0);
  const [showWeightsMode, setShowWeightsMode] = useState('all'); // 'all', 'active_only', 'hover'
  const [hoveredNode, setHoveredNode] = useState(null);
  const [selectedNode, setSelectedNode] = useState(null);
  const [hoveredEdgeKey, setHoveredEdgeKey] = useState(null);

  // High-Resolution 3D Coordinate Plane (Optimized compact framing with zero dead space)
  const canvasW = 1200;
  const canvasH = 620;
  const padX = 120;
  const padY = 70;

  // Screen coordinate projection
  const screenCoords = useMemo(() => {
    const map = {};
    const scaleX = (canvasW - 2 * padX) / 10.0;
    const scaleY = (canvasH - 2 * padY) / 5.0;

    Object.values(CAMPUS_NODES_CONFIG).forEach((n) => {
      const sx = padX + n.x * scaleX;
      const sy = canvasH - (padY + n.y * scaleY);
      map[n.id] = { x: Math.round(sx), y: Math.round(sy) };
    });
    return map;
  }, [canvasW, canvasH, padX, padY]);

  // Set of edges present in the active path
  const activeEdgeMap = useMemo(() => {
    const map = new Map();
    if (!normalizedPath || normalizedPath.length < 2) return map;
    for (let i = 0; i < normalizedPath.length - 1; i++) {
      const u = normalizedPath[i];
      const v = normalizedPath[i + 1];
      map.set(`${u}__${v}`, i + 1);
      map.set(`${v}__${u}`, i + 1);
    }
    return map;
  }, [normalizedPath]);

  // Precompute Bezier trajectories and collision-free badge positions
  const renderedEdges = useMemo(() => {
    return CAMPUS_EDGES_CONFIG.map((edge) => {
      const p1 = screenCoords[edge.from];
      const p2 = screenCoords[edge.to];
      if (!p1 || !p2) return null;

      const edgeKey = `${edge.from}__${edge.to}`;
      const isEdgeActive = activeEdgeMap.has(edgeKey);
      const stepIndex = activeEdgeMap.get(edgeKey);
      const isIncident =
        (hoveredNode && (edge.from === hoveredNode || edge.to === hoveredNode)) ||
        (selectedNode && (edge.from === selectedNode || edge.to === selectedNode));

      let d = '';
      let badgeX = (p1.x + p2.x) / 2;
      let badgeY = (p1.y + p2.y) / 2;

      if (edge.curveType === 'straight') {
        d = `M ${p1.x} ${p1.y} L ${p2.x} ${p2.y}`;
        badgeX = (p1.x + p2.x) / 2 + (edge.badgeOffset?.x || 0);
        badgeY = (p1.y + p2.y) / 2 + (edge.badgeOffset?.y || 0);
      } else {
        // Quadratic Bezier Curve: M p1.x p1.y Q ctrlX ctrlY p2.x p2.y
        let ctrlX = (p1.x + p2.x) / 2;
        let ctrlY = (p1.y + p2.y) / 2;
        const t = edge.tBadge || 0.5;

        if (edge.curveType === 'arc_far_left') {
          ctrlX += edge.bend;
        } else if (edge.curveType === 'arc_left') {
          ctrlX += edge.bend;
        } else if (edge.curveType === 'arc_right') {
          ctrlX += edge.bend;
        } else if (edge.curveType === 'arc_high_above' || edge.curveType === 'arc_up') {
          ctrlY += edge.bend;
        } else if (edge.curveType === 'arc_down') {
          ctrlY += edge.bend;
        }

        d = `M ${p1.x} ${p1.y} Q ${ctrlX} ${ctrlY} ${p2.x} ${p2.y}`;

        // Bezier formula at parameter t: B(t) = (1-t)^2 P1 + 2(1-t)t Pctrl + t^2 P2
        const oneMinusT = 1.0 - t;
        const bx = oneMinusT * oneMinusT * p1.x + 2 * oneMinusT * t * ctrlX + t * t * p2.x;
        const by = oneMinusT * oneMinusT * p1.y + 2 * oneMinusT * t * ctrlY + t * t * p2.y;

        badgeX = bx + (edge.badgeOffset?.x || 0);
        badgeY = by + (edge.badgeOffset?.y || 0);
      }

      return {
        ...edge,
        edgeKey,
        d,
        badgeX: Math.round(badgeX),
        badgeY: Math.round(badgeY),
        isEdgeActive,
        stepIndex,
        isIncident,
      };
    }).filter(Boolean);
  }, [screenCoords, activeEdgeMap, hoveredNode, selectedNode]);

  // Euclidean heuristic calculation helper to current destination
  const getHeuristicToDestination = (nodeId) => {
    if (!normDestination || !CAMPUS_NODES_CONFIG[nodeId] || !CAMPUS_NODES_CONFIG[normDestination]) {
      return null;
    }
    const n1 = CAMPUS_NODES_CONFIG[nodeId];
    const n2 = CAMPUS_NODES_CONFIG[normDestination];
    const dx = n1.x - n2.x;
    const dy = n1.y - n2.y;
    // Scale factor k = 0.447214 from admissible search specification
    const rawDist = Math.sqrt(dx * dx + dy * dy);
    const hAdmissible = Math.min(1.0, 0.447214) * rawDist;
    return {
      raw: rawDist.toFixed(2),
      admissible: hAdmissible.toFixed(2),
    };
  };

  // 3D Perspective Transformations
  const getSceneTransformStyle = () => {
    if (viewAngle === 'isometric') {
      return {
        transform: `perspective(1100px) rotateX(24deg) rotateZ(-3deg) scale(${zoomLevel})`,
        transformStyle: 'preserve-3d',
        transition: 'transform 0.6s cubic-bezier(0.16, 1, 0.3, 1)',
      };
    }
    if (viewAngle === 'tactical') {
      return {
        transform: `perspective(1200px) rotateX(12deg) rotateZ(0deg) scale(${zoomLevel})`,
        transformStyle: 'preserve-3d',
        transition: 'transform 0.6s cubic-bezier(0.16, 1, 0.3, 1)',
      };
    }
    return {
      transform: `scale(${zoomLevel})`,
      transition: 'transform 0.5s ease',
    };
  };

  // Detect Theme (Dark / Light) dynamically
  const [isDark, setIsDark] = useState(() => {
    if (typeof document !== 'undefined') {
      return document.documentElement.classList.contains('dark');
    }
    return false;
  });

  useEffect(() => {
    const checkTheme = () => {
      setIsDark(document.documentElement.classList.contains('dark'));
    };
    checkTheme();
    const observer = new MutationObserver(checkTheme);
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    return () => observer.disconnect();
  }, []);

  // The map uses a bright parchment-and-brass blueprint in light mode and a black-and-gold studio in dark mode.
  const pal = useMemo(() => {
    if (isDark) {
      return {
        cardBg: '#111214',
        headerBg: 'rgba(21, 21, 22, 0.97)',
        border: 'rgba(224, 185, 95, 0.22)',
        borderHighlight: '#E0B95F',
        accent: '#E0B95F',
        controlBg: '#1D1D1E',
        viewportGradient: 'radial-gradient(ellipse at 50% 45%, rgba(195, 150, 53, 0.2) 0%, rgba(39, 33, 22, 0.88) 55%, rgba(12, 13, 14, 0.99) 100%)',
        gridStroke: 'rgba(224, 185, 95, 0.15)',
        plinthFill: 'url(#campus-grid-pattern)',
        plinthStroke: '#B18B3B',
        outerRim: '#D6BD7B',
        edgeDefault: 'rgba(219, 211, 192, 0.27)',
        edgeIncident: '#B88F3C',
        edgeActive: '#E0B95F',
        edgeActiveBeam: '#FFF2C8',
        badgeBgDefault: '#29261F',
        badgeBgActive: '#B78C34',
        badgeTextDefault: '#D4CDBD',
        badgeTextActive: '#17130A',
        labelBg: '#211F1B',
        labelText: '#F4EBD6',
        labelBorder: 'rgba(224, 185, 95, 0.35)',
        pillarBaseOrigin: '#7C5D24',
        pillarBaseDest: '#534629',
        pillarBaseActive: '#B78C34',
        pillarBaseDefault: '#282722',
        pedestalDefaultTop: ['#766A4F', '#39352C'],
        pedestalActiveTop: ['#F0D58E', '#B78C34'],
        pedestalOriginTop: ['#F0D58E', '#98712B'],
        pedestalDestTop: ['#D8C48C', '#67542B'],
        pillOriginBg: '#92702C',
        pillOriginBorder: '#E5C978',
        pillOriginText: '#FFF7E5',
        pillDestBg: '#51462D',
        pillDestBorder: '#B99C58',
        pillDestText: '#FFF7E5',
        hudBg: 'rgba(20, 20, 21, 0.97)',
        hudText: '#F3EBD9',
        hudMuted: '#B6AE9D',
        hudCodeBg: '#292720',
        footerBg: 'rgba(20, 20, 21, 0.97)',
        footerBorder: 'rgba(224, 185, 95, 0.22)',
        footerText: '#BDB5A4',
      };
    }
    // Light mode deliberately switches to a bright ivory canvas and dark ink for stronger contrast.
    return {
      cardBg: '#FBF9F3',
      headerBg: 'rgba(251, 249, 243, 0.98)',
      border: '#DED5C1',
      borderHighlight: '#997328',
      accent: '#997328',
      controlBg: '#EEE9DD',
      viewportGradient: 'radial-gradient(ellipse at 50% 42%, rgba(226, 201, 137, 0.42) 0%, rgba(242, 237, 224, 0.96) 55%, rgba(226, 220, 205, 1) 100%)',
      gridStroke: 'rgba(129, 111, 70, 0.25)',
      plinthFill: 'url(#campus-grid-pattern)',
      plinthStroke: '#A98A4A',
      outerRim: '#8C7745',
      edgeDefault: 'rgba(69, 63, 51, 0.32)',
      edgeIncident: '#8D6926',
      edgeActive: '#A77C23',
      edgeActiveBeam: '#FFF8E7',
      badgeBgDefault: '#E7E0D1',
      badgeBgActive: '#C49A43',
      badgeTextDefault: '#433C2C',
      badgeTextActive: '#211A0C',
      labelBg: '#FBF9F3',
      labelText: '#29251C',
      labelBorder: '#CFC4AA',
      pillarBaseOrigin: '#8E6C2A',
      pillarBaseDest: '#64583B',
      pillarBaseActive: '#B88E39',
      pillarBaseDefault: '#D4CBB6',
      pedestalDefaultTop: ['#D8D0BE', '#8C826B'],
      pedestalActiveTop: ['#E3C875', '#A77C23'],
      pedestalOriginTop: ['#DCC276', '#8D6926'],
      pedestalDestTop: ['#C9B47D', '#6C592D'],
      pillOriginBg: '#94702A',
      pillOriginBorder: '#B58D3A',
      pillOriginText: '#FFF9EA',
      pillDestBg: '#5E5237',
      pillDestBorder: '#8C7745',
      pillDestText: '#FFF9EA',
      hudBg: 'rgba(251, 249, 243, 0.98)',
      hudText: '#29251C',
      hudMuted: '#625A46',
      hudCodeBg: '#EEE9DD',
      footerBg: 'rgba(251, 249, 243, 0.98)',
      footerBorder: '#DED5C1',
      footerText: '#625A46',
    };
  }, [isDark]);

  const activeInspectedNode = selectedNode
    ? CAMPUS_NODES_CONFIG[selectedNode]
    : hoveredNode
      ? CAMPUS_NODES_CONFIG[hoveredNode]
      : null;

  return (
    <div
      className="w-full rounded-2xl border shadow-lg overflow-hidden flex flex-col relative select-none transition-colors"
      style={{ backgroundColor: pal.cardBg, borderColor: pal.border, color: pal.hudText }}
    >
      {/* 1. TOP TACTICAL 3D CONTROL BAR */}
      <div
        className="px-4 py-3 border-b flex flex-wrap items-center justify-between gap-3 backdrop-blur-md z-20 transition-colors"
        style={{ backgroundColor: pal.headerBg, borderColor: pal.border }}
      >
        {/* Left: Module Badge & Title */}
        <div className="flex items-center space-x-2.5">
          <div
            className="p-1.5 rounded-lg shadow-xs flex items-center justify-center"
            style={{ backgroundColor: pal.accent, color: isDark ? '#17130A' : '#FFF9EA' }}
          >
            <Compass className="h-4 w-4 animate-pulse" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h3 className="text-sm sm:text-base font-semibold tracking-tight" style={{ color: pal.hudText }}>
                Campus 3D Spatial Twin
              </h3>
              <span
                className="text-[10px] font-mono font-semibold px-1.5 py-0.2 rounded border"
                style={{
                  backgroundColor: pal.controlBg,
                  color: pal.accent,
                  borderColor: pal.border,
                }}
              >
                13 Nodes · 19 Edges
              </span>
            </div>
            <p className="text-[11px] font-medium tracking-[0.005em]" style={{ color: pal.hudMuted }}>
              Collision-Free Isometric Routing & Dynamic Edge Costs
            </p>
          </div>
        </div>

        {/* Center: Camera Angle Presets */}
        <div
          className="flex items-center p-0.5 rounded-lg border text-xs"
          style={{ backgroundColor: pal.controlBg, borderColor: pal.border }}
        >
          <button
            type="button"
            onClick={() => setViewAngle('isometric')}
            className={`px-2.5 py-1 rounded text-xs font-semibold transition-all flex items-center space-x-1.5 ${viewAngle === 'isometric' ? 'shadow-xs font-bold' : ''
              }`}
            style={
              viewAngle === 'isometric'
                ? { backgroundColor: pal.accent, color: isDark ? '#17130A' : '#FFF9EA' }
                : { color: pal.hudMuted }
            }
          >
            <Layers className="h-3 w-3" />
            <span>3D Isometric</span>
          </button>
          <button
            type="button"
            onClick={() => setViewAngle('tactical')}
            className={`px-2.5 py-1 rounded text-xs font-semibold transition-all flex items-center space-x-1.5 ${viewAngle === 'tactical' ? 'shadow-xs font-bold' : ''
              }`}
            style={
              viewAngle === 'tactical'
                ? { backgroundColor: pal.accent, color: isDark ? '#17130A' : '#FFF9EA' }
                : { color: pal.hudMuted }
            }
          >
            <Eye className="h-3 w-3" />
            <span>2.5D Tactical</span>
          </button>
          <button
            type="button"
            onClick={() => setViewAngle('topdown')}
            className={`px-2.5 py-1 rounded text-xs font-semibold transition-all flex items-center space-x-1.5 ${viewAngle === 'topdown' ? 'shadow-xs font-bold' : ''
              }`}
            style={
              viewAngle === 'topdown'
                ? { backgroundColor: pal.accent, color: isDark ? '#17130A' : '#FFF9EA' }
                : { color: pal.hudMuted }
            }
          >
            <Sliders className="h-3 w-3" />
            <span>Top-Down CAD</span>
          </button>
        </div>

        {/* Right: Edge Weight Filter & Zoom Controls */}
        <div className="flex items-center space-x-2">
          {/* Edge Weight Filter Toggle */}
          <div
            className="flex items-center space-x-1 px-1.5 py-0.5 rounded-lg border text-xs"
            style={{ backgroundColor: pal.controlBg, borderColor: pal.border }}
          >
            <span className="text-[10px] uppercase font-bold mr-1 hidden sm:inline" style={{ color: pal.hudMuted }}>
              Costs:
            </span>
            <button
              type="button"
              onClick={() => setShowWeightsMode('all')}
              className="px-2 py-0.5 rounded text-[10px] font-bold transition-colors"
              style={
                showWeightsMode === 'all'
                  ? { backgroundColor: pal.accent, color: isDark ? '#17130A' : '#FFF9EA' }
                  : { color: pal.hudMuted }
              }
            >
              All 19
            </button>
            <button
              type="button"
              onClick={() => setShowWeightsMode('active_only')}
              className="px-2 py-0.5 rounded text-[10px] font-bold transition-colors"
              style={
                showWeightsMode === 'active_only'
                  ? { backgroundColor: pal.accent, color: isDark ? '#17130A' : '#FFF9EA' }
                  : { color: pal.hudMuted }
              }
            >
              Route Only
            </button>
          </div>

          {/* Zoom Buttons */}
          <div
            className="flex items-center space-x-0.5 p-0.5 rounded-lg border"
            style={{ backgroundColor: pal.controlBg, borderColor: pal.border }}
          >
            <button
              type="button"
              onClick={() => setZoomLevel((z) => Math.min(1.4, +(z + 0.1).toFixed(1)))}
              className="p-1 rounded hover:opacity-80"
              style={{ color: pal.hudMuted }}
              title="Zoom In"
            >
              <Maximize2 className="h-3 w-3" />
            </button>
            <span className="text-[10px] font-mono px-1" style={{ color: pal.hudText }}>
              {Math.round(zoomLevel * 100)}%
            </span>
            <button
              type="button"
              onClick={() => setZoomLevel((z) => Math.max(0.7, +(z - 0.1).toFixed(1)))}
              className="p-1 rounded hover:opacity-80"
              style={{ color: pal.hudMuted }}
              title="Zoom Out"
            >
              <Minimize2 className="h-3 w-3" />
            </button>
            <button
              type="button"
              onClick={() => setZoomLevel(1.0)}
              className="p-1 rounded hover:opacity-80"
              style={{ color: pal.hudMuted }}
              title="Reset Zoom"
            >
              <RotateCcw className="h-3 w-3" />
            </button>
          </div>
        </div>
      </div>

      {/* 2. MAIN 3D ISOMETRIC VIEWPORT (Snug vertical framing with zero excess whitespace) */}
      <div
        className="relative w-full overflow-hidden px-2 py-3 sm:px-4 sm:py-4 flex items-center justify-center transition-colors"
        style={{
          background: pal.viewportGradient,
        }}
        onClick={() => setSelectedNode(null)}
      >
        {/* Floating 3D Stage Container */}
        <div className="w-full flex justify-center items-center" style={getSceneTransformStyle()}>
          <svg
            viewBox={`0 0 ${canvasW} ${canvasH}`}
            className="w-full max-w-[1200px] h-auto select-none overflow-visible filter drop-shadow-md"
            preserveAspectRatio="xMidYMid meet"
          >
            <defs>
              {/* Pedestal Drop Shadow Filter */}
              <filter id="pedestal-shadow" x="-50%" y="-50%" width="200%" height="200%">
                <feDropShadow dx="0" dy="8" stdDeviation="6" floodColor="#000000" floodOpacity={isDark ? '0.6' : '0.18'} />
              </filter>

              {/* Glowing Route Filter */}
              <filter id="route-glow" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur stdDeviation="3.5" result="coloredBlur" />
                <feMerge>
                  <feMergeNode in="coloredBlur" />
                  <feMergeNode in="coloredBlur" />
                  <feMergeNode in="SourceGraphic" />
                </feMerge>
              </filter>

              {/* Soft Badge Glow */}
              <filter id="badge-glow" x="-40%" y="-40%" width="180%" height="180%">
                <feDropShadow dx="0" dy="3" stdDeviation="3" floodColor="#000000" floodOpacity={isDark ? '0.45' : '0.15'} />
              </filter>

              {/* Linear Gradients for 3D Buildings */}
              <linearGradient id="pedestal-top-origin" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stopColor={pal.pedestalOriginTop[0]} />
                <stop offset="100%" stopColor={pal.pedestalOriginTop[1]} />
              </linearGradient>

              <linearGradient id="pedestal-top-dest" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stopColor={pal.pedestalDestTop[0]} />
                <stop offset="100%" stopColor={pal.pedestalDestTop[1]} />
              </linearGradient>

              <linearGradient id="pedestal-top-active" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stopColor={pal.pedestalActiveTop[0]} />
                <stop offset="100%" stopColor={pal.pedestalActiveTop[1]} />
              </linearGradient>

              <linearGradient id="pedestal-top-default" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stopColor={pal.pedestalDefaultTop[0]} />
                <stop offset="100%" stopColor={pal.pedestalDefaultTop[1]} />
              </linearGradient>

              {/* Isometric Botanical Grid Pattern */}
              <pattern id="campus-grid-pattern" width="60" height="60" patternUnits="userSpaceOnUse">
                <path
                  d="M 60 0 L 0 0 0 60"
                  fill="none"
                  stroke={pal.gridStroke}
                  strokeWidth="0.8"
                  strokeOpacity={isDark ? '0.35' : '0.22'}
                />
                <circle cx="0" cy="0" r="1.5" fill={pal.outerRim} fillOpacity={isDark ? '0.35' : '0.3'} />
                <circle cx="60" cy="60" r="1.5" fill={pal.outerRim} fillOpacity={isDark ? '0.35' : '0.3'} />
              </pattern>
            </defs>

            {/* 3D Foundation Ground Grid Plinth */}
            <g className="ground-stage">
              <rect
                x="24"
                y="18"
                width={canvasW - 48}
                height={canvasH - 36}
                rx="30"
                fill="url(#campus-grid-pattern)"
                stroke={pal.plinthStroke}
                strokeWidth="1.8"
                strokeOpacity={isDark ? '0.6' : '0.4'}
              />
              {/* Outer boundary rim */}
              <rect
                x="14"
                y="10"
                width={canvasW - 28}
                height={canvasH - 20}
                rx="36"
                fill="none"
                stroke={pal.outerRim}
                strokeWidth="0.8"
                strokeOpacity="0.25"
                strokeDasharray="8 12"
              />
            </g>

            {/* 3. RENDER 19 EDGES & COLLISION-FREE BADGES */}
            <g className="edges-layer">
              {renderedEdges.map((e) => {
                const isWeightVisible =
                  showWeightsMode === 'all' ||
                  (showWeightsMode === 'active_only' && e.isEdgeActive) ||
                  e.isIncident ||
                  hoveredEdgeKey === e.edgeKey;

                return (
                  <g
                    key={`edge-group-${e.edgeKey}`}
                    className="transition-all duration-300"
                    onMouseEnter={() => setHoveredEdgeKey(e.edgeKey)}
                    onMouseLeave={() => setHoveredEdgeKey(null)}
                  >
                    {/* Depth Ground Shadow Line */}
                    <path
                      d={e.d}
                      fill="none"
                      stroke="#000000"
                      strokeWidth={e.isEdgeActive ? 7 : 3}
                      strokeOpacity={isDark ? '0.4' : '0.12'}
                      transform="translate(0, 6)"
                    />

                    {/* Pathway Line */}
                    <path
                      d={e.d}
                      fill="none"
                      stroke={
                        e.isEdgeActive
                          ? pal.edgeActive
                          : e.isIncident
                            ? pal.edgeIncident
                            : pal.edgeDefault
                      }
                      strokeWidth={e.isEdgeActive ? 4.5 : e.isIncident ? 2.8 : 2.0}
                      strokeOpacity={e.isEdgeActive ? 1.0 : e.isIncident ? 0.95 : isDark ? 0.45 : 0.4}
                      strokeLinecap="round"
                      filter={e.isEdgeActive ? 'url(#route-glow)' : undefined}
                    />

                    {/* Animated Traversed Beam along Active Route with real-time flowing dashed photons */}
                    {e.isEdgeActive && (
                      <path
                        d={e.d}
                        fill="none"
                        stroke={pal.edgeActiveBeam}
                        strokeWidth="3.0"
                        strokeDasharray="8 12"
                        strokeLinecap="round"
                        className="animate-route-flow filter drop-shadow-sm"
                      />
                    )}

                    {/* Edge Cost Badge */}
                    {isWeightVisible && (
                      <g
                        transform={`translate(${e.badgeX}, ${e.badgeY})`}
                        className="transition-transform duration-200 hover:scale-125 cursor-pointer"
                        filter="url(#badge-glow)"
                      >
                        <rect
                          x={e.isEdgeActive ? -16 : -13}
                          y={e.isEdgeActive ? -11 : -9.5}
                          width={e.isEdgeActive ? 32 : 26}
                          height={e.isEdgeActive ? 22 : 19}
                          rx={e.isEdgeActive ? 8 : 6}
                          fill={e.isEdgeActive ? pal.badgeBgActive : pal.badgeBgDefault}
                          stroke={
                            e.isEdgeActive
                              ? pal.borderHighlight
                              : e.isIncident
                                ? pal.edgeIncident
                                : pal.border
                          }
                          strokeWidth={e.isEdgeActive ? '2' : '1.2'}
                        />
                        <text
                          x="0"
                          y="0.5"
                          textAnchor="middle"
                          dominantBaseline="central"
                          fill={e.isEdgeActive ? pal.badgeTextActive : pal.badgeTextDefault}
                          fontSize={e.isEdgeActive ? '10.5' : '9.5'}
                          fontWeight="900"
                          fontFamily="monospace"
                        >
                          {Math.round(e.weight)}
                        </text>

                        {e.isEdgeActive && e.stepIndex && (
                          <g transform="translate(14, -8)">
                            <circle cx="0" cy="0" r="6" fill={pal.accent} stroke={pal.edgeActiveBeam} strokeWidth="1" />
                            <text
                              x="0"
                              y="0.5"
                              textAnchor="middle"
                              dominantBaseline="central"
                              fill={pal.edgeActiveBeam}
                              fontSize="7.5"
                              fontWeight="bold"
                            >
                              {e.stepIndex}
                            </text>
                          </g>
                        )}
                      </g>
                    )}
                  </g>
                );
              })}
            </g>

            {/* 4. RENDER 13 ARCHITECTURAL 3D BUILDINGS & NON-OVERLAPPING LABELS */}
            <g className="nodes-layer">
              {Object.values(CAMPUS_NODES_CONFIG).map((node) => {
                const pos = screenCoords[node.id];
                if (!pos) return null;

                const isOrigin = normOrigin === node.id;
                const isDest = normDestination === node.id;
                const pathIndex = normalizedPath.indexOf(node.id);
                const inPath = pathIndex !== -1;
                const isHovered = hoveredNode === node.id;
                const isSelected = selectedNode === node.id;

                const bh = node.buildingHeight || 28;
                const elevationY = isHovered || isSelected ? bh + 6 : bh;
                const radiusX = isOrigin || isDest ? 22 : inPath ? 19 : 17;
                const radiusY = Math.round(radiusX * 0.58);

                return (
                  <g
                    key={`building-${node.id}`}
                    onClick={(e) => {
                      e.stopPropagation();
                      setSelectedNode(node.id);
                      if (onSelectNode) onSelectNode(node.id);
                    }}
                    onMouseEnter={() => setHoveredNode(node.id)}
                    onMouseLeave={() => setHoveredNode(null)}
                    className="cursor-pointer group"
                  >
                    {/* Ground Contact Drop Shadow */}
                    <ellipse
                      cx={pos.x}
                      cy={pos.y + 12}
                      rx={radiusX + 8}
                      ry={radiusY + 4}
                      fill="#000000"
                      fillOpacity={isDark ? '0.55' : '0.18'}
                    />

                    {/* Pulsing Energy Beacon for Origin / Goal */}
                    {(isOrigin || isDest) && (
                      <g>
                        <ellipse
                          cx={pos.x}
                          cy={pos.y + 10}
                          rx={radiusX + 18}
                          ry={radiusY + 10}
                          fill="none"
                          stroke={isOrigin ? pal.pillOriginBg : pal.pillDestBg}
                          strokeWidth="2"
                          strokeDasharray="6 6"
                          className="animate-spin"
                          style={{ animationDuration: '14s', transformOrigin: `${pos.x}px ${pos.y + 10}px` }}
                        />
                        <line
                          x1={pos.x}
                          y1={pos.y + 10}
                          x2={pos.x}
                          y2={pos.y - elevationY - 45}
                          stroke={isOrigin ? pal.pillOriginBg : pal.pillDestBg}
                          strokeWidth="2.5"
                          strokeOpacity="0.75"
                          strokeDasharray="4 6"
                        />
                      </g>
                    )}

                    {/* 3D Extruded Building Plinth */}
                    <path
                      d={`
                        M ${pos.x - radiusX} ${pos.y}
                        L ${pos.x - radiusX} ${pos.y - elevationY}
                        Q ${pos.x} ${pos.y - elevationY + radiusY} ${pos.x + radiusX} ${pos.y - elevationY}
                        L ${pos.x + radiusX} ${pos.y}
                        Q ${pos.x} ${pos.y + radiusY} ${pos.x - radiusX} ${pos.y}
                        Z
                      `}
                      fill={
                        isOrigin
                          ? pal.pillarBaseOrigin
                          : isDest
                            ? pal.pillarBaseDest
                            : inPath
                              ? pal.pillarBaseActive
                              : pal.pillarBaseDefault
                      }
                      stroke={pal.border}
                      strokeWidth="1.2"
                    />

                    {/* 3D Isometric Rooftop Platform */}
                    <ellipse
                      cx={pos.x}
                      cy={pos.y - elevationY}
                      rx={radiusX}
                      ry={radiusY}
                      fill={
                        isOrigin
                          ? 'url(#pedestal-top-origin)'
                          : isDest
                            ? 'url(#pedestal-top-dest)'
                            : inPath
                              ? 'url(#pedestal-top-active)'
                              : 'url(#pedestal-top-default)'
                      }
                      stroke={
                        isOrigin
                          ? pal.borderHighlight
                          : isDest
                            ? pal.pillDestBorder
                            : inPath
                              ? pal.borderHighlight
                              : pal.border
                      }
                      strokeWidth={isOrigin || isDest ? 2.5 : inPath ? 2.0 : 1.4}
                      filter="url(#pedestal-shadow)"
                      className="transition-transform duration-200"
                    />

                    {/* Center LED Indicator */}
                    <circle
                      cx={pos.x}
                      cy={pos.y - elevationY}
                      r={isOrigin || isDest ? 5 : inPath ? 4 : 3}
                      fill={isOrigin ? pal.edgeActiveBeam : isDest ? pal.edgeActiveBeam : inPath ? pal.edgeActive : pal.plinthStroke}
                    />

                    {/* Anchor Guide Line to Label Pill */}
                    <line
                      x1={pos.x}
                      y1={pos.y - elevationY}
                      x2={pos.x + node.labelPos.dx}
                      y2={pos.y - elevationY + node.labelPos.dy}
                      stroke={isOrigin ? pal.pillOriginBg : isDest ? pal.pillDestBg : pal.border}
                      strokeWidth="1.2"
                      strokeDasharray="2 3"
                      strokeOpacity="0.75"
                    />

                    {/* Non-Overlapping Label Card */}
                    <g
                      transform={`translate(${pos.x + node.labelPos.dx}, ${pos.y - elevationY + node.labelPos.dy
                        })`}
                      className="pointer-events-none"
                    >
                      <rect
                        x={
                          node.labelPos.anchor === 'end'
                            ? -(node.name.length * 6.6 + 18)
                            : node.labelPos.anchor === 'start'
                              ? -4
                              : -(node.name.length * 3.3 + 9)
                        }
                        y="-11"
                        width={node.name.length * 6.8 + 16}
                        height="22"
                        rx="7"
                        fill={pal.labelBg}
                        fillOpacity="0.96"
                        stroke={
                          isOrigin
                            ? pal.pillOriginBg
                            : isDest
                              ? pal.pillDestBg
                              : inPath
                                ? pal.borderHighlight
                                : isHovered || isSelected
                                  ? pal.borderHighlight
                                  : pal.border
                        }
                        strokeWidth={isOrigin || isDest ? 2.0 : inPath ? 1.6 : 1.2}
                        filter="url(#pedestal-shadow)"
                      />

                      <text
                        x={
                          node.labelPos.anchor === 'end'
                            ? -(node.name.length * 3.3 + 9)
                            : node.labelPos.anchor === 'start'
                              ? node.name.length * 3.4 + 4
                              : 0
                        }
                        y="0.5"
                        textAnchor="middle"
                        dominantBaseline="central"
                        fill={pal.labelText}
                        fontSize="10"
                        fontWeight={isOrigin || isDest || inPath ? '800' : '600'}
                        fontFamily="system-ui, -apple-system, sans-serif"
                        letterSpacing="0.2px"
                      >
                        {node.name}
                      </text>
                    </g>

                    {/* ORIGIN Badge */}
                    {isOrigin && (
                      <g transform={`translate(${pos.x}, ${pos.y - elevationY - 40})`}>
                        <rect
                          x="-28"
                          y="-10"
                          width="56"
                          height="20"
                          rx="6"
                          fill={pal.pillOriginBg}
                          stroke={pal.pillOriginBorder}
                          strokeWidth="1.8"
                          filter="url(#pedestal-shadow)"
                        />
                        <text
                          x="0"
                          y="0.5"
                          textAnchor="middle"
                          dominantBaseline="central"
                          fill={pal.pillOriginText}
                          fontSize="9.5"
                          fontWeight="900"
                          letterSpacing="0.5px"
                        >
                          ORIGIN
                        </text>
                      </g>
                    )}

                    {/* GOAL Badge */}
                    {isDest && (
                      <g transform={`translate(${pos.x}, ${pos.y - elevationY - 40})`}>
                        <rect
                          x="-25"
                          y="-10"
                          width="50"
                          height="20"
                          rx="6"
                          fill={pal.pillDestBg}
                          stroke={pal.pillDestBorder}
                          strokeWidth="1.8"
                          filter="url(#pedestal-shadow)"
                        />
                        <text
                          x="0"
                          y="0.5"
                          textAnchor="middle"
                          dominantBaseline="central"
                          fill={pal.pillDestText}
                          fontSize="9.5"
                          fontWeight="900"
                          letterSpacing="0.5px"
                        >
                          GOAL
                        </text>
                      </g>
                    )}

                    {/* Route Step Sequence Pin along the Active Path */}
                    {inPath && !isOrigin && !isDest && (
                      <g transform={`translate(${pos.x}, ${pos.y - elevationY - 26})`}>
                        <circle cx="0" cy="0" r="9" fill={pal.accent} stroke={pal.edgeActiveBeam} strokeWidth="1.5" />
                        <text
                          x="0"
                          y="0.5"
                          textAnchor="middle"
                          dominantBaseline="central"
                          fill={pal.edgeActiveBeam}
                          fontSize="8.5"
                          fontWeight="bold"
                        >
                          {pathIndex + 1}
                        </text>
                      </g>
                    )}
                  </g>
                );
              })}
            </g>
          </svg>
        </div>

        {/* 5. FLOATING 3D HUD NODE INSPECTION CARD (Appears on Hover / Selection) */}
        {activeInspectedNode && (
          <div
            className="absolute top-4 right-4 z-30 w-72 rounded-xl border p-4 shadow-xl backdrop-blur-xl transition-all duration-300"
            style={{ backgroundColor: pal.hudBg, borderColor: pal.border, color: pal.hudText }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between pb-2 border-b" style={{ borderColor: pal.border }}>
              <div className="flex items-center space-x-2">
                <span className="w-2.5 h-2.5 rounded-full animate-ping" style={{ backgroundColor: pal.accent }} />
                <h4 className="text-xs font-bold uppercase tracking-wider" style={{ color: pal.hudText }}>
                  {activeInspectedNode.name}
                </h4>
              </div>
              <span
                className="text-[10px] font-mono px-2 py-0.5 rounded font-bold border"
                style={{ backgroundColor: pal.hudCodeBg, borderColor: pal.border, color: pal.hudText }}
              >
                {activeInspectedNode.code}
              </span>
            </div>

            <div className="mt-2.5 space-y-2 text-xs">
              <div className="flex justify-between" style={{ color: pal.hudMuted }}>
                <span>Category:</span>
                <span className="font-semibold" style={{ color: pal.hudText }}>{activeInspectedNode.category}</span>
              </div>
              <div className="flex justify-between" style={{ color: pal.hudMuted }}>
                <span>Cartesian Grid:</span>
                <span className="font-mono font-bold" style={{ color: pal.hudText }}>
                  ({activeInspectedNode.x}, {activeInspectedNode.y})
                </span>
              </div>

              {destination && activeInspectedNode.id !== destination && (
                <div className="flex justify-between pt-1 border-t" style={{ borderColor: pal.border, color: pal.hudMuted }}>
                  <span>Admissible h(n) to Goal:</span>
                  <span className="font-mono font-bold" style={{ color: pal.hudText }}>
                    {getHeuristicToDestination(activeInspectedNode.id)?.admissible}
                  </span>
                </div>
              )}
            </div>

            {/* Quick Map Action Buttons */}
            <div className="mt-3.5 pt-2.5 border-t grid grid-cols-2 gap-2" style={{ borderColor: pal.border }}>
              <button
                type="button"
                onClick={() => {
                  if (onSelectOrigin) onSelectOrigin(activeInspectedNode.id);
                  else if (onSelectNode) onSelectNode(activeInspectedNode.id);
                }}
                disabled={origin === activeInspectedNode.id}
                className={`py-1.5 px-2 rounded-lg text-[11px] font-bold border transition-all flex items-center justify-center space-x-1 ${origin === activeInspectedNode.id
                  ? 'opacity-50 cursor-not-allowed'
                  : 'hover:opacity-90'
                  }`}
                style={{
                  backgroundColor: origin === activeInspectedNode.id ? pal.border : pal.pillOriginBg,
                  borderColor: pal.border,
                  color: pal.pillOriginText,
                }}
              >
                <MapPin className="h-3 w-3" />
                <span>Set Start</span>
              </button>

              <button
                type="button"
                onClick={() => {
                  if (onSelectDestination) onSelectDestination(activeInspectedNode.id);
                  else if (onSelectNode) onSelectNode(activeInspectedNode.id);
                }}
                disabled={destination === activeInspectedNode.id}
                className={`py-1.5 px-2 rounded-lg text-[11px] font-bold border transition-all flex items-center justify-center space-x-1 ${destination === activeInspectedNode.id
                  ? 'opacity-50 cursor-not-allowed'
                  : 'hover:opacity-90'
                  }`}
                style={{
                  backgroundColor: destination === activeInspectedNode.id ? pal.border : pal.pillDestBg,
                  borderColor: pal.border,
                  color: pal.pillDestText,
                }}
              >
                <Navigation className="h-3 w-3" />
                <span>Set Goal</span>
              </button>
            </div>
          </div>
        )}
      </div>

      {/* 6. BOTTOM TELEMETRY FOOTER */}
      <div
        className="px-4 py-2.5 border-t flex flex-wrap items-center justify-between text-xs gap-2 transition-colors"
        style={{ backgroundColor: pal.footerBg, borderColor: pal.footerBorder, color: pal.footerText }}
      >
        <div className="flex items-center space-x-2">
          <Info className="h-3.5 w-3.5" style={{ color: pal.borderHighlight }} />
          <span className="text-[11px]">
            {normalizedPath && normalizedPath.length > 0 ? (
              <span className="font-medium" style={{ color: pal.hudText }}>
                Active Trajectory: <strong>{normalizedPath.join(' → ')}</strong> ({normalizedPath.length - 1} hops)
              </span>
            ) : (
              <span>Click any building pedestal to inspect or assign Start/Goal navigation nodes</span>
            )}
          </span>
        </div>

        <div className="flex items-center space-x-3 text-[10px] font-mono">
          <span className="flex items-center space-x-1">
            <span className="w-2 h-2 rounded-full" style={{ backgroundColor: pal.pillOriginBg }} />
            <span>Origin: {normOrigin || 'None'}</span>
          </span>
          <span>·</span>
          <span className="flex items-center space-x-1">
            <span className="w-2 h-2 rounded-full" style={{ backgroundColor: pal.pillDestBg }} />
            <span>Goal: {normDestination || 'None'}</span>
          </span>
        </div>
      </div>
    </div>
  );
}
