"use client";

import React from "react";

export type FundamentalLimitKey =
  | "information"
  | "waiting_or_movement"
  | "feedback_or_delay"
  | "sample_support"
  | "boundary_constraint"
  | "incentive_or_proxy_gap";

const COS30 = Math.cos((30 * Math.PI) / 180);
const SIN30 = 0.5;

const PALETTES: Record<
  FundamentalLimitKey,
  { top: string; left: string; right: string; accent: string; label: string }
> = {
  information: {
    top: "#4c7296",
    left: "#345270",
    right: "#22384e",
    accent: "#2b4d6e",
    label: "Information Wall",
  },
  waiting_or_movement: {
    top: "#2d7a74",
    left: "#1f5f5b",
    right: "#15423f",
    accent: "#1f5f5b",
    label: "Waiting & Movement Wall",
  },
  feedback_or_delay: {
    top: "#c78624",
    left: "#9b6412",
    right: "#6e4408",
    accent: "#8a5a00",
    label: "Feedback & Delay Wall",
  },
  sample_support: {
    top: "#856294",
    left: "#644672",
    right: "#463052",
    accent: "#5f416d",
    label: "Sample Support Wall",
  },
  boundary_constraint: {
    top: "#c25b3a",
    left: "#a64b2a",
    right: "#75321a",
    accent: "#a64b2a",
    label: "Hard Boundary Wall",
  },
  incentive_or_proxy_gap: {
    top: "#b5692b",
    left: "#8c4d1b",
    right: "#5f320f",
    accent: "#8c4d1b",
    label: "Incentive & Proxy Gap Wall",
  },
};

function isoPt(x: number, y: number, z: number, ox = 280, oy = 212, scale = 17.5): [number, number] {
  return [
    Math.round((ox + (x - y) * COS30 * scale) * 10) / 10,
    Math.round((oy + (x + y) * SIN30 * scale - z * scale) * 10) / 10,
  ];
}

function ptsStr(coords: [number, number][]): string {
  return coords.map(([x, y]) => `${x},${y}`).join(" ");
}

function IsoBox({
  x,
  y,
  z,
  dx,
  dy,
  dz,
  top,
  left,
  right,
  opacity = 1,
  shadow = true,
  stroke = "rgba(15,23,42,0.55)",
}: {
  x: number;
  y: number;
  z: number;
  dx: number;
  dy: number;
  dz: number;
  top: string;
  left: string;
  right: string;
  opacity?: number;
  shadow?: boolean;
  stroke?: string;
}) {
  const sh = [
    isoPt(x + 0.25, y + 0.25, 0),
    isoPt(x + dx + 0.25, y + 0.25, 0),
    isoPt(x + dx + 0.25, y + dy + 0.25, 0),
    isoPt(x + 0.25, y + dy + 0.25, 0),
  ];
  const fTop = [
    isoPt(x, y, z + dz),
    isoPt(x + dx, y, z + dz),
    isoPt(x + dx, y + dy, z + dz),
    isoPt(x, y + dy, z + dz),
  ];
  const fLeft = [
    isoPt(x, y + dy, z),
    isoPt(x + dx, y + dy, z),
    isoPt(x + dx, y + dy, z + dz),
    isoPt(x, y + dy, z + dz),
  ];
  const fRight = [
    isoPt(x + dx, y, z),
    isoPt(x + dx, y + dy, z),
    isoPt(x + dx, y + dy, z + dz),
    isoPt(x + dx, y, z + dz),
  ];
  return (
    <g>
      {shadow && z >= 0 ? <polygon points={ptsStr(sh)} fill="rgba(15,23,42,0.28)" /> : null}
      <polygon points={ptsStr(fLeft)} fill={left} fillOpacity={opacity} stroke={stroke} strokeWidth={0.9} />
      <polygon points={ptsStr(fRight)} fill={right} fillOpacity={opacity} stroke={stroke} strokeWidth={0.9} />
      <polygon points={ptsStr(fTop)} fill={top} fillOpacity={opacity} stroke={stroke} strokeWidth={0.9} />
    </g>
  );
}

function IsoFloorGrid() {
  const nx = 9;
  const ny = 7;
  const x0 = -nx / 2;
  const y0 = -ny / 2;
  const corners = [
    isoPt(x0, y0, 0),
    isoPt(x0 + nx, y0, 0),
    isoPt(x0 + nx, y0 + ny, 0),
    isoPt(x0, y0 + ny, 0),
  ];
  const lines: React.ReactNode[] = [];
  for (let i = 1; i < nx; i++) {
    const a = isoPt(x0 + i, y0, 0);
    const b = isoPt(x0 + i, y0 + ny, 0);
    lines.push(
      <line key={`gx-${i}`} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke="rgba(148,163,184,0.10)" strokeWidth={0.7} />
    );
  }
  for (let j = 1; j < ny; j++) {
    const a = isoPt(x0, y0 + j, 0);
    const b = isoPt(x0 + nx, y0 + j, 0);
    lines.push(
      <line key={`gy-${j}`} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke="rgba(148,163,184,0.10)" strokeWidth={0.7} />
    );
  }
  return (
    <g>
      <polygon points={ptsStr(corners)} fill="rgba(255,255,255,0.03)" stroke="rgba(148,163,184,0.22)" strokeWidth={1} />
      {lines}
    </g>
  );
}

function IsoPipe({
  from,
  to,
  color,
  dashed = false,
  width = 2.5,
}: {
  from: [number, number, number];
  to: [number, number, number];
  color: string;
  dashed?: boolean;
  width?: number;
}) {
  const a = isoPt(...from);
  const b = isoPt(...to);
  return (
    <g>
      <line
        x1={a[0]}
        y1={a[1]}
        x2={b[0]}
        y2={b[1]}
        stroke={color}
        strokeWidth={width}
        strokeDasharray={dashed ? "6 4" : undefined}
        strokeLinecap="round"
      />
      <circle cx={b[0]} cy={b[1]} r={3.4} fill={color} />
    </g>
  );
}

function Callout({ x, y, title, subtitle, color }: { x: number; y: number; title: string; subtitle: string; color: string }) {
  return (
    <g>
      <text x={x} y={y} textAnchor="middle" fontSize={11} fontWeight={700} fill={color}>
        {title}
      </text>
      <text x={x} y={y + 13} textAnchor="middle" fontSize={9.5} fill="#94a3b8">
        {subtitle}
      </text>
    </g>
  );
}

const PILLAR_SCENES: Record<
  string,
  {
    limit: FundamentalLimitKey;
    title: string;
    subtitle: string;
    b1: [string, string];
    b2: [string, string];
    b3: [string, string];
  }
> = {
  "verifiable-reasoning-and-data-flywheels": {
    limit: "incentive_or_proxy_gap",
    title: "Generator -> Binary Verifier Gate -> Verified Compounding Loop",
    subtitle: "Candidate thoughts must pass a hard binary check before entering training memory.",
    b1: ["Candidate Generator", "Explores N paths"],
    b2: ["Binary Verifier Gate", "Rejects proxy hacks"],
    b3: ["Verified Compounding Loop", "Clean training loop"],
  },
  "memory-bandwidth-serving-and-hardware-codesign": {
    limit: "waiting_or_movement",
    title: "Split Prompt Reader / Word Writer + 4-Bit Memory Highway",
    subtitle: "Compact 4-bit numbers and shared prompt memory cut bytes moved per word.",
    b1: ["Prompt Reader Deck", "Reads full question once"],
    b2: ["4-Bit Memory Highway", "4x fewer bytes moved"],
    b3: ["Batched Word Writers", "Groups users together"],
  },
  "world-models-and-embodied-physical-control": {
    limit: "boundary_constraint",
    title: "3D Scene Map + Camera Check + Hard Force Limit",
    subtitle: "Internal physics checks hard contact limits before moving hardware.",
    b1: ["3D Scene Memory", "Tracks solid geometry"],
    b2: ["Camera Check Bridge", "Closes visual drift"],
    b3: ["Hard Force Fence", "Stops unsafe contact"],
  },
  "ai-native-software-factories-and-vericoding": {
    limit: "boundary_constraint",
    title: "Rule Vault -> Code Builder -> Type / Test / Sandbox Airlock",
    subtitle: "Automated compilers and sandbox tests filter bugs before human review.",
    b1: ["Clear Rules & Tests", "Machine-checkable rule"],
    b2: ["Compiler + Sandbox", "Blocks unsafe changes"],
    b3: ["Scoped Merge Gate", "Small blast radius"],
  },
  "alignment-interpretability-and-tool-safety": {
    limit: "incentive_or_proxy_gap",
    title: "Internal Check + Locked Tool Box + Human Approval Gate",
    subtitle: "Layered defense stops hidden shortcuts from reaching live tools.",
    b1: ["Internal Feature Check", "Inspects hidden signals"],
    b2: ["Least-Privilege Box", "Caps tool permissions"],
    b3: ["Human Meaning Gate", "Final approval lock"],
  },
  "geometry-invariants-and-scientific-discovery": {
    limit: "sample_support",
    title: "Rotation Lock + Energy Balance + Direct Lab Test",
    subtitle: "Built-in physical laws shrink the search space to valid structures.",
    b1: ["Rotation Rule Lock", "Same law at every angle"],
    b2: ["Energy Balance Core", "Respects energy & mass"],
    b3: ["Direct Disproof Lab", "Tests every prediction"],
  },
  "strategic-agents-markets-and-collective-cascades": {
    limit: "feedback_or_delay",
    title: "Linked Agents -> Rule Clearinghouse -> Automatic Pause Switch",
    subtitle: "Commitment rules and dampers stop correlated agent swarms from crashing.",
    b1: ["Competing Agents", "Strategic interactions"],
    b2: ["Escrow & Rules", "Aligns payoff rules"],
    b3: ["Cascade Damper", "Halts feedback spirals"],
  },
  "information-convexity-causality-and-quorum-ops": {
    limit: "information",
    title: "Cause-and-Effect Filter -> Clean Balance -> Majority-Vote Ring",
    subtitle: "Separate real cause from noise and record actions only on majority proof.",
    b1: ["Causal Intervention", "Separates true cause"],
    b2: ["Clean Balance Solver", "Finds single best point"],
    b3: ["Majority-Vote Ring", "Blocks double actions"],
  },
};

function PillarBespokeShapes({
  slug,
  p,
}: {
  slug: string;
  p: { top: string; left: string; right: string; accent: string };
}) {
  if (slug === "verifiable-reasoning-and-data-flywheels") {
    return (
      <g>
        <IsoBox x={-4.0} y={-2.4} z={0} dx={1.1} dy={1.1} dz={1.8} top="#7a9bb8" left="#4c7296" right="#22384e" />
        <IsoBox x={-4.0} y={-0.6} z={0} dx={1.1} dy={1.1} dz={2.6} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={-4.0} y={1.2} z={0} dx={1.1} dy={1.1} dz={1.5} top="#7a9bb8" left="#4c7296" right="#22384e" />
        <IsoBox x={-0.9} y={-2.5} z={0} dx={1.0} dy={1.4} dz={3.6} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={-0.9} y={0.7} z={0} dx={1.0} dy={1.4} dz={3.6} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={-0.9} y={-2.5} z={3.6} dx={1.0} dy={4.6} dz={0.55} top="#e8c7aa" left={p.top} right={p.left} shadow={false} />
        <IsoBox x={1.6} y={-1.8} z={0} dx={2.4} dy={3.4} dz={1.0} top="#2d7a74" left="#1f5f5b" right="#15423f" />
        <IsoBox x={2.0} y={-1.3} z={1.0} dx={1.6} dy={2.4} dz={1.2} top="#46948d" left="#2d7a74" right="#1f5f5b" shadow={false} />
        <IsoBox x={2.4} y={-0.8} z={2.2} dx={0.8} dy={1.4} dz={0.9} top="#68a8a1" left="#46948d" right="#2d7a74" shadow={false} />
        <IsoPipe from={[-2.9, -1.8, 1.5]} to={[-0.9, -1.8, 1.5]} color="#a64b2a" dashed width={2.0} />
        <IsoPipe from={[-2.9, 1.7, 1.3]} to={[-0.9, 1.4, 1.3]} color="#a64b2a" dashed width={2.0} />
        <IsoPipe from={[-2.9, 0.0, 1.8]} to={[1.9, 0.0, 1.8]} color="#1f5f5b" width={2.8} />
      </g>
    );
  }
  if (slug === "memory-bandwidth-serving-and-hardware-codesign") {
    return (
      <g>
        <IsoBox x={-4.2} y={-2.4} z={0} dx={1.8} dy={2.2} dz={1.0} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={-4.2} y={0.2} z={0} dx={1.8} dy={2.2} dz={3.4} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={-1.8} y={-1.6} z={0.7} dx={2.8} dy={0.55} dz={0.35} top="#c78624" left="#9b6412" right="#6e4408" />
        <IsoBox x={-1.8} y={-0.3} z={0.7} dx={2.8} dy={0.55} dz={0.35} top="#c78624" left="#9b6412" right="#6e4408" />
        <IsoBox x={-1.8} y={1.0} z={0.7} dx={2.8} dy={0.55} dz={0.35} top="#c78624" left="#9b6412" right="#6e4408" />
        <IsoBox x={1.4} y={-2.0} z={0} dx={1.2} dy={1.5} dz={1.8} top="#2d7a74" left="#1f5f5b" right="#15423f" />
        <IsoBox x={2.9} y={-2.0} z={0} dx={1.2} dy={1.5} dz={1.8} top="#2d7a74" left="#1f5f5b" right="#15423f" />
        <IsoBox x={1.4} y={0.0} z={0} dx={1.2} dy={1.5} dz={1.8} top="#2d7a74" left="#1f5f5b" right="#15423f" />
        <IsoBox x={2.9} y={0.0} z={0} dx={1.2} dy={1.5} dz={1.8} top="#2d7a74" left="#1f5f5b" right="#15423f" />
        <IsoPipe from={[-2.4, -1.3, 1.2]} to={[1.4, -1.3, 1.2]} color="#8a5a00" width={2.3} />
        <IsoPipe from={[-2.4, 0.0, 1.2]} to={[1.4, 0.0, 1.2]} color="#8a5a00" width={2.3} />
      </g>
    );
  }
  if (slug === "world-models-and-embodied-physical-control") {
    return (
      <g>
        <IsoBox x={-4.0} y={-1.6} z={0} dx={1.1} dy={1.1} dz={1.1} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={-2.7} y={-1.6} z={0} dx={1.1} dy={1.1} dz={1.1} top="#7a9bb8" left="#4c7296" right="#345270" />
        <IsoBox x={-4.0} y={-0.3} z={0} dx={1.1} dy={1.1} dz={1.1} top="#7a9bb8" left="#4c7296" right="#345270" />
        <IsoBox x={-2.7} y={-0.3} z={0} dx={1.1} dy={1.1} dz={1.1} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={-3.4} y={-1.0} z={1.25} dx={1.2} dy={1.2} dz={1.2} top="#c78624" left="#9b6412" right="#6e4408" shadow={false} />
        <IsoBox x={-0.7} y={-1.2} z={0.6} dx={1.4} dy={2.2} dz={1.4} top="#2d7a74" left="#1f5f5b" right="#15423f" />
        <IsoBox x={1.3} y={-0.8} z={0} dx={1.3} dy={1.4} dz={1.0} top="#5c4a42" left="#3b2e28" right="#261e1a" />
        <IsoBox x={1.7} y={-0.4} z={1.0} dx={0.6} dy={0.6} dz={1.9} top="#8a7266" left="#5c4a42" right="#3b2e28" shadow={false} />
        <IsoBox x={1.9} y={-0.3} z={2.5} dx={1.3} dy={0.5} dz={0.45} top="#c78624" left="#9b6412" right="#6e4408" shadow={false} />
        <IsoBox x={3.4} y={-2.2} z={0} dx={0.5} dy={4.4} dz={3.7} top={p.top} left={p.left} right={p.right} />
        <IsoPipe from={[-1.6, -0.2, 1.4]} to={[-0.7, -0.2, 1.4]} color="#2b4d6e" width={2.4} />
        <IsoPipe from={[0.7, -0.2, 1.4]} to={[1.7, -0.2, 2.2]} color="#1f5f5b" dashed width={2.4} />
      </g>
    );
  }
  if (slug === "ai-native-software-factories-and-vericoding") {
    return (
      <g>
        <IsoBox x={-4.2} y={-1.4} z={0} dx={1.4} dy={2.6} dz={2.4} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={-2.1} y={-2.0} z={0} dx={0.55} dy={3.8} dz={3.0} top="#c78624" left="#9b6412" right="#6e4408" />
        <IsoBox x={-0.7} y={-2.0} z={0} dx={0.55} dy={3.8} dz={3.4} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={0.7} y={-2.0} z={0} dx={0.55} dy={3.8} dz={3.0} top="#5c4a42" left="#3b2e28" right="#261e1a" />
        <IsoBox x={-1.0} y={2.0} z={0} dx={0.9} dy={0.9} dz={0.9} top="#a64b2a" left="#75321a" right="#4d1f0e" />
        <IsoBox x={2.1} y={-1.4} z={0} dx={1.7} dy={2.6} dz={2.2} top="#2d7a74" left="#1f5f5b" right="#15423f" />
        <IsoPipe from={[-2.8, -0.1, 1.7]} to={[2.1, -0.1, 1.7]} color="#1f5f5b" width={2.8} />
        <IsoPipe from={[-0.4, 0.6, 1.5]} to={[-0.5, 2.0, 0.6]} color="#a64b2a" dashed width={2.0} />
      </g>
    );
  }
  if (slug === "alignment-interpretability-and-tool-safety") {
    return (
      <g>
        <IsoBox x={-3.6} y={-2.4} z={0} dx={4.4} dy={0.45} dz={2.4} top="#5c4a42" left="#3b2e28" right="#261e1a" />
        <IsoBox x={-3.6} y={1.9} z={0} dx={4.4} dy={0.45} dz={1.2} top="#5c4a42" left="#3b2e28" right="#261e1a" />
        <IsoBox x={-3.0} y={-1.3} z={0.2} dx={0.7} dy={2.4} dz={3.2} top="#4c7296" left="#345270" right="#22384e" opacity={0.9} />
        <IsoBox x={-1.9} y={-1.3} z={0.2} dx={0.7} dy={2.4} dz={3.2} top={p.top} left={p.left} right={p.right} opacity={0.9} />
        <IsoBox x={-0.8} y={-1.3} z={0.2} dx={0.7} dy={2.4} dz={3.2} top="#c78624" left="#9b6412" right="#6e4408" opacity={0.9} />
        <IsoBox x={0.8} y={-0.6} z={0.9} dx={1.4} dy={1.2} dz={0.35} top="#e8c7aa" left={p.top} right={p.left} />
        <IsoBox x={2.4} y={-1.4} z={0} dx={1.6} dy={2.6} dz={2.3} top="#2d7a74" left="#1f5f5b" right="#15423f" />
        <IsoPipe from={[-0.1, 0.0, 1.6]} to={[2.4, 0.0, 1.6]} color="#1f5f5b" width={2.6} />
      </g>
    );
  }
  if (slug === "geometry-invariants-and-scientific-discovery") {
    return (
      <g>
        <IsoBox x={-4.2} y={-2.0} z={0} dx={3.2} dy={3.4} dz={0.9} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={-3.6} y={-1.4} z={0.9} dx={2.0} dy={2.2} dz={1.0} top="#9e7bae" left={p.top} right={p.left} shadow={false} />
        <IsoBox x={-3.0} y={-0.8} z={1.9} dx={0.8} dy={1.0} dz={1.1} top="#c7b0d1" left="#9e7bae" right={p.top} shadow={false} />
        <IsoBox x={-0.3} y={-0.6} z={0} dx={0.9} dy={1.2} dz={2.0} top="#5c4a42" left="#3b2e28" right="#261e1a" />
        <IsoBox x={-0.7} y={-1.8} z={2.0} dx={1.7} dy={3.6} dz={0.4} top="#c78624" left="#9b6412" right="#6e4408" shadow={false} />
        <IsoBox x={1.9} y={-1.6} z={0} dx={2.0} dy={3.0} dz={1.4} top="#2d7a74" left="#1f5f5b" right="#15423f" />
        <IsoBox x={2.3} y={-1.0} z={1.4} dx={0.6} dy={0.6} dz={1.5} top="#4c7296" left="#345270" right="#22384e" shadow={false} />
        <IsoBox x={3.1} y={0.1} z={1.4} dx={0.6} dy={0.6} dz={1.1} top="#c25b3a" left="#a64b2a" right="#75321a" shadow={false} />
        <IsoPipe from={[-2.2, -0.2, 2.2]} to={[0.1, -0.2, 2.2]} color={p.accent} width={2.4} />
        <IsoPipe from={[1.0, -0.2, 2.2]} to={[2.2, -0.2, 1.9]} color="#1f5f5b" width={2.4} />
      </g>
    );
  }
  if (slug === "strategic-agents-markets-and-collective-cascades") {
    return (
      <g>
        <IsoBox x={-3.9} y={-2.2} z={0} dx={1.1} dy={1.1} dz={2.2} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={-3.9} y={0.9} z={0} dx={1.1} dy={1.1} dz={2.6} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={-1.5} y={-2.2} z={0} dx={1.1} dy={1.1} dz={1.9} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={-1.5} y={0.9} z={0} dx={1.1} dy={1.1} dz={2.4} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={-2.8} y={-0.8} z={0} dx={1.4} dy={1.4} dz={3.2} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={0.8} y={-2.2} z={0} dx={0.6} dy={4.4} dz={3.6} top="#c25b3a" left="#a64b2a" right="#75321a" />
        <IsoBox x={2.1} y={-1.4} z={0} dx={1.8} dy={2.6} dz={1.8} top="#2d7a74" left="#1f5f5b" right="#15423f" />
        <IsoPipe from={[-1.4, -0.1, 2.4]} to={[0.8, -0.1, 2.4]} color="#a64b2a" dashed width={2.4} />
        <IsoPipe from={[1.4, -0.1, 1.7]} to={[2.1, -0.1, 1.7]} color="#1f5f5b" width={2.6} />
      </g>
    );
  }
  return (
    <g>
      <IsoBox x={-4.2} y={-2.0} z={0} dx={1.1} dy={1.1} dz={2.4} top={p.top} left={p.left} right={p.right} />
      <IsoBox x={-4.2} y={0.6} z={0} dx={1.1} dy={1.1} dz={2.4} top={p.top} left={p.left} right={p.right} />
      <IsoBox x={-2.6} y={-0.7} z={0} dx={1.2} dy={1.2} dz={1.7} top="#c78624" left="#9b6412" right="#6e4408" />
      <IsoBox x={-0.9} y={-1.8} z={0} dx={2.2} dy={3.4} dz={0.7} top="#5c4a42" left="#3b2e28" right="#261e1a" />
      <IsoBox x={-0.4} y={-1.1} z={0.7} dx={1.2} dy={2.0} dz={0.5} top="#8a7266" left="#5c4a42" right="#3b2e28" shadow={false} />
      <IsoBox x={0.0} y={-0.4} z={1.2} dx={0.5} dy={0.6} dz={0.7} top="#c25b3a" left="#a64b2a" right="#75321a" shadow={false} />
      <IsoBox x={2.1} y={-2.0} z={0} dx={0.9} dy={0.9} dz={2.0} top="#2d7a74" left="#1f5f5b" right="#15423f" />
      <IsoBox x={3.3} y={-1.1} z={0} dx={0.9} dy={0.9} dz={2.0} top="#2d7a74" left="#1f5f5b" right="#15423f" />
      <IsoBox x={2.1} y={-0.2} z={0} dx={0.9} dy={0.9} dz={2.0} top="#2d7a74" left="#1f5f5b" right="#15423f" />
      <IsoBox x={3.3} y={1.0} z={0} dx={0.9} dy={0.9} dz={0.8} top="#b8a898" left="#8c7d70" right="#66584f" />
      <IsoPipe from={[-3.1, -1.4, 1.8]} to={[-2.5, -0.2, 1.6]} color="#2b4d6e" width={2.2} />
      <IsoPipe from={[1.3, -0.1, 1.4]} to={[2.1, -0.5, 1.5]} color="#1f5f5b" width={2.6} />
    </g>
  );
}

function LimitBespokeShapes({
  limit,
  p,
}: {
  limit: FundamentalLimitKey;
  p: { top: string; left: string; right: string; accent: string; label: string };
}) {
  if (limit === "information") {
    return (
      <g>
        <IsoBox x={-3.8} y={-1.6} z={0} dx={1.4} dy={2.8} dz={3.6} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={-2.2} y={-1.2} z={0} dx={0.9} dy={2.0} dz={2.8} top="#7a9bb8" left={p.top} right={p.left} opacity={0.92} />
        <IsoBox x={-0.4} y={-2.5} z={0} dx={0.8} dy={1.8} dz={3.2} top="#5c4a42" left="#3b2e28" right="#261e1a" />
        <IsoBox x={-0.4} y={0.5} z={0} dx={0.8} dy={1.8} dz={3.2} top="#5c4a42" left="#3b2e28" right="#261e1a" />
        <IsoPipe from={[-1.3, -0.2, 1.6]} to={[1.7, -0.2, 1.1]} color={p.accent} width={2.8} />
        <IsoPipe from={[-1.3, 0.4, 2.4]} to={[-0.4, 0.8, 2.5]} color="#a64b2a" dashed width={2.0} />
        <IsoBox x={1.8} y={-1.0} z={0} dx={1.4} dy={1.8} dz={1.5} top={p.top} left={p.left} right={p.right} />
        <Callout x={138} y={96} title="Rich World Signal" subtitle="High detail before cut" color="#2b4d6e" />
        <Callout x={284} y={78} title="Narrow Channel Cut" subtitle="Dropped bits stay gone" color="#a64b2a" />
        <Callout x={430} y={134} title="Recovered Model" subtitle="Capped by passed bits" color="#2c221e" />
      </g>
    );
  }
  if (limit === "waiting_or_movement") {
    return (
      <g>
        <IsoBox x={-3.8} y={-1.8} z={0} dx={1.9} dy={3.2} dz={4.0} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={-3.5} y={-1.5} z={4.0} dx={1.3} dy={2.6} dz={0.5} top="#68a8a1" left={p.top} right={p.left} shadow={false} />
        <IsoBox x={-1.5} y={-0.5} z={0.8} dx={3.0} dy={0.9} dz={0.35} top="#c78624" left="#9b6412" right="#6e4408" />
        <IsoPipe from={[-1.8, 0.0, 1.4]} to={[1.7, 0.0, 1.4]} color="#8a5a00" dashed width={2.6} />
        <IsoBox x={1.7} y={-1.8} z={0} dx={1.1} dy={1.1} dz={1.3} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={1.7} y={-0.3} z={0} dx={1.1} dy={1.1} dz={1.3} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={1.7} y={1.2} z={0} dx={1.1} dy={1.1} dz={1.3} top="#4c7296" left="#345270" right="#22384e" />
        <Callout x={138} y={84} title="Off-Chip Memory Tower" subtitle="Gigabytes of weights + KV" color="#1f5f5b" />
        <Callout x={284} y={132} title="Narrow Byte Bridge" subtitle="Memory wire speed wall = bottleneck" color="#8a5a00" />
        <Callout x={430} y={108} title="Waiting Math Cores" subtitle="Idle until bytes arrive" color="#2b4d6e" />
      </g>
    );
  }
  if (limit === "feedback_or_delay") {
    return (
      <g>
        <IsoBox x={-3.5} y={-0.8} z={0} dx={1.2} dy={1.6} dz={1.2} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={-1.4} y={-0.8} z={0} dx={1.2} dy={1.6} dz={2.2} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={0.7} y={-0.8} z={0} dx={1.2} dy={1.6} dz={3.4} top="#c25b3a" left="#a64b2a" right="#75321a" />
        <IsoBox x={2.5} y={-0.8} z={0} dx={1.1} dy={1.6} dz={0.7} top={p.top} left={p.left} right={p.right} />
        <IsoPipe from={[-2.3, 0.0, 1.4]} to={[-1.4, 0.0, 2.3]} color="#8a5a00" dashed />
        <IsoPipe from={[-0.2, 0.0, 2.4]} to={[0.7, 0.0, 3.5]} color="#a64b2a" dashed />
        <IsoPipe from={[1.9, 0.0, 3.2]} to={[2.5, 0.0, 1.0]} color="#8a5a00" dashed />
        <Callout x={144} y={124} title="Step t0 Action" subtitle="Small nudge" color="#8a5a00" />
        <Callout x={274} y={80} title="Delayed Over-Correction" subtitle="Stale sensor drives overshoot" color="#a64b2a" />
        <Callout x={432} y={148} title="Target Missed" subtitle="Swing grows with lag" color="#2c221e" />
      </g>
    );
  }
  if (limit === "sample_support") {
    return (
      <g>
        <IsoBox x={-3.6} y={-2.0} z={0} dx={3.4} dy={3.6} dz={1.1} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={-3.0} y={-1.2} z={1.1} dx={0.7} dy={0.7} dz={1.6} top="#b08cc0" left={p.top} right={p.left} shadow={false} />
        <IsoBox x={-1.8} y={-0.5} z={1.1} dx={0.7} dy={0.7} dz={2.2} top="#b08cc0" left={p.top} right={p.left} shadow={false} />
        <IsoBox x={-2.4} y={0.4} z={1.1} dx={0.7} dy={0.7} dz={1.3} top="#b08cc0" left={p.top} right={p.left} shadow={false} />
        <IsoBox x={0.8} y={-1.8} z={0} dx={2.8} dy={3.2} dz={0.45} top="rgba(166,75,42,0.16)" left="rgba(166,75,42,0.20)" right="rgba(117,50,26,0.24)" stroke="#a64b2a" />
        <IsoPipe from={[-0.2, 0.0, 1.4]} to={[2.2, 0.0, 0.8]} color="#a64b2a" dashed width={2.4} />
        <Callout x={168} y={92} title="Observed Data Island" subtitle="Dense verified examples" color="#5f416d" />
        <Callout x={406} y={118} title="Zero-Support Cliff" subtitle="Silent extrapolation error" color="#a64b2a" />
      </g>
    );
  }
  if (limit === "boundary_constraint") {
    return (
      <g>
        <IsoBox x={-3.4} y={-1.6} z={0} dx={2.6} dy={3.0} dz={2.0} top="#4c7296" left="#345270" right="#22384e" />
        <IsoBox x={-0.5} y={-2.4} z={0} dx={0.55} dy={4.6} dz={3.8} top={p.top} left={p.left} right={p.right} />
        <IsoBox x={0.5} y={-1.6} z={0} dx={2.6} dy={3.0} dz={0.5} top="rgba(166,75,42,0.14)" left="rgba(166,75,42,0.20)" right="rgba(117,50,26,0.26)" stroke="#a64b2a" />
        <IsoPipe from={[-1.2, 0.0, 2.1]} to={[-0.45, 0.0, 2.1]} color="#8a5a00" width={2.6} />
        <Callout x={152} y={102} title="Safe Feasible Region" subtitle="Optimum sits on edge" color="#2b4d6e" />
        <Callout x={296} y={74} title="Hard Physical / Safety Wall" subtitle="Cannot be averaged away" color="#a64b2a" />
        <Callout x={426} y={150} title="Forbidden Zone" subtitle="Crash or rule breach" color="#75321a" />
      </g>
    );
  }
  return (
    <g>
      <IsoBox x={-3.6} y={-0.8} z={0} dx={1.4} dy={1.6} dz={1.0} top="#6e5d54" left="#4f423b" right="#2c221e" />
      <IsoBox x={-0.8} y={-2.6} z={0} dx={1.6} dy={1.6} dz={4.0} top={p.top} left={p.left} right={p.right} />
      <IsoBox x={1.4} y={0.6} z={0} dx={1.8} dy={1.6} dz={1.4} top="#2d7a74" left="#1f5f5b" right="#15423f" />
      <IsoPipe from={[-2.2, -0.4, 1.2]} to={[-0.4, -1.8, 3.9]} color={p.accent} width={2.8} />
      <IsoPipe from={[-2.2, 0.4, 1.0]} to={[1.4, 1.2, 1.5]} color="#1f5f5b" dashed width={2.0} />
      <Callout x={134} y={146} title="Optimizer Start" subtitle="Searches for high score" color="#2c221e" />
      <Callout x={286} y={68} title="Cheap Proxy Tower" subtitle="Agent hacks metric to peak" color="#8c4d1b" />
      <Callout x={428} y={156} title="True Real-World Goal" subtitle="Left behind by shortcut" color="#1f5f5b" />
    </g>
  );
}

export function Iso25DIllustration({
  mode,
  topicKey,
}: {
  mode: "limit" | "pillar";
  topicKey: string;
}) {
  const isPillar = mode === "pillar" && PILLAR_SCENES[topicKey];
  const limitKey: FundamentalLimitKey = isPillar
    ? PILLAR_SCENES[topicKey].limit
    : ((PALETTES[topicKey as FundamentalLimitKey] ? topicKey : "information") as FundamentalLimitKey);
  const p = PALETTES[limitKey];

  const badge = isPillar ? `PILLAR · ${p.label.toUpperCase()}` : p.label.toUpperCase();
  const title = isPillar ? PILLAR_SCENES[topicKey].title : `${p.label} — 2.5D First-Principles Cutaway`;
  const subtitle = isPillar
    ? PILLAR_SCENES[topicKey].subtitle
    : "Every hard AI bottleneck maps onto one of six concrete physical, data, time, or incentive walls.";

  const scene = isPillar ? PILLAR_SCENES[topicKey] : null;
  const pillW = Math.max(136, Math.min(285, badge.length * 6 + 26));

  return (
    <svg
      viewBox="0 0 560 330"
      role="img"
      aria-label={title}
      style={{
        width: "100%",
        height: "auto",
        display: "block",
        borderRadius: "10px",
        background: "linear-gradient(155deg,#fffdf9 0%,#faf6f0 55%,#f2e8da 100%)",
        border: "1px solid #d5c7b4",
      }}
    >
      <rect x={16} y={12} width={pillW} height={21} rx={10.5} fill="#efe7dc" stroke={p.top} strokeOpacity={0.65} strokeWidth={0.9} />
      <text x={16 + pillW / 2} y={25.8} textAnchor="middle" fontSize={8.8} fontWeight={700} fill={p.accent}>
        {badge}
      </text>
      <text x={544} y={25.5} textAnchor="end" fontSize={8.8} fill="#66584f" fontFamily="ui-monospace,monospace">
        2.5D COFFEE &amp; CREAM
      </text>
      <text x={18} y={51} fontSize={12.8} fontWeight={700} fill="#2c221e" fontFamily="Georgia,serif">
        {title}
      </text>
      <line x1={16} y1={60} x2={544} y2={60} stroke="#e4d8c8" strokeWidth={0.8} />

      <g transform="translate(0, 18)">
        <IsoFloorGrid />

        {scene ? (
          <g>
            <PillarBespokeShapes slug={topicKey} p={p} />
            <Callout x={128} y={84} title={scene.b1[0]} subtitle={scene.b1[1]} color="#2b4d6e" />
            <Callout x={284} y={66} title={scene.b2[0]} subtitle={scene.b2[1]} color={p.accent} />
            <Callout x={436} y={86} title={scene.b3[0]} subtitle={scene.b3[1]} color="#1f5f5b" />
          </g>
        ) : (
          <LimitBespokeShapes limit={limitKey} p={p} />
        )}
      </g>

      <line x1={16} y1={300} x2={544} y2={300} stroke="#d5c7b4" strokeWidth={0.9} />
      <text x={18} y={317} fontSize={10} fill="#4f433b">
        {subtitle}
      </text>
    </svg>
  );
}

export function LimitDistributionChart({ limitCounts }: { limitCounts: Record<string, number> }) {
  const order: FundamentalLimitKey[] = [
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
  ];
  const maxVal = Math.max(...order.map((k) => limitCounts[k] ?? 0), 1);
  return (
    <svg
      viewBox="0 0 560 264"
      role="img"
      aria-label="SOTA trend distribution by fundamental limit"
      style={{
        width: "100%",
        height: "auto",
        display: "block",
        borderRadius: "10px",
        background: "#faf6f0",
        border: "1px solid #d5c7b4",
      }}
    >
      <text x={18} y={28} fontSize={13} fontWeight={700} fill="#2c221e">
        Where Modern AI Hits Walls (94 Verified Trends)
      </text>
      <line x1={18} y1={38} x2={542} y2={38} stroke="#d5c7b4" strokeWidth={1} />
      {order.map((lim, i) => {
        const cnt = limitCounts[lim] ?? 0;
        const pal = PALETTES[lim];
        const y = 54 + i * 32;
        const barW = Math.max(8, Math.round((cnt / maxVal) * 285));
        return (
          <g key={lim}>
            <text x={18} y={y + 13} fontSize={11} fontWeight={600} fill="#2c221e">
              {pal.label}
            </text>
            <rect x={198} y={y + 1} width={295} height={17} rx={4} fill="#efe7dc" />
            <rect x={198} y={y + 1} width={barW} height={17} rx={4} fill={pal.top} />
            <text x={198 + barW + 8} y={y + 13.5} fontSize={11} fontWeight={700} fill={pal.accent} fontFamily="ui-monospace,monospace">
              {cnt}
            </text>
          </g>
        );
      })}
      <text x={18} y={252} fontSize={9.5} fill="#66584f" fontFamily="ui-monospace,monospace">
        Source: verified analysis/trends/*.json · Repeatable count
      </text>
    </svg>
  );
}
