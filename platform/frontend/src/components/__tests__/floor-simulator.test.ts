import { describe, expect, it } from "vitest";
import {
  buildEvidenceRegister,
  buildFloorStations,
  buildMissionSpecHandoffUrl,
  buildPlatformPlanes,
  computeHardwareBudget,
  mapTopicToHardwareFamily,
  type FloorPageData,
} from "../floor/floorData";

const SAMPLE_FLOOR_DATA: FloorPageData = {
  constellationSummary: {
    total_repos: 44,
    total_packets: 582,
    total_labs: 378,
    deep_surveys_count: 188,
  },
  repoLabCounts: {
    "mit-65940-efficient-ai-concepts-research": 12,
  },
  landscapeSummary: {
    total_topics: 20,
    total_subtopics: 95,
    limit_counts: {
      waiting_or_movement: 18,
    },
  },
  topics: [
    {
      id: "llm_serving_systems",
      title: "LLM Serving Systems",
      subtopic_count: 1,
      limits: ["waiting_or_movement"],
      subtopics: [
        {
          slug: "prefill-decode-disaggregation",
          title: "Prefill-Decode Disaggregation",
          fundamental_limit: "waiting_or_movement",
          anchor_repo: "mit-65940-efficient-ai-concepts-research",
          claims_allowed: false,
          source_sha256: "a".repeat(64),
          research_problem: "Prefill batches stall active decode tokens on shared GPUs.",
          solution_approach: "Split prefill and decode pools with KV transfer.",
        },
      ],
    },
  ],
};

describe("Platform Floor modular physics & contract helpers", () => {
  it("computes H100 70B INT4 memory fit and roofline regime", () => {
    const res = computeHardwareBudget(70, 4, 32, 16, "h100_sxm_80gb");
    expect(res.weightGb).toBe(35);
    expect(res.totalGb).toBeGreaterThan(35);
    expect(res.fits).toBe(true);
    expect(res.minDevices).toBe(1);
    expect(res.ridgeFlopsPerByte).toBe(295);
    expect(res.regime).toBe("Memory Wire Speed Bound (Word-by-Word Writing)");
  });

  it("scales minDevices when model footprint exceeds single-device HBM", () => {
    const res = computeHardwareBudget(405, 16, 32, 16, "h100_sxm_80gb");
    expect(res.fits).toBe(false);
    expect(res.minDevices).toBeGreaterThanOrEqual(10);
  });

  it("encodes valid base64url MissionSpec handoff with claims_allowed=false", () => {
    const calc = computeHardwareBudget(70, 4, 32, 16, "h100_sxm_80gb");
    const url = buildMissionSpecHandoffUrl(70, 4, 32, "h100_sxm_80gb", calc);
    expect(url).toContain("?handoff_b64=");
    const b64url = url.split("?handoff_b64=")[1];
    const b64 = b64url.replace(/-/g, "+").replace(/_/g, "/");
    const decoded = JSON.parse(Buffer.from(b64, "base64").toString("utf-8"));
    expect(decoded.mission_spec.contract_type).toBe("MissionSpec");
    expect(decoded.mission_spec.workload.profile.hardware_id).toBe("h100_sxm_80gb");
    expect(decoded.evidence_bundles[0].claims_allowed).toBe(false);
  });

  it("maps frontier topic slugs to the 5 RooflineOS hardware families", () => {
    expect(mapTopicToHardwareFamily("llm_serving_systems")).toBe("serving");
    expect(mapTopicToHardwareFamily("efficient_architectures")).toBe("quant");
    expect(mapTopicToHardwareFamily("robotics_physical_ai")).toBe("edge");
    expect(mapTopicToHardwareFamily("distributed_training")).toBe("cluster");
    expect(mapTopicToHardwareFamily("multimodal_generation")).toBe("visual");
  });

  it("builds 7 floor stations with safe defaults and custom FloorPageData", () => {
    const defaultStations = buildFloorStations();
    expect(defaultStations).toHaveLength(7);
    expect(defaultStations[5].isGate).toBe(true);
    expect(defaultStations[6].isGhost).toBe(true);
    expect(defaultStations[0].dataCount).toBe("Plain-language proofs & CPU labs");

    const stations = buildFloorStations(SAMPLE_FLOOR_DATA);
    expect(stations[0].dataCount).toBe("Plain-language proofs & CPU labs");
    expect(stations[1].dataCount).toBe("Problems, fixes & physical limits");
  });

  it("builds 4 platform planes from slim FloorPageData", () => {
    const planes = buildPlatformPlanes(SAMPLE_FLOOR_DATA);
    expect(planes).toHaveLength(4);
    expect(planes[0].id).toBe("signal-desk-studio");
    expect(planes[0].metrics).toBe("Source-pinned proofs · Three-View map · Human review gate");
    expect(planes[1].external).toBe(true);
  });

  it("builds 5 evidence register entries from slim FloorPageData", () => {
    const register = buildEvidenceRegister(SAMPLE_FLOOR_DATA);
    expect(register).toHaveLength(5);
    expect(register[0].id).toBe("EV-01");
    expect(register[0].claim).toContain("44 course & systems repos, 582 Why-Ladder MML packets, 378 interactive labs");
    expect(register[1].claim).toContain("20 frontier topics and 95 source-pinned subtopics");
    expect(register[4].status).toContain("Open");
  });
});
