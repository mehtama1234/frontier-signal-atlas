"use client";
import Link from "next/link";
import type { Summary } from "../../app/operations/types";
import { formatAgeSeconds, formatCount } from "./operationsHelpers";

export type OperationsAgentQueueSectionProps = {
  jobs: Summary["agent_jobs"];
};

export function OperationsAgentQueueSection({ jobs }: OperationsAgentQueueSectionProps) {
  return (
    <>
      <section className="panel" id="agentos-work-queue">
        <h2>AgentOS work queue</h2>
        <div className="kpis">
          {[
            ["Queued", jobs.queued],
            ["Running", jobs.running],
            ["Failed jobs", jobs.failed],
            ["Expired leases", jobs.expired_leases],
            ["Oldest queued", formatAgeSeconds(jobs.oldest_queued_age_seconds)],
            ["Verifier failures", jobs.verifier_failures],
            ["Budget exhaustion", jobs.budget_exhaustions],
            ["Provider attempts", jobs.provider_attempts_reserved],
          ].map(([label, value]) => (
            <div className="card" key={String(label)}>
              <div className="muted">{label}</div>
              <div className="big">{typeof value === "number" ? formatCount(value) : value}</div>
            </div>
          ))}
        </div>
        <div className="row" style={{ marginTop: "0.8rem" }}>
          <span>Runs completed · {formatCount(jobs.run_statuses.completed)}</span>
          <span>Halted · {formatCount(jobs.run_statuses.halted)}</span>
          <span>Aborted · {formatCount(jobs.run_statuses.aborted)}</span>
          <span>Provider errors · {formatCount(jobs.provider_results_raised)}</span>
        </div>
        <p className="muted" style={{ marginTop: "0.8rem" }}>
          Tenant concurrency cap · {jobs.tenant_concurrency_limit_effective ?? "disabled"}
          {jobs.tenant_concurrency_limit_effective != null ? ` (${jobs.tenant_concurrency_scope})` : ""}
          {jobs.tenant_concurrency_limit_effective !== jobs.tenant_concurrency_limit && jobs.tenant_concurrency_limit != null
            ? ` · configured ${jobs.tenant_concurrency_limit}; shared effective cap ${jobs.tenant_concurrency_limit_effective ?? "disabled"}`
            : ""}
        </p>
      </section>
      <section className="panel" id="expired-leases" aria-label="Expired AgentOS lease recovery queue" style={{ marginTop: "1rem" }}>
        <h2>Expired lease recovery</h2>
        <p className="muted">These tenant-owned jobs have expired worker leases. The scheduler recovers them automatically; inspect the verified run history to understand prior attempts.</p>
        {jobs.expired_lease_recovery_queue.length === 0 ? (
          <p>No expired leases are waiting for recovery.</p>
        ) : (
          <ul>
            {jobs.expired_lease_recovery_queue.map((item) => (
              <li key={item.run_id} style={{ marginBottom: "0.8rem" }}>
                <Link href={`/agents?run=${encodeURIComponent(item.run_id)}`}>{item.run_name || item.run_id}</Link>
                <div className="muted">Run {item.run_id} · created by {item.created_by || "unknown legacy actor"} · attempts {formatCount(item.attempts)} · lease expired {formatAgeSeconds(item.expired_for_seconds)} ago</div>
                <div className="muted">Latest verified event · {item.latest_event_type || "none"}{item.latest_event_sequence != null ? ` · sequence ${formatCount(item.latest_event_sequence)}` : ""}{item.latest_event_sha256 ? ` · Fingerprint ${item.latest_event_sha256}` : ""}</div>
              </li>
            ))}
          </ul>
        )}
        {jobs.expired_lease_recovery_queue_truncated && <p className="muted">Showing the 20 oldest expired leases; additional tenant jobs are omitted from this snapshot.</p>}
      </section>
    </>
  );
}
