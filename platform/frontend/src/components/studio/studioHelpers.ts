import type { ArchBlock, ArchFlow, TrustZone } from "@mehtama1234/signal-desk-ui/flow/Architecture";
import { ROOFLINEOS_ORIGIN } from "../CommandPalette";

export type ReaderTab = "layer1" | "layer2" | "layer3" | "ladder" | "deep" | "story" | "deck";

export type SortMode = "default" | "pinned_first" | "title_asc" | "repo_asc";

export interface CoursePacket {
  id: string;
  repo: string;
  repo_label: string;
  slug: string;
  title: string;
  fundamental_limit: string;
  review_status: string;
  claims_allowed: boolean;
  provenance: {
    source: string;
    sha256: string;
    inspection_scope: string;
  };
  plain_language_audit?: {
    cliche_count: number;
    circular_why_count: number;
    avg_sentence_words: number;
    has_sha256: boolean;
    has_disproof_test: boolean;
  };
  deep_survey_md?: string;
  verified_labs?: { lab_id: string; passed: boolean; takeaway: string }[];
  why_ladder: {
    what_changed: string;
    why_it_helps: string;
    why_that_matters: string;
    simple_picture: string;
    disproof_test: string;
  };
  mml: {
    question_and_purpose: string;
    everyday_words: string[];
    layer_1_plain_answer: string;
    answer_changing_condition: string;
    familiar_situation: string;
    what_analogy_does_not_preserve: string;
    transfer_scenario: string;
    transfer_question: string;
    rubric: {
      strong: string;
      partial: string;
      misconception: string;
    };
    precise_terms: { term: string; plain_meaning: string }[];
  };
}

export interface RepoSummary {
  name: string;
  label: string;
  packet_count: number;
  labs_count: number;
  has_static_site: boolean;
  limits: string[];
  claims_allowed_count: number;
}

export interface CourseConstellationData {
  summary: {
    total_repos: number;
    repos_with_packets: number;
    total_packets: number;
    total_labs: number;
    limit_counts: Record<string, number>;
  };
  repos: RepoSummary[];
  packets: CoursePacket[];
}

export interface CourseFilterCriteria {
  selectedLimit: string;
  selectedRepo: string;
  search: string;
}

export interface RooflineHandoffPayload {
  mission_spec: {
    contract_type: "MissionSpec";
    contract_version: "1.0.0";
    id: string;
    title: string;
    outcome: string;
    workload: {
      family: "serving" | "edge" | "quant";
      profile: {
        profile_version: string;
        hardware_id: "h100_sxm_80gb";
        model_params_b: number;
        target_bits: number;
        source_repo: string;
        fundamental_limit: string;
      };
    };
    constraints: {
      name: string;
      operator: "lte";
      value: number;
      unit: string;
      hard_limit: boolean;
    }[];
  };
  evidence_bundles: {
    contract_type: "EvidenceBundle";
    contract_version: "1.0.0";
    id: string;
    source: string;
    sha256: string;
    claims_allowed: false;
  }[];
}

export const LIMIT_LABELS: Record<string, string> = {
  information: "Information",
  waiting_or_movement: "Waiting or Movement",
  feedback_or_delay: "Feedback or Delay",
  sample_support: "Sample Support",
  boundary_constraint: "Boundary Constraint",
  incentive_or_proxy_gap: "Incentive or Proxy Gap",
};

export const READER_TABS: readonly [ReaderTab, string][] = [
  ["layer1", "Layer 1 · Everyday Words"],
  ["layer2", "Layer 2 · Analogy & Transfer Puzzle"],
  ["layer3", "Layer 3 · Precise Terms & Source Record"],
  ["ladder", "5-Rung Why-Ladder"],
  ["deep", "Deep Writeup & Labs"],
  ["story", "Guided Storyboard"],
  ["deck", "Slide Deck & Export"],
];

export const VALID_READER_TABS: ReadonlySet<string> = new Set(READER_TABS.map(([id]) => id));

export const PLATFORM_ARCH_BLOCKS: ArchBlock[] = [
  { id: "courses", name: "Foundational Courses", kind: "outside", does: "Primary lecture notes, papers, and source-pinned first-principles briefs.", x: 40, y: 60 },
  { id: "atlas", name: "Frontier Signal Atlas", kind: "service", does: "Three-View triangulation, Decision Desk, and AgentOS planning.", x: 300, y: 60 },
  { id: "roofline", name: "RooflineOS Compiler", kind: "service", does: "Compiles MissionSpec into hardware-bounded serving, quant, and edge plans.", x: 580, y: 60 },
  { id: "router", name: "ElasticServe Fleet", kind: "service", does: "Executes governed canary rollouts with automatic wait time rollback.", x: 580, y: 240 },
  { id: "ledger", name: "SQLite Audit Ledger", kind: "store", does: "Append-only run history, metric diffs, and verified source fingerprint drift proposals.", x: 300, y: 240 },
  { id: "reviewer", name: "Independent Reviewer", kind: "role", does: "Completes Blinded Human Review before any claim is promoted.", x: 40, y: 240 },
];

export const PLATFORM_ARCH_FLOWS: ArchFlow[] = [
  { from: "courses", to: "atlas", what: "Verified source fingerprint MML briefs" },
  { from: "atlas", to: "roofline", what: "?handoff_b64= MissionSpec" },
  { from: "roofline", to: "router", what: "Governed canary policy" },
  { from: "router", to: "ledger", what: "Kill-gate & rollback receipts" },
  { from: "ledger", to: "reviewer", what: "?drift_b64= draft proposal" },
  { from: "reviewer", to: "atlas", what: "Signed Human Review verdict" },
];

export const PLATFORM_ARCH_ZONES: TrustZone[] = [
  { id: "z-ext", name: "External Sources", trust: "untrusted", blocks: ["courses"] },
  { id: "z-staff", name: "Draft & Rehearsal Control Plane", trust: "staff", blocks: ["atlas", "roofline", "router", "ledger"] },
  { id: "z-pub", name: "Human Review Gate", trust: "published", blocks: ["reviewer"] },
];

export function getLimitLabel(limit: string): string {
  return LIMIT_LABELS[limit] || limit;
}

export function encodeBase64Url(obj: Record<string, unknown>): string {
  const bytes = new TextEncoder().encode(JSON.stringify(obj));
  let binary = "";
  for (let i = 0; i < bytes.length; i += 1) binary += String.fromCharCode(bytes[i]);
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

export function mapLimitToWorkloadFamily(fundamentalLimit: string): "serving" | "edge" | "quant" {
  if (fundamentalLimit === "waiting_or_movement") return "serving";
  if (fundamentalLimit === "boundary_constraint") return "edge";
  return "quant";
}

export const LIMIT_TO_CONFERENCE_TOPIC_ID: Record<string, string> = {
  waiting_or_movement: "efficient_ai_systems_and_hardware_codesign",
  information: "information_limits_convexity_and_causal_rigor",
  boundary_constraint: "preference_alignment_interpretability_and_safety",
  feedback_or_delay: "physical_ai_control_and_world_models",
  sample_support: "data_flywheels_continual_learning_and_memory",
  incentive_or_proxy_gap: "strategic_agents_and_market_mechanisms",
};

export const DEFAULT_CONFERENCE_TOPIC_ID = "efficient_ai_systems_and_hardware_codesign";

export function mapLimitToConferenceTopicId(limit: string): string {
  return LIMIT_TO_CONFERENCE_TOPIC_ID[limit] ?? DEFAULT_CONFERENCE_TOPIC_ID;
}

export function buildStudioConferenceHref(limit: string): string {
  return `/conference?topic=${encodeURIComponent(mapLimitToConferenceTopicId(limit))}`;
}

export function buildRooflineHandoffPayload(pkt: CoursePacket): RooflineHandoffPayload {
  const family = mapLimitToWorkloadFamily(pkt.fundamental_limit);
  return {
    mission_spec: {
      contract_type: "MissionSpec",
      contract_version: "1.0.0",
      id: `mission:course:${pkt.slug}`,
      title: `${pkt.repo_label}: ${pkt.title}`,
      outcome: pkt.mml.layer_1_plain_answer.slice(0, 220),
      workload: {
        family,
        profile: {
          profile_version: `rooflineos.${family}.v1`,
          hardware_id: "h100_sxm_80gb",
          model_params_b: 70,
          target_bits: 4,
          source_repo: pkt.repo,
          fundamental_limit: pkt.fundamental_limit,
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
        id: `evidence:${pkt.repo}:${pkt.slug}`,
        source: pkt.provenance.source,
        sha256: pkt.provenance.sha256,
        claims_allowed: false,
      },
    ],
  };
}

export function buildRooflineHandoffUrl(pkt: CoursePacket, origin: string = ROOFLINEOS_ORIGIN): string {
  const payload = buildRooflineHandoffPayload(pkt);
  return `${origin}/?handoff_b64=${encodeBase64Url(payload as unknown as Record<string, unknown>)}`;
}

export function filterCoursePackets(
  packets: CoursePacket[],
  criteria: CourseFilterCriteria,
): CoursePacket[] {
  const q = criteria.search.trim().toLowerCase();
  return packets.filter((p) => {
    if (criteria.selectedLimit !== "all" && p.fundamental_limit !== criteria.selectedLimit) {
      return false;
    }
    if (criteria.selectedRepo !== "all" && p.repo !== criteria.selectedRepo) {
      return false;
    }
    if (!q) return true;
    return (
      p.title.toLowerCase().includes(q) ||
      p.repo_label.toLowerCase().includes(q) ||
      p.mml.layer_1_plain_answer.toLowerCase().includes(q) ||
      p.why_ladder.what_changed.toLowerCase().includes(q)
    );
  });
}

export function sortCoursePackets(
  packets: CoursePacket[],
  mode: SortMode = "default",
  pinnedIds: readonly string[] = [],
): CoursePacket[] {
  if (mode === "default") return [...packets];
  const pinnedSet = new Set(pinnedIds);
  const copy = [...packets];
  if (mode === "pinned_first") {
    return copy.sort((a, b) => {
      const aPinned = pinnedSet.has(a.id) ? 0 : 1;
      const bPinned = pinnedSet.has(b.id) ? 0 : 1;
      if (aPinned !== bPinned) return aPinned - bPinned;
      return a.title.localeCompare(b.title);
    });
  }
  if (mode === "title_asc") {
    return copy.sort((a, b) => a.title.localeCompare(b.title));
  }
  return copy.sort((a, b) => {
    const repoCmp = a.repo_label.localeCompare(b.repo_label);
    return repoCmp !== 0 ? repoCmp : a.title.localeCompare(b.title);
  });
}

export function getCompareCandidates(
  packets: CoursePacket[],
  activePacketId: string,
  maxCount: number = 60,
): CoursePacket[] {
  return packets.filter((p) => p.id !== activePacketId).slice(0, maxCount);
}
