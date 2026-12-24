import { describe, expect, it } from "vitest";
import { decodeDriftProposalParam } from "../blind/blindHelpers";
import {
  buildMissionSpecHandoffUrl,
  computeHardwareBudget,
  encodeBase64Url,
} from "../floor/floorData";
import {
  buildRooflineHandoffPayload,
  buildRooflineHandoffUrl,
  type CoursePacket,
} from "../studio/studioHelpers";

const STRICT_BASE64URL_RE = /^[A-Za-z0-9\-_]+$/;

function decodeBase64UrlJson(encoded: string): Record<string, unknown> {
  expect(STRICT_BASE64URL_RE.test(encoded)).toBe(true);
  const normalized = encoded.replace(/-/g, "+").replace(/_/g, "/");
  const pad = normalized.length % 4 === 0 ? "" : "=".repeat(4 - (normalized.length % 4));
  const json = Buffer.from(normalized + pad, "base64").toString("utf-8");
  return JSON.parse(json) as Record<string, unknown>;
}

function makeCoursePacket(overrides: Partial<CoursePacket> = {}): CoursePacket {
  return {
    id: "course_concept:paged-attention-kv-cache",
    repo: "mit-65940-efficient-ai-concepts-research",
    repo_label: "MIT 6.5940 EfficientML",
    slug: "paged-attention-kv-cache",
    title: "PagedAttention & KV-Cache Fragmentation",
    fundamental_limit: "waiting_or_movement",
    review_status: "draft_awaiting_meaning_review",
    claims_allowed: false,
    provenance: {
      source: "sources/lecture-12-llm-serving.pdf",
      sha256: "b".repeat(64),
      inspection_scope: "selected_sections_read",
    },
    why_ladder: {
      what_changed: "Split KV cache into fixed-size virtual blocks mapped by a block table.",
      why_it_helps: "Eliminates reserved contiguous slack so more concurrent requests fit in HBM.",
      why_that_matters: "Raises active batch size before memory capacity stalls decode throughput.",
      simple_picture: "Like storing book chapters in any free locker with an index card.",
      disproof_test: "Fixed-length prompts with zero slack show no memory-capacity gain.",
    },
    mml: {
      question_and_purpose: "Why do LLM servers run out of GPU memory while half is unused?",
      everyday_words: ["memory", "blocks", "index", "room"],
      layer_1_plain_answer:
        "Servers waste memory by reserving huge empty blocks — slicing memory into small pages with an index reclaims that room.",
      answer_changing_condition: "If every prompt has the exact same known length, paging adds overhead.",
      familiar_situation: "Renting a whole conference hall for a two-person meeting.",
      what_analogy_does_not_preserve: "Hardware page tables still require non-contiguous gather reads.",
      transfer_scenario: "Warehouse pallet slots for unpredictable order sizes.",
      transfer_question: "How do you avoid empty reserved aisles?",
      rubric: {
        strong: "Allocate small uniform bins on demand and track them with a lookup list.",
        partial: "Shrink the reserved aisle size.",
        misconception: "Buy a bigger warehouse without changing slot reservation.",
      },
      precise_terms: [{ term: "PagedAttention", plain_meaning: "Non-contiguous KV cache blocks." }],
    },
    ...overrides,
  };
}

describe("Cross-repo wire contracts: Atlas -> RooflineOS (?handoff_b64=)", () => {
  it("round-trips /floor MissionSpec + EvidenceBundle JSON with claims_allowed=false", () => {
    const calc = computeHardwareBudget(70, 4, 32, 16, "h100_sxm_80gb");
    const handoffUrl = buildMissionSpecHandoffUrl(70, 4, 32, "h100_sxm_80gb", calc);
    const parsedUrl = new URL(handoffUrl);

    const encoded = parsedUrl.searchParams.get("handoff_b64");
    expect(encoded).toBeTruthy();

    const decoded = decodeBase64UrlJson(encoded!);
    const missionSpec = decoded.mission_spec as Record<string, unknown>;
    const workload = missionSpec.workload as Record<string, unknown>;
    const profile = workload.profile as Record<string, unknown>;
    const constraints = missionSpec.constraints as Array<Record<string, unknown>>;
    const evidenceBundles = decoded.evidence_bundles as Array<Record<string, unknown>>;

    expect(missionSpec.contract_type).toBe("MissionSpec");
    expect(missionSpec.contract_version).toBe("1.0.0");
    expect(missionSpec.id).toBe("mission:guide-floor:70b-int4-h100_sxm_80gb");
    expect(workload.family).toBe("serving");
    expect(profile.profile_version).toBe("rooflineos.serving.v1");
    expect(profile.hardware_id).toBe("h100_sxm_80gb");
    expect(profile.model_params_b).toBe(70);
    expect(profile.target_bits).toBe(4);
    expect(profile.num_devices).toBe(calc.minDevices);
    expect(profile.context_tokens).toBe(32 * 1024);

    expect(Array.isArray(constraints)).toBe(true);
    expect(constraints.length).toBeGreaterThanOrEqual(2);
    expect(constraints.map((c) => c.name)).toEqual(["ttft_ms", "tpot_ms"]);
    for (const constraint of constraints) {
      expect(constraint.operator).toBe("lte");
      expect(constraint.hard_limit).toBe(true);
      expect(typeof constraint.value).toBe("number");
    }

    expect(Array.isArray(evidenceBundles)).toBe(true);
    expect(evidenceBundles).toHaveLength(1);
    expect(evidenceBundles[0].contract_type).toBe("EvidenceBundle");
    expect(evidenceBundles[0].contract_version).toBe("1.0.0");
    expect(evidenceBundles[0].claims_allowed).toBe(false);
  });

  it("round-trips /floor multi-device handoff when footprint exceeds a single device", () => {
    const calc = computeHardwareBudget(405, 8, 64, 32, "b200_sxm_192gb");
    const handoffUrl = buildMissionSpecHandoffUrl(405, 8, 64, "b200_sxm_192gb", calc);
    const encoded = new URL(handoffUrl).searchParams.get("handoff_b64");
    expect(encoded).toBeTruthy();

    const decoded = decodeBase64UrlJson(encoded!);
    const missionSpec = decoded.mission_spec as Record<string, unknown>;
    const workload = missionSpec.workload as Record<string, unknown>;
    const profile = workload.profile as Record<string, unknown>;
    const evidenceBundles = decoded.evidence_bundles as Array<Record<string, unknown>>;

    expect(missionSpec.contract_type).toBe("MissionSpec");
    expect(workload.family).toBe("serving");
    expect(profile.hardware_id).toBe("b200_sxm_192gb");
    expect(profile.num_devices).toBeGreaterThan(1);
    expect(evidenceBundles[0].claims_allowed).toBe(false);
  });

  it("round-trips /studio MissionSpec + EvidenceBundle across serving, edge, and quant families", () => {
    const cases: Array<{ limit: string; expectedFamily: "serving" | "edge" | "quant" }> = [
      { limit: "waiting_or_movement", expectedFamily: "serving" },
      { limit: "boundary_constraint", expectedFamily: "edge" },
      { limit: "information", expectedFamily: "quant" },
    ];

    for (const { limit, expectedFamily } of cases) {
      const pkt = makeCoursePacket({ fundamental_limit: limit });
      const expectedPayload = buildRooflineHandoffPayload(pkt);
      const urlStr = buildRooflineHandoffUrl(pkt, "https://rooflineos.example.org");
      const parsedUrl = new URL(urlStr);

      expect(parsedUrl.origin).toBe("https://rooflineos.example.org");
      const encoded = parsedUrl.searchParams.get("handoff_b64");
      expect(encoded).toBeTruthy();

      const decoded = decodeBase64UrlJson(encoded!);
      expect(decoded).toEqual(expectedPayload);

      const missionSpec = decoded.mission_spec as Record<string, unknown>;
      const workload = missionSpec.workload as Record<string, unknown>;
      const profile = workload.profile as Record<string, unknown>;
      const constraints = missionSpec.constraints as Array<Record<string, unknown>>;
      const evidenceBundles = decoded.evidence_bundles as Array<Record<string, unknown>>;

      expect(missionSpec.contract_type).toBe("MissionSpec");
      expect(workload.family).toBe(expectedFamily);
      expect(profile.profile_version).toBe(`rooflineos.${expectedFamily}.v1`);
      expect(constraints.length).toBeGreaterThanOrEqual(2);
      expect(evidenceBundles[0].contract_type).toBe("EvidenceBundle");
      expect(evidenceBundles[0].sha256).toBe(pkt.provenance.sha256);
      expect(evidenceBundles[0].claims_allowed).toBe(false);
    }
  });
});

describe("Cross-repo wire contracts: RooflineOS -> Atlas (?drift_b64=)", () => {
  const goldenRooflineDriftPayload = {
    proposal_id: "drift-2026-0108",
    proposal_sha256: "c".repeat(64),
    source_run_id: 108,
    source_module: "serving",
    hardware_id: "h100_sxm_80gb",
    disproof_signal: "triggers_disproof",
    target_atlas_slug: "speculative-decoding-and-disaggregated-serving",
    reason: "TTFT regression — Δ +22.5 ms on H100 disaggregated prefill replay",
    status: "draft_awaiting_meaning_review",
    claims_allowed: false,
  };

  it("decodes a golden RooflineOS ?drift_b64= payload cleanly with claims_allowed=false", () => {
    const encoded = encodeBase64Url(goldenRooflineDriftPayload);
    expect(STRICT_BASE64URL_RE.test(encoded)).toBe(true);

    const decoded = decodeDriftProposalParam(encoded);
    expect(decoded).not.toBeNull();
    expect(decoded).toEqual(goldenRooflineDriftPayload);
    expect(decoded?.claims_allowed).toBe(false);
  });

  it("strictly rejects tampered ?drift_b64= payloads asserting claims_allowed=true", () => {
    const tampered = encodeBase64Url({
      ...goldenRooflineDriftPayload,
      claims_allowed: true,
    });
    expect(decodeDriftProposalParam(tampered)).toBeNull();

    const tamperedString = encodeBase64Url({
      ...goldenRooflineDriftPayload,
      claims_allowed: "true",
    });
    expect(decodeDriftProposalParam(tamperedString)).toBeNull();

    const tamperedNumber = encodeBase64Url({
      ...goldenRooflineDriftPayload,
      claims_allowed: 1,
    });
    expect(decodeDriftProposalParam(tamperedNumber)).toBeNull();
  });

  it("rejects ?drift_b64= payloads missing required proposal_id or proposal_sha256", () => {
    const missingId = encodeBase64Url({
      ...goldenRooflineDriftPayload,
      proposal_id: "",
    });
    const missingSha = encodeBase64Url({
      ...goldenRooflineDriftPayload,
      proposal_sha256: "   ",
    });

    expect(decodeDriftProposalParam(missingId)).toBeNull();
    expect(decodeDriftProposalParam(missingSha)).toBeNull();
    expect(decodeDriftProposalParam("not+valid/base64url!")).toBeNull();
  });
});
