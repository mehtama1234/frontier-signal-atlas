"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { OperationsGovernancePanel } from "../../components/OperationsGovernancePanel";
import { useData, request, words } from "../../lib/api";
import { OpsInstrumentWall } from "../../components/boards/OpsInstrumentWall";

type Summary = {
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
type LabAuditPacket = {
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

type LocalKpiRule = {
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
type LocalKpiOutcome = {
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
type LocalKpiFollowup = {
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
type LocalKpiState = {
  metric_scope: string;
  rules: LocalKpiRule[];
  benchmarks: { id: string; sha256: string; created_at: string | null; run_id: string; plan_ref: string; selected_candidate_id: string; median_ms: number; followup_proposal_ref: string | null; measurement_kind: "initial_measurement" | "followup_measurement" | "replan_measurement" }[];
  outcomes: LocalKpiOutcome[];
  follow_up_proposals: LocalKpiFollowup[];
  evidence_limits: string[];
};

function number(value: number | null | undefined) {
  return value == null ? "—" : new Intl.NumberFormat().format(value);
}

function age(seconds: number | null) {
  if (seconds == null) return "No activity yet";
  if (seconds < 60) return `${Math.round(seconds)} sec ago`;
  if (seconds < 3600) return `${Math.floor(seconds / 60)} min ago`;
  if (seconds < 86400) return `${(seconds / 3600).toFixed(1)} hr ago`;
  return `${(seconds / 86400).toFixed(1)} days ago`;
}

export default function Operations() {
  const [operationsVersion, setOperationsVersion] = useState(0);
  const { data, error, retry: retryOperations } = useData<Summary>(`/operations/summary?revision=${operationsVersion}`);
  const [localKpiVersion, setLocalKpiVersion] = useState(0);
  const localKpiPath = `/operations/local-kpis?revision=${localKpiVersion}`;
  const localKpi = useData<LocalKpiState>(localKpiPath);
  const [localKpiError, setLocalKpiError] = useState("");
  const [localKpiBusy, setLocalKpiBusy] = useState(false);
  const [queueControlBusy, setQueueControlBusy] = useState(false);
  const [queueControlError, setQueueControlError] = useState("");
  const [labAuditBusy, setLabAuditBusy] = useState(false);
  const [labAuditError, setLabAuditError] = useState("");
  const [auditPacketRevision, setAuditPacketRevision] = useState(0);
  const auditPackets = useData<LabAuditPacket[]>(`/operations/labs/audit-packets?revision=${auditPacketRevision}`);
  const [auditPacketBusy, setAuditPacketBusy] = useState(false);
  const [auditPacketError, setAuditPacketError] = useState("");
  const [auditPacketRationale, setAuditPacketRationale] = useState("");
  const [auditPacketDispositionSelection, setAuditPacketDispositionSelection] = useState<Record<string, string>>({});
  const [kpiLabPacketSelection, setKpiLabPacketSelection] = useState<Record<string, string>>({});
  const [leaseTickSeconds, setLeaseTickSeconds] = useState(0);
  useEffect(() => {
    setLeaseTickSeconds(0);
    if (!data?.lab_worker.queue.active_slots.length) return;
    const timer = window.setInterval(() => {
      setLeaseTickSeconds((seconds) => seconds + 1);
    }, 1000);
    return () => window.clearInterval(timer);
  }, [data]);
  const jobs = data?.agent_jobs;
  const publication = data?.publication;
  const evidence = data?.evidence;
  async function runLocalKpiAction(path: string, method: string, body: unknown) {
    setLocalKpiBusy(true);
    setLocalKpiError("");
    try {
      await request(path, method, body);
      setLocalKpiVersion((version) => version + 1);
    } catch (error) {
      setLocalKpiError(String(error));
    } finally {
      setLocalKpiBusy(false);
    }
  }
  async function runQueueControl(path: string) {
    setQueueControlBusy(true);
    setQueueControlError("");
    try {
      await request(path, "POST", {});
      setOperationsVersion((version) => version + 1);
    } catch (error) {
      setQueueControlError(String(error));
    } finally {
      setQueueControlBusy(false);
    }
  }
  async function replayUncertainLab(executionId: string) {
    if (!window.confirm("The sandbox may already have completed. Replaying can duplicate execution. Queue one audited replay?")) return;
    setQueueControlBusy(true);
    setQueueControlError("");
    try {
      await request(`/operations/labs/${encodeURIComponent(executionId)}/replay`, "POST", {
        acknowledge_possible_duplicate: true,
      });
      setOperationsVersion((version) => version + 1);
    } catch (error) {
      setQueueControlError(String(error));
    } finally {
      setQueueControlBusy(false);
    }
  }
  async function downloadLabAudit() {
    setLabAuditBusy(true);
    setLabAuditError("");
    try {
      const audit = await request<{ manifest: { payload_sha256: string } }>("/operations/labs/audit-export");
      const blob = new Blob([JSON.stringify(audit, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `lab-audit-${audit.manifest.payload_sha256.slice(0, 16)}.json`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) {
      setLabAuditError(String(error));
    } finally {
      setLabAuditBusy(false);
    }
  }
  async function uploadLabAuditPacket(file?: File) {
    if (!file) return;
    setAuditPacketBusy(true);
    setAuditPacketError("");
    try {
      const archive: unknown = JSON.parse(await file.text());
      await request("/operations/labs/audit-packets", "POST", { archive });
      setAuditPacketRevision((version) => version + 1);
    } catch (error) {
      setAuditPacketError(String(error));
    } finally {
      setAuditPacketBusy(false);
    }
  }
  async function downloadStoredLabAudit(packetId: string) {
    setAuditPacketBusy(true);
    setAuditPacketError("");
    try {
      const archive = await request<unknown>(`/operations/labs/audit-packets/${encodeURIComponent(packetId)}/archive`);
      const blob = new Blob([JSON.stringify(archive, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `verified-lab-audit-${packetId.slice(0, 12)}.json`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) {
      setAuditPacketError(String(error));
    } finally {
      setAuditPacketBusy(false);
    }
  }
  async function reviewLabAuditPacket(packetId: string, decision: "accept_for_internal_review" | "request_changes") {
    setAuditPacketBusy(true);
    setAuditPacketError("");
    try {
      await request(`/operations/labs/audit-packets/${encodeURIComponent(packetId)}/review`, "POST", {
        decision, rationale: auditPacketRationale,
      });
      setAuditPacketRationale("");
      setAuditPacketRevision((version) => version + 1);
    } catch (error) {
      setAuditPacketError(String(error));
    } finally {
      setAuditPacketBusy(false);
    }
  }
  async function linkLabAuditDisposition(packetId: string, sourceExecutionId: string) {
    setAuditPacketBusy(true);
    setAuditPacketError("");
    try {
      await request(`/operations/labs/audit-packets/${encodeURIComponent(packetId)}/dispositions/${encodeURIComponent(sourceExecutionId)}/link`, "POST", {});
      setAuditPacketRevision((version) => version + 1);
    } catch (error) {
      setAuditPacketError(String(error));
    } finally {
      setAuditPacketBusy(false);
    }
  }
  return (
    <>
      <div className="eyebrow">Platform operations</div>
      <h1>Operations</h1>
      <p className="intro">
        Tenant-scoped durable work and evidence, plus your mapped principal's activity on the shared review ledger.
        Counts describe stored records; they are not service-level guarantees.
      </p>
      {error && <div className="error request-error" role="alert">
        <span>Operations access unavailable: {error}</span>
        <button type="button" onClick={retryOperations}>Retry operations data</button>
      </div>}
      {!data && !error && <p className="muted" role="status">Loading tenant operations…</p>}
      {data && (
        <>
          <div className="row" style={{ margin: "1rem 0" }}>
            <span className="tag">{data.evidence_class}</span>
            <span className="muted">Snapshot: {new Date(data.as_of).toLocaleString()}</span>
          </div>
          <nav className="operations-jumps" aria-label="Operations sections">
            {[
              ["agentos-work-queue", "AgentOS queue"],
              ["lab-worker-recovery", "Lab recovery"],
              ["lab-audit-packets", "Audit packets"],
              ["expired-leases", "Expired leases"],
              ["publication-flow", "Publication"],
              ["review-ledger-activity", "Review ledger"],
              ["evidence-freshness", "Evidence"],
              ["local-kpi-rules", "Local KPIs"],
              ["snapshot-notes", "Snapshot notes"],
            ].map(([id, label]) => <a key={id} href={`#${id}`}>{label}</a>)}
          </nav>
          <OpsInstrumentWall summary={data} />
          <section className="panel" id="agentos-work-queue">
            <h2>AgentOS work queue</h2>
            <div className="kpis">
              {[
                ["Queued", jobs!.queued],
                ["Running", jobs!.running],
                ["Failed jobs", jobs!.failed],
                ["Expired leases", jobs!.expired_leases],
                ["Oldest queued", age(jobs!.oldest_queued_age_seconds)],
                ["Verifier failures", jobs!.verifier_failures],
                ["Budget exhaustion", jobs!.budget_exhaustions],
                ["Provider attempts", jobs!.provider_attempts_reserved],
              ].map(([label, value]) => (
                <div className="card" key={String(label)}>
                  <div className="muted">{label}</div>
                  <div className="big">{typeof value === "number" ? number(value) : value}</div>
                </div>
              ))}
            </div>
            <div className="row" style={{ marginTop: "0.8rem" }}>
              <span>Runs completed · {number(jobs!.run_statuses.completed)}</span>
              <span>Halted · {number(jobs!.run_statuses.halted)}</span>
              <span>Aborted · {number(jobs!.run_statuses.aborted)}</span>
              <span>Provider errors · {number(jobs!.provider_results_raised)}</span>
            </div>
            <p className="muted" style={{ marginTop: "0.8rem" }}>
              Tenant concurrency cap · {jobs!.tenant_concurrency_limit_effective ?? "disabled"}
              {jobs!.tenant_concurrency_limit_effective != null ? ` (${jobs!.tenant_concurrency_scope})` : ""}
              {jobs!.tenant_concurrency_limit_effective !== jobs!.tenant_concurrency_limit && jobs!.tenant_concurrency_limit != null
                ? ` · configured ${jobs!.tenant_concurrency_limit}; shared effective cap ${jobs!.tenant_concurrency_limit_effective ?? "disabled"}`
                : ""}
            </p>
          </section>
          <section className="panel" id="lab-worker-recovery" aria-label="Lab worker operations" style={{ marginTop: "1rem" }}>
            <h2>Lab worker health and recovery</h2>
            <div className="row" style={{ margin: "0.7rem 0" }}>
              <button className="action" disabled={labAuditBusy} onClick={() => void downloadLabAudit()}>
                {labAuditBusy ? "Preparing audit export…" : "Download tenant lab audit"}
              </button>
              <span className="muted">Up to 500 latest executions · manifest includes digest and truncation status</span>
              {labAuditError ? <span className="error" role="alert">{labAuditError}</span> : null}
            </div>
            <div className="row">
              <span className="tag">Worker · {data.lab_worker.status.replaceAll("_", " ")}</span>
              <span className="tag">Admission · {data.lab_worker.admission}</span>
              <span className="tag">Queue · {data.lab_worker.queue.drain_mode}</span>
              <span>Sandbox active · {data.lab_worker.active_executions == null ? "unknown" : `${data.lab_worker.active_executions} / ${data.lab_worker.concurrency_limit ?? "?"}`}</span>
              <span>Health checked · {new Date(data.lab_worker.health_checked_at).toLocaleString()}</span>
            </div>
            <p className="muted" style={{ marginTop: "0.6rem" }}>{data.lab_worker.capacity_note}</p>
            {data.lab_worker.queue.drain_mode === "draining" ? (
              <p role="status">{data.lab_worker.queue.drained
                ? "Lab queue drained. New runs remain paused until resumed."
                : `Drain requested by ${data.lab_worker.queue.drain_requested_by ?? "operator"}; current sandboxes are finishing.`}</p>
            ) : null}
            {data.can_manage_lab_queue ? (
              <div className="row" style={{ margin: "0.7rem 0" }}>
                {data.lab_worker.queue.drain_mode === "draining" ? (
                  <button className="action" disabled={queueControlBusy} onClick={() => runQueueControl("/operations/labs/resume")}>Resume lab claims</button>
                ) : (
                  <button className="action" disabled={queueControlBusy} onClick={() => runQueueControl("/operations/labs/drain")}>Drain lab queue</button>
                )}
                {queueControlError ? <span className="error" role="alert">{queueControlError}</span> : null}
              </div>
            ) : null}
            {(() => {
              const slotLimit = Math.max(1, data.lab_worker.queue.execution_limit || data.lab_worker.concurrency_limit || 1);
              const runningCount = data.lab_worker.queue.running;
              const queuedCount = data.lab_worker.queue.queued;
              const utilPct = Math.min(100, Math.round((runningCount / slotLimit) * 100));
              const queuePct = Math.min(100, Math.round((queuedCount / Math.max(slotLimit, runningCount + queuedCount, 1)) * 100));
              return (
                <div className="card" style={{ margin: "0.7rem 0", padding: "0.75rem" }} aria-label="Queue depth and worker utilization">
                  <div className="row" style={{ justifyContent: "space-between", marginBottom: "0.35rem" }}>
                    <small>Queue-depth &amp; slot meter</small>
                    <small className="muted">
                      Running {runningCount}/{slotLimit} ({utilPct}%) · Queued {queuedCount} · {data.lab_worker.queue.drain_mode}
                    </small>
                  </div>
                  <div
                    role="progressbar"
                    aria-label="Active lab worker slot utilization"
                    aria-valuenow={runningCount}
                    aria-valuemin={0}
                    aria-valuemax={slotLimit}
                    style={{ height: 8, background: "#1b2631", borderRadius: 999, overflow: "hidden", display: "flex" }}
                  >
                    <div style={{ width: `${utilPct}%`, background: utilPct >= 90 ? "#efc98d" : "#78e4c1", transition: "width 0.3s ease" }} />
                    {queuedCount > 0 && (
                      <div style={{ width: `${Math.min(100 - utilPct, queuePct)}%`, background: "#7ca8d6", opacity: 0.75 }} />
                    )}
                  </div>
                </div>
              );
            })()}
            {data.lab_worker.queue.active_slots.length > 0 ? (
              <ul aria-label="Active lab slots" style={{ listStyle: "none", paddingLeft: 0 }}>{data.lab_worker.queue.active_slots.map((slot) => {
                const initialRemaining = Math.max(1, Math.round(slot.lease_seconds_remaining));
                const remaining = Math.max(0, Math.round(slot.lease_seconds_remaining - leaseTickSeconds));
                const pct = Math.max(0, Math.min(100, Math.round((remaining / initialRemaining) * 100)));
                const barColor = remaining <= 15 ? "#fb9892" : remaining <= 30 ? "#efc98d" : "#78e4c1";
                return (
                  <li key={slot.execution_id} style={{ marginBottom: "0.55rem" }}>
                    <div className="row" style={{ justifyContent: "space-between", marginBottom: "0.2rem" }}>
                      <span>Slot · <Link href="/labs">{slot.lab_id}</Link> · attempt {slot.attempt}</span>
                      <span className="muted">lease {remaining}s remaining</span>
                    </div>
                    <div
                      role="progressbar"
                      aria-label={`Lease remaining for ${slot.lab_id}`}
                      aria-valuenow={remaining}
                      aria-valuemin={0}
                      aria-valuemax={initialRemaining}
                      style={{ height: 6, background: "#1b2631", borderRadius: 999, overflow: "hidden" }}
                    >
                      <div style={{ width: `${pct}%`, height: "100%", background: barColor, transition: "width 0.4s linear" }} />
                    </div>
                  </li>
                );
              })}</ul>
            ) : null}
            {data.lab_worker.queue.recovery_items.length > 0 ? (
              <section aria-label="Lab RPC recovery decisions">
                <h3>Lab retry and recovery decisions</h3>
                <ul>{data.lab_worker.queue.recovery_items.map((item) => (
                  <li key={item.execution_id}>
                    <Link href="/labs">{item.lab_id}</Link> · attempt {item.attempts} · {item.decision.replaceAll("_", " ")}
                    {item.failure_class ? ` · ${item.failure_class.replaceAll("_", " ")}` : ""}
                    {item.available_in_seconds != null ? ` · retry in ${item.available_in_seconds}s` : ""}
                    {item.reason ? <div className="muted">{item.reason}</div> : null}
                    {item.replay_of_execution_id ? <div className="muted">Replay of {item.replay_of_execution_id}</div> : null}
                    {data.can_manage_lab_queue && item.replay_available ? (
                      <button className="action" disabled={queueControlBusy}
                        onClick={() => replayUncertainLab(item.execution_id)}>
                        Acknowledge duplicate risk and replay
                      </button>
                    ) : null}
                  </li>
                ))}</ul>
              </section>
            ) : null}
            <section aria-label="Lab replay disposition review" style={{ marginTop: "1rem" }}>
              <h3>Uncertain lab replay review</h3>
              {data.lab_worker.queue.replay_disposition_items.length === 0 ? (
                <p>No terminal uncertain replay pairs need review.</p>
              ) : (
                <ul>{data.lab_worker.queue.replay_disposition_items.map((item) => (
                  <li key={item.source_execution_id}>
                    <Link href={item.review_href}>Review {item.lab_id}</Link>
                    <div>Source {item.source_execution_id} · {item.source_status.replaceAll("_", " ")}</div>
                    <div>Replay {item.replay_execution_id || "not queued"} · {item.replay_status?.replaceAll("_", " ") || "—"}</div>
                    <strong>{item.decision_status.replaceAll("_", " ")}</strong>
                    {item.outcome ? <div>Outcome · {item.outcome.replaceAll("_", " ")}</div> : null}
                    {item.rationale ? <div>{item.rationale}</div> : null}
                    {item.recorded_by ? <div className="muted">Recorded by {item.recorded_by}{item.recorded_at ? ` · ${new Date(item.recorded_at).toLocaleString()}` : ""}</div> : null}
                    {item.decision_status === "recorded" ? <details>
                      <summary>Disposition evidence digests</summary>
                      <div>Source · {item.source_metrics_sha256 || "no metrics recorded"}</div>
                      <div>Replay · {item.replay_metrics_sha256 || "no metrics recorded"}</div>
                    </details> : null}
                  </li>
                ))}</ul>
              )}
            </section>
            {data.lab_worker.status === "not_configured" ? (
              <p className="muted">No dedicated worker is configured. The backend leases up to {data.lab_worker.queue.execution_limit} lab job(s) at once; sandbox isolation and worker health depend on the deployment.</p>
            ) : data.lab_worker.status !== "healthy" ? (
              <p className="error" role="status">The dedicated worker is not confirmed healthy. Lab runs may be rejected or fail until the local worker deployment is available.</p>
            ) : null}
            <div className="kpis">
              {[
                ["Attempts in snapshot", data.lab_worker.attempts_in_snapshot],
                ["Queued", data.lab_worker.queue.queued],
                ["Running", data.lab_worker.queue.running],
                ["Oldest queue age (sec)", Math.round(data.lab_worker.queue.oldest_queued_age_seconds)],
                ["Rejected", data.lab_worker.attempt_counts.rejected],
                ["Timed out", data.lab_worker.attempt_counts.timed_out],
                ["Failed", data.lab_worker.attempt_counts.failed],
                ["Interrupted", data.lab_worker.attempt_counts.interrupted],
              ].map(([label, value]) => (
                <div className="card" key={String(label)}><div className="muted">{label}</div><div className="big">{number(value as number)}</div></div>
              ))}
            </div>
            <p className="muted">Dispatch · round robin across eligible tenants, oldest eligible job first within each tenant. Leases renew during execution. Queue details below are private to your tenant.</p>
            {data.lab_worker.queue.oldest_queued ? (
              <p>Oldest queued · <Link href="/labs">{data.lab_worker.queue.oldest_queued.lab_id}</Link> · {age(data.lab_worker.queue.oldest_queued.age_seconds)} waiting · {data.lab_worker.queue.oldest_queued.attempts} prior attempts</p>
            ) : <p>No queued lab jobs for this tenant.</p>}
            <h3>Recent attempts needing attention</h3>
            {data.lab_worker.recent_attention.length === 0 ? (
              <p>No rejected, failed, timed-out, or interrupted lab attempts for this tenant.</p>
            ) : (
              <ul>{data.lab_worker.recent_attention.map((attempt) => (
                <li key={attempt.execution_id}>
                  <Link href="/labs">{attempt.lab_id}</Link> · {attempt.status.replaceAll("_", " ")} · {new Date(attempt.updated_at).toLocaleString()}
                  {attempt.reason ? <div className="muted">{attempt.reason}</div> : null}
                </li>
              ))}</ul>
            )}
            <Link className="action" href="/labs">Inspect history and retry a lab</Link>
          </section>
          <section className="panel" id="lab-audit-packets" aria-label="Lab audit review packets" style={{ marginTop: "1rem" }}>
            <h2>Verified lab audit review packets</h2>
            <p className="muted">Upload a locally verified archive. The server recomputes its digest report; an independent tenant reviewer can record an immutable decision. This does not promote synthetic results into measured evidence.</p>
            {auditPackets.error && <div className="error request-error" role="alert">
              <span>Audit packets unavailable: {auditPackets.error}</span>
              <button type="button" onClick={auditPackets.retry}>Retry audit packets</button>
            </div>}
            {!auditPackets.data && !auditPackets.error && <p className="muted" role="status">Loading verified audit packets…</p>}
            {data.can_manage_lab_queue ? <label className="row">
              <span>Upload audit archive for review</span>
              <input type="file" accept="application/json,.json" disabled={auditPacketBusy}
                onChange={(event) => { const file = event.target.files?.[0]; void uploadLabAuditPacket(file); event.currentTarget.value = ""; }} />
            </label> : null}
            {auditPacketError ? <p className="error" role="alert">{auditPacketError}</p> : null}
            {auditPackets.data?.map((packet) => <article className="card" id={`lab-audit-packet-${packet.id}`} key={packet.id} style={{ marginTop: "0.7rem" }}>
              <div className="row"><strong>{packet.id.slice(0, 12)}</strong><span className="tag">{packet.report.valid ? "digest verified" : "invalid"}</span>
                <span className="tag">{packet.evidence_class}</span><span>{packet.entry_count} attempts{packet.truncated ? " · truncated" : ""}</span></div>
              <p className="muted">Payload SHA-256 · {packet.payload_sha256}<br />Manifest SHA-256 · {packet.manifest_sha256}<br />Uploaded by {packet.uploaded_by} · {new Date(packet.created_at).toLocaleString()}</p>
              <button className="action" disabled={auditPacketBusy} onClick={() => void downloadStoredLabAudit(packet.id)}>Download retained archive</button>
              <p>{packet.latest_review ? `Latest decision: ${packet.latest_review.decision} by ${packet.latest_review.reviewer}` : "Awaiting independent review"}</p>
              {packet.latest_review?.rationale ? <p className="muted">{packet.latest_review.rationale}</p> : null}
              {data.can_manage_lab_queue && packet.can_review ? <>
                <label>Independent review rationale<textarea value={auditPacketRationale} onChange={(event) => setAuditPacketRationale(event.target.value)} maxLength={2000} /></label>
                <div className="row"><button className="action" disabled={auditPacketBusy || auditPacketRationale.trim().length < 12}
                  onClick={() => void reviewLabAuditPacket(packet.id, "accept_for_internal_review")}>Accept for internal review</button>
                  <button className="action" disabled={auditPacketBusy || auditPacketRationale.trim().length < 12}
                    onClick={() => void reviewLabAuditPacket(packet.id, "request_changes")}>Request changes</button></div>
              </> : null}
              {packet.review_history.map((review) => <p className="muted" key={review.id}>{review.decision} · {review.reviewer} · {new Date(review.created_at).toLocaleString()} · {review.rationale}</p>)}
              {packet.linked_dispositions.map((link) => <div className="card" key={link.link_id}>
                <p>Linked resolution {link.source_execution_id} → {link.replay_execution_id} · {link.outcome ?? "unknown"}</p>
                <p className="muted">Integrity {link.integrity_valid ? "verified" : "failed"} · disposition SHA-256 {link.disposition_sha256} · link SHA-256 {link.link_sha256}</p>
              </div>)}
              {packet.latest_review?.decision === "accept_for_internal_review" && data.can_manage_lab_queue ? <div className="row">
                <label>Recorded tenant replay disposition<select value={auditPacketDispositionSelection[packet.id] ?? ""}
                  onChange={(event) => setAuditPacketDispositionSelection((values) => ({ ...values, [packet.id]: event.target.value }))}>
                  <option value="">Select a disposition</option>
                  {data.lab_worker.queue.replay_disposition_items.filter((item) => item.decision_status === "recorded")
                    .map((item) => <option key={item.source_execution_id} value={item.source_execution_id}>
                      {item.source_execution_id} → {item.replay_execution_id} · {item.outcome}
                    </option>)}
                </select></label>
                <button className="action" disabled={auditPacketBusy || !auditPacketDispositionSelection[packet.id]}
                  onClick={() => void linkLabAuditDisposition(packet.id, auditPacketDispositionSelection[packet.id])}>Link reviewed packet to disposition</button>
              </div> : null}
            </article>)}
          </section>
          <section className="panel" id="expired-leases" aria-label="Expired AgentOS lease recovery queue" style={{ marginTop: "1rem" }}>
            <h2>Expired lease recovery</h2>
            <p className="muted">These tenant-owned jobs have expired worker leases. The scheduler recovers them automatically; inspect the verified run history to understand prior attempts.</p>
            {jobs!.expired_lease_recovery_queue.length === 0 ? (
              <p>No expired leases are waiting for recovery.</p>
            ) : (
              <ul>
                {jobs!.expired_lease_recovery_queue.map((item) => (
                  <li key={item.run_id} style={{ marginBottom: "0.8rem" }}>
                    <Link href={`/agents?run=${encodeURIComponent(item.run_id)}`}>{item.run_name || item.run_id}</Link>
                    <div className="muted">Run {item.run_id} · created by {item.created_by || "unknown legacy actor"} · attempts {number(item.attempts)} · lease expired {age(item.expired_for_seconds)} ago</div>
                    <div className="muted">Latest verified event · {item.latest_event_type || "none"}{item.latest_event_sequence != null ? ` · sequence ${number(item.latest_event_sequence)}` : ""}{item.latest_event_sha256 ? ` · SHA-256 ${item.latest_event_sha256}` : ""}</div>
                  </li>
                ))}
              </ul>
            )}
            {jobs!.expired_lease_recovery_queue_truncated && <p className="muted">Showing the 20 oldest expired leases; additional tenant jobs are omitted from this snapshot.</p>}
          </section>
          <section className="panel" id="publication-flow" style={{ marginTop: "1rem" }}>
            <h2>Publication flow</h2>
            <div className="kpis">
              {[
                ["Tenant proposals", publication!.tenant_watchlist_proposals],
                ["Without delivery report", publication!.proposals_without_delivery_report],
                ["Publisher failures", publication!.publisher_failures],
                ["Publisher successes", publication!.publisher_successes],
                ["CI pending", publication!.ci_pending],
                ["CI failures", publication!.ci_failures],
                ["CI successes", publication!.ci_successes],
                ["Authenticated CI events", publication!.authenticated_ci_event_count],
                ["Event integrity failures", publication!.event_integrity_failures],
              ].map(([label, value]) => (
                <div className="card" key={String(label)}>
                  <div className="muted">{label}</div>
                  <div className="big">{number(value as number)}</div>
                </div>
              ))}
            </div>
            <p className="muted" style={{ marginTop: "0.8rem" }}>
              Publisher outcomes are {publication!.publisher_result_source}. Authenticated CI events are counted separately.
            </p>
          </section>
          <section className="panel" id="review-ledger-activity" style={{ marginTop: "1rem" }}>
            <h2>Shared review ledger activity</h2>
            <div className="kpis">
              {[
                ["Your proposals", publication!.shared_review_ledger_proposals_created_by_principal],
                ["Without tenant delivery report", publication!.shared_review_ledger_proposals_without_tenant_delivery_report],
                ["Publisher failures", publication!.shared_review_ledger_publisher_failures],
                ["Publisher successes", publication!.shared_review_ledger_publisher_successes],
                ["CI pending", publication!.shared_review_ledger_ci_pending],
                ["CI failures", publication!.shared_review_ledger_ci_failures],
                ["CI successes", publication!.shared_review_ledger_ci_successes],
                ["Event integrity failures", publication!.shared_review_ledger_event_integrity_failures],
              ].map(([label, value]) => (
                <div className="card" key={String(label)}>
                  <div className="muted">{label}</div>
                  <div className="big">{number(value as number)}</div>
                </div>
              ))}
            </div>
            <p className="muted" style={{ marginTop: "0.8rem" }}>
              The ledger is a shared Atlas artifact. These counts show only proposals created by your mapped principal; delivery reports are filtered to this tenant. Legacy proposals with unknown creators are omitted.
            </p>
          </section>
          <section className="panel" id="evidence-freshness" style={{ marginTop: "1rem" }}>
            <h2>Evidence freshness and links</h2>
            <div className="kpis">
              <div className="card"><div className="muted">Candidate observations</div><div className="big">{number(evidence!.tenant_candidate_observations)}</div></div>
              <div className="card"><div className="muted">With source and evidence</div><div className="big">{number(evidence!.observations_with_source_and_evidence)}</div></div>
              <div className="card"><div className="muted">With run or hardware link</div><div className="big">{number(evidence!.observations_with_run_or_hardware_link)}</div></div>
              <div className="card"><div className="muted">Latest activity</div><div className="big">{age(evidence!.latest_activity_age_seconds)}</div></div>
            </div>
            <p className="muted" style={{ marginTop: "0.8rem" }}>
              Latest observation or run: {evidence!.latest_observation_or_run_at ? new Date(evidence!.latest_observation_or_run_at).toLocaleString() : "none"}
              {" · "}Latest publication event: {evidence!.latest_publication_event_at ? new Date(evidence!.latest_publication_event_at).toLocaleString() : "none"}
            </p>
          </section>
          <section className="panel" id="local-kpi-rules" style={{ marginTop: "1rem" }}>
            <h2>Tenant local KPI rules and outcomes</h2>
            <p className="muted">Review a rule that maps measured Fabric plan-calculation latency to local operational thresholds. It cannot change public Atlas watchlist status.</p>
            {localKpiError && <p className="error" role="alert">Local KPI action failed: {localKpiError}</p>}
            {localKpi.error && <div className="error request-error" role="alert">
              <span>Local KPI records unavailable: {localKpi.error}</span>
              <button type="button" onClick={localKpi.retry}>Retry local KPI records</button>
            </div>}
            {!localKpi.data && !localKpi.error && <p className="muted" role="status">Loading tenant local KPI records…</p>}
            {localKpi.data && (
              <>
                <p className="tag">{localKpi.data.metric_scope}</p>
                <form onSubmit={(event) => {
                  event.preventDefault();
                  const form = new FormData(event.currentTarget);
                  void runLocalKpiAction("/operations/local-kpis/rules", "POST", {
                    name: form.get("local_kpi_name"),
                    target_max_ms: Number(form.get("local_kpi_target")),
                    breach_above_ms: Number(form.get("local_kpi_breach")),
                    rationale: form.get("local_kpi_rationale"),
                  });
                  event.currentTarget.reset();
                }}>
                  <fieldset disabled={localKpiBusy}>
                    <legend>Propose a plan-latency KPI rule</legend>
                    <label>Rule name <input name="local_kpi_name" required minLength={3} maxLength={120} /></label>
                    <label>On-track median ceiling (ms) <input name="local_kpi_target" type="number" min="0.000001" max="100000" step="any" required /></label>
                    <label>Breach above (ms) <input name="local_kpi_breach" type="number" min="0.000002" max="100000" step="any" required /></label>
                    <label>Why this threshold fits the local planning operation <textarea name="local_kpi_rationale" required minLength={10} maxLength={2000} /></label>
                    <button className="action" type="submit">Save rule for independent review</button>
                  </fieldset>
                </form>
                <h3>Rules</h3>
                {localKpi.data.rules.length === 0 && <p className="muted">No local KPI rules yet.</p>}
                {localKpi.data.rules.map((rule) => (
                  <article className="card" key={rule.id} style={{ marginTop: ".7rem" }}>
                    <strong>{rule.rule.name}</strong>
                    <p>On track ≤ {number(rule.rule.target_max_ms)} ms · breach &gt; {number(rule.rule.breach_above_ms)} ms · {rule.review_status}</p>
                    {rule.rule.interpretation_policy && <p className="muted">Interpretation policy {rule.rule.interpretation_policy.policy_version} · {rule.rule.interpretation_policy.measurement_statistic} · threshold equality stays in the lower severity class · digest {rule.rule.interpretation_policy_sha256?.slice(0, 16)}…</p>}
                    <p className="muted">Authored by {rule.authored_by} · rule {rule.rule_sha256.slice(0, 16)}…</p>
                    {!rule.review && (
                      <div className="row">
                        <button className="action" disabled={localKpiBusy} onClick={() => void runLocalKpiAction(`/operations/local-kpis/rules/${encodeURIComponent(rule.id)}/reviews`, "POST", { decision: "accept", rationale: "The thresholds are suitable for this local planner-latency metric." })}>Accept mapping</button>
                        <button disabled={localKpiBusy} onClick={() => void runLocalKpiAction(`/operations/local-kpis/rules/${encodeURIComponent(rule.id)}/reviews`, "POST", { decision: "reject", rationale: "The thresholds need a different operational rationale." })}>Reject mapping</button>
                      </div>
                    )}
                    {rule.review && <p>Reviewed by {rule.review.reviewer} · {rule.review.decision} · {rule.review.rationale}</p>}
                    {rule.review?.decision === "accept" && localKpi.data && localKpi.data.benchmarks.length > 0 && (
                      <form onSubmit={(event) => {
                        event.preventDefault();
                        const form = new FormData(event.currentTarget);
                        void runLocalKpiAction(`/operations/local-kpis/rules/${encodeURIComponent(rule.id)}/evaluate`, "POST", {
                          benchmark_id: form.get("benchmark_id"), request_key: crypto.randomUUID(),
                        });
                      }}>
                        <fieldset disabled={localKpiBusy}>
                          <label>Verified local benchmark <select name="benchmark_id" required>
                            {localKpi.data.benchmarks.map((benchmark) => <option key={benchmark.id} value={benchmark.id}>{benchmark.measurement_kind === "replan_measurement" ? "Reviewed replan · " : benchmark.measurement_kind === "followup_measurement" ? "Follow-up repeat · " : "Initial · "}{benchmark.id} · median {benchmark.median_ms.toFixed(3)} ms · {benchmark.selected_candidate_id}</option>)}
                          </select></label>
                          <button className="action" type="submit">Evaluate local KPI</button>
                        </fieldset>
                      </form>
                    )}
                  </article>
                ))}
                <h3>Durable evaluation outcomes</h3>
                {localKpi.data.outcomes.length === 0 && <p className="muted">No local KPI outcomes yet.</p>}
                {localKpi.data.outcomes.map((outcome) => (
                  <article className="card" id={`outcome-${outcome.id}`} key={outcome.id} style={{ marginTop: ".7rem" }}>
                    <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                      <strong>{outcome.state.replaceAll("_", " ")} · {outcome.value.toFixed(3)} {outcome.unit}</strong>
                      <button
                        type="button"
                        onClick={() => {
                          window.dispatchEvent(
                            new CustomEvent("signal-desk:inspect-lineage", {
                              detail: {
                                title: `KPI Outcome · ${outcome.state.replaceAll("_", " ")} (${outcome.value.toFixed(3)} ${outcome.unit})`,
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
                                    status: `${outcome.state.replaceAll("_", " ")} · ${outcome.review_status}`,
                                    sha256: outcome.outcome_sha256,
                                  },
                                  ...(outcome.follow_up_resolution
                                    ? [{
                                        stage: "Proposal",
                                        label: outcome.follow_up_resolution.preceding_proposal_ref,
                                        href: `#proposal-${outcome.follow_up_resolution.preceding_proposal_ref}`,
                                        sha256: outcome.follow_up_resolution.preceding_proposal_sha256,
                                      }]
                                    : []),
                                  ...(outcome.source_agentos_run
                                    ? [{
                                        stage: "AgentOS Run",
                                        label: `${outcome.source_agentos_run.id} (${outcome.source_agentos_run.event_count} events)`,
                                        href: `/agents?run=${encodeURIComponent(outcome.source_agentos_run.id)}`,
                                        status: outcome.source_agentos_run.status,
                                        sha256: outcome.source_agentos_run.latest_event_sha256 ?? undefined,
                                      }]
                                    : []),
                                  ...(outcome.follow_up_resolution_agentos_run
                                    ? [{
                                        stage: "Repeat AgentOS Run",
                                        label: `${outcome.follow_up_resolution_agentos_run.id} (${outcome.follow_up_resolution_agentos_run.event_count} events)`,
                                        href: `/agents?run=${encodeURIComponent(outcome.follow_up_resolution_agentos_run.id)}`,
                                        status: outcome.follow_up_resolution_agentos_run.status,
                                        sha256: outcome.follow_up_resolution_agentos_run.latest_event_sha256 ?? undefined,
                                      }]
                                    : []),
                                  {
                                    stage: "Resolution",
                                    label: outcome.follow_up_resolution
                                      ? `${outcome.follow_up_resolution.resolution.replaceAll("_", " ")} · ${outcome.follow_up_resolution.review_decision.replaceAll("_", " ")} by ${outcome.follow_up_resolution.reviewer_id}`
                                      : `Follow-up state: ${outcome.follow_up_state}`,
                                    status: outcome.follow_up_resolution?.resolution ?? outcome.follow_up_state,
                                  },
                                ],
                              },
                            })
                          );
                        }}
                      >
                        Inspect lineage
                      </button>
                    </div>
                    <p>Review · {outcome.review_status} · follow-up · {outcome.follow_up_state}</p>
                    {outcome.follow_up_resolution && (
                      <details>
                        <summary>Verified follow-up resolution · {outcome.follow_up_resolution.resolution.replaceAll("_", " ")}</summary>
                        <p>Independent review · {outcome.follow_up_resolution.review_decision.replaceAll("_", " ")} by {outcome.follow_up_resolution.reviewer_id} · review {outcome.follow_up_resolution.outcome_review_id}</p>
                        <p>Prior proposal · <Link href={`#proposal-${outcome.follow_up_resolution.preceding_proposal_ref}`}>Inspect reviewed follow-up proposal</Link> · SHA-256 {outcome.follow_up_resolution.preceding_proposal_sha256.slice(0, 16)}…</p>
                        <p>Repeat measurement · {outcome.follow_up_resolution.repeat_measurement_ref} · SHA-256 {outcome.follow_up_resolution.repeat_measurement_sha256.slice(0, 16)}…</p>
                        <p>Repeat measurement origin · {outcome.repeat_measurement_contract_type === "AgentLocalKpiReplanFabricMeasurement" ? "reviewed Fabric replan measurement" : "AgentOS follow-up measurement"}{outcome.repeat_measurement_plan_ref ? ` · Fabric plan ${outcome.repeat_measurement_plan_ref}` : ""}</p>
                        {outcome.follow_up_resolution_agentos_run && (
                          <p>
                            <Link href={`/agents?run=${encodeURIComponent(outcome.follow_up_resolution_agentos_run.id)}`}>Inspect repeat measurement AgentOS run</Link>
                            <span className="muted"> · {words(outcome.follow_up_resolution_agentos_run.status)} · created by {outcome.follow_up_resolution_agentos_run.created_by || "unknown legacy actor"} · {number(outcome.follow_up_resolution_agentos_run.event_count)} verified events · latest {outcome.follow_up_resolution_agentos_run.latest_event_type || "none"}{outcome.follow_up_resolution_agentos_run.latest_event_sequence != null ? ` at sequence ${number(outcome.follow_up_resolution_agentos_run.latest_event_sequence)}` : ""}{outcome.follow_up_resolution_agentos_run.latest_event_sha256 ? ` · SHA-256 ${outcome.follow_up_resolution_agentos_run.latest_event_sha256.slice(0, 16)}…` : ""}</span>
                          </p>
                        )}
                        <p>Repeat benchmark · <Link href={`#benchmark-${outcome.follow_up_resolution.repeat_benchmark_ref}`}>Inspect pinned local benchmark</Link> · SHA-256 {outcome.follow_up_resolution.repeat_benchmark_sha256.slice(0, 16)}…</p>
                        {outcome.follow_up_resolution.continuation_proposal_ref && <p>Continuation proposal · {outcome.follow_up_resolution.continuation_proposal_ref}</p>}
                        <p>Resolution contract · {outcome.follow_up_resolution.id} · evidence {outcome.follow_up_resolution.evidence_class} · public claims {outcome.follow_up_resolution.claims_allowed ? "allowed" : "disabled"}</p>
                      </details>
                    )}
                    {outcome.reopened_by && <p>Reopened by later reviewed KPI evidence · outcome <Link href={`#outcome-${outcome.reopened_by.trigger_outcome_ref}`}>Inspect later KPI outcome</Link> · follow-up proposal <Link href={`#proposal-${outcome.reopened_by.follow_up_proposal_ref}`}>Inspect reopened proposal</Link> · reviewed by {outcome.reopened_by.reviewer_id}</p>}
                    <p className="muted">Benchmark <Link href={`#benchmark-${outcome.benchmark_ref}`}>Inspect pinned local benchmark</Link> · outcome {outcome.outcome_sha256.slice(0, 16)}…</p>
                    {outcome.lab_provenance_links?.map((link) => <p className="muted" key={link.id}>
                      Lab provenance · <Link href={`#lab-audit-packet-${link.packet_id}`}>inspect accepted lab packet</Link> · lab evidence {link.lab_evidence_class} · KPI evidence {link.kpi_evidence_class} · packet {link.packet_sha256.slice(0, 16)}… · packet review {link.packet_review_sha256.slice(0, 16)}… · KPI review {link.outcome_review_sha256.slice(0, 16)}… · link {link.link_sha256.slice(0, 16)}… · {link.integrity_valid ? "verified" : "invalid"}
                    </p>)}
                    {outcome.review && ["accept_for_internal_followup", "accept_as_resolved"].includes(outcome.review.decision) && data.can_manage_lab_queue && <form className="row" onSubmit={(event) => {
                      event.preventDefault();
                      const packetId = kpiLabPacketSelection[outcome.id];
                      if (packetId) void runLocalKpiAction(`/operations/local-kpis/outcomes/${encodeURIComponent(outcome.id)}/lab-provenance-links`, "POST", { packet_id: packetId });
                    }}>
                      <label>Attach accepted lab provenance
                        <select value={kpiLabPacketSelection[outcome.id] || ""} onChange={(event) => setKpiLabPacketSelection((current) => ({ ...current, [outcome.id]: event.target.value }))}>
                          <option value="">Choose independently accepted packet</option>
                          {auditPackets.data?.filter((packet) => packet.latest_review?.decision === "accept_for_internal_review" && packet.report.valid).map((packet) => <option key={packet.id} value={packet.id}>{packet.id.slice(0, 12)} · {packet.evidence_class} · {packet.entry_count} attempts</option>)}
                        </select>
                      </label>
                      <button className="action" disabled={localKpiBusy || !kpiLabPacketSelection[outcome.id]}>Link provenance</button>
                    </form>}
                    {outcome.source_agentos_run && (
                      <p>
                        <Link href={`/agents?run=${encodeURIComponent(outcome.source_agentos_run.id)}`}>Inspect source AgentOS run</Link>
                        <span className="muted"> · {words(outcome.source_agentos_run.status)} · created by {outcome.source_agentos_run.created_by || "unknown legacy actor"} · {number(outcome.source_agentos_run.event_count)} verified events · latest {outcome.source_agentos_run.latest_event_type || "none"}{outcome.source_agentos_run.latest_event_sequence != null ? ` at sequence ${number(outcome.source_agentos_run.latest_event_sequence)}` : ""}{outcome.source_agentos_run.latest_event_sha256 ? ` · SHA-256 ${outcome.source_agentos_run.latest_event_sha256.slice(0, 16)}…` : ""}</span>
                      </p>
                    )}
                    {outcome.interpretation_policy_version && <p className="muted">Evaluated with interpretation policy v{outcome.interpretation_policy_version} · digest {outcome.interpretation_policy_sha256?.slice(0, 16)}…</p>}
                    {!outcome.review && (
                      <form onSubmit={(event) => {
                        event.preventDefault();
                        const form = new FormData(event.currentTarget);
                        void runLocalKpiAction(`/operations/local-kpis/outcomes/${encodeURIComponent(outcome.id)}/reviews`, "POST", {
                          decision: form.get("outcome_decision"), rationale: form.get("outcome_rationale"),
                        });
                      }}>
                        <fieldset disabled={localKpiBusy}>
                          <label>Outcome review <select name="outcome_decision"><option value="accept_for_internal_followup" disabled={outcome.state !== "breach"}>Accept for internal follow-up</option>{outcome.repeat_followup_measurement && outcome.state === "on_track" && <option value="accept_as_resolved">Accept as resolved</option>}<option value="request_revision">Request revision</option><option value="reject">Reject</option></select></label>
                          <label>Rationale <textarea name="outcome_rationale" required minLength={10} maxLength={2000} defaultValue="The local benchmark digest and threshold result are suitable for internal follow-up." /></label>
                          <button className="action" type="submit">Record independent outcome review</button>
                        </fieldset>
                      </form>
                    )}
                    {outcome.review && <p>Reviewed by {outcome.review.reviewer} · {outcome.review.decision} · {outcome.review.rationale}</p>}
                  </article>
                ))}
                <h3>Pinned local KPI benchmarks</h3>
                <p className="muted">Tenant-scoped benchmark contracts are integrity-checked by the API before display. Results are local measurement evidence and do not support hardware or public performance claims.</p>
                {localKpi.data.benchmarks.length === 0 && <p className="muted">No verified local KPI benchmarks yet.</p>}
                {localKpi.data.benchmarks.map((benchmark) => (
                  <article className="card" id={`benchmark-${benchmark.id}`} key={benchmark.id} style={{ marginTop: ".7rem" }}>
                    <strong>{benchmark.measurement_kind.replaceAll("_", " ")} · {number(benchmark.median_ms)} ms median</strong>
                    <p>Candidate {benchmark.selected_candidate_id} · Fabric plan {benchmark.followup_proposal_ref ? <Link href={`#proposal-${benchmark.followup_proposal_ref}`}>Inspect reviewed Fabric plan and gates</Link> : benchmark.plan_ref}</p>
                    <p><Link href={`/agents?run=${encodeURIComponent(benchmark.run_id)}`}>Inspect benchmark AgentOS run</Link></p>
                    <p className="muted">Benchmark {benchmark.id} · SHA-256 {benchmark.sha256.slice(0, 16)}… · recorded {benchmark.created_at ? new Date(benchmark.created_at).toLocaleString() : "unknown time"}</p>
                  </article>
                ))}
                <h3>AgentOS local KPI follow-up proposals</h3>
                <p className="muted">An accepted breach creates a digest-pinned proposal. Work-plan approval and measurement authorization are separate human decisions; repeat timings remain local planner evidence and require a separately reviewed KPI evaluation.</p>
                {localKpi.data.follow_up_proposals.length === 0 && <p className="muted">No accepted breach has created a follow-up proposal.</p>}
                {localKpi.data.follow_up_proposals.map((proposal) => (
                  <article className="card" id={`proposal-${proposal.id}`} key={proposal.id} style={{ marginTop: ".7rem" }}>
                    <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                      <strong>{proposal.review ? proposal.review.decision.replaceAll("_", " ") : "Awaiting review · local planner breach follow-up"}</strong>
                      <button
                        type="button"
                        onClick={() => {
                          window.dispatchEvent(
                            new CustomEvent("signal-desk:inspect-lineage", {
                              detail: {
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
                                    ? [{
                                        stage: "AgentOS Run",
                                        label: `${proposal.agentos_run.id} (gate ${proposal.agentos_run.human_gate_status ?? "pending"})`,
                                        href: `/agents?run=${encodeURIComponent(proposal.agentos_run.id)}`,
                                        status: proposal.agentos_run.status,
                                      }]
                                    : []),
                                  {
                                    stage: "Resolution",
                                    label: proposal.replan_decision
                                      ? `Replan ${proposal.replan_decision.decision.replaceAll("_", " ")} (${proposal.replan_decision.comparison})`
                                      : proposal.review
                                        ? `Reviewed: ${proposal.review.decision.replaceAll("_", " ")}`
                                        : "Awaiting independent review / resolution",
                                    status: proposal.state,
                                  },
                                ],
                              },
                            })
                          );
                        }}
                      >
                        Inspect lineage
                      </button>
                    </div>
                    <p>{proposal.objective}</p>
                    {proposal.reopening && <p>Reopened KPI outcome · prior resolution <Link href={`#outcome-${proposal.reopening.resolved_outcome_ref}`}>Inspect prior resolved outcome</Link> · later breach <Link href={`#outcome-${proposal.reopening.trigger_outcome_ref}`}>Inspect later breach outcome</Link> · reviewed by {proposal.reopening.reviewer_id}</p>}
                    <p className="muted">Source KPI outcome <Link href={`#outcome-${proposal.outcome_ref}`}>Inspect originating outcome</Link> · proposal {proposal.sha256.slice(0, 16)}… · authored by {proposal.authored_by}</p>
                    <ol>{proposal.proposed_steps.map((step) => <li key={step}>{step.replaceAll("_", " ")}</li>)}</ol>
                    {proposal.review ? (
                      <p>Reviewed by {proposal.review.reviewer_id} · {proposal.review.decision} · {proposal.review.rationale}</p>
                    ) : (
                      <form onSubmit={(event) => {
                        event.preventDefault();
                        const form = new FormData(event.currentTarget);
                        void runLocalKpiAction(`/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/reviews`, "POST", {
                          decision: form.get("followup_decision"), rationale: form.get("followup_rationale"),
                        });
                      }}>
                        <fieldset disabled={localKpiBusy}>
                          <label>Proposal review <select name="followup_decision"><option value="accept_for_internal_followup">Accept for internal follow-up</option><option value="request_revision">Request revision</option><option value="reject">Reject</option></select></label>
                          <label>Rationale <textarea name="followup_rationale" required minLength={10} maxLength={2000} defaultValue="The proposed local measurement loop is bounded and preserves human control." /></label>
                          <button className="action" type="submit">Record independent proposal review</button>
                        </fieldset>
                      </form>
                    )}
                    {proposal.reopening && proposal.review?.decision === "accept_for_internal_followup" && !proposal.replan_decision && (
                      <form onSubmit={(event) => {
                        event.preventDefault();
                        const form = new FormData(event.currentTarget);
                        void runLocalKpiAction(`/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/replan-decisions`, "POST", {
                          decision: form.get("replan_decision"), comparison: form.get("replan_comparison"), rationale: form.get("replan_rationale"),
                        });
                      }}>
                        <fieldset disabled={localKpiBusy}>
                          <label>Compare the later breach with the prior resolution<textarea name="replan_comparison" required minLength={20} maxLength={2000} defaultValue="The later same-rule benchmark breaches the threshold after the previous repeat measurement resolved it." /></label>
                          <label>AgentOS replan decision <select name="replan_decision"><option value="accept_replan">Accept bounded replan</option><option value="request_more_evidence">Request more evidence</option><option value="reject">Reject replan</option></select></label>
                          <label>Rationale <textarea name="replan_rationale" required minLength={10} maxLength={2000} defaultValue="The prior closure and later breach are pinned; continue only through the separate work-plan review gate." /></label>
                          <button className="action" type="submit">Record independent replan decision</button>
                        </fieldset>
                      </form>
                    )}
                    {proposal.replan_decision && <p>AgentOS replan · {proposal.replan_decision.decision.replaceAll("_", " ")} · authenticated actor {proposal.replan_decision_authenticated_reviewer_id ?? "unknown"} · {proposal.replan_decision.comparison}</p>}
                    {proposal.replan_decision?.decision === "accept_replan" && !proposal.replan_fabric_plan && (
                      <form onSubmit={(event) => {
                        event.preventDefault();
                        const form = new FormData(event.currentTarget);
                        void runLocalKpiAction(`/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/replan-fabric-plans`, "POST", {
                          seq_len: Number(form.get("fabric_seq_len")), batch_size: Number(form.get("fabric_batch_size")),
                          output_tokens: Number(form.get("fabric_output_tokens")), device_memory_gb: Number(form.get("fabric_memory_gb")),
                          ttft_sla_ms: Number(form.get("fabric_ttft_ms")), tpot_sla_ms: Number(form.get("fabric_tpot_ms")),
                        });
                      }}>
                        <fieldset disabled={localKpiBusy}>
                          <label>Revised Fabric assumptions · sequence length <input name="fabric_seq_len" type="number" min="1" max="262144" defaultValue="2048" required /></label>
                          <label>Batch size <input name="fabric_batch_size" type="number" min="1" max="8192" defaultValue="8" required /></label>
                          <label>Output tokens <input name="fabric_output_tokens" type="number" min="1" max="32768" defaultValue="128" required /></label>
                          <label>Operator memory ceiling (GB) <input name="fabric_memory_gb" type="number" min="1" max="512" step="any" defaultValue="80" required /></label>
                          <label>TTFT ceiling (ms) <input name="fabric_ttft_ms" type="number" min="1" step="any" defaultValue="3000" required /></label>
                          <label>TPOT ceiling (ms) <input name="fabric_tpot_ms" type="number" min="1" step="any" defaultValue="50" required /></label>
                          <button className="action" type="submit">Generate pinned simulated Fabric plan</button>
                        </fieldset>
                      </form>
                    )}
                    {proposal.replan_fabric_plan && (
                      <section className="card" style={{ marginTop: ".7rem" }}>
                        <strong>Fabric PlanBundle · {proposal.replan_fabric_plan.candidates.length} simulated candidates</strong>
                        <p className="muted">Plan {proposal.replan_fabric_plan.id} · SHA-256 {proposal.replan_fabric_plan_sha256?.slice(0, 20)}… · no candidate selected; public claims and simulation authorization remain disabled.</p>
                        {proposal.replan_fabric_plan.candidates.slice(0, 3).map((candidate) => <p key={candidate.candidate_id}>
                          {candidate.candidate_id} · {candidate.metrics.map((metric) => `${metric.metric} ${number(metric.value)} ${metric.evidence_class}`).join(" · ")}
                        </p>)}
                        {proposal.replan_fabric_plan_review ? (
                          <p>Plan Meaning Review · {proposal.replan_fabric_plan_review.decision.replaceAll("_", " ")} · authenticated actor {proposal.replan_fabric_plan_review_authenticated_reviewer_id ?? "unknown"} · simulation authorization remains false.</p>
                        ) : (
                          <form onSubmit={(event) => {
                            event.preventDefault();
                            const form = new FormData(event.currentTarget);
                            void runLocalKpiAction(`/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/replan-fabric-plan-reviews`, "POST", {
                              decision: form.get("fabric_meaning_decision"), rationale: form.get("fabric_meaning_rationale"),
                            });
                          }}>
                            <fieldset disabled={localKpiBusy}>
                              <label>Independent Plan Meaning Review <select name="fabric_meaning_decision"><option value="accept_plan_meaning">Accept plan meaning</option><option value="request_revision">Request revision</option><option value="reject">Reject</option></select></label>
                              <label>Rationale <textarea name="fabric_meaning_rationale" required minLength={10} maxLength={2000} defaultValue="The pinned comparison, operator assumptions, and simulated estimates are clear for planning." /></label>
                              <button className="action" type="submit">Record independent Fabric plan review</button>
                            </fieldset>
                          </form>
                        )}
                        {proposal.replan_fabric_plan_review?.decision === "accept_plan_meaning" && !proposal.replan_simulation_authorization && (
                          <form onSubmit={(event) => {
                            event.preventDefault();
                            const form = new FormData(event.currentTarget);
                            void runLocalKpiAction(`/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/replan-fabric-simulations`, "POST", {
                              selected_candidate_id: form.get("fabric_simulation_candidate"), rationale: form.get("fabric_simulation_rationale"),
                            });
                          }}>
                            <fieldset disabled={localKpiBusy}>
                              <label>Candidate for one local simulation <select name="fabric_simulation_candidate" required defaultValue="">
                                <option value="" disabled>Select a reviewed candidate</option>
                                {proposal.replan_fabric_plan.candidates.map((candidate) => <option key={candidate.candidate_id} value={candidate.candidate_id}>{candidate.candidate_id}</option>)}
                              </select></label>
                              <label>Separate simulation authorization rationale <textarea name="fabric_simulation_rationale" required minLength={10} maxLength={2000} defaultValue="Authorize one bounded deterministic local simulation of the independently reviewed candidate." /></label>
                              <button className="action" type="submit">Authorize and run local simulation</button>
                            </fieldset>
                          </form>
                        )}
                        {proposal.replan_experiment && proposal.replan_simulation_authorization && (
                          <div>
                            <p>Local Fabric simulation · {proposal.replan_experiment.status} · candidate {proposal.replan_simulation_authorization.selected_candidate_id} · authenticated actor {proposal.replan_simulation_authorization_authenticated_reviewer_id ?? "unknown"}</p>
                            <p>{proposal.replan_experiment.observations.map((value) => `${value.metric} ${number(value.value)} (${value.evidence_class})`).join(" · ")}</p>
                            <p className="muted">ExperimentRun {proposal.replan_experiment.id} · result SHA-256 {proposal.replan_experiment.artifacts[0]?.sha256.slice(0, 20)}… · local simulation only; measurement and claims remain separately gated.</p>
                          </div>
                        )}
                        {proposal.replan_experiment && !proposal.replan_benchmark && (
                          <form onSubmit={(event) => {
                            event.preventDefault();
                            const form = new FormData(event.currentTarget);
                            void runLocalKpiAction(`/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/replan-fabric-measurements`, "POST", {
                              rationale: form.get("fabric_measurement_rationale"),
                            });
                          }}>
                            <fieldset disabled={localKpiBusy}>
                              <label>Separate local measurement authorization rationale <textarea name="fabric_measurement_rationale" required minLength={10} maxLength={2000} defaultValue="Authorize five bounded local planner timing samples for this reviewed plan." /></label>
                              <button className="action" type="submit">Authorize and measure local planner</button>
                            </fieldset>
                          </form>
                        )}
                        {proposal.replan_benchmark && proposal.replan_measurement_authorization && (
                          <div>
                            <p>Local planner measurement · median {number(proposal.replan_benchmark.benchmark.median_ms)} ms · range {number(proposal.replan_benchmark.benchmark.minimum_ms)}–{number(proposal.replan_benchmark.benchmark.maximum_ms)} ms · {proposal.replan_benchmark.benchmark.measured_iterations} samples · authenticated actor {proposal.replan_measurement_authorization_authenticated_reviewer_id ?? "unknown"}</p>
                            <p className="muted">{proposal.replan_benchmark.benchmark.measurement_class}: {proposal.replan_benchmark.benchmark.note} No model, provider, hardware, live KPI, or public Atlas claim is established.</p>
                          </div>
                        )}
                      </section>
                    )}
                    {proposal.review?.decision === "accept_for_internal_followup" && !proposal.agentos_run && (!proposal.reopening || proposal.replan_decision?.decision === "accept_replan") && (
                      <button className="action" disabled={localKpiBusy} onClick={() => void runLocalKpiAction(`/departments/local-kpi-followups/${encodeURIComponent(proposal.id)}/runs`, "POST", {})}>
                        Prepare AgentOS work plan
                      </button>
                    )}
                    {proposal.agentos_run && (
                      <p>
                        AgentOS run · {proposal.agentos_run.status} · work plan {proposal.agentos_run.work_plan_sha256?.slice(0, 16) || "preparing"}… · human gate {proposal.agentos_run.human_gate_status || "queued"} ·{" "}
                        <a href={`/agents?run=${encodeURIComponent(proposal.agentos_run.id)}`}>Open AgentOS work plan</a>
                      </p>
                    )}
                    {proposal.agentos_run?.plan_review?.decision === "accept_work_plan_for_future_measurement" && !proposal.measurement && (
                      <form onSubmit={(event) => {
                        event.preventDefault();
                        const form = new FormData(event.currentTarget);
                        void runLocalKpiAction(`/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/measurements`, "POST", {
                          rationale: form.get("measurement_authorization_rationale"),
                        });
                      }}>
                        <fieldset disabled={localKpiBusy}>
                          <p>This separate approval authorizes only one five-sample, two-second local Fabric planner timing run. It grants no provider, hardware, deployment, or public-claim authority.</p>
                          {proposal.measurement_authorization && <p>Authorization already recorded by {proposal.measurement_authorization.reviewer_id}; retrying this action resumes the same bounded measurement.</p>}
                          <label>Measurement authorization rationale <textarea name="measurement_authorization_rationale" required minLength={10} maxLength={2000} defaultValue="Authorize only the pinned five-sample local Fabric planner benchmark and nothing external." /></label>
                          <button className="action" type="submit">Authorize and run repeat measurement</button>
                        </fieldset>
                      </form>
                    )}
                    {proposal.measurement && (
                      <p>Repeat measurement · median {proposal.measurement.measured_median_ms.toFixed(3)} ms vs baseline {proposal.measurement.baseline_median_ms.toFixed(3)} ms ({proposal.measurement.change_from_baseline}, {proposal.measurement.median_delta_ms.toFixed(3)} ms) · sample range {proposal.measurement.measured_sample_range_ms[0].toFixed(3)}–{proposal.measurement.measured_sample_range_ms[1].toFixed(3)} ms · {proposal.measurement.comparison.replaceAll("_", " ")} · independent KPI evaluation required.</p>
                    )}
                  </article>
                ))}
                <ul>{localKpi.data.evidence_limits.map((limit) => <li key={limit}>{limit}</li>)}</ul>
              </>
            )}
          </section>
          <section className="panel" id="snapshot-notes" style={{ marginTop: "1rem" }}>
            <h2>How to read this snapshot</h2>
            <ul>{data.limits.map((limit) => <li key={limit}>{limit}</li>)}</ul>
          </section>
        </>
      )}
      <OperationsGovernancePanel />
    </>
  );
}
