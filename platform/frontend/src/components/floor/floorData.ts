import { REPO_COUNTS } from "../../lib/repoCounts";
import { ROOFLINEOS_ORIGIN } from "../CommandPalette";

export type CountMode = "data" | "docs";
export type FloorState = "populated" | "empty" | "blocked" | "rollback";
export type HardwareFamily = "all" | "serving" | "quant" | "edge" | "cluster" | "visual";

export interface Station {
  id: string;
  num: string;
  name: string;
  short: string;
  repo: string;
  dataCount: string;
  docsCount: string;
  fileRef: string;
  href: string;
  external?: boolean;
  isGate?: boolean;
  isGhost?: boolean;
  x: number;
  y: number;
  summary: string;
}

export interface PlatformPlane {
  id: string;
  name: string;
  repo: string;
  role: string;
  metrics: string;
  href: string;
  external: boolean;
}

export interface EvidenceRegisterEntry {
  id: string;
  claim: string;
  source: string;
  status: string;
  gate: string;
}

export interface FloorConstellationSummary {
  total_repos: number;
  total_packets: number;
  total_labs: number;
  deep_surveys_count?: number;
}

export interface FloorLandscapeSummary {
  total_topics: number;
  total_subtopics: number;
  limit_counts: Record<string, number>;
}

export interface LandscapeSubtopic {
  slug: string;
  title: string;
  fundamental_limit: string;
  anchor_repo: string;
  claims_allowed: boolean;
  source_sha256: string;
  research_problem?: string;
  solution_approach?: string;
}

export interface LandscapeTopic {
  id: string;
  title: string;
  subtopic_count: number;
  limits: string[];
  subtopics: LandscapeSubtopic[];
}

export interface FloorPageData {
  constellationSummary: FloorConstellationSummary;
  repoLabCounts: Record<string, number>;
  landscapeSummary: FloorLandscapeSummary;
  topics: LandscapeTopic[];
}

export const DEFAULT_FLOOR_DATA: FloorPageData = {
  constellationSummary: {
    total_repos: 0,
    total_packets: 0,
    total_labs: 0,
  },
  repoLabCounts: {},
  landscapeSummary: {
    total_topics: 0,
    total_subtopics: 0,
    limit_counts: {},
  },
  topics: [],
};

export const FAMILY_LABELS: Record<Exclude<HardwareFamily, "all">, { label: string; workspace: string; tab: string }> = {
  serving: { label: "Serving", workspace: "ElasticServe", tab: "serving" },
  quant: { label: "Quantization", workspace: "BitSmith", tab: "quant" },
  edge: { label: "Edge / MCU", workspace: "TinyForge", tab: "edge" },
  cluster: { label: "Cluster", workspace: "ClusterCoPilot", tab: "cluster" },
  visual: { label: "Visual / Multimodal", workspace: "FastGen", tab: "visual" },
};

export const HARDWARE_SPECS = {
  h100_sxm_80gb: { label: "NVIDIA H100 SXM (80 GB HBM3)", memGb: 80, bwTbs: 3.35, tflops: 989 },
  b200_sxm_192gb: { label: "NVIDIA B200 SXM (192 GB HBM3e)", memGb: 192, bwTbs: 8.0, tflops: 2250 },
  a100_sxm_80gb: { label: "NVIDIA A100 SXM (80 GB HBM2e)", memGb: 80, bwTbs: 2.0, tflops: 312 },
  edge_jetson_16gb: { label: "Edge Orin Module (16 GB LPDDR5)", memGb: 16, bwTbs: 0.204, tflops: 40 },
} as const;

export type HardwareKey = keyof typeof HARDWARE_SPECS;

export interface HardwareBudgetResult {
  weightGb: number;
  kvGb: number;
  totalGb: number;
  ridgeFlopsPerByte: number;
  decodeIntensity: number;
  regime: string;
  fits: boolean;
  minDevices: number;
}

export function encodeBase64Url(obj: Record<string, unknown>): string {
  const bytes = new TextEncoder().encode(JSON.stringify(obj));
  let binary = "";
  for (let i = 0; i < bytes.length; i += 1) binary += String.fromCharCode(bytes[i]);
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

export function mapTopicToHardwareFamily(topicId: string): Exclude<HardwareFamily, "all"> {
  if (topicId.includes("serving") || topicId.includes("infrastructure") || topicId.includes("test_time") || topicId.includes("agents")) return "serving";
  if (topicId.includes("efficient") || topicId.includes("representation") || topicId.includes("information")) return "quant";
  if (topicId.includes("physical") || topicId.includes("robotics") || topicId.includes("world_model")) return "edge";
  if (topicId.includes("distributed") || topicId.includes("collective") || topicId.includes("data_flywheels")) return "cluster";
  return "visual";
}

export function computeHardwareBudget(
  paramsB: number,
  bits: number,
  contextK: number,
  batch: number,
  hw: HardwareKey,
): HardwareBudgetResult {
  const spec = HARDWARE_SPECS[hw];
  const weightGb = Number(((paramsB * bits) / 8).toFixed(1));
  const kvGb = Number((0.00016 * contextK * 1024 * (paramsB / 70) * (batch / 16) * (bits <= 4 ? 0.5 : 1)).toFixed(1));
  const totalGb = Number((weightGb + kvGb).toFixed(1));
  const ridgeFlopsPerByte = Math.round((spec.tflops * 1e12) / (spec.bwTbs * 1e12));
  const decodeIntensity = Math.round(batch * (16 / Math.max(4, bits)));
  const regime = decodeIntensity < ridgeFlopsPerByte ? "Memory-Bandwidth Bound (Decode)" : "Compute Bound";
  const fits = totalGb <= spec.memGb;
  const minDevices = Math.max(1, Math.ceil(totalGb / (spec.memGb * 0.85)));
  return { weightGb, kvGb, totalGb, ridgeFlopsPerByte, decodeIntensity, regime, fits, minDevices };
}

export function buildMissionSpecHandoffUrl(
  paramsB: number,
  bits: number,
  contextK: number,
  hw: HardwareKey,
  calc: HardwareBudgetResult,
): string {
  const spec = HARDWARE_SPECS[hw];
  const payload = {
    mission_spec: {
      contract_type: "MissionSpec",
      contract_version: "1.0.0",
      id: `mission:guide-floor:${paramsB}b-int${bits}-${hw}`,
      title: `Floor Budget: ${paramsB}B INT${bits} on ${calc.minDevices}x ${spec.label}`,
      outcome: `Simulated ${calc.totalGb} GB footprint (${calc.regime}); verify against hardware SLOs.`,
      workload: {
        family: "serving",
        profile: {
          profile_version: "rooflineos.serving.v1",
          hardware_id: hw,
          model_params_b: paramsB,
          num_devices: calc.minDevices,
          target_bits: bits,
          context_tokens: contextK * 1024,
        },
      },
      constraints: [
        { name: "ttft_ms", operator: "lte", value: 500, unit: "ms", hard_limit: true },
        { name: "tpot_ms", operator: "lte", value: 35, unit: "ms", hard_limit: true },
      ],
    },
    evidence_bundles: [
      {
        contract_type: "EvidenceBundle",
        contract_version: "1.0.0",
        id: `evidence:guide-floor:${hw}`,
        source: "frontier-signal-atlas/platform/frontend/src/components/floor/HardwareBudgetSimulator.tsx",
        claims_allowed: false,
      },
    ],
  };
  return `${ROOFLINEOS_ORIGIN}/?handoff_b64=${encodeBase64Url(payload)}`;
}

export function buildPlatformPlanes(data: FloorPageData = DEFAULT_FLOOR_DATA): PlatformPlane[] {
  return [
    {
      id: "signal-desk-studio",
      name: "Signal-Desk Studio",
      repo: "frontier-signal-atlas",
      role: "Research, 3-Lens Triangulation & Human Meaning Review Control Plane",
      metrics: `${data.constellationSummary.total_repos} repos · ${data.constellationSummary.total_packets} MML briefs · ${data.landscapeSummary.total_subtopics} subtopics`,
      href: "/studio",
      external: false,
    },
    {
      id: "rooflineos",
      name: "RooflineOS",
      repo: "mit-65940-efficient-ai-concepts-research",
      role: "Hardware-Bounded Compilation, Preflight Gate & Governed Canary Rollout",
      metrics: "5 hardware families · SQLite WAL audit ledger · ?handoff_b64= / ?drift_b64=",
      href: `${ROOFLINEOS_ORIGIN}/`,
      external: true,
    },
    {
      id: "agent-os",
      name: "AgentOS Platform",
      repo: "agent-os-platform + /agents",
      role: "Multi-Step Agent Execution, Verifier Gates & Approval Workflows",
      metrics: "Digest-pinned MissionSpecs · TaskProgress · Consent Ledger",
      href: "/agents",
      external: false,
    },
    {
      id: "world-models-os",
      name: "World Models & Physical AI OS",
      repo: "world-models-os + /landscape",
      role: "Learned Dynamics, MPC Safety Envelopes & Physics Verification",
      metrics: "Driving, robotics & PDE surrogates · Disproof-gated claims",
      href: "/landscape",
      external: false,
    },
  ];
}

export function buildEvidenceRegister(data: FloorPageData = DEFAULT_FLOOR_DATA): EvidenceRegisterEntry[] {
  return [
    {
      id: "EV-01",
      claim: `${data.constellationSummary.total_repos} course & systems repos, ${data.constellationSummary.total_packets} Why-Ladder MML packets, ${data.constellationSummary.total_labs} Zero-GPU labs`,
      source: "scripts/build_course_constellation.py -> platform/frontend/src/data/course-constellation.json",
      status: "Verified in repo",
      gate: "0 Layer-1 clichés · 0 circular why-words",
    },
    {
      id: "EV-02",
      claim: `${data.landscapeSummary.total_topics} frontier topics and ${data.landscapeSummary.total_subtopics} source-pinned subtopics with 3-Lens triangulation`,
      source: "data/taxonomy.json + analysis/trends/*.json -> scripts/build_frontier_landscape.py",
      status: "Verified in repo",
      gate: "SHA-256 pinned · claims_allowed: false",
    },
    {
      id: "EV-03",
      claim: "Zero-copy-paste Atlas -> RooflineOS (?handoff_b64=) and RooflineOS -> Atlas (?drift_b64=) round-trip",
      source: "mit-65940/platform/deploy/verify_unified_stack.py + frontier-signal-atlas/platform/frontend/src/app/blind/ClientPage.tsx",
      status: "Verified in Chromium E2E",
      gate: "Passes desktop + tablet + mobile",
    },
    {
      id: "EV-04",
      claim: "Governed canary policy rollout + automatic latency rollback on roofline-router",
      source: "mit-65940/platform/backend/app/services/router_fleet.py + tests/test_governed_rollout.py",
      status: "Verified in local rehearsal",
      gate: "Fails closed without ROOFLINE_ADMIN_TOKEN",
    },
    {
      id: "EV-05",
      claim: "External GPU serving acceptance & independent human Meaning Review promotion",
      source: "mit-65940/vision/acceptance/platform-family-acceptance-matrix.md",
      status: "Open external gate (hold)",
      gate: "Requires external GPU + OIDC/JWKS + human reviewer",
    },
  ];
}

export function buildFloorStations(data: FloorPageData = DEFAULT_FLOOR_DATA): Station[] {
  return [
    {
      id: "constellation",
      num: "01",
      name: "Research Constellation",
      short: "Constellation",
      repo: `${REPO_COUNTS.courseRepos} sibling repos`,
      dataCount: `${data.constellationSummary.total_packets} MML briefs · ${data.constellationSummary.total_labs} labs`,
      docsCount: `${REPO_COUNTS.courseRepos} course & systems repos`,
      fileRef: "scripts/build_course_constellation.py",
      href: "/studio",
      x: 34,
      y: 120,
      summary: "Source-pinned 3-layer MML briefs, 6-limit SVG mental models, 5-rung Why-Ladders, and Zero-GPU verification labs.",
    },
    {
      id: "landscape",
      num: "02",
      name: "Frontier Landscape & AtlasOS",
      short: "Landscape",
      repo: "frontier-signal-atlas",
      dataCount: `${data.landscapeSummary.total_topics} topics · ${data.landscapeSummary.total_subtopics} subtopics`,
      docsCount: `${REPO_COUNTS.topics} topics · ${REPO_COUNTS.trends} trends`,
      fileRef: "data/taxonomy.json",
      href: "/landscape",
      x: 174,
      y: 120,
      summary: "Maps every research problem to its solution approach, Academia/Lab/Industry 3-Lens triangulation, and disproof test.",
    },
    {
      id: "agents",
      num: "03",
      name: "FabricOS & AgentOS",
      short: "AgentOS",
      repo: "frontier-signal-atlas",
      dataCount: "?handoff_b64= MissionSpec",
      docsCount: "Digest-pinned contracts",
      fileRef: "platform/frontend/src/app/agents/ClientPage.tsx",
      href: "/agents",
      x: 314,
      y: 120,
      summary: "Plans multi-step runs with TaskProgress governance and encodes MissionSpec + EvidenceBundle directly to RooflineOS.",
    },
    {
      id: "roofline",
      num: "04",
      name: "RooflineOS Hardware Plane",
      short: "RooflineOS",
      repo: "mit-65940-efficient-ai",
      dataCount: "5 hardware families · Preflight",
      docsCount: "Serving · Quant · Edge · Cluster · Visual",
      fileRef: "platform/backend/app/services/production_preflight.py",
      href: `${ROOFLINEOS_ORIGIN}/`,
      external: true,
      x: 454,
      y: 120,
      summary: "Compiles MissionSpec against roofline ceilings, runs the fail-closed Preflight Gate, and logs every run to SQLite.",
    },
    {
      id: "fleet",
      num: "05",
      name: "ElasticServe & Audit Ledger",
      short: "Fleet & Ledger",
      repo: "mit-65940-efficient-ai",
      dataCount: "Canary + rollback · ?drift_b64=",
      docsCount: "Immutable draft proposals",
      fileRef: "platform/backend/app/routers/ledger.py",
      href: `${ROOFLINEOS_ORIGIN}/?tab=serving`,
      external: true,
      x: 594,
      y: 120,
      summary: "Executes governed canary rollouts with automatic latency rollback and emits SHA-256 drift proposals back to Atlas.",
    },
    {
      id: "gate",
      num: "06",
      name: "Human Meaning Review Gate",
      short: "Human Gate",
      repo: "frontier-signal-atlas",
      dataCount: `0 reviewed · ${REPO_COUNTS.trends} waiting`,
      docsCount: "Accept / Revise / Reject",
      fileRef: "platform/frontend/src/app/blind/ClientPage.tsx",
      href: "/blind",
      isGate: true,
      x: 734,
      y: 120,
      summary: "The single human checkpoint. Machines harvest, compile, and test; only an independent reviewer may flip claims_allowed to true.",
    },
    {
      id: "ghost",
      num: "07",
      name: "External GPU Promotion",
      short: "GPU Promotion",
      repo: "External target",
      dataCount: "HOLD · 0/5 families closed",
      docsCount: "Needs GPU + OIDC + reviewer",
      fileRef: "vision/acceptance/platform-family-acceptance-matrix.md",
      href: "/operations",
      isGhost: true,
      x: 874,
      y: 120,
      summary: "Dashed ghost station: not yet proven in this VM because no NVIDIA GPU, external OIDC/JWKS issuer, or human reviewer is attached.",
    },
  ];
}
