"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { OperationsGovernancePanel } from "../../components/OperationsGovernancePanel";
import { useData, request } from "../../lib/api";
import { OpsInstrumentWall } from "../../components/boards/OpsInstrumentWall";
import { OperationsReadinessStrip } from "../../components/operations/OperationsReadinessStrip";
import { OperationsLocalKpiSection } from "../../components/operations/OperationsLocalKpiSection";
import {
  OPERATIONS_JUMP_LINKS,
  computeLeaseCountdown,
  computeQueueUtilization,
  filterRecordedDispositions,
  formatAgeSeconds,
  formatCount,
  formatTokenLabel,
  normalizeWorkerStatus,
  type LabAuditPacket,
  type LocalKpiState,
  type Summary,
} from "../../components/operations/operationsHelpers";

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
      <OperationsReadinessStrip />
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
            {OPERATIONS_JUMP_LINKS.map(([id, label]) => <a key={id} href={`#${id}`}>{label}</a>)}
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
                ["Oldest queued", formatAgeSeconds(jobs!.oldest_queued_age_seconds)],
                ["Verifier failures", jobs!.verifier_failures],
                ["Budget exhaustion", jobs!.budget_exhaustions],
                ["Provider attempts", jobs!.provider_attempts_reserved],
              ].map(([label, value]) => (
                <div className="card" key={String(label)}>
                  <div className="muted">{label}</div>
                  <div className="big">{typeof value === "number" ? formatCount(value) : value}</div>
                </div>
              ))}
            </div>
            <div className="row" style={{ marginTop: "0.8rem" }}>
              <span>Runs completed · {formatCount(jobs!.run_statuses.completed)}</span>
              <span>Halted · {formatCount(jobs!.run_statuses.halted)}</span>
              <span>Aborted · {formatCount(jobs!.run_statuses.aborted)}</span>
              <span>Provider errors · {formatCount(jobs!.provider_results_raised)}</span>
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
              <span className="tag">Worker · {normalizeWorkerStatus(data.lab_worker.status).label}</span>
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
              const { slotLimit, runningCount, queuedCount, utilPct, queuePct, barColor } =
                computeQueueUtilization(data.lab_worker.queue, data.lab_worker.concurrency_limit);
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
                    <div style={{ width: `${utilPct}%`, background: barColor, transition: "width 0.3s ease" }} />
                    {queuedCount > 0 && (
                      <div style={{ width: `${Math.min(100 - utilPct, queuePct)}%`, background: "#7ca8d6", opacity: 0.75 }} />
                    )}
                  </div>
                </div>
              );
            })()}
            {data.lab_worker.queue.active_slots.length > 0 ? (
              <ul aria-label="Active lab slots" style={{ listStyle: "none", paddingLeft: 0 }}>{data.lab_worker.queue.active_slots.map((slot) => {
                const { initialRemaining, remaining, pct, barColor } = computeLeaseCountdown(
                  slot.lease_seconds_remaining,
                  leaseTickSeconds,
                );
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
                    <Link href="/labs">{item.lab_id}</Link> · attempt {item.attempts} · {formatTokenLabel(item.decision)}
                    {item.failure_class ? ` · ${formatTokenLabel(item.failure_class)}` : ""}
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
                    <div>Source {item.source_execution_id} · {formatTokenLabel(item.source_status)}</div>
                    <div>Replay {item.replay_execution_id || "not queued"} · {formatTokenLabel(item.replay_status)}</div>
                    <strong>{formatTokenLabel(item.decision_status)}</strong>
                    {item.outcome ? <div>Outcome · {formatTokenLabel(item.outcome)}</div> : null}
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
                <div className="card" key={String(label)}><div className="muted">{label}</div><div className="big">{formatCount(value as number)}</div></div>
              ))}
            </div>
            <p className="muted">Dispatch · round robin across eligible tenants, oldest eligible job first within each tenant. Leases renew during execution. Queue details below are private to your tenant.</p>
            {data.lab_worker.queue.oldest_queued ? (
              <p>Oldest queued · <Link href="/labs">{data.lab_worker.queue.oldest_queued.lab_id}</Link> · {formatAgeSeconds(data.lab_worker.queue.oldest_queued.age_seconds)} waiting · {data.lab_worker.queue.oldest_queued.attempts} prior attempts</p>
            ) : <p>No queued lab jobs for this tenant.</p>}
            <h3>Recent attempts needing attention</h3>
            {data.lab_worker.recent_attention.length === 0 ? (
              <p>No rejected, failed, timed-out, or interrupted lab attempts for this tenant.</p>
            ) : (
              <ul>{data.lab_worker.recent_attention.map((attempt) => (
                <li key={attempt.execution_id}>
                  <Link href="/labs">{attempt.lab_id}</Link> · {formatTokenLabel(attempt.status)} · {new Date(attempt.updated_at).toLocaleString()}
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
                  {filterRecordedDispositions(data.lab_worker.queue.replay_disposition_items)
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
                    <div className="muted">Run {item.run_id} · created by {item.created_by || "unknown legacy actor"} · attempts {formatCount(item.attempts)} · lease expired {formatAgeSeconds(item.expired_for_seconds)} ago</div>
                    <div className="muted">Latest verified event · {item.latest_event_type || "none"}{item.latest_event_sequence != null ? ` · sequence ${formatCount(item.latest_event_sequence)}` : ""}{item.latest_event_sha256 ? ` · SHA-256 ${item.latest_event_sha256}` : ""}</div>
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
                  <div className="big">{formatCount(value as number)}</div>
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
                  <div className="big">{formatCount(value as number)}</div>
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
              <div className="card"><div className="muted">Candidate observations</div><div className="big">{formatCount(evidence!.tenant_candidate_observations)}</div></div>
              <div className="card"><div className="muted">With source and evidence</div><div className="big">{formatCount(evidence!.observations_with_source_and_evidence)}</div></div>
              <div className="card"><div className="muted">With run or hardware link</div><div className="big">{formatCount(evidence!.observations_with_run_or_hardware_link)}</div></div>
              <div className="card"><div className="muted">Latest activity</div><div className="big">{formatAgeSeconds(evidence!.latest_activity_age_seconds)}</div></div>
            </div>
            <p className="muted" style={{ marginTop: "0.8rem" }}>
              Latest observation or run: {evidence!.latest_observation_or_run_at ? new Date(evidence!.latest_observation_or_run_at).toLocaleString() : "none"}
              {" · "}Latest publication event: {evidence!.latest_publication_event_at ? new Date(evidence!.latest_publication_event_at).toLocaleString() : "none"}
            </p>
          </section>
          <OperationsLocalKpiSection
            canManageLabQueue={data.can_manage_lab_queue}
            auditPackets={auditPackets.data ?? undefined}
            localKpi={localKpi}
            localKpiBusy={localKpiBusy}
            localKpiError={localKpiError}
            onRunAction={runLocalKpiAction}
          />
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
