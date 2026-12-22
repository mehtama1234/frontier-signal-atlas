export type Summary = {
  as_of: string;
  evidence_class: string;
  can_manage_lab_queue: boolean;
  agent_jobs: {
    queued: number;
    running: number;
    failed: number;
    expired_leases: number;
    expired_lease_recovery_queue: {
      run_id: string;
      run_name: string | null;
      created_by: string | null;
      attempts: number;
      expired_for_seconds: number;
      latest_event_type: string | null;
      latest_event_sequence: number | null;
      latest_event_sha256: string | null;
    }[];
    expired_lease_recovery_queue_truncated: boolean;
    oldest_queued_age_seconds: number;
    run_statuses: Record<string, number>;
    verifier_failures: number;
    budget_exhaustions: number;
    provider_attempts_reserved: number;
    provider_results_returned: number;
    provider_results_raised: number;
    tenant_concurrency_limit: number | null;
    tenant_concurrency_limit_effective: number | null;
    tenant_concurrency_scope: "postgresql_database" | "current_process" | "disabled";
  };
  lab_worker: {
    status: "healthy" | "unavailable" | "misconfigured" | "not_configured";
    admission: "available" | "busy" | "unknown";
    active_executions: number | null;
    concurrency_limit: number | null;
    capacity_scope: string;
    capacity_note: string;
    health_checked_at: string;
    attempts_in_snapshot: number;
    attempt_counts: Record<string, number>;
    queue: {
      queued: number;
      running: number;
      execution_limit: number;
      drain_mode: "serving" | "draining" | "unknown";
      drain_requested_at: string | null;
      drain_requested_by: string | null;
      drained: boolean;
      active_slots: {
        execution_id: string;
        lab_id: string;
        attempt: number;
        lease_expires_at: string;
        lease_seconds_remaining: number;
      }[];
      recovery_items: {
        execution_id: string;
        lab_id: string;
        attempts: number;
        failure_class: string | null;
        decision: string;
        reason: string | null;
        available_in_seconds: number | null;
        replay_of_execution_id: string | null;
        replay_available: boolean;
      }[];
      replay_disposition_items: {
        source_execution_id: string;
        lab_id: string;
        source_status: string;
        replay_execution_id: string | null;
        replay_status: string | null;
        decision_status:
          | "awaiting_replay"
          | "awaiting_replay_completion"
          | "awaiting_disposition"
          | "recorded";
        outcome: string | null;
        rationale: string | null;
        recorded_by: string | null;
        recorded_at: string | null;
        source_metrics_sha256: string | null;
        replay_metrics_sha256: string | null;
        review_href: string;
      }[];
      oldest_queued_age_seconds: number;
      oldest_queued: {
        execution_id: string;
        lab_id: string;
        created_at: string;
        age_seconds: number;
        attempts: number;
        available_in_seconds: number;
      } | null;
      dispatch_policy: string;
    };
    recent_attention: {
      execution_id: string;
      lab_id: string;
      status: string;
      updated_at: string;
      reason: string | null;
    }[];
  };
  publication: {
    tenant_watchlist_proposals: number;
    proposals_without_delivery_report: number;
    publisher_failures: number;
    publisher_successes: number;
    ci_failures: number;
    ci_pending: number;
    ci_successes: number;
    publisher_result_source: string;
    authenticated_ci_event_count: number;
    event_integrity_failures: number;
    shared_review_ledger_proposals_created_by_principal: number;
    shared_review_ledger_proposals_without_tenant_delivery_report: number;
    shared_review_ledger_publisher_failures: number;
    shared_review_ledger_publisher_successes: number;
    shared_review_ledger_ci_failures: number;
    shared_review_ledger_ci_pending: number;
    shared_review_ledger_ci_successes: number;
    shared_review_ledger_event_integrity_failures: number;
  };
  evidence: {
    tenant_candidate_observations: number;
    observations_with_source_and_evidence: number;
    observations_with_run_or_hardware_link: number;
    latest_observation_or_run_at: string | null;
    latest_activity_age_seconds: number | null;
    latest_publication_event_at: string | null;
  };
  limits: string[];
};

export type LabAuditPacket = {
  id: string;
  created_at: string;
  uploaded_by: string;
  can_review: boolean;
  archive_sha256: string;
  payload_sha256: string;
  manifest_sha256: string;
  report_sha256: string;
  evidence_class: string;
  entry_count: number;
  truncated: boolean;
  report: { valid: boolean; evidence_class: string; errors: string[] };
  latest_review: { reviewer: string; decision: string; rationale: string; created_at: string } | null;
  review_history: { id: string; reviewer: string; decision: string; rationale: string; created_at: string }[];
  linked_dispositions: {
    link_id: string;
    source_execution_id: string;
    replay_execution_id: string;
    disposition_id: string;
    outcome: string | null;
    link_sha256: string;
    disposition_sha256: string;
    review_decision_sha256: string;
    integrity_valid: boolean;
  }[];
  limits: string[];
};

export type LocalKpiRule = {
  id: string;
  authored_by: string;
  review_status: string;
  rule_sha256: string;
  rule: {
    name: string;
    target_max_ms: number;
    breach_above_ms: number;
    rationale: string;
    interpretation_policy?: {
      policy_id: string;
      policy_version: string;
      measurement_statistic: string;
      equality_rule: string;
    };
    interpretation_policy_sha256?: string;
  };
  review: { reviewer: string; rationale: string; decision: string } | null;
};

export type LocalKpiOutcome = {
  id: string;
  state: string;
  value: number;
  unit: string;
  follow_up_state: string;
  review_status: string;
  benchmark_ref: string;
  outcome_sha256: string;
  lab_provenance_links?: {
    id: string;
    packet_id: string;
    packet_sha256: string;
    report_sha256: string;
    packet_review_sha256: string;
    outcome_review_sha256: string;
    link_sha256: string;
    integrity_valid: boolean;
    lab_evidence_class: string;
    kpi_evidence_class: string;
  }[];
  source_agentos_run: {
    id: string;
    status: string;
    created_by: string | null;
    event_count: number;
    latest_event_type: string | null;
    latest_event_sequence: number | null;
    latest_event_sha256: string | null;
  } | null;
  interpretation_policy_version?: string;
  interpretation_policy_sha256?: string;
  repeat_followup_measurement: boolean;
  repeat_measurement_contract_type: string | null;
  repeat_measurement_plan_ref: string | null;
  follow_up_resolution: {
    id: string;
    resolution: string;
    outcome_review_id: string;
    reviewer_id: string;
    review_decision: string;
    preceding_proposal_ref: string;
    preceding_proposal_sha256: string;
    repeat_measurement_ref: string;
    repeat_measurement_sha256: string;
    repeat_benchmark_ref: string;
    repeat_benchmark_sha256: string;
    continuation_proposal_ref: string | null;
    evidence_class: string;
    claims_allowed: boolean;
  } | null;
  follow_up_resolution_agentos_run: {
    id: string;
    status: string;
    created_by: string | null;
    event_count: number;
    latest_event_type: string | null;
    latest_event_sequence: number | null;
    latest_event_sha256: string | null;
  } | null;
  reopened_by: {
    id: string;
    trigger_outcome_ref: string;
    trigger_outcome_sha256: string;
    reviewer_id: string;
    follow_up_proposal_ref: string;
    follow_up_proposal_sha256: string;
  } | null;
  review: { reviewer: string; rationale: string; decision: string } | null;
};

export type LocalKpiFollowup = {
  id: string;
  state: string;
  objective: string;
  outcome_ref: string;
  outcome_sha256: string;
  proposed_steps: string[];
  authored_by: string;
  sha256: string;
  review: { reviewer_id: string; rationale: string; decision: string } | null;
  agentos_run: {
    id: string;
    status: string;
    work_plan_sha256: string | null;
    human_gate_status: string | null;
    plan_review: { decision: string } | null;
  } | null;
  measurement_authorization: { reviewer_id: string } | null;
  measurement: {
    measured_median_ms: number;
    baseline_median_ms: number;
    median_delta_ms: number;
    change_from_baseline: string;
    measured_sample_range_ms: [number, number];
    comparison: string;
  } | null;
  reopening: {
    id: string;
    resolved_outcome_ref: string;
    resolution_ref: string;
    trigger_outcome_ref: string;
    reviewer_id: string;
  } | null;
  replan_decision: {
    decision: string;
    comparison: string;
    rationale: string;
    reviewer_id: string;
    replan_allowed: boolean;
  } | null;
  replan_decision_authenticated_reviewer_id: string | null;
  replan_fabric_plan: {
    id: string;
    candidates: {
      candidate_id: string;
      assumptions: string[];
      metrics: { metric: string; value: number; evidence_class: string }[];
    }[];
  } | null;
  replan_fabric_plan_sha256: string | null;
  replan_fabric_plan_review: {
    decision: string;
    rationale: string;
    reviewer_id: string;
    local_simulation_authorized: false;
  } | null;
  replan_fabric_plan_review_authenticated_reviewer_id: string | null;
  replan_simulation_authorization: {
    id: string;
    selected_candidate_id: string;
    reviewer_id: string;
    local_simulation_authorized: true;
  } | null;
  replan_simulation_authorization_authenticated_reviewer_id: string | null;
  replan_experiment: {
    id: string;
    status: string;
    environment: { mode: string };
    observations: { metric: string; value: number; evidence_class: string }[];
    artifacts: { artifact_id: string; sha256: string }[];
  } | null;
  replan_measurement_authorization: { reviewer_id: string } | null;
  replan_measurement_authorization_authenticated_reviewer_id: string | null;
  replan_benchmark: {
    id: string;
    benchmark: {
      median_ms: number;
      minimum_ms: number;
      maximum_ms: number;
      measured_iterations: number;
      measurement_class: string;
      note: string;
    };
  } | null;
};

export type LocalKpiState = {
  metric_scope: string;
  rules: LocalKpiRule[];
  benchmarks: {
    id: string;
    sha256: string;
    created_at: string | null;
    run_id: string;
    plan_ref: string;
    selected_candidate_id: string;
    median_ms: number;
    followup_proposal_ref: string | null;
    measurement_kind: "initial_measurement" | "followup_measurement" | "replan_measurement";
  }[];
  outcomes: LocalKpiOutcome[];
  follow_up_proposals: LocalKpiFollowup[];
  evidence_limits: string[];
};

export type AtlasReadinessState = "ready" | "degraded" | "offline";

export type AtlasReadinessResult = {
  state: AtlasReadinessState;
  label: string;
  database: string;
  httpStatus: number | null;
  checkedAt: string;
  detail: string;
};

export type NormalizedWorkerStatus = {
  code: string;
  label: string;
  tone: "ok" | "warn" | "error" | "muted";
};

export type QueueUtilizationMetrics = {
  slotLimit: number;
  runningCount: number;
  queuedCount: number;
  utilPct: number;
  queuePct: number;
  barColor: string;
};

export type LeaseSlotCountdown = {
  initialRemaining: number;
  remaining: number;
  pct: number;
  barColor: string;
};

export type LineageChainItem = {
  stage: string;
  label: string;
  href?: string;
  status?: string;
  sha256?: string;
};

export type LineageInspectDetail = {
  title: string;
  evidenceClass: string;
  sha256: string;
  payload: unknown;
  chain: LineageChainItem[];
};

export const OPERATIONS_JUMP_LINKS: readonly [string, string][] = [
  ["agentos-work-queue", "AgentOS queue"],
  ["lab-worker-recovery", "Lab recovery"],
  ["lab-audit-packets", "Audit packets"],
  ["expired-leases", "Expired leases"],
  ["publication-flow", "Publication"],
  ["review-ledger-activity", "Review ledger"],
  ["evidence-freshness", "Evidence"],
  ["local-kpi-rules", "Local KPIs"],
  ["snapshot-notes", "Snapshot notes"],
];

export function formatCount(value: number | null | undefined): string {
  return value == null ? "—" : new Intl.NumberFormat().format(value);
}

export function formatAgeSeconds(seconds: number | null): string {
  if (seconds == null) return "No activity yet";
  if (seconds < 60) return `${Math.round(seconds)} sec ago`;
  if (seconds < 3600) return `${Math.floor(seconds / 60)} min ago`;
  if (seconds < 86400) return `${(seconds / 3600).toFixed(1)} hr ago`;
  return `${(seconds / 86400).toFixed(1)} days ago`;
}

export function formatTokenLabel(raw: string | null | undefined, fallback = "—"): string {
  if (!raw) return fallback;
  return raw.replaceAll("_", " ");
}

export function shortenDigest(digest: string | null | undefined, length = 16): string {
  if (!digest) return "";
  if (digest.length <= length) return digest;
  return `${digest.slice(0, length)}…`;
}

export function normalizeWorkerStatus(
  status: Summary["lab_worker"]["status"] | string | null | undefined,
): NormalizedWorkerStatus {
  const code = (status ?? "unknown").trim().toLowerCase() || "unknown";
  if (code === "healthy") {
    return { code, label: "healthy", tone: "ok" };
  }
  if (code === "not_configured") {
    return { code, label: "not configured", tone: "muted" };
  }
  if (code === "unavailable" || code === "misconfigured") {
    return { code, label: formatTokenLabel(code), tone: "error" };
  }
  return { code, label: formatTokenLabel(code), tone: "warn" };
}

export function computeQueueUtilization(
  queue: Pick<Summary["lab_worker"]["queue"], "running" | "queued" | "execution_limit">,
  concurrencyLimit: number | null,
): QueueUtilizationMetrics {
  const slotLimit = Math.max(1, queue.execution_limit || concurrencyLimit || 1);
  const runningCount = Math.max(0, queue.running);
  const queuedCount = Math.max(0, queue.queued);
  const utilPct = Math.min(100, Math.round((runningCount / slotLimit) * 100));
  const queuePct = Math.min(
    100,
    Math.round((queuedCount / Math.max(slotLimit, runningCount + queuedCount, 1)) * 100),
  );
  const barColor = utilPct >= 90 ? "#efc98d" : "#78e4c1";
  return { slotLimit, runningCount, queuedCount, utilPct, queuePct, barColor };
}

export function computeLeaseCountdown(
  initialRemainingSeconds: number,
  elapsedSeconds: number,
): LeaseSlotCountdown {
  const initialRemaining = Math.max(1, Math.round(initialRemainingSeconds));
  const remaining = Math.max(0, Math.round(initialRemainingSeconds - elapsedSeconds));
  const pct = Math.max(0, Math.min(100, Math.round((remaining / initialRemaining) * 100)));
  const barColor = remaining <= 15 ? "#fb9892" : remaining <= 30 ? "#efc98d" : "#78e4c1";
  return { initialRemaining, remaining, pct, barColor };
}

export function filterAcceptedValidPackets(packets: LabAuditPacket[] | undefined): LabAuditPacket[] {
  if (!packets) return [];
  return packets.filter(
    (packet) => packet.latest_review?.decision === "accept_for_internal_review" && packet.report.valid,
  );
}

export function filterRecordedDispositions(
  items: Summary["lab_worker"]["queue"]["replay_disposition_items"],
): Summary["lab_worker"]["queue"]["replay_disposition_items"] {
  return items.filter((item) => item.decision_status === "recorded");
}

export function formatBenchmarkKindPrefix(
  kind: LocalKpiState["benchmarks"][number]["measurement_kind"],
): string {
  if (kind === "replan_measurement") return "Reviewed replan · ";
  if (kind === "followup_measurement") return "Follow-up repeat · ";
  return "Initial · ";
}

export function buildOutcomeLineageDetail(outcome: LocalKpiOutcome): LineageInspectDetail {
  return {
    title: `KPI Outcome · ${formatTokenLabel(outcome.state)} (${outcome.value.toFixed(3)} ${outcome.unit})`,
    evidenceClass: outcome.follow_up_resolution?.evidence_class ?? "local_measurement_only",
    sha256: outcome.outcome_sha256,
    payload: outcome,
    chain: [
      {
        stage: "Benchmark",
        label: outcome.benchmark_ref,
        href: `#benchmark-${outcome.benchmark_ref}`,
      },
      {
        stage: "KPI Outcome",
        label: `${outcome.id} (${outcome.value.toFixed(3)} ${outcome.unit})`,
        href: `#outcome-${outcome.id}`,
        status: `${formatTokenLabel(outcome.state)} · ${outcome.review_status}`,
        sha256: outcome.outcome_sha256,
      },
      ...(outcome.follow_up_resolution
        ? [
            {
              stage: "Proposal",
              label: outcome.follow_up_resolution.preceding_proposal_ref,
              href: `#proposal-${outcome.follow_up_resolution.preceding_proposal_ref}`,
              sha256: outcome.follow_up_resolution.preceding_proposal_sha256,
            },
          ]
        : []),
      ...(outcome.source_agentos_run
        ? [
            {
              stage: "AgentOS Run",
              label: `${outcome.source_agentos_run.id} (${outcome.source_agentos_run.event_count} events)`,
              href: `/agents?run=${encodeURIComponent(outcome.source_agentos_run.id)}`,
              status: outcome.source_agentos_run.status,
              sha256: outcome.source_agentos_run.latest_event_sha256 ?? undefined,
            },
          ]
        : []),
      ...(outcome.follow_up_resolution_agentos_run
        ? [
            {
              stage: "Repeat AgentOS Run",
              label: `${outcome.follow_up_resolution_agentos_run.id} (${outcome.follow_up_resolution_agentos_run.event_count} events)`,
              href: `/agents?run=${encodeURIComponent(outcome.follow_up_resolution_agentos_run.id)}`,
              status: outcome.follow_up_resolution_agentos_run.status,
              sha256: outcome.follow_up_resolution_agentos_run.latest_event_sha256 ?? undefined,
            },
          ]
        : []),
      {
        stage: "Resolution",
        label: outcome.follow_up_resolution
          ? `${formatTokenLabel(outcome.follow_up_resolution.resolution)} · ${formatTokenLabel(outcome.follow_up_resolution.review_decision)} by ${outcome.follow_up_resolution.reviewer_id}`
          : `Follow-up state: ${outcome.follow_up_state}`,
        status: outcome.follow_up_resolution?.resolution ?? outcome.follow_up_state,
      },
    ],
  };
}

export function buildProposalLineageDetail(proposal: LocalKpiFollowup): LineageInspectDetail {
  return {
    title: `Follow-up Proposal · ${proposal.id}`,
    evidenceClass: "local_measurement_only",
    sha256: proposal.sha256,
    payload: proposal,
    chain: [
      {
        stage: "Benchmark",
        label: proposal.measurement
          ? `${proposal.measurement.measured_median_ms} ms vs ${proposal.measurement.baseline_median_ms} ms baseline`
          : proposal.replan_benchmark?.id ?? "Pinned local benchmark",
      },
      {
        stage: "KPI Outcome",
        label: proposal.outcome_ref,
        href: `#outcome-${proposal.outcome_ref}`,
        sha256: proposal.outcome_sha256,
      },
      {
        stage: "Proposal",
        label: proposal.id,
        href: `#proposal-${proposal.id}`,
        status: proposal.review ? proposal.review.decision : "awaiting review",
        sha256: proposal.sha256,
      },
      ...(proposal.agentos_run
        ? [
            {
              stage: "AgentOS Run",
              label: `${proposal.agentos_run.id} (gate ${proposal.agentos_run.human_gate_status ?? "pending"})`,
              href: `/agents?run=${encodeURIComponent(proposal.agentos_run.id)}`,
              status: proposal.agentos_run.status,
            },
          ]
        : []),
      {
        stage: "Resolution",
        label: proposal.replan_decision
          ? `Replan ${formatTokenLabel(proposal.replan_decision.decision)} (${proposal.replan_decision.comparison})`
          : proposal.review
            ? `Reviewed: ${formatTokenLabel(proposal.review.decision)}`
            : "Awaiting independent review / resolution",
        status: proposal.state,
      },
    ],
  };
}

export function normalizeReadinessPayload(
  httpStatus: number | null,
  payload: unknown,
  checkedAt = new Date().toISOString(),
): AtlasReadinessResult {
  const record = payload && typeof payload === "object" ? (payload as Record<string, unknown>) : null;
  const rawStatus = typeof record?.status === "string" ? record.status.trim().toLowerCase() : "";
  const database = typeof record?.database === "string" ? record.database.trim().toLowerCase() : "unknown";

  if (httpStatus != null && httpStatus >= 200 && httpStatus < 300 && (rawStatus === "ready" || rawStatus === "ok")) {
    return {
      state: "ready",
      label: "Atlas API ready",
      database: database === "unknown" ? "ok" : database,
      httpStatus,
      checkedAt,
      detail: `Database ${database === "unknown" ? "ok" : database}`,
    };
  }

  if (httpStatus === 503 || rawStatus === "not_ready" || rawStatus === "degraded") {
    return {
      state: "degraded",
      label: "Atlas API degraded",
      database: database === "unknown" ? "error" : database,
      httpStatus,
      checkedAt,
      detail:
        database !== "unknown"
          ? `Database ${database} (HTTP ${httpStatus ?? "503"})`
          : `Readiness check returned HTTP ${httpStatus ?? "503"}`,
    };
  }

  return {
    state: "offline",
    label: "Atlas API offline",
    database: "unknown",
    httpStatus,
    checkedAt,
    detail:
      httpStatus != null
        ? `Static or unreachable endpoint (HTTP ${httpStatus})`
        : "API endpoint unreachable; showing static fallback",
  };
}

export async function fetchAtlasReadiness(
  fetchImpl: typeof fetch = fetch,
  signal?: AbortSignal,
): Promise<AtlasReadinessResult> {
  const checkedAt = new Date().toISOString();
  try {
    const response = await fetchImpl("/api/v1/ready", {
      method: "GET",
      cache: "no-store",
      headers: { Accept: "application/json" },
      signal,
    });
    let payload: unknown = null;
    try {
      payload = await response.json();
    } catch {
      payload = null;
    }
    return normalizeReadinessPayload(response.status, payload, checkedAt);
  } catch (error) {
    const message = error instanceof Error && error.message ? error.message : "Network error";
    return {
      state: "offline",
      label: "Atlas API offline",
      database: "unknown",
      httpStatus: null,
      checkedAt,
      detail: `API unreachable (${message}); operating in offline fallback`,
    };
  }
}
