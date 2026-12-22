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
      active_slots: { execution_id: string; lab_id: string; attempt: number; lease_expires_at: string; lease_seconds_remaining: number }[];
      recovery_items: {
        execution_id: string; lab_id: string; attempts: number; failure_class: string | null;
        decision: string; reason: string | null; available_in_seconds: number | null;
        replay_of_execution_id: string | null; replay_available: boolean;
      }[];
      replay_disposition_items: {
        source_execution_id: string; lab_id: string; source_status: string;
        replay_execution_id: string | null; replay_status: string | null;
        decision_status: "awaiting_replay" | "awaiting_replay_completion" | "awaiting_disposition" | "recorded";
        outcome: string | null; rationale: string | null; recorded_by: string | null; recorded_at: string | null;
        source_metrics_sha256: string | null; replay_metrics_sha256: string | null; review_href: string;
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
    recent_attention: { execution_id: string; lab_id: string; status: string; updated_at: string; reason: string | null }[];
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
  id: string; created_at: string; uploaded_by: string; can_review: boolean; archive_sha256: string;
  payload_sha256: string; manifest_sha256: string; report_sha256: string;
  evidence_class: string; entry_count: number; truncated: boolean;
  report: { valid: boolean; evidence_class: string; errors: string[] };
  latest_review: { reviewer: string; decision: string; rationale: string; created_at: string } | null;
  review_history: { id: string; reviewer: string; decision: string; rationale: string; created_at: string }[];
  linked_dispositions: { link_id: string; source_execution_id: string; replay_execution_id: string;
    disposition_id: string; outcome: string | null; link_sha256: string; disposition_sha256: string;
    review_decision_sha256: string; integrity_valid: boolean }[];
  limits: string[];
};

export type LocalKpiRule = {
  id: string;
  authored_by: string;
  review_status: string;
  rule_sha256: string;
  rule: {
    name: string; target_max_ms: number; breach_above_ms: number; rationale: string;
    interpretation_policy?: { policy_id: string; policy_version: string; measurement_statistic: string; equality_rule: string };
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
  lab_provenance_links?: { id: string; packet_id: string; packet_sha256: string; report_sha256: string; packet_review_sha256: string; outcome_review_sha256: string; link_sha256: string; integrity_valid: boolean; lab_evidence_class: string; kpi_evidence_class: string }[];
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
  agentos_run: { id: string; status: string; work_plan_sha256: string | null; human_gate_status: string | null; plan_review: { decision: string } | null } | null;
  measurement_authorization: { reviewer_id: string } | null;
  measurement: { measured_median_ms: number; baseline_median_ms: number; median_delta_ms: number; change_from_baseline: string; measured_sample_range_ms: [number, number]; comparison: string } | null;
  reopening: { id: string; resolved_outcome_ref: string; resolution_ref: string; trigger_outcome_ref: string; reviewer_id: string } | null;
  replan_decision: { decision: string; comparison: string; rationale: string; reviewer_id: string; replan_allowed: boolean } | null;
  replan_decision_authenticated_reviewer_id: string | null;
  replan_fabric_plan: { id: string; candidates: { candidate_id: string; assumptions: string[]; metrics: { metric: string; value: number; evidence_class: string }[] }[] } | null;
  replan_fabric_plan_sha256: string | null;
  replan_fabric_plan_review: { decision: string; rationale: string; reviewer_id: string; local_simulation_authorized: false } | null;
  replan_fabric_plan_review_authenticated_reviewer_id: string | null;
  replan_simulation_authorization: { id: string; selected_candidate_id: string; reviewer_id: string; local_simulation_authorized: true } | null;
  replan_simulation_authorization_authenticated_reviewer_id: string | null;
  replan_experiment: { id: string; status: string; environment: { mode: string }; observations: { metric: string; value: number; evidence_class: string }[]; artifacts: { artifact_id: string; sha256: string }[] } | null;
  replan_measurement_authorization: { reviewer_id: string } | null;
  replan_measurement_authorization_authenticated_reviewer_id: string | null;
  replan_benchmark: { id: string; benchmark: { median_ms: number; minimum_ms: number; maximum_ms: number; measured_iterations: number; measurement_class: string; note: string } } | null;
};

export type LocalKpiState = {
  metric_scope: string;
  rules: LocalKpiRule[];
  benchmarks: { id: string; sha256: string; created_at: string | null; run_id: string; plan_ref: string; selected_candidate_id: string; median_ms: number; followup_proposal_ref: string | null; measurement_kind: "initial_measurement" | "followup_measurement" | "replan_measurement" }[];
  outcomes: LocalKpiOutcome[];
  follow_up_proposals: LocalKpiFollowup[];
  evidence_limits: string[];
};
