export type AgentNode = {
  id: string;
  role: string;
  reasoning_mode: string;
  status: string;
  gate_type: string;
  gate_log: string;
  retries: number;
  output_json?: Record<string, any>;
};

export type FlywheelAlert = {
  role: string;
  gate_type: string;
  reason: string;
  decision_run_id?: string | null;
};

export type WatchlistAudit = {
  watchlist_count: number;
  watchlist_signal_ids: string[];
  fabric_ms_saved: number;
};

export type RunEvent = {
  event_type?: string;
  job_attempt?: number;
  recovered_from_attempt?: number;
  run_status?: string;
};

export type LiveRunEvent = RunEvent & {
  status?: string;
  node_id?: string;
  tokens_used?: number;
  fabric_ms_saved?: number;
  retries?: number;
  gate_log?: string;
  role?: string;
  gate_type?: string;
  reason?: string;
  decision_run_id?: string | null;
  watchlist_count?: number;
  watchlist_signal_ids?: string[];
};

export type LedgerEvent = {
  sequence: number;
  event_json: RunEvent;
  previous_sha256: string;
  event_sha256: string;
  created_at: string;
};

export type AgentJob = {
  status: string;
  attempts: number;
  context_sha256: string;
  max_run_wall_time_seconds: number;
  active_wall_time_seconds: number;
  remaining_wall_time_seconds: number;
  wall_time_budget_exhausted: boolean;
};

export type PlatformContractEntry = {
  id: string;
  contract_type: string;
  contract: Record<string, any>;
};

export type Run = {
  id: string;
  blueprint_id: string;
  status: string;
  created_by?: string | null;
  can_cancel?: boolean;
  cancellation_requested?: boolean;
  cancellation_requested_at?: string | null;
  cancellation_requested_by?: string | null;
  nodes: AgentNode[];
  tokens_saved_by_routing: number;
  total_tokens_used: number;
  fabric_ms_saved?: number;
  flywheel_alerts?: FlywheelAlert[];
  watchlist_audits?: WatchlistAudit[];
  events?: RunEvent[];
  event_ledger?: LedgerEvent[];
  platform_contracts?: PlatformContractEntry[];
  plan_review_decision?: Record<string, any> | null;
  agent_job?: AgentJob | null;
};

export type Plan = {
  id: string;
  nodes: { id: string; gate_type: string; reasoning_mode: string }[];
};

export type AtlasTheme = {
  id: string;
  repo_id: string;
  title: string;
};

export type EvidenceBundle = {
  id: string;
  sources: { source_ref: string; sha256: string; revision: string; revision_kind: string }[];
  claims: {
    text: string;
    disproof_test: string;
    review_status: string;
    claims_allowed: boolean;
  }[];
};

export type FabricParams = {
  fromFabric: boolean;
  batch_size: number;
  seq_len: number;
  kv_compression: string;
  precision: string;
  disaggregate: boolean;
  eagle3_enabled: boolean;
  output_tokens: number;
  ttft_sla_ms: number;
  tpot_sla_ms: number;
  rl_rollout_fraction: number;
  reward_noise: number;
};

export type FeedbackProposal = {
  id: string;
  proposal_sha256: string;
};

export type TaskProgressSummary = {
  total: number;
  passed: number;
  active: number;
  escalated: number;
  pending: number;
  percentComplete: number;
};

export const DEFAULT_BLUEPRINT_ID = "research-paper-to-mml";
export const ROOFLINE_PLAN_REVIEW_BLUEPRINT = "roofline-plan-review";
export const LOCAL_KPI_FOLLOWUP_BLUEPRINT = "local-kpi-followup";

export const DEFAULT_GATE_RATIONALE =
  "The pinned source digests and five-sample local budget are suitable for a future operator-reviewed measurement.";

export const DEFAULT_FABRIC_PARAMS: FabricParams = {
  fromFabric: false,
  batch_size: 8,
  seq_len: 2048,
  kv_compression: "gqa",
  precision: "bf16",
  disaggregate: true,
  eagle3_enabled: true,
  output_tokens: 128,
  ttft_sla_ms: 3000,
  tpot_sla_ms: 50,
  rl_rollout_fraction: 0.25,
  reward_noise: 0,
};

export const NODE_STATUS_PALETTE: Record<string, string> = {
  passed: "#7bdfba",
  pending: "#8190a4",
  running: "#85cafa",
  verifying: "#d1b5fd",
  retrying: "#edbd79",
  escalated: "#fb9a98",
};

export const ACTIVE_RUN_STATUSES: ReadonlySet<string> = new Set([
  "running",
  "queued",
]);

export const TERMINAL_RUN_STATUSES: ReadonlySet<string> = new Set([
  "completed",
  "failed",
  "escalated",
  "cancelled",
  "canceled",
  "timed_out",
  "rejected",
  "interrupted",
]);

export function formatWordLabel(value: string): string {
  return value.replaceAll("_", " ");
}

export function getNodeStatusColor(status: string): string {
  return NODE_STATUS_PALETTE[status] || NODE_STATUS_PALETTE.pending;
}

export function isActiveRunStatus(status: string | null | undefined): boolean {
  if (!status) return false;
  return ACTIVE_RUN_STATUSES.has(status);
}

export function isTerminalRunStatus(status: string | null | undefined): boolean {
  if (!status) return false;
  return !ACTIVE_RUN_STATUSES.has(status);
}

export function shouldClearCancelConfirm(
  run: Pick<Run, "status" | "cancellation_requested">,
): boolean {
  return Boolean(run.cancellation_requested || run.status !== "running");
}

export function canRequestCancellation(
  run: Pick<Run, "status" | "can_cancel" | "cancellation_requested"> | undefined,
): boolean {
  return Boolean(
    run && run.status === "running" && run.can_cancel && !run.cancellation_requested,
  );
}

export function resolveRunNodes(
  run: Run | undefined,
  blueprint: Plan | undefined,
): AgentNode[] {
  if (run?.nodes) return run.nodes;
  if (!blueprint?.nodes) return [];
  return blueprint.nodes.map((n) => ({
    ...n,
    role: n.id,
    status: "pending",
    gate_log: "",
    retries: 0,
  }));
}

export function selectFocusedNode(
  nodes: AgentNode[],
  focusId: string,
): AgentNode | undefined {
  return (
    nodes.find((n) => n.id === focusId) ||
    nodes.find((n) => n.status === "verifying") ||
    nodes[0]
  );
}

export function findPendingHumanGate(nodes: AgentNode[]): AgentNode | undefined {
  return nodes.find((n) => n.gate_type === "human" && n.status === "verifying");
}

export function computeRoutingSavingsPercent(
  run: Pick<Run, "tokens_saved_by_routing" | "total_tokens_used"> | undefined,
): number {
  if (!run) return 0;
  return (
    (100 * run.tokens_saved_by_routing) /
    Math.max(1, run.tokens_saved_by_routing + run.total_tokens_used)
  );
}

export function summarizeTaskProgress(nodes: AgentNode[]): TaskProgressSummary {
  const total = nodes.length;
  let passed = 0;
  let active = 0;
  let escalated = 0;
  let pending = 0;
  for (const node of nodes) {
    if (node.status === "passed") passed += 1;
    else if (
      node.status === "running" ||
      node.status === "verifying" ||
      node.status === "retrying"
    ) {
      active += 1;
    } else if (node.status === "escalated") {
      escalated += 1;
    } else {
      pending += 1;
    }
  }
  const percentComplete = total === 0 ? 0 : Math.round((passed / total) * 100);
  return { total, passed, active, escalated, pending, percentComplete };
}

export function applyLiveRunEvent(
  old: Run | undefined,
  msg: LiveRunEvent,
): Run | undefined {
  if (!old) return old;
  return {
    ...old,
    total_tokens_used: msg.tokens_used ?? old.total_tokens_used,
    fabric_ms_saved:
      msg.status === "passed" && msg.fabric_ms_saved
        ? Number(((old.fabric_ms_saved || 0) + msg.fabric_ms_saved).toFixed(2))
        : old.fabric_ms_saved,
    flywheel_alerts:
      msg.event_type === "flywheel_alert" && msg.role && msg.gate_type && msg.reason
        ? [
            ...(old.flywheel_alerts || []),
            {
              role: msg.role,
              gate_type: msg.gate_type,
              reason: msg.reason,
              decision_run_id: msg.decision_run_id,
            },
          ]
        : old.flywheel_alerts,
    watchlist_audits:
      msg.event_type === "watchlist_audit" &&
      msg.watchlist_count !== undefined &&
      msg.watchlist_signal_ids &&
      msg.fabric_ms_saved !== undefined
        ? [
            ...(old.watchlist_audits || []),
            {
              watchlist_count: msg.watchlist_count,
              watchlist_signal_ids: msg.watchlist_signal_ids,
              fabric_ms_saved: msg.fabric_ms_saved,
            },
          ]
        : old.watchlist_audits,
    nodes: msg.node_id
      ? old.nodes.map((n) =>
          n.id === msg.node_id
            ? {
                ...n,
                status: msg.status ?? n.status,
                retries: msg.retries ?? n.retries,
                gate_log: msg.gate_log ? n.gate_log + "\n" + msg.gate_log : n.gate_log,
              }
            : n,
        )
      : old.nodes,
  };
}

export function parseFabricParamsFromSearch(search: string): {
  runId: string | null;
  blueprintId: string | null;
  fabricParams: FabricParams | null;
} {
  const sp = new URLSearchParams(search);
  const runId = sp.get("run");
  const blueprintId = sp.get("blueprint");
  const hasFabricQuery = sp.has("batch_size") || sp.has("seq_len") || sp.has("kv");
  if (!hasFabricQuery) {
    return { runId, blueprintId, fabricParams: null };
  }
  return {
    runId,
    blueprintId,
    fabricParams: {
      fromFabric: true,
      batch_size: Number(sp.get("batch_size")) || 8,
      seq_len: Number(sp.get("seq_len")) || 2048,
      kv_compression: sp.get("kv") || "gqa",
      precision: sp.get("precision") || "bf16",
      disaggregate: sp.get("disaggregate") !== "false",
      eagle3_enabled: sp.get("eagle3") !== "false",
      output_tokens: Number(sp.get("output_tokens")) || 128,
      ttft_sla_ms: Number(sp.get("ttft_sla_ms")) || 3000,
      tpot_sla_ms: Number(sp.get("tpot_sla_ms")) || 50,
      rl_rollout_fraction: Number(sp.get("rl_rollout_fraction")) || 0.25,
      reward_noise: Number(sp.get("reward_noise")) || 0,
    },
  };
}

export function buildPlanReviewLaunchBody(
  plan: string,
  inputContractJson: string,
  atlasEvidence: EvidenceBundle | undefined,
): Record<string, unknown> {
  const parsed: unknown = JSON.parse(inputContractJson);
  if (
    !parsed ||
    typeof parsed !== "object" ||
    Array.isArray(parsed) ||
    !("mission_spec" in parsed) ||
    !("plan_bundle" in parsed) ||
    !("evidence_bundles" in parsed) ||
    !Array.isArray(parsed.evidence_bundles)
  ) {
    throw Error("Provide a MissionSpec, PlanBundle, and EvidenceBundle list.");
  }
  const contract = parsed as Record<string, unknown>;
  const evidenceBundles = contract.evidence_bundles as EvidenceBundle[];
  if (!atlasEvidence) {
    throw Error("Select a source-pinned Atlas evidence bundle first.");
  }
  if (!evidenceBundles.some((bundle) => bundle.id === atlasEvidence.id)) {
    throw Error("The contract must reference the selected Atlas evidence bundle ID.");
  }
  const mission = contract.mission_spec as Record<string, unknown>;
  if (
    !Array.isArray(mission.evidence_bundle_refs) ||
    !mission.evidence_bundle_refs.includes(atlasEvidence.id)
  ) {
    throw Error("MissionSpec evidence_bundle_refs must include the selected Atlas bundle.");
  }
  return {
    blueprint_id: plan,
    input_contract: {
      ...contract,
      evidence_bundles: evidenceBundles.every(
        (bundle) => "sources" in bundle && "claims" in bundle,
      )
        ? evidenceBundles
        : [atlasEvidence],
    },
  };
}

export function encodeUtf8Base64Url(raw: string): string {
  const bytes = new TextEncoder().encode(raw);
  let binary = "";
  for (let i = 0; i < bytes.length; i += 1) {
    binary += String.fromCharCode(bytes[i]);
  }
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

export function buildRooflineHandoffUrl(
  atlasEvidence: EvidenceBundle,
  inputContractJson: string,
  originOverride?: string,
): string {
  const origin = (originOverride || "http://127.0.0.1:8090").replace(/\/$/, "");
  let missionSpec: Record<string, unknown> = {
    contract_type: "MissionSpec",
    contract_version: "1.0.0",
    id: `mission:atlas-${atlasEvidence.id.replace(/[^a-zA-Z0-9_-]/g, "-")}`,
    title: `RooflineOS handoff from ${atlasEvidence.id}`,
    evidence_bundle_refs: [atlasEvidence.id],
    risk_class: "analysis",
  };
  try {
    const parsed = JSON.parse(inputContractJson);
    if (parsed && typeof parsed === "object" && "mission_spec" in parsed) {
      missionSpec = parsed.mission_spec as Record<string, unknown>;
    }
  } catch {
    // Use minimal source-bound MissionSpec shell when textarea is empty or invalid JSON
  }
  const raw = JSON.stringify({
    mission_spec: missionSpec,
    evidence_bundles: [atlasEvidence],
  });
  const b64 = typeof btoa === "function" ? encodeUtf8Base64Url(raw) : "";
  return `${origin}/?handoff_b64=${encodeURIComponent(b64)}`;
}

export function extractRunContracts(run: Run | undefined) {
  const importedPlan = run?.nodes.find((node) => node.role === "import_plan")?.output_json
    ?.plan_bundle;
  const planCandidates = importedPlan?.candidates || [];
  const simulation = run?.platform_contracts?.find(
    (item) =>
      item.contract_type === "ExperimentRun" &&
      item.contract.id?.startsWith("agentos:local-simulation:"),
  )?.contract;
  const localBenchmark = run?.platform_contracts?.find(
    (item) => item.contract_type === "LocalBenchmarkRun",
  )?.contract;
  const localKpiWorkPlan = run?.platform_contracts?.find(
    (item) => item.contract_type === "AgentLocalKpiFollowupWorkPlan",
  )?.contract;
  const localKpiWorkPlanReview = run?.platform_contracts?.find(
    (item) => item.contract_type === "AgentLocalKpiFollowupPlanReview",
  )?.contract;
  return {
    importedPlan,
    planCandidates,
    simulation,
    localBenchmark,
    localKpiWorkPlan,
    localKpiWorkPlanReview,
  };
}

export function formatLedgerEventSummary(event: RunEvent): string {
  let text = event.event_type ? formatWordLabel(event.event_type) : "Legacy event";
  if (event.job_attempt !== undefined) {
    text += ` · attempt ${event.job_attempt}`;
  }
  if (event.recovered_from_attempt !== undefined) {
    text += ` · recovered after attempt ${event.recovered_from_attempt}`;
  }
  if (event.run_status) {
    text += ` · run ${formatWordLabel(event.run_status)}`;
  }
  return text;
}

export function formatLedgerEventMetadata(
  entry: Pick<LedgerEvent, "created_at" | "sequence" | "event_sha256" | "previous_sha256">,
): string {
  return `Recorded ${entry.created_at} · ledger sequence ${entry.sequence} · event fingerprint ${entry.event_sha256} · previous fingerprint ${entry.previous_sha256}`;
}

export function formatWorkerBudgetSummary(job: AgentJob): string {
  return (
    `Active worker budget · ${job.max_run_wall_time_seconds}s total · ` +
    `${job.active_wall_time_seconds.toFixed(2)}s used · ` +
    `${job.remaining_wall_time_seconds.toFixed(2)}s remaining` +
    (job.wall_time_budget_exhausted ? " · exhausted and escalated" : "")
  );
}

export function formatFabricPolicySummary(params: FabricParams): string {
  return (
    `Fabric policy (simulated) · batch ${params.batch_size} · seq ${params.seq_len} · ` +
    `${params.kv_compression.toUpperCase()} · ${params.precision.toUpperCase()} · ` +
    `${params.disaggregate ? "DistServe" : "Colocated"} · TTFT ≤ ${params.ttft_sla_ms} ms`
  );
}

export function formatFeedbackSubmissionError(
  error: unknown,
  status?: number,
): string {
  if (status === 401) {
    return "This signed proposer identity is invalid or expired. Connect a current operator or agent service identity.";
  }
  if (status === 403) {
    return "This identity cannot submit Atlas proposals. It needs the operator or agent_service role and atlas:feedback:propose permission.";
  }
  return error instanceof Error ? error.message : String(error);
}
