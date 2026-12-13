import { describe, expect, it } from "vitest";
import {
  buildFloorStations,
  buildMissionSpecHandoffUrl,
  computeHardwareBudget,
  mapTopicToHardwareFamily,
} from "../floor/floorData";

describe("Platform Floor modular physics & contract helpers", () => {
  it("computes H100 70B INT4 memory fit and roofline regime", () => {
    const res = computeHardwareBudget(70, 4, 32, 16, "h100_sxm_80gb");
    expect(res.weightGb).toBe(35);
    expect(res.totalGb).toBeGreaterThan(35);
    expect(res.fits).toBe(true);
    expect(res.minDevices).toBe(1);
    expect(res.ridgeFlopsPerByte).toBe(295);
    expect(res.regime).toBe("Memory-Bandwidth Bound (Decode)");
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

  it("builds 7 floor stations ending in Human Gate and Ghost External GPU Promotion", () => {
    const stations = buildFloorStations();
    expect(stations).toHaveLength(7);
    expect(stations[5].isGate).toBe(true);
    expect(stations[6].isGhost).toBe(true);
  });
});
