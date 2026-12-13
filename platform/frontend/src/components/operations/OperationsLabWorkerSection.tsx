"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import type { Summary } from "../../app/operations/types";
import { request } from "../../lib/api";
import {
  computeLeaseCountdown,
  computeQueueUtilization,
  formatAgeSeconds,
  formatCount,
  formatTokenLabel,
  normalizeWorkerStatus,
} from "./operationsHelpers";

export type OperationsLabWorkerSectionProps = {
  labWorker: Summary["lab_worker"];
  canManageLabQueue: boolean;
  onSummaryChanged: () => void;
};

export function OperationsLabWorkerSection({
  labWorker,
  canManageLabQueue,
  onSummaryChanged,
}: OperationsLabWorkerSectionProps) {
  const [queueControlBusy, setQueueControlBusy] = useState(false);
  const [queueControlError, setQueueControlError] = useState("");
  const [labAuditBusy, setLabAuditBusy] = useState(false);
  const [labAuditError, setLabAuditError] = useState("");
  const [leaseTickSeconds, setLeaseTickSeconds] = useState(0);

  useEffect(() => {
    setLeaseTickSeconds(0);
    if (!labWorker.queue.active_slots.length) return;
    const timer = window.setInterval(() => {
      setLeaseTickSeconds((seconds) => seconds + 1);
    }, 1000);
    return () => window.clearInterval(timer);
  }, [labWorker]);

  async function runQueueControl(path: string) {
    setQueueControlBusy(true);
    setQueueControlError("");
    try {
      await request(path, "POST", {});
      onSummaryChanged();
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
      onSummaryChanged();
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

  const { slotLimit, runningCount, queuedCount, utilPct, queuePct, barColor } =
    computeQueueUtilization(labWorker.queue, labWorker.concurrency_limit);

  return (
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
        <span className="tag">Worker · {normalizeWorkerStatus(labWorker.status).label}</span>
        <span className="tag">Admission · {labWorker.admission}</span>
        <span className="tag">Queue · {labWorker.queue.drain_mode}</span>
        <span>Sandbox active · {labWorker.active_executions == null ? "unknown" : `${labWorker.active_executions} / ${labWorker.concurrency_limit ?? "?"}`}</span>
        <span>Health checked · {new Date(labWorker.health_checked_at).toLocaleString()}</span>
      </div>
      <p className="muted" style={{ marginTop: "0.6rem" }}>{labWorker.capacity_note}</p>
      {labWorker.queue.drain_mode === "draining" ? (
        <p role="status">{labWorker.queue.drained
          ? "Lab queue drained. New runs remain paused until resumed."
          : `Drain requested by ${labWorker.queue.drain_requested_by ?? "operator"}; current sandboxes are finishing.`}</p>
      ) : null}
      {canManageLabQueue ? (
        <div className="row" style={{ margin: "0.7rem 0" }}>
          {labWorker.queue.drain_mode === "draining" ? (
            <button className="action" disabled={queueControlBusy} onClick={() => runQueueControl("/operations/labs/resume")}>Resume lab claims</button>
          ) : (
            <button className="action" disabled={queueControlBusy} onClick={() => runQueueControl("/operations/labs/drain")}>Drain lab queue</button>
          )}
          {queueControlError ? <span className="error" role="alert">{queueControlError}</span> : null}
        </div>
      ) : null}
      <div className="card" style={{ margin: "0.7rem 0", padding: "0.75rem" }} aria-label="Queue depth and worker utilization">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: "0.35rem" }}>
          <small>Queue-depth &amp; slot meter</small>
          <small className="muted">
            Running {runningCount}/{slotLimit} ({utilPct}%) · Queued {queuedCount} · {labWorker.queue.drain_mode}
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
      {labWorker.queue.active_slots.length > 0 ? (
        <ul aria-label="Active lab slots" style={{ listStyle: "none", paddingLeft: 0 }}>{labWorker.queue.active_slots.map((slot) => {
          const { initialRemaining, remaining, pct, barColor: slotBarColor } = computeLeaseCountdown(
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
                <div style={{ width: `${pct}%`, height: "100%", background: slotBarColor, transition: "width 0.4s linear" }} />
              </div>
            </li>
          );
        })}</ul>
      ) : null}
      {labWorker.queue.recovery_items.length > 0 ? (
        <section aria-label="Lab RPC recovery decisions">
          <h3>Lab retry and recovery decisions</h3>
          <ul>{labWorker.queue.recovery_items.map((item) => (
            <li key={item.execution_id}>
              <Link href="/labs">{item.lab_id}</Link> · attempt {item.attempts} · {formatTokenLabel(item.decision)}
              {item.failure_class ? ` · ${formatTokenLabel(item.failure_class)}` : ""}
              {item.available_in_seconds != null ? ` · retry in ${item.available_in_seconds}s` : ""}
              {item.reason ? <div className="muted">{item.reason}</div> : null}
              {item.replay_of_execution_id ? <div className="muted">Replay of {item.replay_of_execution_id}</div> : null}
              {canManageLabQueue && item.replay_available ? (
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
        {labWorker.queue.replay_disposition_items.length === 0 ? (
          <p>No terminal uncertain replay pairs need review.</p>
        ) : (
          <ul>{labWorker.queue.replay_disposition_items.map((item) => (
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
      {labWorker.status === "not_configured" ? (
        <p className="muted">No dedicated worker is configured. The backend leases up to {labWorker.queue.execution_limit} lab job(s) at once; sandbox isolation and worker health depend on the deployment.</p>
      ) : labWorker.status !== "healthy" ? (
        <p className="error" role="status">The dedicated worker is not confirmed healthy. Lab runs may be rejected or fail until the local worker deployment is available.</p>
      ) : null}
      <div className="kpis">
        {[
          ["Attempts in snapshot", labWorker.attempts_in_snapshot],
          ["Queued", labWorker.queue.queued],
          ["Running", labWorker.queue.running],
          ["Oldest queue age (sec)", Math.round(labWorker.queue.oldest_queued_age_seconds)],
          ["Rejected", labWorker.attempt_counts.rejected],
          ["Timed out", labWorker.attempt_counts.timed_out],
          ["Failed", labWorker.attempt_counts.failed],
          ["Interrupted", labWorker.attempt_counts.interrupted],
        ].map(([label, value]) => (
          <div className="card" key={String(label)}><div className="muted">{label}</div><div className="big">{formatCount(value as number)}</div></div>
        ))}
      </div>
      <p className="muted">Dispatch · round robin across eligible tenants, oldest eligible job first within each tenant. Leases renew during execution. Queue details below are private to your tenant.</p>
      {labWorker.queue.oldest_queued ? (
        <p>Oldest queued · <Link href="/labs">{labWorker.queue.oldest_queued.lab_id}</Link> · {formatAgeSeconds(labWorker.queue.oldest_queued.age_seconds)} waiting · {labWorker.queue.oldest_queued.attempts} prior attempts</p>
      ) : <p>No queued lab jobs for this tenant.</p>}
      <h3>Recent attempts needing attention</h3>
      {labWorker.recent_attention.length === 0 ? (
        <p>No rejected, failed, timed-out, or interrupted lab attempts for this tenant.</p>
      ) : (
        <ul>{labWorker.recent_attention.map((attempt) => (
          <li key={attempt.execution_id}>
            <Link href="/labs">{attempt.lab_id}</Link> · {formatTokenLabel(attempt.status)} · {new Date(attempt.updated_at).toLocaleString()}
            {attempt.reason ? <div className="muted">{attempt.reason}</div> : null}
          </li>
        ))}</ul>
      )}
      <Link className="action" href="/labs">Inspect history and retry a lab</Link>
    </section>
  );
}
