import { describe, expect, it } from "vitest";
import {
  DRAFT_MODEL_OPTIONS,
  FABRIC_DEFAULTS,
  KL_STEPS_COUNT,
  KV_CACHE_OPTIONS,
  PRECISION_OPTIONS,
  buildAgentOsHandoffHref,
  buildClusterPlanPayload,
  buildFabricLineageDetail,
  buildKlGuardPayload,
  buildKlSteps,
  buildRooflinePayload,
  buildSpeculativePayload,
  computeKlPlotBounds,
  computeParetoScales,
  computeRooflineAchievedTflops,
  formatParetoSelectionSummary,
  formatSpeculativeComparison,
  getComparisonDraftModel,
  paretoKey,
  resolveActivePareto,
  resolveHandoffPolicy,
  rooflineX,
  rooflineY,
  toggleParetoCandidate,
  type ClusterPlan,
  type PlanCandidate,
  type SpecSim,
} from "../fabric/fabricHelpers";

function makeCandidate(overrides: Partial<PlanCandidate> = {}): PlanCandidate {
  return {
    precision: "fp8",
    kv_compression: "mla",
    disaggregate: true,
    draft_model: "0.5B",
    kl_beta: 0.55,
    kl_safe_max_d: 4.2,
    regime: "memory_bound",
    ttft_ms: 420,
    tpot_ms: 18,
    total_ms: 2724,
    tokens_per_sec: 55.6,
    kv_gb_per_step: 1.25,
    decode_speedup: 1.85,
    expected_tokens_per_step: 2.9,
    sla_met: true,
    ...overrides,
  };
}

function makeClusterPlan(overrides: Partial<ClusterPlan> = {}): ClusterPlan {
  const recommended = makeCandidate();
  return {
    recommended,
    sla_met: true,
    pareto_frontier: [
      recommended,
      makeCandidate({
        precision: "bf16",
        kv_compression: "gqa",
        disaggregate: false,
        draft_model: "none",
        total_ms: 4100,
        tokens_per_sec: 32.0,
        kv_gb_per_step: 4.5,
        sla_met: false,
      }),
    ],
    total_candidates_evaluated: 24,
    sla_passing_count: 9,
    kl_safe_max_d: 4.2,
    agent_os_planning_context: {
      purpose: "simulated_rollout_capacity_planning",
      enforceable: false,
      throughput_tokens_per_second_estimate: 55.6,
      rollout_throughput_tokens_per_second_estimate: 13.9,
      rollout_fraction: 0.25,
      recommended_draft_model: "0.5B",
      kl_safe_max_d: 4.2,
      ttft_sla_ms: 3000,
      tpot_sla_ms: 50,
      kv_gb_per_step: 1.25,
      not_a_budget_for: ["billing", "hard_quota"],
    },
    ...overrides,
  };
}

function makeSpecSim(overrides: Partial<SpecSim> = {}): SpecSim {
  return {
    simulation_mode: "deterministic_v3",
    hardware_execution: false,
    draft_model: "0.5B",
    target_model: "7B",
    draft_k: 4,
    acceptance_alpha: 0.7,
    prompt_tokens: 508,
    output_tokens: 128,
    kv_prefix_share: 0.5,
    precision: "bf16",
    expected_tokens_per_step: 2.92,
    speculative_rounds: 44,
    baseline_total_ms: 1450.2,
    speculative_prefill_ms: 95.0,
    speculative_decode_ms: 680.4,
    speculative_total_ms: 775.4,
    total_speedup: 1.87,
    decode_speedup: 2.01,
    effective_tokens_per_sec: 165.1,
    regime: "memory_bound",
    ...overrides,
  };
}

describe("fabricHelpers constants and payload builders", () => {
  it("exports expected option lists and defaults", () => {
    expect(KV_CACHE_OPTIONS).toEqual(["mha", "gqa", "mla"]);
    expect(PRECISION_OPTIONS).toEqual(["bf16", "fp8"]);
    expect(DRAFT_MODEL_OPTIONS).toEqual(["0.5B", "1.5B"]);
    expect(FABRIC_DEFAULTS.batch).toBe(8);
    expect(FABRIC_DEFAULTS.seq).toBe(2048);
    expect(FABRIC_DEFAULTS.kv).toBe("gqa");
    expect(FABRIC_DEFAULTS.prec).toBe("bf16");
  });

  it("builds evenly spaced KL steps and handles count <= 1", () => {
    const steps = buildKlSteps(6);
    expect(steps).toHaveLength(KL_STEPS_COUNT);
    expect(steps[0]).toBe(0);
    expect(steps[steps.length - 1]).toBe(6);
    expect(steps[30]).toBeCloseTo(3, 8);

    expect(buildKlSteps(10, 1)).toEqual([0]);
    expect(buildKlSteps(10, 0)).toEqual([0]);
  });

  it("selects the opposite draft model for comparison", () => {
    expect(getComparisonDraftModel("0.5B")).toBe("1.5B");
    expect(getComparisonDraftModel("1.5B")).toBe("0.5B");
  });

  it("builds roofline, KL guard, speculative, and cluster plan payloads", () => {
    expect(
      buildRooflinePayload({
        batch: 16,
        seq: 4096,
        kv: "mla",
        prec: "fp8",
        dis: true,
        eagle: false,
      })
    ).toEqual({
      batch_size: 16,
      seq_len: 4096,
      kv_compression: "mla",
      precision: "fp8",
      disaggregate: true,
      eagle3_enabled: false,
    });

    const klPayload = buildKlGuardPayload({ beta: 0.6, distance: 8, noise: 0.15 });
    expect(klPayload.beta).toBe(0.6);
    expect(klPayload.reward_noise).toBe(0.15);
    expect(klPayload.kl_steps).toHaveLength(61);
    expect(klPayload.kl_steps[60]).toBe(8);

    expect(
      buildSpeculativePayload({
        draftModel: "1.5B",
        draftK: 5,
        acceptanceRate: 0.75,
        promptTokens: 1024,
        outputTokens: 256,
        kvPrefixShare: 0.4,
      })
    ).toEqual({
      draft_model: "1.5B",
      target_model: "7B",
      draft_k: 5,
      acceptance_alpha: 0.75,
      prompt_tokens: 1024,
      output_tokens: 256,
      kv_prefix_share: 0.4,
    });

    expect(
      buildClusterPlanPayload({
        seq: 2048,
        batch: 8,
        outputTokens: 128,
        ttftSlaMs: 2500,
        tpotSlaMs: 40,
        rlRolloutFraction: 0.3,
        noise: 0.1,
      })
    ).toEqual({
      seq_len: 2048,
      batch_size: 8,
      output_tokens: 128,
      ttft_sla_ms: 2500,
      tpot_sla_ms: 40,
      rl_rollout_fraction: 0.3,
      reward_noise: 0.1,
    });
  });
});

describe("Pareto selection and AgentOS handoff helpers", () => {
  it("generates stable Pareto keys and resolves/toggles selection", () => {
    const a = makeCandidate({ precision: "fp8", kv_compression: "mla", disaggregate: true, draft_model: "0.5B" });
    const b = makeCandidate({ precision: "bf16", kv_compression: "gqa", disaggregate: false, draft_model: "none" });
    expect(paretoKey(a)).toBe("fp8-mla-true-0.5B");
    expect(paretoKey(b)).toBe("bf16-gqa-false-none");

    expect(resolveActivePareto([a, b], null)).toBeNull();
    expect(resolveActivePareto([a, b], { ...b })).toBe(b);
    expect(resolveActivePareto([a], b)).toBeNull();

    expect(toggleParetoCandidate(null, a)).toBe(a);
    expect(toggleParetoCandidate(a, { ...a })).toBeNull();
    expect(toggleParetoCandidate(a, b)).toBe(b);
  });

  it("resolves handoff policy from active Pareto candidate or fallback", () => {
    const fallback = { precision: "bf16", kv: "gqa", disaggregate: true, eagle3: true };
    expect(resolveHandoffPolicy(null, fallback)).toEqual(fallback);

    const noDraft = makeCandidate({
      precision: "fp8",
      kv_compression: "mla",
      disaggregate: false,
      draft_model: "none",
    });
    expect(resolveHandoffPolicy(noDraft, fallback)).toEqual({
      precision: "fp8",
      kv: "mla",
      disaggregate: false,
      eagle3: false,
    });

    const withDraft = makeCandidate({ draft_model: "1.5B" });
    expect(resolveHandoffPolicy(withDraft, fallback).eagle3).toBe(true);
  });

  it("builds AgentOS handoff URL and lineage inspection detail", () => {
    const handoff = {
      batchSize: 8,
      seqLen: 2048,
      kv: "mla",
      precision: "fp8",
      disaggregate: true,
      eagle3: true,
      outputTokens: 128,
      ttftSlaMs: 3000,
      tpotSlaMs: 50,
      rlRolloutFraction: 0.25,
      rewardNoise: 0.1,
    };
    const href = buildAgentOsHandoffHref(handoff);
    expect(href).toBe(
      "/agents?blueprint=roofline-plan-review&batch_size=8&seq_len=2048&kv=mla&precision=fp8&disaggregate=true&eagle3=true&output_tokens=128&ttft_sla_ms=3000&tpot_sla_ms=50&rl_rollout_fraction=0.25&reward_noise=0.1"
    );

    const plan = makeClusterPlan();
    const failingCandidate = plan.pareto_frontier[1];
    const detail = buildFabricLineageDetail({
      plan,
      activePareto: failingCandidate,
      handoff,
    });
    expect(detail.title).toBe("Simulated Fabric Plan (BF16 · GQA)");
    expect(detail.evidenceClass).toBe("simulated_planning_only");
    expect(detail.payload).toBe(plan.agent_os_planning_context);
    expect(detail.chain).toHaveLength(5);
    expect(detail.chain[1].label).toContain("Colocated");
    expect(detail.chain[3].status).toBe("SLA FAIL");
    expect(detail.chain[4].href).toBe(href);
    expect(detail.chain[4].status).toBe("non-enforceable");

    const fallbackDetail = buildFabricLineageDetail({
      plan,
      activePareto: null,
      handoff,
    });
    expect(fallbackDetail.title).toBe("Simulated Fabric Plan (FP8 · MLA)");
    expect(fallbackDetail.chain[3].status).toBe("SLA PASS");
  });
});

describe("Roofline, KL plot, Pareto scales, and formatting helpers", () => {
  it("computes roofline coordinates and caps achieved TFLOP/s at peak", () => {
    expect(rooflineX(0.001)).toBeCloseTo(47, 6);
    expect(rooflineX(1)).toBeCloseTo(242, 6);
    expect(rooflineY(0.001)).toBeCloseTo(180, 6);
    expect(rooflineY(10)).toBeCloseTo(80, 6);

    expect(
      computeRooflineAchievedTflops({
        arithmetic_intensity: 10,
        peak_tflops: 989,
        bandwidth_tb_s: 3.35,
      })
    ).toBeCloseTo(33.5, 6);
    expect(
      computeRooflineAchievedTflops({
        arithmetic_intensity: 500,
        peak_tflops: 989,
        bandwidth_tb_s: 3.35,
      })
    ).toBe(989);
  });

  it("computes KL plot bounds and coordinate transforms", () => {
    const bounds = computeKlPlotBounds([
      { d: 0, gold: 0, proxy: 0 },
      { d: 3, gold: 1.5, proxy: 2.0 },
      { d: 6, gold: -0.5, proxy: 4.0 },
    ]);
    expect(bounds.max).toBe(6);
    expect(bounds.lo).toBe(-0.5);
    expect(bounds.hi).toBe(6);
    expect(bounds.x(0)).toBe(40);
    expect(bounds.x(6)).toBe(460);
    expect(bounds.y(-0.5)).toBeCloseTo(160, 6);
    expect(bounds.y(6)).toBeCloseTo(20, 6);
  });

  it("computes Pareto scatter scales for multi-point and single-point frontiers", () => {
    const c1 = makeCandidate({ total_ms: 3000, tokens_per_sec: 40, kv_gb_per_step: 2, sla_met: true });
    const c2 = makeCandidate({ total_ms: 1500, tokens_per_sec: 80, kv_gb_per_step: 6, sla_met: false });
    const scales = computeParetoScales([c1, c2]);
    expect(scales.minMs).toBe(1500);
    expect(scales.maxMs).toBe(3000);
    expect(scales.sorted.map((c) => c.total_ms)).toEqual([1500, 3000]);
    expect(scales.passCount).toBe(1);
    expect(scales.failCount).toBe(1);
    expect(scales.x(1500)).toBeCloseTo(56, 6);
    expect(scales.x(3000)).toBeCloseTo(490, 6);
    expect(scales.y(40)).toBeCloseTo(172, 6);
    expect(scales.y(80)).toBeCloseTo(32, 6);
    expect(scales.r(2)).toBeCloseTo(5, 6);
    expect(scales.r(6)).toBeCloseTo(13, 6);

    const single = computeParetoScales([c1]);
    expect(Number.isFinite(single.x(c1.total_ms))).toBe(true);
    expect(Number.isFinite(single.y(c1.tokens_per_sec))).toBe(true);
    expect(Number.isFinite(single.r(c1.kv_gb_per_step))).toBe(true);
  });

  it("formats speculative comparison and Pareto selection summaries", () => {
    expect(formatSpeculativeComparison("0.5B", undefined, undefined)).toBe(
      "Repeatable v3-calibrated speculative word-by-word writing simulator"
    );

    const sp = makeSpecSim({ draft_model: "0.5B", total_speedup: 1.87, speculative_total_ms: 775.4, baseline_total_ms: 1450.2 });
    const spAlt = makeSpecSim({ draft_model: "1.5B", total_speedup: 1.62, speculative_total_ms: 895.1 });
    expect(formatSpeculativeComparison("0.5B", sp, spAlt)).toBe(
      "0.5B→7B: 1.87× (775.4 ms) vs 1.5B→7B: 1.62× (895.1 ms) · baseline 7B: 1450.2 ms · repeatable v3-calibrated"
    );

    expect(formatParetoSelectionSummary(makeCandidate())).toBe(
      "Selected Pareto policy: FP8 · MLA · DistServe · draft 0.5B (SLA PASS)"
    );
    expect(
      formatParetoSelectionSummary(
        makeCandidate({ precision: "bf16", kv_compression: "gqa", disaggregate: false, draft_model: "none", sla_met: false })
      )
    ).toBe("Selected Pareto policy: BF16 · GQA · Colocated · draft none (SLA FAIL)");
  });
});
