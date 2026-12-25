"use client";
import { useState } from "react";
import { request, useData, words } from "../../lib/api";
import {
  buildProposalDownloadHref,
  formatDeliveryEventHeadline,
  type WatchlistObservation,
  type WatchlistProposal,
  type WatchlistProposalDeliveryEvent,
} from "./atlasHelpers";

export function AtlasWatchlistProposals({
  observations,
  selectedProposalId,
  onSelectProposalId,
  onError,
}: {
  observations: WatchlistObservation[];
  selectedProposalId: string;
  onSelectProposalId: (id: string) => void;
  onError: (msg: string) => void;
}) {
  const [proposalBusy, setProposalBusy] = useState(false);
  const [watchlistProposal, setWatchlistProposal] = useState<WatchlistProposal | null>(null);
  const [proposalDownload, setProposalDownload] = useState("");

  const watchlistProposals = useData<WatchlistProposal[]>(
    "/atlas/watchlist/observations/proposals?limit=20",
  );
  const selectedProposal = useData<WatchlistProposal>(
    selectedProposalId
      ? `/atlas/watchlist/observations/proposals/${encodeURIComponent(selectedProposalId)}`
      : "",
    undefined,
    Boolean(selectedProposalId),
  );
  const selectedProposalEvents = useData<WatchlistProposalDeliveryEvent[]>(
    selectedProposalId
      ? `/atlas/publication/watchlist_observation_candidates/${encodeURIComponent(selectedProposalId)}/events`
      : "",
    undefined,
    Boolean(selectedProposalId),
  );

  const activeProposal =
    selectedProposal.data ||
    (watchlistProposal?.id === selectedProposalId ? watchlistProposal : null);

  return (
    <>
      <section aria-label="Watchlist proposal publication">
        <p>
          Create a frozen Git proposal for the visible observations. The public artifact
          contains evidence hashes, source links, and candidate statuses; raw evidence text
          and notes stay in the database. Candidates never change canonical signal status.
        </p>
        <button
          type="button"
          disabled={proposalBusy || !observations.length}
          onClick={async () => {
            const observationIds = observations.map((item) => item.id);
            if (!observationIds.length) return;
            setProposalBusy(true);
            onError("");
            try {
              const proposal = await request<WatchlistProposal & Record<string, unknown>>(
                "/atlas/watchlist/observations/proposals",
                "POST",
                { observation_ids: observationIds },
              );
              setWatchlistProposal(proposal);
              onSelectProposalId(proposal.id);
              const proposalUrl = new URL(window.location.href);
              proposalUrl.searchParams.set("view", "watchlist");
              proposalUrl.searchParams.set("proposal", proposal.id);
              proposalUrl.searchParams.delete("observation");
              window.history.replaceState({}, "", proposalUrl);
              setProposalDownload(buildProposalDownloadHref(proposal));
            } catch (e) {
              onError(e instanceof Error ? e.message : "Proposal creation failed");
            } finally {
              setProposalBusy(false);
            }
          }}
        >
          {proposalBusy
            ? "Freezing proposal…"
            : `Prepare PR proposal for ${observations.length} observations`}
        </button>
        {watchlistProposal && proposalDownload && (
          <p aria-live="polite">
            Frozen proposal <code>{watchlistProposal.id}</code> at base{" "}
            <code>{watchlistProposal.base_revision}</code>.{" "}
            <a
              href={proposalDownload}
              download={`watchlist-proposal-${watchlistProposal.id}.json`}
            >
              Download proposal JSON
            </a>{" "}
            validate locally with{" "}
            <code>python3 scripts/publish_review_ledger_proposal.py proposal.json</code>.
            Add <code>--publish --draft</code> to open or reuse a PR when GitHub access is
            configured; the script never merges it.
          </p>
        )}
      </section>
      <section aria-label="Frozen Watchlist proposal history">
        <h3>Frozen Watchlist proposals</h3>
        {(watchlistProposals.data || []).length === 0 && (
          <p className="muted">No frozen tenant proposals yet.</p>
        )}
        {(watchlistProposals.data || []).map((proposal) => (
          <article className="card" key={proposal.id} style={{ marginTop: ".7rem" }}>
            <strong>{words(proposal.status)}</strong>
            <p>
              <a href={`/atlas?proposal=${encodeURIComponent(proposal.id)}`}>
                Inspect frozen proposal and entries
              </a>
            </p>
            <p className="muted">
              Proposal {proposal.id} · {proposal.source_observation_ids.length} observations ·
              Fingerprint {proposal.snapshot_sha256.slice(0, 16)}…
            </p>
          </article>
        ))}
      </section>
      {activeProposal && (
        <section className="panel" aria-label="Frozen Watchlist proposal details">
          <h3>Frozen proposal · {activeProposal.status.replaceAll("_", " ")}</h3>
          <p>
            Proposal {activeProposal.id} · base {activeProposal.base_revision} · created by{" "}
            {activeProposal.created_by || "unknown legacy actor"}
          </p>
          <p className="muted">
            Snapshot fingerprint {activeProposal.snapshot_sha256} · payload fingerprint{" "}
            {activeProposal.payload_sha256} · record fingerprint {activeProposal.record_sha256}
          </p>
          <ol>
            {activeProposal.payload.entries.map((entry) => (
              <li key={entry.observation_id}>
                <a href={`/atlas?observation=${encodeURIComponent(entry.observation_id)}`}>
                  Inspect observation {entry.observation_id}
                </a>
                {` · ${entry.signal_id} · ${words(entry.proposed_status)} · ${entry.observed_value} ${entry.unit} · ${entry.review_status} · ${entry.evidence_class} · evidence fingerprint ${entry.evidence_sha256.slice(0, 16)}…`}
                {entry.meaning_review_link &&
                  ` · Human Review ${entry.meaning_review_link.review_id} by ${entry.meaning_review_link.reviewer_id}`}
                {entry.agentos_run_link && (
                  <>
                    {" "}
                    ·{" "}
                    <a
                      href={`/agents?run=${encodeURIComponent(entry.agentos_run_link.agent_run_id)}`}
                    >
                      Inspect source AgentOS run
                    </a>
                  </>
                )}
              </li>
            ))}
          </ol>
        </section>
      )}
      {selectedProposalId && (
        <section className="panel" aria-label="Frozen proposal delivery history">
          <h3>Proposal delivery history</h3>
          {selectedProposalEvents.error && (
            <div className="error request-error" role="alert">
              <span>Delivery history unavailable: {selectedProposalEvents.error}</span>
              <button type="button" onClick={selectedProposalEvents.retry}>
                Retry delivery history
              </button>
            </div>
          )}
          {!selectedProposalEvents.data && !selectedProposalEvents.error && (
            <p className="muted" role="status">
              Loading tenant-scoped delivery reports…
            </p>
          )}
          {selectedProposalEvents.data?.length === 0 && (
            <p className="muted">
              No delivery reports recorded. A queued proposal has not been validated or
              published by this report ledger.
            </p>
          )}
          {selectedProposalEvents.data && selectedProposalEvents.data.length > 0 && (
            <ol>
              {selectedProposalEvents.data.map((delivery) => (
                <li key={delivery.id}>
                  <strong>{formatDeliveryEventHeadline(delivery.event)}</strong>
                  {delivery.event.branch && ` · ${delivery.event.branch}`}
                  {` · ${delivery.event.source === "github_signed_webhook" ? "authenticated GitHub workflow" : `reported by ${delivery.recorded_by || "unknown legacy actor"}`} · ${delivery.created_at ? new Date(delivery.created_at).toLocaleString() : "unknown time"}`}
                  {delivery.event.commit && ` · commit ${delivery.event.commit}`}
                  {delivery.event.pull_request_url && (
                    <>
                      {" "}
                      · <a href={delivery.event.pull_request_url}>Open reported pull request</a>
                    </>
                  )}
                  {delivery.event.workflow_url && (
                    <>
                      {" "}
                      ·{" "}
                      <a href={delivery.event.workflow_url}>
                        Inspect workflow {delivery.event.workflow_run_id}
                      </a>
                    </>
                  )}
                  {delivery.event.changed_paths && delivery.event.changed_paths.length > 0 && (
                    <div className="muted">
                      Changed paths · {delivery.event.changed_paths.join(", ")}
                    </div>
                  )}
                  <div className="muted">Append-only event fingerprint {delivery.event_sha256}</div>
                  <div className="muted">
                    Report source ·{" "}
                    {delivery.event.source === "github_signed_webhook"
                      ? "GitHub HMAC authenticated workflow event."
                      : "operator reported; authenticated GitHub CI events are counted separately."}
                  </div>
                </li>
              ))}
            </ol>
          )}
        </section>
      )}
    </>
  );
}
