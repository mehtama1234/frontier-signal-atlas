export type KvCompression = "mha" | "gqa" | "mla";
export type PrecisionMode = "bf16" | "fp8";
export type DraftModel = "0.5B" | "1.5B";

export type Roof = {
  arithmetic_intensity: number;
  ridge_point: number;
  regime: string;
  ttft_ms: number;
  tpot_ms: number;
  tokens_per_sec: number;
  kv_gb_per_step: number;
  eagle3_active: boolean;
  peak_tflops: number;
  bandwidth_tb_s: number;
};

export type CurvePoint = {
  d: number;
  gold: number;
  proxy: number;
};

export type Curve = {
  points: CurvePoint[];
  peak_d: number;
  trigger_stop_d: number | null;
  status: string;
};

export type SpecSim = {
  simulation_mode: string;
  hardware_execution: boolean;
  draft_model: DraftModel;
  target_model: "7B";
  draft_k: number;
  acceptance_alpha: number;
  prompt_tokens: number;
  output_tokens: number;
  kv_prefix_share: number;
  precision: string;
  expected_tokens_per_step: number;
  speculative_rounds: number;
  baseline_total_ms: number;
  speculative_prefill_ms: number;
  speculative_decode_ms: number;
  speculative_total_ms: number;
  total_speedup: number;
  decode_speedup: number;
  effective_tokens_per_sec: number;
  regime: string;
};

export type PlanCandidate = {
  precision: string;
  kv_compression: string;
  disaggregate: boolean;
  draft_model: string;
  kl_beta: number;
  kl_safe_max_d: number;
  regime: string;
  ttft_ms: number;
  tpot_ms: number;
  total_ms: number;
  tokens_per_sec: number;
  kv_gb_per_step: number;
  decode_speedup: number;
  expected_tokens_per_step: number;
  sla_met: boolean;
};

export type AgentOsPlanningContext = {
  purpose: string;
  enforceable: false;
  throughput_tokens_per_second_estimate: number;
  rollout_throughput_tokens_per_second_estimate: number;
  rollout_fraction: number;
  recommended_draft_model: string;
  kl_safe_max_d: number;
  ttft_sla_ms: number;
  tpot_sla_ms: number;
  kv_gb_per_step: number;
  not_a_budget_for: string[];
};

export type ClusterPlan = {
  recommended: PlanCandidate;
  sla_met: boolean;
  pareto_frontier: PlanCandidate[];
  total_candidates_evaluated: number;
  sla_passing_count: number;
  kl_safe_max_d: number;
  agent_os_planning_context: AgentOsPlanningContext;
};

export type FabricLineageStage = {
  stage: string;
  label: string;
  href?: string;
  status?: string;
};

export type FabricLineageDetail = {
  title: string;
  evidenceClass: "simulated_planning_only";
  payload: AgentOsPlanningContext;
  chain: FabricLineageStage[];
};

export type AgentOsHandoffParams = {
  batchSize: number;
  seqLen: number;
  kv: string;
  precision: string;
  disaggregate: boolean;
  eagle3: boolean;
  outputTokens: number;
  ttftSlaMs: number;
  tpotSlaMs: number;
  rlRolloutFraction: number;
  rewardNoise: number;
};

export const KV_CACHE_OPTIONS: readonly KvCompression[] = ["mha", "gqa", "mla"];
export const PRECISION_OPTIONS: readonly PrecisionMode[] = ["bf16", "fp8"];
export const DRAFT_MODEL_OPTIONS: readonly DraftModel[] = ["0.5B", "1.5B"];
export const ROOFLINE_GRID_TFLOPS = [0.001, 0.1, 10, 1000] as const;
export const ROOFLINE_X_TICKS = [0.001, 1, 100, 10000] as const;
export const KL_STEPS_COUNT = 61;

export const FABRIC_DEFAULTS = {
  batch: 8,
  seq: 2048,
  kv: "gqa" as KvCompression,
  prec: "bf16" as PrecisionMode,
  dis: true,
  eagle: true,
  beta: 0.55,
  distance: 6,
  noise: 0,
  draftModel: "0.5B" as DraftModel,
  draftK: 4,
  acceptanceRate: 0.7,
  promptTokens: 508,
  outputTokens: 128,
  kvPrefixShare: 0.5,
  ttftSlaMs: 3000,
  tpotSlaMs: 50,
  rlRolloutFraction: 0.25,
} as const;

export function buildKlSteps(distance: number, count = KL_STEPS_COUNT): number[] {
  if (count <= 1) return [0];
  const intervals = count - 1;
  return Array.from({ length: count }, (_, i) => (distance * i) / intervals);
}

export function getComparisonDraftModel(draftModel: DraftModel): DraftModel {
  return draftModel === "0.5B" ? "1.5B" : "0.5B";
}

export function buildRooflinePayload(params: {
  batch: number;
  seq: number;
  kv: string;
  prec: string;
  dis: boolean;
  eagle: boolean;
}) {
  return {
    batch_size: params.batch,
    seq_len: params.seq,
    kv_compression: params.kv,
    precision: params.prec,
    disaggregate: params.dis,
    eagle3_enabled: params.eagle,
  };
}

export function buildKlGuardPayload(params: {
  beta: number;
  distance: number;
  noise: number;
}) {
  return {
    beta: params.beta,
    kl_steps: buildKlSteps(params.distance),
    reward_noise: params.noise,
  };
}

export function buildSpeculativePayload(params: {
  draftModel: DraftModel;
  draftK: number;
  acceptanceRate: number;
  promptTokens: number;
  outputTokens: number;
  kvPrefixShare: number;
}) {
  return {
    draft_model: params.draftModel,
    target_model: "7B" as const,
    draft_k: params.draftK,
    acceptance_alpha: params.acceptanceRate,
    prompt_tokens: params.promptTokens,
    output_tokens: params.outputTokens,
    kv_prefix_share: params.kvPrefixShare,
  };
}

export function buildClusterPlanPayload(params: {
  seq: number;
  batch: number;
  outputTokens: number;
  ttftSlaMs: number;
  tpotSlaMs: number;
  rlRolloutFraction: number;
  noise: number;
}) {
  return {
    seq_len: params.seq,
    batch_size: params.batch,
    output_tokens: params.outputTokens,
    ttft_sla_ms: params.ttftSlaMs,
    tpot_sla_ms: params.tpotSlaMs,
    rl_rollout_fraction: params.rlRolloutFraction,
    reward_noise: params.noise,
  };
}

export function paretoKey(c: Pick<PlanCandidate, "precision" | "kv_compression" | "disaggregate" | "draft_model">): string {
  return `${c.precision}-${c.kv_compression}-${c.disaggregate}-${c.draft_model}`;
}

export function resolveActivePareto(
  frontier: PlanCandidate[],
  selected: PlanCandidate | null
): PlanCandidate | null {
  if (!selected) return null;
  const targetKey = paretoKey(selected);
  return frontier.find((row) => paretoKey(row) === targetKey) ?? null;
}

export function toggleParetoCandidate(
  current: PlanCandidate | null,
  candidate: PlanCandidate
): PlanCandidate | null {
  return current && paretoKey(current) === paretoKey(candidate) ? null : candidate;
}

export function resolveHandoffPolicy(
  activePareto: PlanCandidate | null,
  fallback: { precision: string; kv: string; disaggregate: boolean; eagle3: boolean }
) {
  if (!activePareto) {
    return { ...fallback };
  }
  return {
    precision: activePareto.precision,
    kv: activePareto.kv_compression,
    disaggregate: activePareto.disaggregate,
    eagle3: activePareto.draft_model !== "none",
  };
}

export function buildAgentOsHandoffHref(params: AgentOsHandoffParams): string {
  return (
    `/agents?blueprint=roofline-plan-review` +
    `&batch_size=${params.batchSize}` +
    `&seq_len=${params.seqLen}` +
    `&kv=${encodeURIComponent(params.kv)}` +
    `&precision=${encodeURIComponent(params.precision)}` +
    `&disaggregate=${params.disaggregate}` +
    `&eagle3=${params.eagle3}` +
    `&output_tokens=${params.outputTokens}` +
    `&ttft_sla_ms=${params.ttftSlaMs}` +
    `&tpot_sla_ms=${params.tpotSlaMs}` +
    `&rl_rollout_fraction=${params.rlRolloutFraction}` +
    `&reward_noise=${params.rewardNoise}`
  );
}

export function buildFabricLineageDetail(params: {
  plan: ClusterPlan;
  activePareto: PlanCandidate | null;
  handoff: AgentOsHandoffParams;
}): FabricLineageDetail {
  const { plan, activePareto, handoff } = params;
  const target = activePareto ?? plan.recommended;
  const href = buildAgentOsHandoffHref(handoff);
  return {
    title: `Simulated Fabric Plan (${target.precision.toUpperCase()} · ${target.kv_compression.toUpperCase()})`,
    evidenceClass: "simulated_planning_only",
    payload: plan.agent_os_planning_context,
    chain: [
      {
        stage: "Workload & SLA Inputs",
        label: `Batch ${handoff.batchSize}, seq ${handoff.seqLen}, output ${handoff.outputTokens}, TTFT ≤ ${handoff.ttftSlaMs} ms, TPOT ≤ ${handoff.tpotSlaMs} ms`,
      },
      {
        stage: "Hardware Speed Ceiling & Speculative Model",
        label: `Precision ${target.precision.toUpperCase()}, KV ${target.kv_compression.toUpperCase()}, ${target.disaggregate ? "DistServe disaggregated" : "Colocated"}, draft ${target.draft_model}`,
      },
      {
        stage: "KL Guardrail",
        label: `KL safe max d = ${plan.kl_safe_max_d.toFixed(2)}, RL rollout fraction = ${handoff.rlRolloutFraction}`,
      },
      {
        stage: "Pareto Candidate",
        label: `${target.total_ms.toFixed(1)} ms total, ${target.tokens_per_sec.toFixed(1)} tok/s, ${target.kv_gb_per_step.toFixed(2)} GB/step`,
        status: target.sla_met ? "SLA PASS" : "SLA FAIL",
      },
      {
        stage: "AgentOS Planning Handoff",
        label: `blueprint=roofline-plan-review (precision=${handoff.precision}, kv=${handoff.kv}, disaggregate=${handoff.disaggregate}, eagle3=${handoff.eagle3})`,
        href,
        status: "non-enforceable",
      },
    ],
  };
}

export function rooflineX(n: number): number {
  return 47 + 65 * (Math.log10(n) + 3);
}

export function rooflineY(n: number): number {
  return 180 - 25 * (Math.log10(n) + 3);
}

export function computeRooflineAchievedTflops(r: Pick<Roof, "arithmetic_intensity" | "peak_tflops" | "bandwidth_tb_s">): number {
  return Math.min(r.peak_tflops, r.arithmetic_intensity * r.bandwidth_tb_s);
}

export function computeKlPlotBounds(points: CurvePoint[]) {
  const first = points[0];
  const last = points[points.length - 1];
  const max = last.d;
  const lo = Math.min(0, ...points.map((p) => p.gold));
  const hi = Math.max(1, max);
  const x = (n: number) => 40 + (420 * n) / max;
  const y = (n: number) => 160 - (140 * (n - lo)) / (hi - lo);
  return { first, last, max, lo, hi, x, y };
}

export function computeParetoScales(frontier: PlanCandidate[]) {
  const minMs = Math.min(...frontier.map((c) => c.total_ms));
  const maxMs = Math.max(...frontier.map((c) => c.total_ms));
  const spanMs = maxMs - minMs || Math.max(1, minMs * 0.1);
  const minTok = Math.min(...frontier.map((c) => c.tokens_per_sec));
  const maxTok = Math.max(...frontier.map((c) => c.tokens_per_sec));
  const spanTok = maxTok - minTok || Math.max(1, minTok * 0.1);
  const minKv = Math.min(...frontier.map((c) => c.kv_gb_per_step));
  const maxKv = Math.max(...frontier.map((c) => c.kv_gb_per_step));
  const spanKv = maxKv - minKv || 1;
  const x = (ms: number) => 56 + ((ms - minMs) / spanMs) * 434;
  const y = (tok: number) => 172 - ((tok - minTok) / spanTok) * 140;
  const r = (kvGb: number) => 5 + ((kvGb - minKv) / spanKv) * 8;
  const sorted = [...frontier].sort((a, b) => a.total_ms - b.total_ms);
  const passCount = frontier.filter((c) => c.sla_met).length;
  const failCount = frontier.length - passCount;
  return {
    minMs,
    maxMs,
    spanMs,
    minTok,
    maxTok,
    spanTok,
    minKv,
    maxKv,
    spanKv,
    x,
    y,
    r,
    sorted,
    passCount,
    failCount,
  };
}

export function formatSpeculativeComparison(
  draftModel: DraftModel,
  sp: SpecSim | undefined,
  spAlt: SpecSim | undefined
): string {
  if (!sp || !spAlt) {
    return "Repeatable v3-calibrated speculative word-by-word writing simulator";
  }
  return `${draftModel}→7B: ${sp.total_speedup.toFixed(2)}× (${sp.speculative_total_ms.toFixed(1)} ms) vs ${spAlt.draft_model}→7B: ${spAlt.total_speedup.toFixed(2)}× (${spAlt.speculative_total_ms.toFixed(1)} ms) · baseline 7B: ${sp.baseline_total_ms.toFixed(1)} ms · repeatable v3-calibrated`;
}

export function formatParetoSelectionSummary(candidate: PlanCandidate): string {
  return `Selected Pareto policy: ${candidate.precision.toUpperCase()} · ${candidate.kv_compression.toUpperCase()} · ${candidate.disaggregate ? "DistServe" : "Colocated"} · draft ${candidate.draft_model} (${candidate.sla_met ? "SLA PASS" : "SLA FAIL"})`;
}
