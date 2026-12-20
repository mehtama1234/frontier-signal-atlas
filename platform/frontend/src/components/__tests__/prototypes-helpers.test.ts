import { describe, expect, it } from "vitest";
import {
  FLAGSHIP_PROTOTYPE_IDS,
  PROTOTYPE_ID_ALIASES,
  PROTOTYPE_METADATA,
  ROOFLINEOS_ORIGIN,
  buildPrototypeConferenceHref,
  buildPrototypeRooflineHandoffPayload,
  buildPrototypeRooflineHandoffUrl,
  getPrototypeMetadata,
  normalizePrototypeId,
  type FundamentalLimitId,
} from "../prototypes/prototypesHelpers";

const SIX_FUNDAMENTAL_LIMITS: ReadonlySet<FundamentalLimitId> = new Set([
  "waiting_or_movement",
  "information",
  "feedback_or_delay",
  "sample_support",
  "boundary_constraint",
  "incentive_or_proxy_gap",
]);

function decodeBase64UrlJson(b64url: string): Record<string, unknown> {
  const padded = b64url
    .replace(/-/g, "+")
    .replace(/_/g, "/")
    .padEnd(Math.ceil(b64url.length / 4) * 4, "=");
  const binary = atob(padded);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) {
    bytes[i] = binary.charCodeAt(i);
  }
  return JSON.parse(new TextDecoder().decode(bytes)) as Record<string, unknown>;
}

describe("prototypesHelpers", () => {
  it("maps all 5 flagship Platform OS prototypes to valid fundamental limits and conference topics", () => {
    expect(FLAGSHIP_PROTOTYPE_IDS).toEqual([
      "roofline_kv_serving_planner",
      "causal_dag_eval_engine",
      "horizon_adaptive_mpc_shield",
      "invariant_equation_discoverer",
      "verifiable_agent_escrow_cage",
    ]);

    for (const id of FLAGSHIP_PROTOTYPE_IDS) {
      const meta = PROTOTYPE_METADATA[id];
      expect(meta).toBeDefined();
      expect(meta.prototypeId).toBe(id);
      expect(SIX_FUNDAMENTAL_LIMITS.has(meta.fundamentalLimit)).toBe(true);
      expect(meta.conferenceTopicId.length).toBeGreaterThan(0);
      expect(["serving", "edge", "quant"]).toContain(meta.workloadFamily);
      expect(meta.sourcePath).toBe(`prototypes/${id}.py`);
    }

    expect(PROTOTYPE_METADATA.roofline_kv_serving_planner.fundamentalLimit).toBe("waiting_or_movement");
    expect(PROTOTYPE_METADATA.causal_dag_eval_engine.fundamentalLimit).toBe("information");
    expect(PROTOTYPE_METADATA.horizon_adaptive_mpc_shield.fundamentalLimit).toBe("boundary_constraint");
    expect(PROTOTYPE_METADATA.invariant_equation_discoverer.fundamentalLimit).toBe("sample_support");
    expect(PROTOTYPE_METADATA.verifiable_agent_escrow_cage.fundamentalLimit).toBe("boundary_constraint");
  });

  it("resolves prefixed prototype-results.json aliases and extra prototypes cleanly", () => {
    for (const [prefixed, canonical] of Object.entries(PROTOTYPE_ID_ALIASES)) {
      expect(normalizePrototypeId(prefixed)).toBe(canonical);
      expect(getPrototypeMetadata(prefixed)).toEqual(PROTOTYPE_METADATA[canonical]);
    }

    const linter = getPrototypeMetadata("agent_authority_map_linter");
    expect(linter.fundamentalLimit).toBe("information");
    expect(linter.conferenceTopicId).toBe("ai_native_software_engineering");

    const oracle = getPrototypeMetadata("agent_property_oracle_cage");
    expect(oracle.fundamentalLimit).toBe("boundary_constraint");
    expect(oracle.conferenceTopicId).toBe("ai_native_software_engineering");

    const fallback = getPrototypeMetadata("custom_unknown_proto", "feedback_or_delay");
    expect(fallback.fundamentalLimit).toBe("feedback_or_delay");
    expect(fallback.conferenceTopicId).toBe("physical_ai_control_and_world_models");
  });

  it("builds /conference?topic=... links for all 5 flagship prototypes and their aliases", () => {
    expect(buildPrototypeConferenceHref("roofline_kv_serving_planner")).toBe(
      "/conference?topic=efficient_ai_systems_and_hardware_codesign",
    );
    expect(buildPrototypeConferenceHref("causal_dag_eval_engine")).toBe(
      "/conference?topic=information_limits_convexity_and_causal_rigor",
    );
    expect(buildPrototypeConferenceHref("horizon_adaptive_mpc_shield")).toBe(
      "/conference?topic=physical_ai_control_and_world_models",
    );
    expect(buildPrototypeConferenceHref("invariant_equation_discoverer")).toBe(
      "/conference?topic=scientific_discovery_and_structure_recovery",
    );
    expect(buildPrototypeConferenceHref("verifiable_agent_escrow_cage")).toBe(
      "/conference?topic=strategic_agents_and_market_mechanisms",
    );

    // Prefixed alias matches canonical href
    expect(buildPrototypeConferenceHref("fabric_roofline_kv_serving_planner")).toBe(
      buildPrototypeConferenceHref("roofline_kv_serving_planner"),
    );
  });

  it("encodes valid base64url ?handoff_b64= MissionSpec + EvidenceBundle with claims_allowed: false for all 5 flagship prototypes", () => {
    for (const id of FLAGSHIP_PROTOTYPE_IDS) {
      const customTitle = `Flagship ${id.replace(/_/g, " ")}`;
      const url = buildPrototypeRooflineHandoffUrl(id, customTitle);
      expect(url.startsWith(`${ROOFLINEOS_ORIGIN}/?handoff_b64=`)).toBe(true);

      const b64url = url.split("?handoff_b64=")[1];
      expect(b64url).toBeTruthy();
      expect(b64url).not.toMatch(/[+/=]/);

      const decoded = decodeBase64UrlJson(b64url);
      const expected = buildPrototypeRooflineHandoffPayload(id, customTitle);
      expect(decoded).toEqual(expected);

      const missionSpec = decoded.mission_spec as Record<string, unknown>;
      const workload = missionSpec.workload as Record<string, unknown>;
      const profile = workload.profile as Record<string, unknown>;
      const constraints = missionSpec.constraints as Array<Record<string, unknown>>;
      const evidenceBundles = decoded.evidence_bundles as Array<Record<string, unknown>>;

      expect(missionSpec.contract_type).toBe("MissionSpec");
      expect(missionSpec.contract_version).toBe("1.0.0");
      expect(missionSpec.id).toBe(`mission:prototype:${id}`);
      expect(missionSpec.title).toBe(`Prototype: ${customTitle}`);
      expect(workload.family).toBe(PROTOTYPE_METADATA[id].workloadFamily);
      expect(profile.profile_version).toBe(`rooflineos.${PROTOTYPE_METADATA[id].workloadFamily}.v1`);
      expect(profile.fundamental_limit).toBe(PROTOTYPE_METADATA[id].fundamentalLimit);
      expect(profile.prototype_id).toBe(id);
      expect(constraints.length).toBeGreaterThanOrEqual(2);

      expect(evidenceBundles).toHaveLength(1);
      expect(evidenceBundles[0].contract_type).toBe("EvidenceBundle");
      expect(evidenceBundles[0].contract_version).toBe("1.0.0");
      expect(evidenceBundles[0].claims_allowed).toBe(false);
    }
  });

  it("supports custom origin (stripping trailing slashes) and receipt SHA-256 pinning", () => {
    const url = buildPrototypeRooflineHandoffUrl(
      "fabric_roofline_kv_serving_planner",
      "Roofline KV Planner",
      "https://roofline.example.org///",
      "47e7eb77e4fde30c",
    );

    expect(url.startsWith("https://roofline.example.org/?handoff_b64=")).toBe(true);
    const decoded = decodeBase64UrlJson(url.split("?handoff_b64=")[1]);
    const evidenceBundles = decoded.evidence_bundles as Array<Record<string, unknown>>;

    expect(evidenceBundles[0].sha256).toBe("47e7eb77e4fde30c");
    expect(evidenceBundles[0].claims_allowed).toBe(false);
  });

  it("contains zero banned marketing cliches in prototype metadata", () => {
    const banned = [
      "revolutionary",
      "paradigm shift",
      "state-of-the-art",
      "holistic",
      "unlocks",
      "seamless",
      "game-changer",
      "synergy",
    ];
    const serialized = JSON.stringify(PROTOTYPE_METADATA).toLowerCase();
    for (const term of banned) {
      expect(serialized).not.toContain(term);
    }
  });
});
