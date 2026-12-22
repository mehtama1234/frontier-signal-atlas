"use client";
import type { Summary } from "../../app/operations/types";
import { formatAgeSeconds, formatCount } from "./operationsHelpers";

export type OperationsPublicationAndEvidenceSectionProps = {
  publication: Summary["publication"];
  evidence: Summary["evidence"];
};

export function OperationsPublicationAndEvidenceSection({
  publication,
  evidence,
}: OperationsPublicationAndEvidenceSectionProps) {
  return (
    <>
      <section className="panel" id="publication-flow" style={{ marginTop: "1rem" }}>
        <h2>Publication flow</h2>
        <div className="kpis">
          {[
            ["Tenant proposals", publication.tenant_watchlist_proposals],
            ["Without delivery report", publication.proposals_without_delivery_report],
            ["Publisher failures", publication.publisher_failures],
            ["Publisher successes", publication.publisher_successes],
            ["CI pending", publication.ci_pending],
            ["CI failures", publication.ci_failures],
            ["CI successes", publication.ci_successes],
            ["Authenticated CI events", publication.authenticated_ci_event_count],
            ["Event integrity failures", publication.event_integrity_failures],
          ].map(([label, value]) => (
            <div className="card" key={String(label)}>
              <div className="muted">{label}</div>
              <div className="big">{formatCount(value as number)}</div>
            </div>
          ))}
        </div>
        <p className="muted" style={{ marginTop: "0.8rem" }}>
          Publisher outcomes are {publication.publisher_result_source}. Authenticated CI events are counted separately.
        </p>
      </section>
      <section className="panel" id="review-ledger-activity" style={{ marginTop: "1rem" }}>
        <h2>Shared review ledger activity</h2>
        <div className="kpis">
          {[
            ["Your proposals", publication.shared_review_ledger_proposals_created_by_principal],
            ["Without tenant delivery report", publication.shared_review_ledger_proposals_without_tenant_delivery_report],
            ["Publisher failures", publication.shared_review_ledger_publisher_failures],
            ["Publisher successes", publication.shared_review_ledger_publisher_successes],
            ["CI pending", publication.shared_review_ledger_ci_pending],
            ["CI failures", publication.shared_review_ledger_ci_failures],
            ["CI successes", publication.shared_review_ledger_ci_successes],
            ["Event integrity failures", publication.shared_review_ledger_event_integrity_failures],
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
          <div className="card"><div className="muted">Candidate observations</div><div className="big">{formatCount(evidence.tenant_candidate_observations)}</div></div>
          <div className="card"><div className="muted">With source and evidence</div><div className="big">{formatCount(evidence.observations_with_source_and_evidence)}</div></div>
          <div className="card"><div className="muted">With run or hardware link</div><div className="big">{formatCount(evidence.observations_with_run_or_hardware_link)}</div></div>
          <div className="card"><div className="muted">Latest activity</div><div className="big">{formatAgeSeconds(evidence.latest_activity_age_seconds)}</div></div>
        </div>
        <p className="muted" style={{ marginTop: "0.8rem" }}>
          Latest observation or run: {evidence.latest_observation_or_run_at ? new Date(evidence.latest_observation_or_run_at).toLocaleString() : "none"}
          {" · "}Latest publication event: {evidence.latest_publication_event_at ? new Date(evidence.latest_publication_event_at).toLocaleString() : "none"}
        </p>
      </section>
    </>
  );
}
