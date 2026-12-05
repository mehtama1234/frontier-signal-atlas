"use client";
import { useData } from "../../lib/api";

type Summary = {
  as_of: string;
  evidence_class: string;
  agent_jobs: {
    queued: number;
    running: number;
    failed: number;
    expired_leases: number;
    oldest_queued_age_seconds: number;
    run_statuses: Record<string, number>;
    verifier_failures: number;
    budget_exhaustions: number;
    provider_attempts_reserved: number;
    provider_results_returned: number;
    provider_results_raised: number;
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
  const { data, error } = useData<Summary>("/operations/summary");
  const jobs = data?.agent_jobs;
  const publication = data?.publication;
  const evidence = data?.evidence;
  return (
    <>
      <div className="eyebrow">Platform operations</div>
      <h1>Operations</h1>
      <p className="intro">
        A tenant-scoped snapshot of durable work, evidence links, and publication reports.
        Counts describe stored records; they are not service-level guarantees.
      </p>
      {error && <p className="error">Operations access unavailable: {error}</p>}
      {!data && !error && <p className="muted">Loading tenant operations…</p>}
      {data && (
        <>
          <div className="row" style={{ margin: "1rem 0" }}>
            <span className="tag">{data.evidence_class}</span>
            <span className="muted">Snapshot: {new Date(data.as_of).toLocaleString()}</span>
          </div>
          <section className="panel">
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
          </section>
          <section className="panel" style={{ marginTop: "1rem" }}>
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
          <section className="panel" style={{ marginTop: "1rem" }}>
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
          <section className="panel" style={{ marginTop: "1rem" }}>
            <h2>How to read this snapshot</h2>
            <ul>{data.limits.map((limit) => <li key={limit}>{limit}</li>)}</ul>
          </section>
        </>
      )}
    </>
  );
}
