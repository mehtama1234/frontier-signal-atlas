"use client";
import { useEffect, useState } from "react";
import { requestWithBearer, words } from "../../lib/api";
import {
  curatorIdentityError,
  formatFeedbackQueueError,
  partitionFeedbackQueue,
  pinnedSourceHref,
  type FeedbackQueueItem,
  type FeedbackReview,
} from "./atlasHelpers";

export function AtlasFields({ items }: { items: [string, string | undefined][] }) {
  return (
    <dl>
      {items
        .filter(([, v]) => v)
        .map(([k, v]) => (
          <div key={k}>
            <dt>{words(k)}</dt>
            <dd>{v}</dd>
          </div>
        ))}
    </dl>
  );
}

export function AtlasFeedbackQueue({ onError }: { onError: (msg: string) => void }) {
  const [refresh, setRefresh] = useState(0);
  const [tokenDraft, setTokenDraft] = useState("");
  const [curatorToken, setCuratorToken] = useState("");
  const [queue, setQueue] = useState<FeedbackQueueItem[] | null>(null);
  const [queueError, setQueueError] = useState("");
  const [connecting, setConnecting] = useState(false);
  const [showReviewed, setShowReviewed] = useState(false);
  const [decision, setDecision] = useState<Record<string, FeedbackReview["decision"]>>({});
  const [rationale, setRationale] = useState<Record<string, string>>({});
  const [busyId, setBusyId] = useState("");

  useEffect(() => {
    const syncReviewFilter = () => {
      setShowReviewed(new URLSearchParams(window.location.search).get("review") === "recorded");
    };
    syncReviewFilter();
    window.addEventListener("popstate", syncReviewFilter);
    return () => window.removeEventListener("popstate", syncReviewFilter);
  }, []);

  function selectReviewFilter(reviewed: boolean) {
    const url = new URL(window.location.href);
    if (reviewed) url.searchParams.set("review", "recorded");
    else url.searchParams.delete("review");
    window.history.pushState({}, "", url);
    setShowReviewed(reviewed);
  }

  useEffect(() => {
    if (!curatorToken) {
      setQueue(null);
      return;
    }
    let active = true;
    requestWithBearer<FeedbackQueueItem[]>(
      "/platform/feedback/proposals?refresh=" + refresh,
      curatorToken,
    )
      .then((items) => {
        if (active) {
          setQueue(items);
          setQueueError("");
        }
      })
      .catch((e: unknown) => {
        if (active) {
          setQueue(null);
          setQueueError(curatorIdentityError(e));
        }
      });
    return () => {
      active = false;
    };
  }, [curatorToken, refresh]);

  const data = queue;
  const error = queueError;
  const { pending, reviewed } = partitionFeedbackQueue(data);
  const visible = showReviewed ? reviewed : pending;

  return (
    <section className="feedback-queue" aria-label="Atlas feedback proposal review queue">
      <section className="panel feedback-intro">
        <div className="row">
          <div>
            <div className="eyebrow">Atlas-owned · human gate</div>
            <h2>Feedback proposal review</h2>
          </div>
          <span className="tag">{pending.length} awaiting review</span>
        </div>
        <p className="muted">
          Inspect the source hashes, run decision, and evidence labels before recording a decision.
          Accept means research follow-up only. This queue cannot publish claims or authorize execution.
          The reviewer subject is only as trustworthy as the configured identity provider; local fixture identities do not prove a real person.
        </p>
        {!curatorToken ? (
          <form
            className="columns"
            onSubmit={async (event) => {
              event.preventDefault();
              const credential = tokenDraft.trim();
              if (!credential) return;
              setConnecting(true);
              setQueueError("");
              try {
                await requestWithBearer<FeedbackQueueItem[]>(
                  "/platform/feedback/proposals",
                  credential,
                );
                setCuratorToken(credential);
                setTokenDraft("");
              } catch (e) {
                const message = curatorIdentityError(e);
                setQueueError(
                  message.includes("Reviewer session required") || message.includes("identity")
                    ? "This credential is not a valid signed Atlas curator identity."
                    : message,
                );
              } finally {
                setConnecting(false);
              }
            }}
          >
            <label>
              Atlas curator access key
              <input
                aria-label="Atlas curator access key"
                type="password"
                autoComplete="off"
                value={tokenDraft}
                onChange={(event) => setTokenDraft(event.target.value)}
                placeholder="Signed curator access key"
              />
              <small className="muted">
                Requires Atlas feedback read and review permissions. Kept in memory for this page only.
              </small>
            </label>
            <button className="primary" disabled={connecting || !tokenDraft.trim()}>
              {connecting ? "Checking access…" : "Connect curator identity"}
            </button>
          </form>
        ) : (
          <div className="row">
            <span className="muted" role="status">
              Curator identity connected for this page.
            </span>
            <button
              onClick={() => {
                setCuratorToken("");
                setQueue(null);
                setQueueError("");
              }}
            >
              Disconnect curator
            </button>
          </div>
        )}
        <div className="row">
          <div className="tabs" role="group" aria-label="Proposal review filter">
            <button
              aria-pressed={!showReviewed}
              className={!showReviewed ? "sel" : ""}
              onClick={() => selectReviewFilter(false)}
            >
              Awaiting review ({pending.length})
            </button>
            <button
              aria-pressed={showReviewed}
              className={showReviewed ? "sel" : ""}
              onClick={() => selectReviewFilter(true)}
            >
              Decisions recorded ({reviewed.length})
            </button>
          </div>
          <button onClick={() => setRefresh((value) => value + 1)}>Refresh queue</button>
        </div>
      </section>
      {error && (
        <p className="error" role="alert">
          {formatFeedbackQueueError(error)}
        </p>
      )}
      {curatorToken && !data && !error && (
        <p className="muted" role="status">
          Loading Atlas feedback proposals…
        </p>
      )}
      {data && visible.length === 0 && (
        <p className="empty">
          {showReviewed
            ? "No review decisions have been recorded."
            : "No proposals are awaiting review."}
        </p>
      )}
      <div className="stack">
        {visible.map(({ proposal: item, review }) => {
          const proposal = item.proposal;
          const selectedDecision = decision[item.id] || "accept";
          const reason = rationale[item.id] || "";
          return (
            <article className="panel feedback-proposal" key={item.id}>
              <div className="row">
                <div>
                  <div className="eyebrow">
                    {review ? "Decision recorded" : "Needs curator review"}
                  </div>
                  <h2>{proposal.source.mission_ref || item.id}</h2>
                </div>
                <span className="tag">
                  {review ? words(review.decision) : words(proposal.status)}
                </span>
              </div>
              <div className="kpis feedback-kpis">
                <div className="card">
                  <span className="muted">Task quality</span>
                  <div className="big">
                    {proposal.task_quality?.value ?? "Unknown"}
                    {proposal.task_quality?.unit ? ` ${proposal.task_quality.unit}` : ""}
                  </div>
                  <span className="tag">
                    {words(proposal.task_quality?.evidence_class || "unavailable")}
                  </span>
                </div>
                <div className="card">
                  <span className="muted">AgentOS receipt</span>
                  <div className="big">{words(proposal.decision.value)}</div>
                  <span className="tag">{words(proposal.decision.gate_status)}</span>
                </div>
                <div className="card">
                  <span className="muted">Authorization</span>
                  <div className="big">Held</div>
                  <span className="tag">claims false · promotion false</span>
                </div>
              </div>
              {proposal.decision.rationale && (
                <p className="muted">{proposal.decision.rationale}</p>
              )}
              <details>
                <summary>Inspect source record and run evidence</summary>
                <AtlasFields
                  items={[
                    ["AgentOS run", proposal.source.agentos_run_id],
                    ["Mission", proposal.source.mission_ref],
                    ["Mission fingerprint", proposal.source.mission_sha256],
                    ["Plan", proposal.source.plan_ref],
                    ["Plan fingerprint", proposal.source.plan_sha256],
                    ["Proposal fingerprint", item.proposal_sha256],
                    ["Submitted", item.created_at],
                  ]}
                />
                <h3>Evidence bundles</h3>
                {(proposal.source.evidence_bundles || []).length ? (
                  <ul className="hash-list">
                    {proposal.source.evidence_bundles?.map((bundle) => (
                      <li key={bundle.id}>
                        <strong>{bundle.id}</strong>
                        <code>{bundle.sha256}</code>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="muted">No evidence bundle references are present.</p>
                )}
                <h3>Contract digests</h3>
                <ul className="hash-list">
                  {Object.entries(proposal.source.contracts || {}).map(([name, contract]) => (
                    <li key={name}>
                      <strong>
                        {name} · {contract.id}
                      </strong>
                      <code>{contract.sha256}</code>
                    </li>
                  ))}
                </ul>
                <h3>Source documents</h3>
                {(proposal.source.source_refs || []).length ? (
                  <ul className="hash-list">
                    {proposal.source.source_refs?.map((source) => {
                      const href = pinnedSourceHref(source);
                      return (
                        <li key={source.source_id}>
                          <strong>{source.source_ref}</strong>
                          <code>
                            {source.repository} · {source.revision_kind} {source.revision}
                          </code>
                          <code>
                            Verified source fingerprint {source.source_sha256} · {source.inspection_scope} ·{" "}
                            {source.access_class}
                          </code>
                          {href && (
                            <a href={href} target="_blank" rel="noreferrer">
                              Open pinned source ↗
                            </a>
                          )}
                        </li>
                      );
                    })}
                  </ul>
                ) : (
                  <p className="muted">No source documents are available to inspect.</p>
                )}
              </details>
              {review ? (
                <section className="feedback-decision" aria-label="Recorded curator decision">
                  <div className="row">
                    <strong>
                      {review.decision === "accept"
                        ? "Accepted for research follow-up"
                        : review.decision === "revise"
                          ? "Revision requested"
                          : "Proposal rejected"}
                    </strong>
                    <span className="tag">{review.created_at}</span>
                  </div>
                  <p>{review.rationale}</p>
                  <small className="muted">
                    Reviewer subject: {review.reviewed_by} · claims and promotion remain disabled.
                  </small>
                </section>
              ) : (
                <form
                  className="feedback-decision"
                  onSubmit={async (event) => {
                    event.preventDefault();
                    setBusyId(item.id);
                    onError("");
                    try {
                      if (!curatorToken) {
                        throw new Error(
                          "Connect an Atlas curator identity before recording a decision.",
                        );
                      }
                      await requestWithBearer(
                        "/platform/feedback/proposals/" + encodeURIComponent(item.id) + "/reviews",
                        curatorToken,
                        "POST",
                        {
                          decision: selectedDecision,
                          rationale: reason.trim(),
                          proposal_sha256: item.proposal_sha256,
                        },
                      );
                      setRationale((old) => ({ ...old, [item.id]: "" }));
                      setRefresh((value) => value + 1);
                    } catch (e) {
                      onError(String(e));
                    } finally {
                      setBusyId("");
                    }
                  }}
                >
                  <div className="columns">
                    <label>
                      Curator decision
                      <select
                        aria-label={`Decision for ${item.id}`}
                        value={selectedDecision}
                        onChange={(event) =>
                          setDecision((old) => ({
                            ...old,
                            [item.id]: event.target.value as FeedbackReview["decision"],
                          }))
                        }
                      >
                        <option value="accept">Accept for research follow-up</option>
                        <option value="revise">Request revision</option>
                        <option value="reject">Reject proposal</option>
                      </select>
                    </label>
                    <label>
                      Decision rationale
                      <textarea
                        aria-label={`Rationale for ${item.id}`}
                        required
                        minLength={1}
                        maxLength={4000}
                        placeholder="Record what you checked and why this proposal should proceed, change, or stop."
                        value={reason}
                        onChange={(event) =>
                          setRationale((old) => ({ ...old, [item.id]: event.target.value }))
                        }
                      />
                    </label>
                  </div>
                  <p className="muted">
                    Your decision is append-only and tied to this proposal hash. It cannot change
                    Atlas claims, signals, publication, or execution permissions.
                  </p>
                  <button className="primary" disabled={busyId === item.id || !reason.trim()}>
                    {busyId === item.id ? "Recording decision…" : "Record curator decision"}
                  </button>
                </form>
              )}
            </article>
          );
        })}
      </div>
    </section>
  );
}
