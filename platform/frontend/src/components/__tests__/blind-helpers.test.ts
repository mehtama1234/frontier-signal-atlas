import { describe, expect, it } from "vitest";
import {
  BLIND_ENDPOINT,
  DEFAULT_DRIFT_STATUS,
  buildBlindClockKey,
  buildBlindSessionKey,
  buildBlindSubmissionPayload,
  buildReceiptHref,
  buildRooflineRunHref,
  createEmptyElapsed,
  createEmptyInterruption,
  decodeDriftProposalParam,
  encodeDriftProposalParam,
  formatDriftBannerHead,
  formatDriftBannerLine,
  getFinalSelectionResolution,
  getPhaseActionLabel,
  getSelectableOptions,
  isValidSelection,
  parseClockSnapshot,
  parseFallbackCostUsd,
  type IncomingDriftProposal,
} from "../blind/blindHelpers";

function toBase64Url(value: unknown): string {
  const bytes = new TextEncoder().encode(JSON.stringify(value));
  let binary = "";
  for (let i = 0; i < bytes.length; i += 1) {
    binary += String.fromCharCode(bytes[i]);
  }
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function makeDriftProposal(overrides: Partial<IncomingDriftProposal> = {}): IncomingDriftProposal {
  return {
    proposal_id: "drift-2026-0042",
    proposal_sha256: "a3f1c9e8b2d470198a3f1c9e8b2d470198a3f1c9e8b2d470198a3f1c9e8b2d470",
    source_run_id: 108,
    source_module: "kv_cache_roofline",
    hardware_id: "h100_sxm_80gb",
    disproof_signal: "measured_bandwidth_exceeds_bound",
    target_atlas_slug: "speculative-decode-memory-wall",
    reason: "Measured decode throughput crossed the predicted memory-wall ceiling by 14%.",
    status: "draft_awaiting_meaning_review",
    claims_allowed: false,
    ...overrides,
  };
}

describe("decodeDriftProposalParam", () => {
  it("round-trips a valid RooflineOS drift proposal with claims_allowed: false", () => {
    const proposal = makeDriftProposal({
      reason: "Measured HBM bandwidth — 3.1 TB/s · exceeds model bound",
    });
    const encoded = encodeDriftProposalParam(proposal);

    expect(encoded).not.toContain("+");
    expect(encoded).not.toContain("/");
    expect(encoded).not.toContain("=");

    const decoded = decodeDriftProposalParam(encoded);
    expect(decoded).toEqual(proposal);
    expect(decoded?.claims_allowed).toBe(false);
  });

  it("applies safe defaults when optional fields are omitted", () => {
    const encoded = toBase64Url({
      proposal_id: "drift-min-1",
      proposal_sha256: "deadbeef1234",
    });

    const decoded = decodeDriftProposalParam(encoded);
    expect(decoded).toEqual({
      proposal_id: "drift-min-1",
      proposal_sha256: "deadbeef1234",
      source_run_id: 0,
      source_module: "unknown",
      hardware_id: "unknown",
      disproof_signal: "triggers_disproof",
      target_atlas_slug: "",
      reason: "",
      status: DEFAULT_DRIFT_STATUS,
      claims_allowed: false,
    });
  });

  it("clamps negative or non-finite source_run_id to 0 and trims string fields", () => {
    const encoded = toBase64Url({
      proposal_id: "  drift-trim-9  ",
      proposal_sha256: "  abc123  ",
      source_run_id: -7,
      source_module: "  prefill_kernel  ",
      hardware_id: "  b200  ",
      claims_allowed: false,
    });

    const decoded = decodeDriftProposalParam(encoded);
    expect(decoded?.proposal_id).toBe("drift-trim-9");
    expect(decoded?.proposal_sha256).toBe("abc123");
    expect(decoded?.source_run_id).toBe(0);
    expect(decoded?.source_module).toBe("prefill_kernel");
    expect(decoded?.hardware_id).toBe("b200");
  });

  it("rejects payloads that attempt to set claims_allowed: true", () => {
    const encoded = toBase64Url({
      proposal_id: "drift-bypass-attempt",
      proposal_sha256: "deadbeef",
      claims_allowed: true,
    });
    expect(decodeDriftProposalParam(encoded)).toBeNull();
  });

  it("returns null on malformed base64, invalid JSON, or missing required fields", () => {
    expect(decodeDriftProposalParam(null)).toBeNull();
    expect(decodeDriftProposalParam(undefined)).toBeNull();
    expect(decodeDriftProposalParam("")).toBeNull();
    expect(decodeDriftProposalParam("   ")).toBeNull();
    expect(decodeDriftProposalParam("not!valid@base64#")).toBeNull();
    expect(decodeDriftProposalParam("a")).toBeNull();

    // Valid base64url, invalid JSON
    const notJson = btoa("{broken json").replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
    expect(decodeDriftProposalParam(notJson)).toBeNull();

    // Valid JSON array instead of object
    expect(decodeDriftProposalParam(toBase64Url(["drift-1"]))).toBeNull();

    // Missing proposal_id or proposal_sha256
    expect(decodeDriftProposalParam(toBase64Url({ proposal_sha256: "abc" }))).toBeNull();
    expect(decodeDriftProposalParam(toBase64Url({ proposal_id: "drift-1" }))).toBeNull();
    expect(decodeDriftProposalParam(toBase64Url({ proposal_id: "   ", proposal_sha256: "abc" }))).toBeNull();
  });
});

describe("drift banner formatting and links", () => {
  it("formats banner heading, detail line, and RooflineOS run href", () => {
    const proposal = makeDriftProposal();
    expect(formatDriftBannerHead(proposal)).toBe("Incoming RooflineOS Drift Proposal · drift-2026-0042");
    expect(formatDriftBannerLine(proposal)).toBe(
      "Measured decode throughput crossed the predicted memory-wall ceiling by 14%. (Source Run #108 · kv_cache_roofline on h100_sxm_80gb · Signal: measured_bandwidth_exceeds_bound · Target: speculative-decode-memory-wall · Fingerprint: a3f1c9e8b2d470198a3f1c9e8b2d470198a3f1c9e8b2d470198a3f1c9e8b2d470)",
    );
    expect(buildRooflineRunHref("https://roofline.example.com", 108)).toBe(
      "https://roofline.example.com/?tab=mission&run_id=108",
    );
  });

  it("displays 'unspecified' when target_atlas_slug is empty", () => {
    const proposal = makeDriftProposal({ target_atlas_slug: "" });
    expect(formatDriftBannerLine(proposal)).toContain("Target: unspecified");
  });

  it("builds receipt URL and storage keys", () => {
    expect(buildReceiptHref("sess-99")).toBe(`/api/v1${BLIND_ENDPOINT}/blind/sess-99/receipt`);
    expect(buildBlindClockKey("item-7")).toBe("blind-clock:item-7");
    expect(buildBlindSessionKey("run-42")).toBe("blind-session:run-42");
  });
});

describe("blind review decision and timing helpers", () => {
  it("computes selectable options and validates selections including ABSENT", () => {
    const lines = { A: "First excerpt", B: "Second excerpt" };
    expect(getSelectableOptions(lines)).toEqual(["A", "B", "ABSENT"]);
    expect(getSelectableOptions(undefined)).toEqual(["ABSENT"]);

    expect(isValidSelection("A", lines)).toBe(true);
    expect(isValidSelection("ABSENT", lines)).toBe(true);
    expect(isValidSelection("C", lines)).toBe(false);
    expect(isValidSelection("", lines)).toBe(false);
    expect(isValidSelection(undefined, lines)).toBe(false);
  });

  it("maps review phases to action labels and final resolutions", () => {
    expect(getPhaseActionLabel("verify")).toBe("verification");
    expect(getPhaseActionLabel("correct")).toBe("correction");
    expect(getPhaseActionLabel("escalate")).toBe("escalation");

    expect(getFinalSelectionResolution("correct")).toBe("correct");
    expect(getFinalSelectionResolution("escalate")).toBe("escalated");
    expect(getFinalSelectionResolution("verify")).toBe("escalated");
  });

  it("parses optional fallback cost in USD", () => {
    expect(parseFallbackCostUsd("")).toBeNull();
    expect(parseFallbackCostUsd("   ")).toBeNull();
    expect(parseFallbackCostUsd("0")).toBe(0);
    expect(parseFallbackCostUsd("12.75")).toBe(12.75);
    expect(parseFallbackCostUsd("not-a-number")).toBeNull();
  });

  it("restores structured and legacy clock snapshots safely", () => {
    expect(parseClockSnapshot(null)).toEqual({
      elapsed: createEmptyElapsed(),
      phase: "verify",
      interruption: createEmptyInterruption(),
    });

    expect(parseClockSnapshot("{malformed")).toEqual({
      elapsed: createEmptyElapsed(),
      phase: "verify",
      interruption: createEmptyInterruption(),
    });

    const structured = JSON.stringify({
      elapsed: { verify: 4.5, correct: 1.25, escalate: 0 },
      phase: "correct",
      interruption: { count: 2, seconds: 9.5, since: 1700000000000 },
    });
    expect(parseClockSnapshot(structured)).toEqual({
      elapsed: { verify: 4.5, correct: 1.25, escalate: 0 },
      phase: "correct",
      interruption: { count: 2, seconds: 9.5, since: 1700000000000 },
    });

    const legacyFlat = JSON.stringify({ verify: 3.2, correct: 0, escalate: 1.1 });
    expect(parseClockSnapshot(legacyFlat)).toEqual({
      elapsed: { verify: 3.2, correct: 0, escalate: 1.1 },
      phase: "verify",
      interruption: createEmptyInterruption(),
    });

    const invalidPhase = JSON.stringify({ phase: "unknown_phase", elapsed: { verify: 1 } });
    expect(parseClockSnapshot(invalidPhase).phase).toBe("verify");
  });

  it("builds submission payloads with ABSENT fallback and timing breakdown", () => {
    const payload = buildBlindSubmissionPayload({
      item: "item-12",
      choice: "B",
      resolution: "escalated",
      interruption: { count: 1, seconds: 6.4 },
      elapsed: { verify: 10.2, correct: 3.1, escalate: 8.5 },
      fallback: "4.50",
    });

    expect(payload).toEqual({
      item: "item-12",
      final_selection: "B",
      resolution: "escalated",
      interruptions: 1,
      paused_seconds: 6.4,
      verify_seconds: 10.2,
      correct_seconds: 3.1,
      escalate_seconds: 8.5,
      fallback_cost_usd: 4.5,
    });

    const emptyChoicePayload = buildBlindSubmissionPayload({
      item: "item-13",
      choice: "",
      resolution: "unresolved",
      interruption: { count: 0, seconds: 0 },
      elapsed: createEmptyElapsed(),
      fallback: "  ",
    });
    expect(emptyChoicePayload.final_selection).toBe("ABSENT");
    expect(emptyChoicePayload.fallback_cost_usd).toBeNull();
  });
});
