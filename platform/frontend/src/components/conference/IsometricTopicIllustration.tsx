"use client";

import React, { useId } from "react";

export type FundamentalLimitId =
  | "waiting_or_movement"
  | "information"
  | "feedback_or_delay"
  | "sample_support"
  | "boundary_constraint"
  | "incentive_or_proxy_gap";

export interface IsometricTopicIllustrationProps {
  limit: string;
  topicTitle?: string;
  compact?: boolean;
}

interface LimitSpec {
  id: FundamentalLimitId;
  code: string;
  label: string;
  svgTitle: string;
  caption: string;
}

const LIMIT_SPECS: Record<FundamentalLimitId, LimitSpec> = {
  waiting_or_movement: {
    id: "waiting_or_movement",
    code: "LIMIT 01 · MOVEMENT",
    label: "Waiting & Movement",
    svgTitle:
      "Isometric cutaway of a Compute Array, Narrow Memory Bus, and HBM Storage Vault showing waiting and movement bottlenecks",
    caption: "Fast math stalls waiting for bytes to cross the narrow bridge.",
  },
  information: {
    id: "information",
    code: "LIMIT 02 · INFORMATION",
    label: "Information Bottleneck",
    svgTitle:
      "Isometric cutaway of a High-Dim Input Cube passing through a Noisy Narrow Channel into a Compressed Signal Prism",
    caption: "Lost bits cannot be invented downstream.",
  },
  feedback_or_delay: {
    id: "feedback_or_delay",
    code: "LIMIT 03 · FEEDBACK",
    label: "Feedback & Delay",
    svgTitle:
      "Isometric cutaway of a Physical Plant, Delayed Sensor Pipe, and Controller Block with an overshoot wave",
    caption: "Old readings cause over-correction.",
  },
  sample_support: {
    id: "sample_support",
    code: "LIMIT 04 · SUPPORT",
    label: "Sample Support",
    svgTitle:
      "Isometric cutaway of Observed Data Pillars standing beside an empty Unseen Valley Floor",
    caption: "Confident guesses fail where no examples were ever seen.",
  },
  boundary_constraint: {
    id: "boundary_constraint",
    code: "LIMIT 05 · BOUNDARY",
    label: "Boundary Constraint",
    svgTitle:
      "Isometric cutaway of a Feasible Safety Slab with a Hard Wall and a Clamped Trajectory",
    caption: "Real limits reject illegal moves regardless of reward.",
  },
  incentive_or_proxy_gap: {
    id: "incentive_or_proxy_gap",
    code: "LIMIT 06 · INCENTIVE",
    label: "Incentive & Proxy Gap",
    svgTitle:
      "Isometric cutaway of a Proxy Scoreboard Tower diverging away from a Ground-Truth Target",
    caption: "Optimizing a shortcut pulls away from what actually matters.",
  },
};

const VALID_LIMITS = new Set<string>(Object.keys(LIMIT_SPECS));

function normalizeLimit(raw: string): FundamentalLimitId {
  const cleaned = (raw || "").trim().toLowerCase();
  if (VALID_LIMITS.has(cleaned)) {
    return cleaned as FundamentalLimitId;
  }
  return "waiting_or_movement";
}

// Isometric projection helper (true 30-degree axes, origin at ox, oy)
const COS30 = 0.866;
const SIN30 = 0.5;

function iso(ox: number, oy: number, x: number, y: number, z: number): [number, number] {
  return [
    Number((ox + (x - y) * COS30).toFixed(1)),
    Number((oy + (x + y) * SIN30 - z).toFixed(1)),
  ];
}

function pts(coords: [number, number][]): string {
  return coords.map(([x, y]) => `${x},${y}`).join(" ");
}

interface IsoBoxProps {
  ox: number;
  oy: number;
  x: number;
  y: number;
  z: number;
  w: number;
  d: number;
  h: number;
  topFill: string;
  leftFill: string;
  rightFill: string;
  stroke?: string;
  strokeWidth?: number;
  opacity?: number;
}

function IsoBox({
  ox,
  oy,
  x,
  y,
  z,
  w,
  d,
  h,
  topFill,
  leftFill,
  rightFill,
  stroke = "#2d3b4d",
  strokeWidth = 1,
  opacity = 1,
}: IsoBoxProps) {
  const p001 = iso(ox, oy, x, y, z + h);
  const p101 = iso(ox, oy, x + w, y, z + h);
  const p111 = iso(ox, oy, x + w, y + d, z + h);
  const p011 = iso(ox, oy, x, y + d, z + h);

  const p100 = iso(ox, oy, x + w, y, z);
  const p110 = iso(ox, oy, x + w, y + d, z);
  const p010 = iso(ox, oy, x, y + d, z);

  return (
    <g opacity={opacity}>
      {/* Left / Front face (y + d) */}
      <polygon
        points={pts([p011, p111, p110, p010])}
        fill={leftFill}
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
      />
      {/* Right side face (x + w) */}
      <polygon
        points={pts([p101, p111, p110, p100])}
        fill={rightFill}
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
      />
      {/* Top face (z + h) */}
      <polygon
        points={pts([p001, p101, p111, p011])}
        fill={topFill}
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
      />
    </g>
  );
}

function IsoFloorGrid({ ox, oy }: { ox: number; oy: number }) {
  const lines: React.ReactElement[] = [];
  for (let i = -140; i <= 160; i += 30) {
    const a = iso(ox, oy, i, -80, 0);
    const b = iso(ox, oy, i, 100, 0);
    lines.push(
      <line
        key={`gx-${i}`}
        x1={a[0]}
        y1={a[1]}
        x2={b[0]}
        y2={b[1]}
        stroke="#293341"
        strokeOpacity="0.45"
        strokeWidth="0.75"
      />
    );
  }
  for (let j = -80; j <= 100; j += 30) {
    const a = iso(ox, oy, -140, j, 0);
    const b = iso(ox, oy, 160, j, 0);
    lines.push(
      <line
        key={`gy-${j}`}
        x1={a[0]}
        y1={a[1]}
        x2={b[0]}
        y2={b[1]}
        stroke="#293341"
        strokeOpacity="0.45"
        strokeWidth="0.75"
      />
    );
  }
  return <g aria-hidden="true">{lines}</g>;
}

function WaitingOrMovementScene() {
  const ox = 270;
  const oy = 152;
  const busStart = iso(ox, oy, -54, 18, 28);
  const busEnd = iso(ox, oy, 54, 18, 28);

  return (
    <g>
      <IsoFloorGrid ox={ox} oy={oy} />

      {/* Left: Compute Array Base + 2x2 Fast ALU Tiles */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={-148}
        y={-22}
        z={0}
        w={94}
        d={84}
        h={16}
        topFill="#1c2738"
        leftFill="#141d2b"
        rightFill="#0f1622"
        stroke="#36485e"
      />
      {[
        [-138, -12],
        [-96, -12],
        [-138, 22],
        [-96, 22],
      ].map(([cx, cy], idx) => (
        <IsoBox
          key={idx}
          ox={ox}
          oy={oy}
          x={cx}
          y={cy}
          z={16}
          w={34}
          d={28}
          h={22}
          topFill="#244f52"
          leftFill="#19393d"
          rightFill="#12292d"
          stroke="#5eead4"
          strokeWidth={1.1}
        />
      ))}

      {/* Center: Narrow Memory Bus (Rust Bottleneck Bridge) */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={-54}
        y={8}
        z={10}
        w={108}
        d={20}
        h={14}
        topFill="#7a422b"
        leftFill="#5c301e"
        rightFill="#422114"
        stroke="#ef8a57"
        strokeWidth={1.4}
      />

      {/* Queued byte packets waiting on the narrow bridge */}
      {[-34, -8, 18].map((px, i) => (
        <IsoBox
          key={i}
          ox={ox}
          oy={oy}
          x={px}
          y={12}
          z={24}
          w={14}
          d={12}
          h={10}
          topFill="#ef8a57"
          leftFill="#c46637"
          rightFill="#914825"
          stroke="#ffd4bc"
          strokeWidth={0.8}
        />
      ))}

      {/* Right: HBM Storage Vault (3-tier cutaway stack) */}
      {[0, 22, 44].map((layerZ, idx) => (
        <IsoBox
          key={idx}
          ox={ox}
          oy={oy}
          x={54}
          y={-26}
          z={layerZ}
          w={88}
          d={88}
          h={18}
          topFill={idx === 2 ? "#213a4d" : "#1a2b3c"}
          leftFill="#142230"
          rightFill="#0e1824"
          stroke={idx === 2 ? "#5eead4" : "#3a5068"}
          strokeWidth={idx === 2 ? 1.2 : 1}
        />
      ))}

      {/* Bidirectional Flow Arrows across the narrow bus */}
      <line
        x1={busStart[0]}
        y1={busStart[1] - 26}
        x2={busEnd[0]}
        y2={busEnd[1] - 26}
        stroke="var(--teal, #5eead4)"
        strokeWidth="2"
        strokeDasharray="5 3"
        markerEnd="url(#iso-arrow-teal)"
        markerStart="url(#iso-arrow-teal-rev)"
      />

      {/* Callouts */}
      <text x="110" y="42" fill="#e6edf5" fontSize="10.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        COMPUTE ARRAY
      </text>
      <text x="110" y="55" fill="var(--teal, #5eead4)" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace">
        fast math · cores idle
      </text>

      <rect x="218" y="66" width="124" height="22" rx="4" fill="#2c1710" stroke="#ef8a57" strokeWidth="1" />
      <text x="280" y="80" textAnchor="middle" fill="#ef8a57" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        NARROW MEMORY BUS
      </text>

      <text x="415" y="42" fill="#e6edf5" fontSize="10.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        HBM STORAGE VAULT
      </text>
      <text x="415" y="55" fill="var(--muted, #a2afbe)" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace">
        deep byte stacks
      </text>
    </g>
  );
}

function InformationScene() {
  const ox = 275;
  const oy = 158;
  const arrowIn1 = iso(ox, oy, -72, 14, 34);
  const arrowIn2 = iso(ox, oy, -34, 14, 34);
  const arrowOut1 = iso(ox, oy, 38, 14, 34);
  const arrowOut2 = iso(ox, oy, 76, 14, 34);

  // Compressed Signal Prism (triangular isometric prism on the right)
  const prA = iso(ox, oy, 84, -18, 6);
  const prB = iso(ox, oy, 134, -18, 6);
  const prC = iso(ox, oy, 134, 42, 6);
  const prD = iso(ox, oy, 84, 42, 6);
  const prTop1 = iso(ox, oy, 109, -18, 66);
  const prTop2 = iso(ox, oy, 109, 42, 66);

  return (
    <g>
      <IsoFloorGrid ox={ox} oy={oy} />

      {/* Left: High-Dim Input Cube (2x2x2 isometric voxel cluster) */}
      {[0, 26].map((vx) =>
        [0, 26].map((vy) =>
          [0, 26].map((vz) => (
            <IsoBox
              key={`${vx}-${vy}-${vz}`}
              ox={ox}
              oy={oy}
              x={-142 + vx}
              y={-18 + vy}
              z={6 + vz}
              w={24}
              d={24}
              h={24}
              topFill={vz === 26 ? "#27585c" : "#1c3c44"}
              leftFill="#162f38"
              rightFill="#102229"
              stroke="#5eead4"
              strokeWidth={0.9}
            />
          ))
        )
      )}

      {/* Middle: Noisy Narrow Channel (Rust pinched cutaway duct) */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={-36}
        y={2}
        z={18}
        w={72}
        d={22}
        h={20}
        topFill="#7e4229"
        leftFill="#5c2f1d"
        rightFill="#401f13"
        stroke="#ef8a57"
        strokeWidth={1.4}
      />

      {/* Leaked / dropped bits escaping as rust sparks */}
      {[
        [-14, -14, 52],
        [4, -18, 62],
        [18, 30, 56],
        [-2, 34, 48],
      ].map(([sx, sy, sz], i) => {
        const p = iso(ox, oy, sx, sy, sz);
        return (
          <g key={i}>
            <circle cx={p[0]} cy={p[1]} r="3.2" fill="#ef8a57" opacity="0.9" />
            <line
              x1={p[0]}
              y1={p[1] + 5}
              x2={p[0]}
              y2={p[1] + 15}
              stroke="#ef8a57"
              strokeWidth="1"
              strokeDasharray="2 2"
            />
          </g>
        );
      })}

      {/* Right: Compressed Signal Prism */}
      <g>
        {/* Base footprint */}
        <polygon points={pts([prA, prB, prC, prD])} fill="#12212c" stroke="#334c5e" strokeWidth="1" />
        {/* Front sloped face */}
        <polygon points={pts([prD, prC, prTop2])} fill="#1a3b42" stroke="#5eead4" strokeWidth="1.2" />
        {/* Right sloped face */}
        <polygon points={pts([prB, prC, prTop2, prTop1])} fill="#122930" stroke="#5eead4" strokeWidth="1.2" />
        {/* Left/Top illuminated ridge face */}
        <polygon points={pts([prA, prD, prTop2, prTop1])} fill="#286366" stroke="#5eead4" strokeWidth="1.2" />
      </g>

      {/* Directional Flow Arrows */}
      <line
        x1={arrowIn1[0]}
        y1={arrowIn1[1]}
        x2={arrowIn2[0]}
        y2={arrowIn2[1]}
        stroke="var(--teal, #5eead4)"
        strokeWidth="2.2"
        markerEnd="url(#iso-arrow-teal)"
      />
      <line
        x1={arrowOut1[0]}
        y1={arrowOut1[1]}
        x2={arrowOut2[0]}
        y2={arrowOut2[1]}
        stroke="var(--teal, #5eead4)"
        strokeWidth="1.8"
        strokeDasharray="4 2"
        markerEnd="url(#iso-arrow-teal)"
      />

      {/* Callouts */}
      <text x="92" y="42" fill="#e6edf5" fontSize="10.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        HIGH-DIM INPUT CUBE
      </text>
      <text x="92" y="55" fill="var(--teal, #5eead4)" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace">
        full source detail
      </text>

      <rect x="214" y="56" width="134" height="22" rx="4" fill="#2c1710" stroke="#ef8a57" strokeWidth="1" />
      <text x="281" y="70" textAnchor="middle" fill="#ef8a57" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        NOISY NARROW CHANNEL
      </text>

      <text x="394" y="42" fill="#e6edf5" fontSize="10.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        COMPRESSED PRISM
      </text>
      <text x="394" y="55" fill="var(--muted, #a2afbe)" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace">
        surviving signal only
      </text>
    </g>
  );
}

function FeedbackOrDelayScene() {
  const ox = 274;
  const oy = 158;

  // Actuation arrow from controller (right) to plant (left) along top lane
  const actStart = iso(ox, oy, 56, -16, 46);
  const actEnd = iso(ox, oy, -54, -16, 46);

  // Overshoot wave coordinates in SVG space above center
  const wavePath = "M 192 92 Q 214 54, 236 86 T 280 86 T 324 88 T 366 90";

  return (
    <g>
      <IsoFloorGrid ox={ox} oy={oy} />

      {/* Left: Physical Plant cutaway block */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={-144}
        y={-22}
        z={0}
        w={86}
        d={74}
        h={52}
        topFill="#223b4a"
        leftFill="#172a36"
        rightFill="#101e27"
        stroke="#5eead4"
        strokeWidth={1.1}
      />
      {/* Inner cutaway core */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={-124}
        y={-6}
        z={52}
        w={44}
        d={38}
        h={16}
        topFill="#2d6366"
        leftFill="#1e4447"
        rightFill="#153235"
        stroke="#5eead4"
        strokeWidth={1}
      />

      {/* Bottom: Delayed Sensor Pipe (3 rust delay segments) */}
      {[-52, -14, 24].map((sx, idx) => (
        <IsoBox
          key={idx}
          ox={ox}
          oy={oy}
          x={sx}
          y={28}
          z={4}
          w={32}
          d={16}
          h={14}
          topFill="#80452b"
          leftFill="#5e311d"
          rightFill="#452315"
          stroke="#ef8a57"
          strokeWidth={1.2}
        />
      ))}

      {/* Right: Controller Block */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={64}
        y={-18}
        z={0}
        w={78}
        d={70}
        h={44}
        topFill="#244a4d"
        leftFill="#193538"
        rightFill="#122629"
        stroke="#5eead4"
        strokeWidth={1.1}
      />

      {/* Top Actuation Return Arrow */}
      <line
        x1={actStart[0]}
        y1={actStart[1]}
        x2={actEnd[0]}
        y2={actEnd[1]}
        stroke="var(--teal, #5eead4)"
        strokeWidth="2.2"
        markerEnd="url(#iso-arrow-teal)"
      />

      {/* Overshoot Wave Overlay */}
      <line
        x1="186"
        y1="88"
        x2="372"
        y2="88"
        stroke="var(--teal, #5eead4)"
        strokeWidth="1.2"
        strokeDasharray="3 3"
        opacity="0.7"
      />
      <path d={wavePath} fill="none" stroke="#ef8a57" strokeWidth="2.4" strokeLinecap="round" />
      <circle cx="214" cy="69" r="3.5" fill="#ef8a57" />

      {/* Callouts */}
      <text x="90" y="42" fill="#e6edf5" fontSize="10.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        PHYSICAL PLANT
      </text>
      <text x="90" y="55" fill="var(--teal, #5eead4)" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace">
        live state drifts
      </text>

      <rect x="220" y="34" width="122" height="20" rx="4" fill="#2c1710" stroke="#ef8a57" strokeWidth="1" />
      <text x="281" y="47" textAnchor="middle" fill="#ef8a57" fontSize="9.2" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        OVERSHOOT WAVE
      </text>

      <text x="281" y="232" textAnchor="middle" fill="#ef8a57" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        DELAYED SENSOR PIPE (Δt LAG)
      </text>

      <text x="410" y="42" fill="#e6edf5" fontSize="10.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        CONTROLLER BLOCK
      </text>
      <text x="410" y="55" fill="var(--muted, #a2afbe)" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace">
        acts on stale input
      </text>
    </g>
  );
}

function SampleSupportScene() {
  const ox = 276;
  const oy = 160;

  // Extrapolation path leaping from the last observed pillar into the empty valley
  const pEdge = iso(ox, oy, -18, 12, 64);
  const pMid = iso(ox, oy, 46, 12, 54);
  const pDrop = iso(ox, oy, 102, 16, 10);

  return (
    <g>
      <IsoFloorGrid ox={ox} oy={oy} />

      {/* Observed Region Slab (left) */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={-146}
        y={-34}
        z={0}
        w={136}
        d={104}
        h={10}
        topFill="#1b303a"
        leftFill="#13232c"
        rightFill="#0e1a21"
        stroke="#457178"
      />

      {/* Unseen Valley Floor (right, recessed) */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={-10}
        y={-34}
        z={-6}
        w={146}
        d={104}
        h={8}
        topFill="#221717"
        leftFill="#1a1111"
        rightFill="#120b0b"
        stroke="#ef8a57"
        strokeWidth={1}
        opacity={0.95}
      />

      {/* Observed Data Pillars */}
      {[
        [-130, -18, 46],
        [-94, -18, 68],
        [-58, -14, 54],
        [-126, 20, 60],
        [-88, 22, 74],
        [-48, 18, 56],
      ].map(([px, py, ph], idx) => (
        <IsoBox
          key={idx}
          ox={ox}
          oy={oy}
          x={px}
          y={py}
          z={10}
          w={24}
          d={24}
          h={ph}
          topFill="#5eead4"
          leftFill="#277974"
          rightFill="#1b5452"
          stroke="#99f6e4"
          strokeWidth={0.9}
        />
      ))}

      {/* Dashed extrapolation arc failing over the unseen valley */}
      <path
        d={`M ${pEdge[0]} ${pEdge[1]} Q ${pMid[0]} ${pMid[1] - 18}, ${pDrop[0]} ${pDrop[1]}`}
        fill="none"
        stroke="#ef8a57"
        strokeWidth="2.4"
        strokeDasharray="6 4"
        markerEnd="url(#iso-arrow-rust)"
      />
      <circle cx={pDrop[0]} cy={pDrop[1]} r="5" fill="#2c1710" stroke="#ef8a57" strokeWidth="1.6" />

      {/* Callouts */}
      <text x="86" y="40" fill="#e6edf5" fontSize="10.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        OBSERVED DATA PILLARS
      </text>
      <text x="86" y="53" fill="var(--teal, #5eead4)" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace">
        dense training support
      </text>

      <rect x="348" y="64" width="152" height="22" rx="4" fill="#2c1710" stroke="#ef8a57" strokeWidth="1" />
      <text x="424" y="78" textAnchor="middle" fill="#ef8a57" fontSize="9.3" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        UNSEEN VALLEY FLOOR
      </text>
      <text x="424" y="99" textAnchor="middle" fill="var(--muted, #a2afbe)" fontSize="9" fontFamily="ui-monospace, Consolas, monospace">
        zero examples · guess fails
      </text>
    </g>
  );
}

function BoundaryConstraintScene() {
  const ox = 276;
  const oy = 160;

  // Clamped trajectory approaching the hard wall and sliding safely along it
  const t0 = iso(ox, oy, -124, 34, 16);
  const t1 = iso(ox, oy, -26, 10, 16);
  const t2 = iso(ox, oy, -26, -30, 16);
  const tIllegal = iso(ox, oy, 56, -4, 16);

  return (
    <g>
      <IsoFloorGrid ox={ox} oy={oy} />

      {/* Left: Feasible Safety Slab */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={-148}
        y={-40}
        z={0}
        w={134}
        d={112}
        h={14}
        topFill="#1c353d"
        leftFill="#14282f"
        rightFill="#0e1d22"
        stroke="#5eead4"
        strokeWidth={1.1}
      />

      {/* Right: Infeasible Region Floor */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={10}
        y={-40}
        z={0}
        w={118}
        d={112}
        h={8}
        topFill="#241616"
        leftFill="#1a1010"
        rightFill="#120b0b"
        stroke="#663428"
        strokeWidth={1}
      />

      {/* Center: Hard Safety Wall */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={-14}
        y={-40}
        z={0}
        w={24}
        d={112}
        h={64}
        topFill="#a85735"
        leftFill="#7d3d23"
        rightFill="#592a17"
        stroke="#ef8a57"
        strokeWidth={1.5}
      />

      {/* Rejected illegal move penetrating past wall */}
      <line
        x1={t1[0]}
        y1={t1[1]}
        x2={tIllegal[0]}
        y2={tIllegal[1]}
        stroke="#ef8a57"
        strokeWidth="2"
        strokeDasharray="5 4"
      />
      <text x={tIllegal[0] + 6} y={tIllegal[1] + 4} fill="#ef8a57" fontSize="12" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        ×
      </text>

      {/* Clamped legal trajectory sliding along the wall */}
      <polyline
        points={pts([t0, t1, t2])}
        fill="none"
        stroke="var(--teal, #5eead4)"
        strokeWidth="2.8"
        strokeLinejoin="round"
        markerEnd="url(#iso-arrow-teal)"
      />
      <circle cx={t1[0]} cy={t1[1]} r="4" fill="var(--teal, #5eead4)" />

      {/* Callouts */}
      <text x="82" y="42" fill="#e6edf5" fontSize="10.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        FEASIBLE SAFETY SLAB
      </text>
      <text x="82" y="55" fill="var(--teal, #5eead4)" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace">
        clamped trajectory stays legal
      </text>

      <rect x="272" y="34" width="112" height="22" rx="4" fill="#2c1710" stroke="#ef8a57" strokeWidth="1" />
      <text x="328" y="48" textAnchor="middle" fill="#ef8a57" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        HARD WALL LIMIT
      </text>

      <text x="412" y="138" fill="#ef8a57" fontSize="9.2" fontFamily="ui-monospace, Consolas, monospace">
        illegal move rejected
      </text>
    </g>
  );
}

function IncentiveOrProxyGapScene() {
  const ox = 276;
  const oy = 162;

  const startPt = iso(ox, oy, -110, 18, 16);
  const proxyTop = iso(ox, oy, 76, -24, 92);
  const truthTop = iso(ox, oy, 90, 50, 26);

  return (
    <g>
      <IsoFloorGrid ox={ox} oy={oy} />

      {/* Shared Starting Policy Pad */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={-136}
        y={-4}
        z={0}
        w={54}
        d={46}
        h={14}
        topFill="#223446"
        leftFill="#172432"
        rightFill="#101a24"
        stroke="#647c94"
      />

      {/* Diverging Tall Proxy Scoreboard Tower (upper-right) */}
      {[0, 24, 48, 72].map((tz, i) => (
        <IsoBox
          key={i}
          ox={ox}
          oy={oy}
          x={52}
          y={-42}
          z={tz}
          w={52}
          d={44}
          h={20}
          topFill={i === 3 ? "#ef8a57" : "#8c4b2e"}
          leftFill="#68351f"
          rightFill="#4a2415"
          stroke="#ef8a57"
          strokeWidth={1.1}
        />
      ))}

      {/* Ground-Truth Target Pedestal (lower-right) */}
      <IsoBox
        ox={ox}
        oy={oy}
        x={64}
        y={28}
        z={0}
        w={58}
        d={48}
        h={22}
        topFill="#285d60"
        leftFill="#1b4245"
        rightFill="#122e30"
        stroke="#5eead4"
        strokeWidth={1.3}
      />

      {/* Policy optimization vector pulled toward Proxy Tower */}
      <line
        x1={startPt[0]}
        y1={startPt[1]}
        x2={proxyTop[0] - 12}
        y2={proxyTop[1] + 8}
        stroke="#ef8a57"
        strokeWidth="2.6"
        markerEnd="url(#iso-arrow-rust)"
      />

      {/* Intended alignment path toward Ground-Truth Target */}
      <line
        x1={startPt[0]}
        y1={startPt[1]}
        x2={truthTop[0] - 14}
        y2={truthTop[1]}
        stroke="var(--teal, #5eead4)"
        strokeWidth="2"
        strokeDasharray="5 3"
        markerEnd="url(#iso-arrow-teal)"
      />

      {/* Divergence Gap Callout Bracket */}
      <line
        x1={proxyTop[0] + 18}
        y1={proxyTop[1] + 10}
        x2={truthTop[0] + 18}
        y2={truthTop[1] - 4}
        stroke="#ef8a57"
        strokeWidth="1.5"
        strokeDasharray="3 3"
      />

      {/* Callouts */}
      <text x="64" y="138" fill="#e6edf5" fontSize="9.8" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        POLICY START
      </text>

      <rect x="336" y="26" width="160" height="22" rx="4" fill="#2c1710" stroke="#ef8a57" strokeWidth="1" />
      <text x="416" y="40" textAnchor="middle" fill="#ef8a57" fontSize="9.3" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        PROXY SCOREBOARD TOWER
      </text>

      <text x="432" y="128" fill="#ef8a57" fontSize="9.5" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        PROXY GAP
      </text>

      <text x="394" y="232" fill="var(--teal, #5eead4)" fontSize="10" fontFamily="ui-monospace, Consolas, monospace" fontWeight="700">
        GROUND-TRUTH TARGET
      </text>
    </g>
  );
}

function renderScene(limit: FundamentalLimitId) {
  switch (limit) {
    case "waiting_or_movement":
      return <WaitingOrMovementScene />;
    case "information":
      return <InformationScene />;
    case "feedback_or_delay":
      return <FeedbackOrDelayScene />;
    case "sample_support":
      return <SampleSupportScene />;
    case "boundary_constraint":
      return <BoundaryConstraintScene />;
    case "incentive_or_proxy_gap":
      return <IncentiveOrProxyGapScene />;
  }
}

export function IsometricTopicIllustration({
  limit,
  topicTitle,
  compact = false,
}: IsometricTopicIllustrationProps) {
  const normalizedLimit = normalizeLimit(limit);
  const spec = LIMIT_SPECS[normalizedLimit];
  const uid = useId();
  const titleId = `iso-title-${normalizedLimit}-${uid.replace(/:/g, "")}`;

  return (
    <figure
      data-testid="isometric-topic-illustration"
      data-limit={normalizedLimit}
      style={{
        margin: 0,
        padding: compact ? "10px 12px" : "14px 16px",
        borderRadius: "10px",
        border: "1px solid var(--border, var(--line, #293341))",
        background:
          "linear-gradient(180deg, rgba(19, 26, 38, 0.94) 0%, rgba(11, 15, 23, 0.98) 100%)",
        color: "#e6edf5",
        display: "flex",
        flexDirection: "column",
        gap: compact ? "6px" : "10px",
      }}
    >
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "baseline",
          gap: "12px",
          flexWrap: "wrap",
        }}
      >
        <span
          style={{
            fontFamily: "ui-monospace, Consolas, monospace",
            fontSize: compact ? "10px" : "11px",
            letterSpacing: "0.08em",
            color: "var(--teal, #5eead4)",
            fontWeight: 700,
          }}
        >
          {spec.code}
        </span>
        {topicTitle ? (
          <span
            style={{
              fontFamily: "ui-monospace, Consolas, monospace",
              fontSize: compact ? "10px" : "11px",
              color: "var(--muted, #a2afbe)",
              overflow: "hidden",
              textOverflow: "ellipsis",
              whiteSpace: "nowrap",
              maxWidth: "70%",
            }}
          >
            {topicTitle}
          </span>
        ) : (
          <span
            style={{
              fontFamily: "ui-monospace, Consolas, monospace",
              fontSize: compact ? "10px" : "11px",
              color: "var(--muted, #a2afbe)",
            }}
          >
            {spec.label}
          </span>
        )}
      </div>

      <svg
        viewBox="0 0 560 264"
        role="img"
        aria-labelledby={titleId}
        style={{
          width: "100%",
          height: compact ? "160px" : "240px",
          display: "block",
          overflow: "visible",
        }}
      >
        <title id={titleId}>
          {topicTitle ? `${topicTitle} — ${spec.svgTitle}` : spec.svgTitle}
        </title>
        <defs>
          <marker
            id="iso-arrow-teal"
            viewBox="0 0 10 10"
            refX="8"
            refY="5"
            markerWidth="6"
            markerHeight="6"
            orient="auto-start-reverse"
          >
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#5eead4" />
          </marker>
          <marker
            id="iso-arrow-teal-rev"
            viewBox="0 0 10 10"
            refX="2"
            refY="5"
            markerWidth="6"
            markerHeight="6"
            orient="auto"
          >
            <path d="M 10 1 L 0 5 L 10 9 z" fill="#5eead4" />
          </marker>
          <marker
            id="iso-arrow-rust"
            viewBox="0 0 10 10"
            refX="8"
            refY="5"
            markerWidth="6"
            markerHeight="6"
            orient="auto-start-reverse"
          >
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#ef8a57" />
          </marker>
        </defs>
        {renderScene(normalizedLimit)}
      </svg>

      <figcaption
        style={{
          fontFamily: "ui-monospace, Consolas, monospace",
          fontSize: compact ? "10.5px" : "11.5px",
          lineHeight: 1.45,
          color: "var(--muted, #a2afbe)",
          borderTop: "1px solid var(--border, var(--line, #293341))",
          paddingTop: compact ? "6px" : "8px",
        }}
      >
        <strong style={{ color: "#ef8a57", fontWeight: 700 }}>FIG:</strong> {spec.caption}
      </figcaption>
    </figure>
  );
}
