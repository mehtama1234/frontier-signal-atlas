import { ROOFLINEOS_ORIGIN } from "../CommandPalette";
import type { FundamentalLimitId } from "../conference/IsometricTopicIllustration";

export { ROOFLINEOS_ORIGIN };
export type { FundamentalLimitId };

export type FlagshipPrototypeId =
  | "roofline_kv_serving_planner"
  | "causal_dag_eval_engine"
  | "horizon_adaptive_mpc_shield"
  | "invariant_equation_discoverer"
  | "verifiable_agent_escrow_cage";

export interface PrototypeMetadata {
  prototypeId: string;
  title: string;
  northStar: string;
  fundamentalLimit: FundamentalLimitId;
  conferenceTopicId: string;
  workloadFamily: "serving" | "edge" | "quant";
  sourcePath: string;
  outcomeSummary: string;
}

export interface PrototypeRooflineHandoffPayload {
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
        hardware_id: string;
        model_params_b: number;
        target_bits: number;
        source_repo: string;
        prototype_id: string;
        fundamental_limit: FundamentalLimitId;
      };
    };
    constraints: Array<{
      name: string;
      operator: "lte";
      value: number;
      unit: string;
      hard_limit: boolean;
    }>;
  };
  evidence_bundles: Array<{
    contract_type: "EvidenceBundle";
    contract_version: "1.0.0";
    id: string;
    source: string;
    sha256: string;
    claims_allowed: false;
  }>;
}

export const FLAGSHIP_PROTOTYPE_IDS: readonly FlagshipPrototypeId[] = [
  "roofline_kv_serving_planner",
  "causal_dag_eval_engine",
  "horizon_adaptive_mpc_shield",
  "invariant_equation_discoverer",
  "verifiable_agent_escrow_cage",
];

export const PROTOTYPE_METADATA: Record<FlagshipPrototypeId, PrototypeMetadata> = {
  roofline_kv_serving_planner: {
    prototypeId: "roofline_kv_serving_planner",
    title: "Hardware Speed Ceiling KV Serving Planner",
    northStar: "fabric-os",
    fundamentalLimit: "waiting_or_movement",
    conferenceTopicId: "efficient_ai_systems_and_hardware_codesign",
    workloadFamily: "serving",
    sourcePath: "prototypes/roofline_kv_serving_planner.py",
    outcomeSummary:
      "Measure HBM byte-movement ceilings, KV-cache footprint, and speculative word-by-word writing gain before serving rollout.",
  },
  causal_dag_eval_engine: {
    prototypeId: "causal_dag_eval_engine",
    title: "Causal DAG Eval Engine",
    northStar: "atlas-os",
    fundamentalLimit: "information",
    conferenceTopicId: "information_limits_convexity_and_causal_rigor",
    workloadFamily: "quant",
    sourcePath: "prototypes/causal_dag_eval_engine.py",
    outcomeSummary:
      "Catch collider-conditioning bias and shrink noisy small-slice evaluation variance with partial pooling.",
  },
  horizon_adaptive_mpc_shield: {
    prototypeId: "horizon_adaptive_mpc_shield",
    title: "Horizon-Adaptive MPC Shield",
    northStar: "world-action-os",
    fundamentalLimit: "boundary_constraint",
    conferenceTopicId: "physical_ai_control_and_world_models",
    workloadFamily: "edge",
    sourcePath: "prototypes/horizon_adaptive_mpc_shield.py",
    outcomeSummary:
      "Bound closed-loop rollout drift with adaptive planning horizons and control-barrier safety checks.",
  },
  invariant_equation_discoverer: {
    prototypeId: "invariant_equation_discoverer",
    title: "Invariant Equation Discoverer",
    northStar: "autonomous-science-os",
    fundamentalLimit: "sample_support",
    conferenceTopicId: "scientific_discovery_and_structure_recovery",
    workloadFamily: "quant",
    sourcePath: "prototypes/invariant_equation_discoverer.py",
    outcomeSummary:
      "Filter candidate laws by dimensional and symmetry invariants to prevent out-of-distribution drift.",
  },
  verifiable_agent_escrow_cage: {
    prototypeId: "verifiable_agent_escrow_cage",
    title: "Verifiable Agent Escrow Cage",
    northStar: "agent-os",
    fundamentalLimit: "boundary_constraint",
    conferenceTopicId: "strategic_agents_and_market_mechanisms",
    workloadFamily: "edge",
    sourcePath: "prototypes/verifiable_agent_escrow_cage.py",
    outcomeSummary:
      "Gate mutating tool calls on verifier proofs, least-privilege scopes, blast-radius caps, and collateral.",
  },
};

const EXTRA_PROTOTYPE_METADATA: Record<string, PrototypeMetadata> = {
  agent_authority_map_linter: {
    prototypeId: "agent_authority_map_linter",
    title: "Agent Authority Map Linter",
    northStar: "agent-os",
    fundamentalLimit: "information",
    conferenceTopicId: "ai_native_software_engineering",
    workloadFamily: "quant",
    sourcePath: "prototypes/authority_map_linter.py",
    outcomeSummary:
      "Verify repository authority maps against schemas and ADRs so agents do not follow stale docs.",
  },
  agent_property_oracle_cage: {
    prototypeId: "agent_property_oracle_cage",
    title: "Agent Property Oracle Cage",
    northStar: "agent-os",
    fundamentalLimit: "boundary_constraint",
    conferenceTopicId: "ai_native_software_engineering",
    workloadFamily: "edge",
    sourcePath: "prototypes/property_oracle_cage.py",
    outcomeSummary:
      "Check generated patches against formal property invariants instead of narrow example tests.",
  },
};

/**
 * Maps prefixed IDs from prototype-results.json to their canonical flagship slugs.
 */
export const PROTOTYPE_ID_ALIASES: Record<string, FlagshipPrototypeId> = {
  fabric_roofline_kv_serving_planner: "roofline_kv_serving_planner",
  atlas_causal_dag_eval_engine: "causal_dag_eval_engine",
  world_action_horizon_adaptive_mpc_shield: "horizon_adaptive_mpc_shield",
  science_invariant_equation_discoverer: "invariant_equation_discoverer",
  agent_verifiable_escrow_cage: "verifiable_agent_escrow_cage",
};

const VALID_LIMITS: ReadonlySet<string> = new Set<FundamentalLimitId>([
  "waiting_or_movement",
  "information",
  "feedback_or_delay",
  "sample_support",
  "boundary_constraint",
  "incentive_or_proxy_gap",
]);

const LIMIT_TO_DEFAULT_CONFERENCE_TOPIC: Record<FundamentalLimitId, string> = {
  waiting_or_movement: "efficient_ai_systems_and_hardware_codesign",
  information: "information_limits_convexity_and_causal_rigor",
  boundary_constraint: "preference_alignment_interpretability_and_safety",
  feedback_or_delay: "physical_ai_control_and_world_models",
  sample_support: "scientific_discovery_and_structure_recovery",
  incentive_or_proxy_gap: "strategic_agents_and_market_mechanisms",
};

function mapLimitToWorkloadFamily(
  fundamentalLimit: FundamentalLimitId,
): "serving" | "edge" | "quant" {
  if (fundamentalLimit === "waiting_or_movement") return "serving";
  if (fundamentalLimit === "boundary_constraint") return "edge";
  return "quant";
}

function encodeBase64Url(obj: Record<string, unknown>): string {
  const bytes = new TextEncoder().encode(JSON.stringify(obj));
  let binary = "";
  for (let i = 0; i < bytes.length; i += 1) {
    binary += String.fromCharCode(bytes[i]);
  }
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

export function normalizePrototypeId(prototypeId: string): string {
  const trimmed = prototypeId.trim();
  return PROTOTYPE_ID_ALIASES[trimmed] ?? trimmed;
}

export function getPrototypeMetadata(
  prototypeId: string,
  fallbackLimit?: string,
): PrototypeMetadata {
  const normalized = normalizePrototypeId(prototypeId);
  if (normalized in PROTOTYPE_METADATA) {
    return PROTOTYPE_METADATA[normalized as FlagshipPrototypeId];
  }
  if (normalized in EXTRA_PROTOTYPE_METADATA) {
    return EXTRA_PROTOTYPE_METADATA[normalized];
  }

  const limit: FundamentalLimitId =
    fallbackLimit && VALID_LIMITS.has(fallbackLimit)
      ? (fallbackLimit as FundamentalLimitId)
      : "waiting_or_movement";

  return {
    prototypeId: normalized || "unknown_prototype",
    title: (normalized || "Platform Prototype").replace(/_/g, " "),
    northStar: "fabric-os",
    fundamentalLimit: limit,
    conferenceTopicId: LIMIT_TO_DEFAULT_CONFERENCE_TOPIC[limit],
    workloadFamily: mapLimitToWorkloadFamily(limit),
    sourcePath: `prototypes/${normalized || "run_all_prototypes"}.py`,
    outcomeSummary: `Verify ${normalized || "prototype"} against ${limit} hardware and governance limits.`,
  };
}

export function buildPrototypeConferenceHref(prototypeId: string): string {
  const meta = getPrototypeMetadata(prototypeId);
  return `/conference?topic=${encodeURIComponent(meta.conferenceTopicId)}`;
}

export function buildPrototypeRooflineHandoffPayload(
  prototypeId: string,
  title?: string,
  receiptSha256?: string,
): PrototypeRooflineHandoffPayload {
  const meta = getPrototypeMetadata(prototypeId);
  const resolvedTitle = title?.trim() || meta.title;

  return {
    mission_spec: {
      contract_type: "MissionSpec",
      contract_version: "1.0.0",
      id: `mission:prototype:${meta.prototypeId}`,
      title: `Prototype: ${resolvedTitle}`,
      outcome: meta.outcomeSummary.slice(0, 220),
      workload: {
        family: meta.workloadFamily,
        profile: {
          profile_version: `rooflineos.${meta.workloadFamily}.v1`,
          hardware_id: "h100_sxm_80gb",
          model_params_b: 70,
          target_bits: 4,
          source_repo: "frontier-signal-atlas",
          prototype_id: meta.prototypeId,
          fundamental_limit: meta.fundamentalLimit,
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
        id: `evidence:prototype:${meta.prototypeId}`,
        source: `frontier-signal-atlas/${meta.sourcePath}`,
        sha256: receiptSha256?.trim() || "unhashed",
        claims_allowed: false,
      },
    ],
  };
}

export function buildPrototypeRooflineHandoffUrl(
  prototypeId: string,
  title?: string,
  origin: string = ROOFLINEOS_ORIGIN,
  receiptSha256?: string,
): string {
  const cleanOrigin = origin.replace(/\/+$/, "");
  const payload = buildPrototypeRooflineHandoffPayload(prototypeId, title, receiptSha256);
  return `${cleanOrigin}/?handoff_b64=${encodeBase64Url(payload as unknown as Record<string, unknown>)}`;
}
