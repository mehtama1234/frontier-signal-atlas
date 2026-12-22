import { describe, expect, it } from "vitest";
import {
  buildRooflineHandoffPayload,
  buildRooflineHandoffUrl,
  buildStudioConferenceHref,
  filterCoursePackets,
  getCompareCandidates,
  getLimitLabel,
  mapLimitToConferenceTopicId,
  mapLimitToWorkloadFamily,
  sortCoursePackets,
  type CoursePacket,
} from "../studio/studioHelpers";

function makePacket(overrides: Partial<CoursePacket> = {}): CoursePacket {
  return {
    id: overrides.id ?? "course:kv-cache",
    repo: overrides.repo ?? "stanford-cs336",
    repo_label: overrides.repo_label ?? "Stanford CS336",
    slug: overrides.slug ?? "kv-cache-paging",
    title: overrides.title ?? "Paged KV Cache Memory Layout",
    fundamental_limit: overrides.fundamental_limit ?? "waiting_or_movement",
    review_status: overrides.review_status ?? "draft_awaiting_meaning_review",
    claims_allowed: overrides.claims_allowed ?? false,
    provenance: overrides.provenance ?? {
      source: "lectures/07-inference.md",
      sha256: "abc123def4567890",
      inspection_scope: "complete_source_read",
    },
    why_ladder: overrides.why_ladder ?? {
      what_changed: "Split key-value memory into fixed-size virtual blocks instead of contiguous buffers.",
      why_it_helps: "Eliminates internal fragmentation so active batches keep keys resident in HBM without copying.",
      why_that_matters: "Reduces idle memory bandwidth stalls during token decode.",
      simple_picture: "Numbered binders on a shelf instead of reserving an entire empty row per notebook.",
      disproof_test: "If requests have identical fixed lengths, paged and contiguous layouts match in throughput.",
    },
    mml: overrides.mml ?? {
      question_and_purpose: "Why do serving engines run out of memory before GPU compute saturates?",
      everyday_words: ["memory", "blocks", "waste", "batch", "waiting"],
      layer_1_plain_answer: "Reserving max-length buffers wastes space, so fixed-size blocks let more requests share memory without waiting.",
      answer_changing_condition: "When every prompt has the exact same known length, pre-allocation wastes no space.",
      familiar_situation: "Assigning small lockers as bags arrive instead of reserving a full closet for every guest.",
      what_analogy_does_not_preserve: "Lockers do not require pointer indirection tables on every read step.",
      transfer_scenario: "A warehouse stores pallets of unpredictable height.",
      transfer_question: "How does splitting shelves into uniform slots change floor usage?",
      rubric: {
        strong: "Explains fragmentation removal and block lookup overhead.",
        partial: "Mentions saving space without addressing lookup cost.",
        misconception: "Claims paging compresses the stored bytes themselves.",
      },
      precise_terms: [{ term: "PagedAttention", plain_meaning: "Block-table indexed KV memory layout." }],
    },
  };
}

const SAMPLE_PACKETS: CoursePacket[] = [
  makePacket({
    id: "p1",
    repo: "stanford-cs336",
    repo_label: "Stanford CS336",
    slug: "kv-cache-paging",
    title: "Paged KV Cache",
    fundamental_limit: "waiting_or_movement",
  }),
  makePacket({
    id: "p2",
    repo: "mit-game-theory",
    repo_label: "MIT 14.12 Game Theory",
    slug: "vcg-mechanism",
    title: "VCG Auction Mechanism",
    fundamental_limit: "incentive_or_proxy_gap",
    why_ladder: {
      what_changed: "Charge each winner the externality they impose on other bidders.",
      why_it_helps: "Aligns truthful bidding with each participant's own payoff.",
      why_that_matters: "Closes the gap between private value and reported bid.",
      simple_picture: "Paying the cost your seat choice adds to everyone else.",
      disproof_test: "If bidders collude in a ring, truthful bidding ceases to be dominant.",
    },
    mml: {
      ...makePacket().mml,
      layer_1_plain_answer: "Pricing each winner by the harm done to others makes honest reporting the best choice.",
    },
  }),
  makePacket({
    id: "p3",
    repo: "stanford-aa203",
    repo_label: "Stanford AA203 Control",
    slug: "cbf-safety-filter",
    title: "Control Barrier Filter",
    fundamental_limit: "boundary_constraint",
    why_ladder: {
      what_changed: "Project nominal control actions onto the safe forward-invariant half-space.",
      why_it_helps: "Prevents the robot state from crossing hard physical safety boundaries.",
      why_that_matters: "Enforces hard physical limits before actuator saturation occurs.",
      simple_picture: "A guardrail that gently steers wheels away from the cliff edge.",
      disproof_test: "If actuator limits are smaller than the required braking force, the filter becomes infeasible.",
    },
    mml: {
      ...makePacket().mml,
      layer_1_plain_answer: "A guardrail filter adjusts steering only when the vehicle approaches a hard boundary.",
    },
  }),
];

describe("Studio pure filtering, sorting, and RooflineOS handoff helpers", () => {
  it("filters packets by fundamental limit, repo, and case-insensitive search query", () => {
    expect(
      filterCoursePackets(SAMPLE_PACKETS, {
        selectedLimit: "all",
        selectedRepo: "all",
        search: "",
      }),
    ).toHaveLength(3);

    const byLimit = filterCoursePackets(SAMPLE_PACKETS, {
      selectedLimit: "boundary_constraint",
      selectedRepo: "all",
      search: "",
    });
    expect(byLimit.map((p) => p.id)).toEqual(["p3"]);

    const byRepo = filterCoursePackets(SAMPLE_PACKETS, {
      selectedLimit: "all",
      selectedRepo: "mit-game-theory",
      search: "",
    });
    expect(byRepo.map((p) => p.id)).toEqual(["p2"]);

    const byWhatChanged = filterCoursePackets(SAMPLE_PACKETS, {
      selectedLimit: "all",
      selectedRepo: "all",
      search: "externality",
    });
    expect(byWhatChanged.map((p) => p.id)).toEqual(["p2"]);

    const byPlainAnswer = filterCoursePackets(SAMPLE_PACKETS, {
      selectedLimit: "all",
      selectedRepo: "all",
      search: "guardrail",
    });
    expect(byPlainAnswer.map((p) => p.id)).toEqual(["p3"]);

    const combinedMiss = filterCoursePackets(SAMPLE_PACKETS, {
      selectedLimit: "waiting_or_movement",
      selectedRepo: "mit-game-theory",
      search: "",
    });
    expect(combinedMiss).toHaveLength(0);
  });

  it("sorts packets by pinned_first, title_asc, and repo_asc without mutating input", () => {
    const originalOrder = SAMPLE_PACKETS.map((p) => p.id);

    const pinnedFirst = sortCoursePackets(SAMPLE_PACKETS, "pinned_first", ["p3"]);
    expect(pinnedFirst[0].id).toBe("p3");

    const byTitle = sortCoursePackets(SAMPLE_PACKETS, "title_asc");
    expect(byTitle.map((p) => p.id)).toEqual(["p3", "p1", "p2"]);

    const byRepo = sortCoursePackets(SAMPLE_PACKETS, "repo_asc");
    expect(byRepo.map((p) => p.id)).toEqual(["p2", "p3", "p1"]);

    expect(SAMPLE_PACKETS.map((p) => p.id)).toEqual(originalOrder);
  });

  it("maps fundamental limits to RooflineOS workload families and resolves labels", () => {
    expect(mapLimitToWorkloadFamily("waiting_or_movement")).toBe("serving");
    expect(mapLimitToWorkloadFamily("boundary_constraint")).toBe("edge");
    expect(mapLimitToWorkloadFamily("information")).toBe("quant");
    expect(mapLimitToWorkloadFamily("incentive_or_proxy_gap")).toBe("quant");
    expect(getLimitLabel("waiting_or_movement")).toBe("Waiting or Movement");
    expect(getLimitLabel("custom_limit")).toBe("custom_limit");
  });

  it("builds valid ?handoff_b64= MissionSpec URL with claims_allowed: false and all required fields", () => {
    const pkt = makePacket({
      claims_allowed: true, // even if packet were accepted, handoff evidence bundle must keep claims_allowed: false
      fundamental_limit: "waiting_or_movement",
      mml: {
        ...makePacket().mml,
        layer_1_plain_answer: "A".repeat(260),
      },
    });

    const payload = buildRooflineHandoffPayload(pkt);
    expect(payload.mission_spec.contract_type).toBe("MissionSpec");
    expect(payload.mission_spec.contract_version).toBe("1.0.0");
    expect(payload.mission_spec.id).toBe("mission:course:kv-cache-paging");
    expect(payload.mission_spec.title).toBe("Stanford CS336: Paged KV Cache Memory Layout");
    expect(payload.mission_spec.outcome).toHaveLength(220);
    expect(payload.mission_spec.workload.family).toBe("serving");
    expect(payload.mission_spec.workload.profile).toEqual({
      profile_version: "rooflineos.serving.v1",
      hardware_id: "h100_sxm_80gb",
      model_params_b: 70,
      target_bits: 4,
      source_repo: "stanford-cs336",
      fundamental_limit: "waiting_or_movement",
    });
    expect(payload.mission_spec.constraints).toEqual([
      { name: "ttft_ms", operator: "lte", value: 500, unit: "ms", hard_limit: true },
      { name: "tpot_ms", operator: "lte", value: 35, unit: "ms", hard_limit: true },
    ]);
    expect(payload.evidence_bundles).toEqual([
      {
        contract_type: "EvidenceBundle",
        contract_version: "1.0.0",
        id: "evidence:stanford-cs336:kv-cache-paging",
        source: "lectures/07-inference.md",
        sha256: "abc123def4567890",
        claims_allowed: false,
      },
    ]);

    const url = buildRooflineHandoffUrl(pkt, "https://roofline.example");
    expect(url.startsWith("https://roofline.example/?handoff_b64=")).toBe(true);
    const b64url = url.split("?handoff_b64=")[1];
    expect(b64url).not.toMatch(/[+/=]/);
    const b64 = b64url.replace(/-/g, "+").replace(/_/g, "/");
    const decoded = JSON.parse(Buffer.from(b64, "base64").toString("utf-8"));
    expect(decoded).toEqual(payload);
    expect(decoded.evidence_bundles[0].claims_allowed).toBe(false);
  });

  it("excludes the active packet from compare candidates and respects maxCount", () => {
    const candidates = getCompareCandidates(SAMPLE_PACKETS, "p2", 1);
    expect(candidates.map((p) => p.id)).toEqual(["p1"]);
    const allCandidates = getCompareCandidates(SAMPLE_PACKETS, "p2", 60);
    expect(allCandidates.map((p) => p.id)).toEqual(["p1", "p3"]);
  });

  it("maps all 6 fundamental limits to their conference topic IDs with fallback for unknown limits", () => {
    expect(mapLimitToConferenceTopicId("waiting_or_movement")).toBe(
      "efficient_ai_systems_and_hardware_codesign",
    );
    expect(mapLimitToConferenceTopicId("information")).toBe(
      "information_limits_convexity_and_causal_rigor",
    );
    expect(mapLimitToConferenceTopicId("boundary_constraint")).toBe(
      "preference_alignment_interpretability_and_safety",
    );
    expect(mapLimitToConferenceTopicId("feedback_or_delay")).toBe(
      "physical_ai_control_and_world_models",
    );
    expect(mapLimitToConferenceTopicId("sample_support")).toBe(
      "data_flywheels_continual_learning_and_memory",
    );
    expect(mapLimitToConferenceTopicId("incentive_or_proxy_gap")).toBe(
      "strategic_agents_and_market_mechanisms",
    );
    expect(mapLimitToConferenceTopicId("unknown_limit")).toBe(
      "efficient_ai_systems_and_hardware_codesign",
    );
    expect(mapLimitToConferenceTopicId("")).toBe(
      "efficient_ai_systems_and_hardware_codesign",
    );
  });

  it("builds encoded /conference?topic= links from fundamental limits", () => {
    expect(buildStudioConferenceHref("waiting_or_movement")).toBe(
      "/conference?topic=efficient_ai_systems_and_hardware_codesign",
    );
    expect(buildStudioConferenceHref("feedback_or_delay")).toBe(
      "/conference?topic=physical_ai_control_and_world_models",
    );
    expect(buildStudioConferenceHref("incentive_or_proxy_gap")).toBe(
      "/conference?topic=strategic_agents_and_market_mechanisms",
    );
    expect(buildStudioConferenceHref("unknown_limit")).toBe(
      "/conference?topic=efficient_ai_systems_and_hardware_codesign",
    );
  });
});
