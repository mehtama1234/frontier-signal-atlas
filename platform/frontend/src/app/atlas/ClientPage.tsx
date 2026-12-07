"use client";
import { useEffect, useState } from "react";
import { ApiRequestError, request, requestWithBearer, useData, colors, limits, words, Lab } from "../../lib/api";
import { WatchlistRulerBoard } from "../../components/boards/WatchlistRulerBoard";
type Theme = {
  id: string;
  slug: string;
  repo_id: string;
  title: string;
  fundamental_limit: string;
  academia_signal: string;
  industrial_lab_signal: string;
  industry_signal: string;
  gap_diagnosis: string;
};
type Detail = Theme & {
  mml_json: {
    layer_1_plain_answer?: string;
    why_ladder?: Record<string, string>;
    familiar_situation?: { what_analogy_does_not_preserve?: string };
    evidence?: { source_sha256?: string };
    review_status?: string;
    claims_allowed?: boolean;
  } | null;
  deep_survey_md?: string;
  labs: Lab[];
};
type MeaningReview = {
  id: string;
  theme_id: string;
  decision: "accept" | "revise" | "reject";
  reviewer: string;
  rationale: string;
  disproof_verified: boolean;
  review_status: string;
  claims_allowed: boolean;
  created_at: string;
  review_ledger_entry?: {
    packet_id: string;
    decision: string;
    self_grade: string;
    reviewer_note: string;
    timestamp_utc: string;
    next_revisit_utc: string;
  };
};
type Row = Record<string, string>;
type EvalResult = Row & {
  evaluation?: {
    signal_id: string;
    previous_status: string;
    proposed_status: string;
    review_status: string;
    observed_value: number;
    unit: string;
    evidence: string;
    source_url: string;
    evaluator: string;
    created_at: string;
    agentos_run_link?: AgentOSRunLink | null;
  };
};
type AgentOSRunLink = {
  agent_run_id: string;
  agent_replay_run_id: string | null;
  execution_plan_sha256: string;
  decision_receipt_sha256: string;
  replay_input_sha256: string | null;
  replay_comparison_sha256: string | null;
};
type MeaningReviewLink = {
  review_id: string;
  theme_id: string;
  reviewer_id?: string;
  source_sha256: string;
  decision: string;
  review_status: string;
  claims_allowed: boolean;
  reviewed_at: string | null;
};
type WatchlistObservation = {
  id: string;
  signal_id: string;
  proposed_status: string;
  observed_value: number;
  unit: string;
  evidence: string;
  evaluator: string | null;
  source_url: string | null;
  review_status: string;
  created_at: string;
  agentos_run_link?: AgentOSRunLink | null;
  meaning_review_link?: MeaningReviewLink | null;
};
type WatchlistProposalEntry = {
  observation_id: string;
  signal_id: string;
  proposed_status: string;
  observed_value: number;
  unit: string;
  evidence_sha256: string;
  review_status: string;
  evidence_class: string;
  agentos_run_link?: { agent_run_id: string; agent_replay_run_id: string | null } | null;
  meaning_review_link?: { review_id: string; reviewer_id: string; source_sha256: string; decision: string } | null;
};
type WatchlistProposal = {
  id: string;
  status: string;
  snapshot_sha256: string;
  payload_sha256: string;
  record_sha256: string;
  base_revision: string;
  created_by: string | null;
  created_at: string | null;
  source_observation_ids: string[];
  payload: { version: string; entries: WatchlistProposalEntry[] };
};
type WatchlistProposalDeliveryEvent = {
  id: string;
  event_sha256: string;
  created_at: string | null;
  recorded_by: string | null;
  event: {
    source?: "github_signed_webhook";
    observation?: string;
    status?: "validated" | "published" | "failed";
    branch?: string;
    commit?: string | null;
    pull_request_url: string | null;
    changed_paths?: string[];
    ci_status: "not_observed" | "pending" | "success" | "failure";
    ci_observed_at: string | null;
    workflow_run_id?: number;
    workflow_name?: string | null;
    workflow_url?: string | null;
    head_sha?: string;
  };
};
type FeedbackReview = {
  id: string;
  proposal_id: string;
  decision: "accept" | "revise" | "reject";
  reviewed_by: string;
  rationale: string;
  proposal_sha256: string;
  created_at: string;
  claims_allowed: false;
  atlas_promotion_authorized: false;
};
type FeedbackProposal = {
  id: string;
  source_run_id: string;
  proposal_sha256: string;
  created_at: string;
  proposal: {
    status: string;
    review_required: boolean;
    reviewed_by: string | null;
    claims_allowed: false;
    atlas_promotion_authorized: false;
    source: {
      agentos_run_id: string;
      mission_ref?: string;
      mission_sha256?: string;
      plan_ref?: string;
      plan_sha256?: string;
      evidence_bundles?: { id: string; sha256: string }[];
      source_refs?: {
        evidence_bundle_id: string;
        source_id: string;
        repository: string;
        revision: string;
        revision_kind: string;
        source_ref: string;
        source_sha256: string;
        inspection_scope: string;
        access_class: string;
      }[];
      contracts?: Record<string, { id: string; sha256: string }>;
    };
    decision: { value: string; gate_status: string; rationale: string };
    task_quality?: { metric?: string; value?: number; unit?: string; evidence_class?: string };
    observations?: { metric?: string; value?: number; unit?: string; evidence_class?: string }[];
    artifacts?: { id?: string; sha256?: string; uri?: string }[];
  };
};
type FeedbackQueueItem = { proposal: FeedbackProposal; review: FeedbackReview | null };
function pinnedSourceHref(source: NonNullable<FeedbackProposal["proposal"]["source"]["source_refs"]>[number]) {
  if (source.revision_kind !== "git_commit" || !/^[0-9a-f]{40}$/.test(source.revision)) return null;
  try {
    const repository = new URL(source.repository);
    if (repository.protocol !== "https:" || repository.hostname !== "github.com") return null;
    const repoName = repository.pathname.split("/").filter(Boolean).at(-1);
    if (!repoName) return null;
    const sourcePath = source.source_ref.replace(/^\/+/, "");
    const relativePath = sourcePath.startsWith(repoName + "/") ? sourcePath.slice(repoName.length + 1) : sourcePath;
    if (!relativePath || relativePath.split("/").some((part) => part === ".." || part === ".")) return null;
    const encodedPath = relativePath.split("/").map(encodeURIComponent).join("/");
    return `${repository.origin}${repository.pathname.replace(/\/$/, "")}/blob/${source.revision}/${encodedPath}`;
  } catch {
    return null;
  }
}
function Fields({ items }: { items: [string, string | undefined][] }) {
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
function MeaningReviewPanel({
  themes,
  selectedId,
  onSelectId,
  onError,
}: {
  themes: Theme[];
  selectedId: string;
  onSelectId: (id: string) => void;
  onError: (msg: string) => void;
}) {
  const activeId = themes.some((t) => t.id === selectedId)
    ? selectedId
    : themes[0].id;
  const { data: fetchedDetail, error, retry: retryDetail } = useData<Detail>(
    "/atlas/themes/" + encodeURIComponent(activeId),
  );
  const [detailOverride, setDetailOverride] = useState<Detail | null>(null);
  const [decision, setDecision] = useState<"accept" | "revise" | "reject">(
    "accept",
  );
  const [reviewer, setReviewer] = useState("");
  const [rationale, setRationale] = useState("");
  const [disproofVerified, setDisproofVerified] = useState(false);
  const [busy, setBusy] = useState(false);
  const [lastReview, setLastReview] = useState<MeaningReview | null>(null);
  const [proposalBusy, setProposalBusy] = useState(false);
  const [reviewProposal, setReviewProposal] = useState<Record<string, unknown> | null>(null);
  const [proposalDownload, setProposalDownload] = useState("");

  const detail =
    detailOverride && detailOverride.id === activeId
      ? detailOverride
      : fetchedDetail;
  const m = detail?.mml_json;
  const claimsAllowed = Boolean(m?.claims_allowed);
  const why = m?.why_ladder || {};

  return (
    <section className="panel" aria-label="Meaning Review">
      <div className="row">
        <div>
          <div className="eyebrow">Human Gate</div>
          <h2>Meaning Review</h2>
        </div>
        <div className="row">
          <span
            className="tag"
            style={{
              borderColor: claimsAllowed ? "#6ed4b2" : "#eebc72",
              color: claimsAllowed ? "#6ed4b2" : "#eebc72",
            }}
          >
            {claimsAllowed ? "Claims allowed" : "Claims blocked"}
          </span>
          {m?.review_status && (
            <span className="tag">{words(m.review_status)}</span>
          )}
        </div>
      </div>
      {error && <div className="error request-error" role="alert">
        <span>Meaning Review detail unavailable: {error}</span>
        <button type="button" onClick={retryDetail}>Retry theme detail</button>
      </div>}
      <label>
        Theme to review
        <select
          aria-label="Review theme"
          value={activeId}
          onChange={(e) => {
            onSelectId(e.target.value);
            setDetailOverride(null);
            setLastReview(null);
          }}
        >
          {themes.map((t) => (
            <option key={t.id} value={t.id}>
              {t.title} ({t.repo_id})
            </option>
          ))}
        </select>
      </label>
      <Fields
        items={[
          ["Layer 1 plain answer", m?.layer_1_plain_answer],
          [
            "Layer 2 analogy break",
            m?.familiar_situation?.what_analogy_does_not_preserve,
          ],
          ["What changed (Rung 1)", why.what_changed],
          ["Why it helps (Rung 2)", why.why_it_helps],
          ["Why that matters (Rung 3)", why.why_that_matters],
          ["Fundamental limit", why.fundamental_limit],
          ["Simple picture (Rung 4)", why.simple_picture],
          ["Disproof test (Rung 5)", why.disproof_test],
        ]}
      />
      <form
        onSubmit={async (ev) => {
          ev.preventDefault();
          setBusy(true);
          onError("");
          try {
            const saved = await request<MeaningReview>("/atlas/reviews", "POST", {
              theme_id: activeId,
              decision,
              reviewer: reviewer.trim() || "atlas-reviewer",
              rationale: rationale.trim(),
              disproof_verified: disproofVerified,
            });
            setLastReview(saved);
            setReviewProposal(null);
            setProposalDownload("");
            const refreshed = await request<Detail>(
              "/atlas/themes/" + encodeURIComponent(activeId),
            );
            setDetailOverride(refreshed);
            setRationale("");
          } catch (e) {
            onError(String(e));
          } finally {
            setBusy(false);
          }
        }}
      >
        <div className="columns">
          <div>
            <label>
              Decision
              <select
                aria-label="Meaning review decision"
                value={decision}
                onChange={(e) =>
                  setDecision(e.target.value as "accept" | "revise" | "reject")
                }
              >
                <option value="accept">Accept (allow claims)</option>
                <option value="revise">Revise (needs revision)</option>
                <option value="reject">Reject (block claims)</option>
              </select>
            </label>
            <label>
              Reviewer
              <input
                aria-label="Reviewer"
                placeholder="Your name or handle"
                value={reviewer}
                onChange={(e) => setReviewer(e.target.value)}
              />
            </label>
          </div>
          <div>
            <label>
              Rationale
              <input
                aria-label="Review rationale"
                placeholder="Plain-language check & boundary note"
                value={rationale}
                onChange={(e) => setRationale(e.target.value)}
              />
            </label>
            <label>
              <input
                type="checkbox"
                checked={disproofVerified}
                onChange={(e) => setDisproofVerified(e.target.checked)}
              />{" "}
              Disproof test verified against source
            </label>
          </div>
        </div>
        <div className="row">
          <button className="primary" disabled={busy || !rationale.trim()}>
            {busy ? "Recording…" : "Submit meaning review"}
          </button>
          {lastReview?.review_ledger_entry && (
            <span className="tag">
              Ledger: {lastReview.review_ledger_entry.decision} (
              {lastReview.review_ledger_entry.self_grade}) · revisit{" "}
              {lastReview.review_ledger_entry.next_revisit_utc.slice(0, 10)}
            </span>
          )}
        </div>
      </form>
      {lastReview && (
        <section aria-label="Meaning Review publication proposal">
          <p>
            Freeze the reviewed ledger at the current Git base and download a
            deterministic proposal. It is validated in a disposable worktree;
            publication opens a draft PR and never merges it.
          </p>
          <button
            type="button"
            disabled={proposalBusy}
            onClick={async () => {
              setProposalBusy(true);
              onError("");
              try {
                const proposal = await request<Record<string, unknown>>(
                  "/atlas/reviews/proposals",
                  "POST",
                  {},
                );
                setReviewProposal(proposal);
                setProposalDownload(
                  "data:application/json;charset=utf-8," +
                    encodeURIComponent(JSON.stringify(proposal, null, 2)),
                );
              } catch (e) {
                onError(e instanceof Error ? e.message : "Proposal creation failed");
              } finally {
                setProposalBusy(false);
              }
            }}
          >
            {proposalBusy ? "Freezing proposal…" : "Prepare reviewed ledger PR"}
          </button>
          {reviewProposal && proposalDownload && (
            <p aria-live="polite">
              Frozen proposal <code>{String(reviewProposal.id)}</code> at base{" "}
              <code>{String(reviewProposal.base_revision)}</code>.{" "}
              <a
                href={proposalDownload}
                download={`review-ledger-proposal-${String(reviewProposal.id)}.json`}
              >
                Download proposal JSON
              </a>
              {" "}validate it locally with <code>python3 scripts/publish_review_ledger_proposal.py proposal.json</code>.
              To open a draft PR when GitHub access is configured, add{" "}
              <code>--publish --draft</code>.
            </p>
          )}
        </section>
      )}
    </section>
  );
}
function curatorIdentityError(error: unknown) {
  if (error instanceof ApiRequestError && error.status === 401) {
    return "This signed curator identity is invalid or expired. Connect a current identity with Atlas curator access.";
  }
  if (error instanceof ApiRequestError && error.status === 403) {
    return "This identity lacks Atlas curator access. It needs the atlas_curator role and feedback review read/record permissions.";
  }
  return error instanceof Error ? error.message : String(error);
}
function FeedbackReviewQueue({ onError }: { onError: (msg: string) => void }) {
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
    if (!curatorToken) { setQueue(null); return; }
    let active = true;
    requestWithBearer<FeedbackQueueItem[]>("/platform/feedback/proposals?refresh=" + refresh, curatorToken)
      .then((items) => { if (active) { setQueue(items); setQueueError(""); } })
      .catch((e: unknown) => { if (active) { setQueue(null); setQueueError(curatorIdentityError(e)); } });
    return () => { active = false; };
  }, [curatorToken, refresh]);
  const data = queue;
  const error = queueError;
  const all = data || [];
  const pending = all.filter((item) => !item.review);
  const reviewed = all.filter((item) => item.review);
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
          <form className="columns" onSubmit={async (event) => {
            event.preventDefault();
            const credential = tokenDraft.trim();
            if (!credential) return;
            setConnecting(true); setQueueError("");
            try {
              await requestWithBearer<FeedbackQueueItem[]>("/platform/feedback/proposals", credential);
              setCuratorToken(credential); setTokenDraft("");
            } catch (e) {
              const message = curatorIdentityError(e);
              setQueueError(message.includes("Reviewer session required") || message.includes("identity")
                ? "This credential is not a valid signed Atlas curator identity."
                : message);
            } finally { setConnecting(false); }
          }}>
            <label>
              Atlas curator bearer token
              <input aria-label="Atlas curator bearer token" type="password" autoComplete="off" value={tokenDraft}
                onChange={(event) => setTokenDraft(event.target.value)} placeholder="Signed curator identity token" />
              <small className="muted">Requires Atlas feedback read and review permissions. Kept in memory for this page only.</small>
            </label>
            <button className="primary" disabled={connecting || !tokenDraft.trim()}>{connecting ? "Checking access…" : "Connect curator identity"}</button>
          </form>
        ) : (
          <div className="row"><span className="muted" role="status">Curator identity connected for this page.</span>
            <button onClick={() => { setCuratorToken(""); setQueue(null); setQueueError(""); }}>Disconnect curator</button></div>
        )}
        <div className="row">
          <div className="tabs" role="group" aria-label="Proposal review filter">
            <button aria-pressed={!showReviewed} className={!showReviewed ? "sel" : ""} onClick={() => selectReviewFilter(false)}>
              Awaiting review ({pending.length})
            </button>
            <button aria-pressed={showReviewed} className={showReviewed ? "sel" : ""} onClick={() => selectReviewFilter(true)}>
              Decisions recorded ({reviewed.length})
            </button>
          </div>
          <button onClick={() => setRefresh((value) => value + 1)}>Refresh queue</button>
        </div>
      </section>
      {error && (
        <p className="error" role="alert">
          {error.toLowerCase().includes("scope is missing") || error.toLowerCase().includes("role is missing")
            ? "This signed-in identity does not have Atlas curator review access."
            : error.toLowerCase().includes("bearer token") || error.toLowerCase().includes("identity or authorization claims")
              ? "Sign in with an Atlas curator identity to view this queue."
              : error.toLowerCase().includes("disabled outside explicit local or test")
                ? "Curator review is disabled in this environment."
              : error}
        </p>
      )}
      {curatorToken && !data && !error && <p className="muted" role="status">Loading Atlas feedback proposals…</p>}
      {data && visible.length === 0 && (
        <p className="empty">
          {showReviewed ? "No review decisions have been recorded." : "No proposals are awaiting review."}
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
                  <div className="eyebrow">{review ? "Decision recorded" : "Needs curator review"}</div>
                  <h2>{proposal.source.mission_ref || item.id}</h2>
                </div>
                <span className="tag">{review ? words(review.decision) : words(proposal.status)}</span>
              </div>
              <div className="kpis feedback-kpis">
                <div className="card">
                  <span className="muted">Task quality</span>
                  <div className="big">
                    {proposal.task_quality?.value ?? "Unknown"}
                    {proposal.task_quality?.unit ? ` ${proposal.task_quality.unit}` : ""}
                  </div>
                  <span className="tag">{words(proposal.task_quality?.evidence_class || "unavailable")}</span>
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
                <summary>Inspect provenance and run evidence</summary>
                <Fields
                  items={[
                    ["AgentOS run", proposal.source.agentos_run_id],
                    ["Mission", proposal.source.mission_ref],
                    ["Mission SHA-256", proposal.source.mission_sha256],
                    ["Plan", proposal.source.plan_ref],
                    ["Plan SHA-256", proposal.source.plan_sha256],
                    ["Proposal SHA-256", item.proposal_sha256],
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
                ) : <p className="muted">No evidence bundle references are present.</p>}
                <h3>Contract digests</h3>
                <ul className="hash-list">
                  {Object.entries(proposal.source.contracts || {}).map(([name, contract]) => (
                    <li key={name}>
                      <strong>{name} · {contract.id}</strong>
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
                          <code>{source.repository} · {source.revision_kind} {source.revision}</code>
                          <code>SHA-256 {source.source_sha256} · {source.inspection_scope} · {source.access_class}</code>
                          {href && <a href={href} target="_blank" rel="noreferrer">Open pinned source ↗</a>}
                        </li>
                      );
                    })}
                  </ul>
                ) : <p className="muted">No source documents are available to inspect.</p>}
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
                  <small className="muted">Reviewer subject: {review.reviewed_by} · claims and promotion remain disabled.</small>
                </section>
              ) : (
                <form
                  className="feedback-decision"
                  onSubmit={async (event) => {
                    event.preventDefault();
                    setBusyId(item.id);
                    onError("");
                    try {
                      if (!curatorToken) throw new Error("Connect an Atlas curator identity before recording a decision.");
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
                        onChange={(event) => setDecision((old) => ({
                          ...old,
                          [item.id]: event.target.value as FeedbackReview["decision"],
                        }))}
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
                        onChange={(event) => setRationale((old) => ({ ...old, [item.id]: event.target.value }))}
                      />
                    </label>
                  </div>
                  <p className="muted">
                    Your decision is append-only and tied to this proposal hash. It cannot change Atlas claims, signals, publication, or execution permissions.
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
function PaperDrawer({ id, close }: { id: string; close: () => void }) {
  const { data: t, error, retry } = useData<Detail>(
    "/atlas/themes/" + encodeURIComponent(id),
  );
  const m = t?.mml_json;
  return (
    <section role="dialog" aria-label="Theme evidence" className="drawer">
      <div className="row">
        <div className="eyebrow">Theme evidence</div>
        <button onClick={close}>Close ×</button>
      </div>
      {error && <div className="error request-error" role="alert"><span>Theme evidence unavailable: {error}</span><button type="button" onClick={retry}>Retry theme evidence</button></div>}
      {!t && !error && <p className="muted" role="status">Loading theme evidence…</p>}
      <h2>{t?.title}</h2>
      <Fields
        items={[
          ["Everyday answer", m?.layer_1_plain_answer],
          ...(Object.entries(m?.why_ladder || {}) as [string, string][]),
          [
            "Analogy break point",
            m?.familiar_situation?.what_analogy_does_not_preserve,
          ],
          ["Evidence SHA-256", m?.evidence?.source_sha256],
        ]}
      />
      {t?.labs.length === 0 && <p className="muted">No repository lab is linked to this theme yet.</p>}
      {t?.labs.map((l) => (
        <div key={l.id}>
          <h3>Zero-GPU lab metrics</h3>
          <p><a href={`/labs?repo=${encodeURIComponent(l.repo_id)}&lab=${encodeURIComponent(l.lab_id)}#repository-lab-${encodeURIComponent(l.repo_id)}-${encodeURIComponent(l.lab_id)}`}>Open {l.topic || l.lab_id} in Repository labs →</a></p>
          <pre>{JSON.stringify(l.last_metrics_json, null, 2)}</pre>
        </div>
      ))}
      {t?.deep_survey_md && (
        <details>
          <summary>Full deep survey</summary>
          <pre>{t.deep_survey_md}</pre>
        </details>
      )}
    </section>
  );
}
export default function Atlas() {
  const [tab, setTab] = useState("themes"),
    [repo, R] = useState(""),
    [limit, L] = useState(""),
    [q, Q] = useState(""),
    [open, O] = useState(""),
    [edited, E] = useState<Record<string, string>>({}),
    [err, F] = useState(""),
    [watchlistOverride, setWatchlistOverride] = useState<Row[] | null>(null),
    [evalSignalId, setEvalSignalId] = useState(""),
    [evalStatus, setEvalStatus] = useState<
      "watching" | "confirmed" | "falsified" | "inconclusive"
    >("watching"),
    [observedMetric, setObservedMetric] = useState(""),
    [observedUnit, setObservedUnit] = useState(""),
    [evidence, setEvidence] = useState(""),
    [sourceUrl, setSourceUrl] = useState(""),
    [evaluator, setEvaluator] = useState(""),
    [agentRunId, setAgentRunId] = useState(""),
    [agentReplayRunId, setAgentReplayRunId] = useState(""),
    [meaningReviewId, setMeaningReviewId] = useState(""),
    [evalBusy, setEvalBusy] = useState(false),
    [observationRevision, setObservationRevision] = useState(0),
    [proposalBusy, setProposalBusy] = useState(false),
    [watchlistProposal, setWatchlistProposal] = useState<WatchlistProposal | null>(null),
    [selectedProposalId, setSelectedProposalId] = useState(""),
    [proposalDownload, setProposalDownload] = useState(""),
    [linkedObservationId, setLinkedObservationId] = useState(""),
    [lastEval, setLastEval] = useState<EvalResult["evaluation"] | null>(null),
    [reviewThemeId, setReviewThemeId] = useState("");
  const all = useData<Theme[]>("/atlas/themes"),
    theme = useData<Theme[]>(
      "/atlas/themes?" + new URLSearchParams({ repo_id: repo, limit, q }),
    ),
    rows = useData<Row[]>(
      "/atlas/" +
        (tab === "themes" ? "papers" : tab === "feedback" ? "watchlist" : tab) +
        (tab === "papers"
          ? "?" + new URLSearchParams({ repo_id: repo, limit })
          : ""),
    );
  function syncAtlasLocation() {
    const params = new URLSearchParams(window.location.search);
    const requestedView = params.get("view");
    const observationId = params.get("observation");
    const signalId = params.get("signal");
    const themeId = params.get("theme");
    const proposalId = params.get("proposal");
    const views = ["themes", "papers", "claims", "watchlist", "feedback"];
    const view = views.includes(requestedView || "") ? requestedView! : "themes";
    setTab(observationId || signalId || proposalId ? "watchlist" : themeId ? "themes" : view);
    setLinkedObservationId(observationId || "");
    setSelectedProposalId(proposalId || "");
    setEvalSignalId(signalId || "");
    setReviewThemeId(themeId || "");
    R(params.get("repo") || "");
    L(params.get("limit") || "");
    Q(params.get("q") || "");
  }
  useEffect(() => {
    syncAtlasLocation();
    window.addEventListener("popstate", syncAtlasLocation);
    return () => window.removeEventListener("popstate", syncAtlasLocation);
  }, []);
  function navigateAtlasView(view: string) {
    const url = new URL(window.location.href);
    if (view === "themes") url.searchParams.delete("view");
    else url.searchParams.set("view", view);
    if (view !== "feedback") url.searchParams.delete("review");
    for (const key of ["observation", "signal", "theme", "proposal"]) url.searchParams.delete(key);
    window.history.pushState({}, "", url);
    setTab(view);
    setLinkedObservationId("");
    setSelectedProposalId("");
    setEvalSignalId("");
    setReviewThemeId("");
  }
  function updateAtlasFilter(name: "repo" | "limit" | "q", value: string, replace = false) {
    const url = new URL(window.location.href);
    if (value) url.searchParams.set(name, value);
    else url.searchParams.delete(name);
    window.history[replace ? "replaceState" : "pushState"]({}, "", url);
    if (name === "repo") R(value);
    if (name === "limit") L(value);
    if (name === "q") Q(value);
    setLinkedObservationId("");
    setSelectedProposalId("");
    setEvalSignalId("");
    setReviewThemeId("");
  }
  const displayRows =
    tab === "watchlist" && watchlistOverride ? watchlistOverride : rows.data;
  const selectedSignalId = evalSignalId || displayRows?.[0]?.id || "";
  const observationParams = new URLSearchParams({
    refresh: String(observationRevision),
  });
  if (linkedObservationId) observationParams.set("observation_id", linkedObservationId);
  else if (selectedSignalId) observationParams.set("signal_id", selectedSignalId);
  const observations = useData<WatchlistObservation[]>(
    "/atlas/watchlist/observations?" + observationParams,
    undefined,
    tab === "watchlist",
  );
  const watchlistProposals = useData<WatchlistProposal[]>(
    "/atlas/watchlist/observations/proposals?limit=20",
    undefined,
    tab === "watchlist",
  );
  const selectedProposal = useData<WatchlistProposal>(
    selectedProposalId ? `/atlas/watchlist/observations/proposals/${encodeURIComponent(selectedProposalId)}` : "",
    undefined,
    tab === "watchlist" && Boolean(selectedProposalId),
  );
  const selectedProposalEvents = useData<WatchlistProposalDeliveryEvent[]>(
    selectedProposalId
      ? `/atlas/publication/watchlist_observation_candidates/${encodeURIComponent(selectedProposalId)}/events`
      : "",
    undefined,
    tab === "watchlist" && Boolean(selectedProposalId),
  );
  useEffect(() => {
    if (!linkedObservationId || !observations.data) return;
    document.getElementById(`watchlist-observation-${linkedObservationId}`)?.scrollIntoView({ block: "center" });
  }, [linkedObservationId, observations.data]);
  const names = [
    "Themes & 3-lens matrix",
    "Paper findings",
    "Red-team claim audit",
    "2027 watchlist",
    "Feedback proposals",
  ];
  return (
    <>
      <div className="eyebrow">AtlasOS</div>
      <h1>Evidence radar</h1>
      <p className="intro">
        Inspect source-pinned findings, competing explanations and falsifiable
        thresholds.
      </p>
      <div className="tabs">
        {["themes", "papers", "claims", "watchlist", "feedback"].map((v, i) => (
          <button
            className={v === tab ? "sel" : ""}
            aria-pressed={tab === v}
            onClick={() => navigateAtlasView(v)}
            key={v}
          >
            {names[i]}
          </button>
        ))}
      </div>
      {["themes", "papers"].includes(tab) && (
        <section className="panel">
          <div className="row">
            <select
              aria-label="Repository"
              value={repo}
              onChange={(e) => updateAtlasFilter("repo", e.target.value)}
            >
              <option value="">All repositories</option>
              {Array.from(new Set(all.data?.map((t) => t.repo_id))).map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
            {all.error && <div className="error request-error" role="alert">
              <span>Repository filters unavailable: {all.error}</span>
              <button type="button" onClick={all.retry}>Retry repository filters</button>
            </div>}
            {tab === "themes" && (
              <input
                aria-label="Search themes"
                placeholder="Find a theme…"
                value={q}
                onChange={(e) => updateAtlasFilter("q", e.target.value, true)}
              />
            )}
          </div>
          <div className="pills">
            {limits.map((v, i) => (
              <button
                key={v}
                style={{
                  color: colors[i],
                  borderColor: limit === v ? colors[i] : undefined,
                }}
                aria-pressed={v === limit}
                onClick={() => updateAtlasFilter("limit", v === limit ? "" : v)}
              >
                {words(v)}
              </button>
            ))}
          </div>
        </section>
      )}
      {tab === "themes" && theme.data && theme.data.length > 0 && (
        <MeaningReviewPanel
          themes={theme.data}
          selectedId={reviewThemeId}
          onSelectId={setReviewThemeId}
          onError={F}
        />
      )}
      {tab === "feedback" && <FeedbackReviewQueue onError={F} />}
      {tab === "watchlist" && (
        <section className="panel">
          <div className="row">
            <h2>Watchlist signal evaluator</h2>
            {lastEval && (
              <span className="tag">
                {lastEval.signal_id}: candidate {words(lastEval.proposed_status)} ·{" "}
                {words(lastEval.review_status)}
              </span>
            )}
          </div>
          <WatchlistRulerBoard
            signals={(displayRows || []).map((r) => ({
              ...r,
              id: r.id,
              status: edited[r.id] || r.status,
            }))}
            observations={observations.data || []}
            selectedSignalId={selectedSignalId}
            onSelectSignal={(id) => setEvalSignalId(id)}
          />
          {tab === "watchlist" && (observations.data || []).length > 0 && (
            <section aria-label="Recent candidate observations">
              <h3>Recent candidate observations</h3>
              {(observations.data || []).map((observation) => {
                return (
                <div className="card" id={`watchlist-observation-${observation.id}`} key={observation.id}>
                  <strong>Candidate {words(observation.proposed_status)}</strong>{" "}
                  <code>{observation.id} · {observation.signal_id}</code>{" "}
                  <span className="tag">{words(observation.review_status)}</span>
                  <Fields
                    items={[
                      ["Observed value", `${observation.observed_value} ${observation.unit}`],
                      ["Evidence note", observation.evidence],
                      ["Evaluator", observation.evaluator || "operator supplied"],
                      ["Recorded at", observation.created_at],
                      ["Decision receipt SHA-256", observation.agentos_run_link?.decision_receipt_sha256],
                      ["Replay comparison SHA-256", observation.agentos_run_link?.replay_comparison_sha256 || undefined],
                      ["Mapped reviewer ID", observation.meaning_review_link?.reviewer_id],
                      ["Meaning Review decision", observation.meaning_review_link?.decision],
                      ["Reviewed source SHA-256", observation.meaning_review_link?.source_sha256],
                    ]}
                  />
                  {observation.agentos_run_link ? (
                    <p>
                      <a href={`/agents?run=${encodeURIComponent(observation.agentos_run_link.agent_run_id)}`}>Inspect linked AgentOS run</a>
                      {observation.agentos_run_link.agent_replay_run_id && <> · <a href={`/agents?run=${encodeURIComponent(observation.agentos_run_link.agent_replay_run_id)}`}>Inspect matching replay run</a></>}
                    </p>
                  ) : <p className="muted">AgentOS provenance not linked</p>}
                  {observation.meaning_review_link ? (
                    <p>
                      <a href={`/atlas?theme=${encodeURIComponent(observation.meaning_review_link.theme_id)}`}>Inspect accepted Meaning Review</a>
                      {" "}· review {observation.meaning_review_link.review_id}
                    </p>
                  ) : <p className="muted">Meaning Review not linked; candidate remains unverified</p>}
                  {observation.source_url && (
                    <a href={observation.source_url} target="_blank" rel="noreferrer">
                      Open evidence source ↗
                    </a>
                  )}
                </div>
                );
              })}
            </section>
          )}
          <section aria-label="Watchlist proposal publication">
            <p>
              Create a frozen Git proposal for the visible observations. The public artifact contains
              evidence hashes, source links, and candidate statuses; raw evidence text and notes stay
              in the database. Candidates never change canonical signal status.
            </p>
            <button
              type="button"
              disabled={proposalBusy || !(observations.data || []).length}
              onClick={async () => {
                const observationIds = (observations.data || []).map((item) => item.id);
                if (!observationIds.length) return;
                setProposalBusy(true);
                F("");
                try {
                  const proposal = await request<WatchlistProposal & Record<string, unknown>>(
                    "/atlas/watchlist/observations/proposals",
                    "POST",
                    { observation_ids: observationIds },
                  );
                  setWatchlistProposal(proposal);
                  setSelectedProposalId(proposal.id);
                  const proposalUrl = new URL(window.location.href);
                  proposalUrl.searchParams.set("view", "watchlist");
                  proposalUrl.searchParams.set("proposal", proposal.id);
                  proposalUrl.searchParams.delete("observation");
                  window.history.replaceState({}, "", proposalUrl);
                  setProposalDownload(
                    "data:application/json;charset=utf-8," +
                      encodeURIComponent(JSON.stringify(proposal, null, 2)),
                  );
                } catch (e) {
                  F(e instanceof Error ? e.message : "Proposal creation failed");
                } finally {
                  setProposalBusy(false);
                }
              }}
            >
              {proposalBusy
                ? "Freezing proposal…"
                : `Prepare PR proposal for ${(observations.data || []).length} observations`}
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
                </a>
                {" "}validate locally with <code>python3 scripts/publish_review_ledger_proposal.py proposal.json</code>.
                Add <code>--publish --draft</code> to open or reuse a PR when GitHub access is configured;
                the script never merges it.
              </p>
            )}
          </section>
          <section aria-label="Frozen Watchlist proposal history">
            <h3>Frozen Watchlist proposals</h3>
            {(watchlistProposals.data || []).length === 0 && <p className="muted">No frozen tenant proposals yet.</p>}
            {(watchlistProposals.data || []).map((proposal) => (
              <article className="card" key={proposal.id} style={{ marginTop: ".7rem" }}>
                <strong>{words(proposal.status)}</strong>
                <p><a href={`/atlas?proposal=${encodeURIComponent(proposal.id)}`}>Inspect frozen proposal and entries</a></p>
                <p className="muted">Proposal {proposal.id} · {proposal.source_observation_ids.length} observations · SHA-256 {proposal.snapshot_sha256.slice(0, 16)}…</p>
              </article>
            ))}
          </section>
          {(selectedProposal.data || (watchlistProposal?.id === selectedProposalId ? watchlistProposal : null)) && (
            <section className="panel" aria-label="Frozen Watchlist proposal details">
              {(() => {
                const proposal = selectedProposal.data || watchlistProposal!;
                return <>
                  <h3>Frozen proposal · {proposal.status.replaceAll("_", " ")}</h3>
                  <p>Proposal {proposal.id} · base {proposal.base_revision} · created by {proposal.created_by || "unknown legacy actor"}</p>
                  <p className="muted">Snapshot SHA-256 {proposal.snapshot_sha256} · payload SHA-256 {proposal.payload_sha256} · record SHA-256 {proposal.record_sha256}</p>
                  <ol>
                    {proposal.payload.entries.map((entry) => (
                      <li key={entry.observation_id}>
                        <a href={`/atlas?observation=${encodeURIComponent(entry.observation_id)}`}>Inspect observation {entry.observation_id}</a>
                        {` · ${entry.signal_id} · ${words(entry.proposed_status)} · ${entry.observed_value} ${entry.unit} · ${entry.review_status} · ${entry.evidence_class} · evidence SHA-256 ${entry.evidence_sha256.slice(0, 16)}…`}
                        {entry.meaning_review_link && ` · Meaning Review ${entry.meaning_review_link.review_id} by ${entry.meaning_review_link.reviewer_id}`}
                        {entry.agentos_run_link && <> · <a href={`/agents?run=${encodeURIComponent(entry.agentos_run_link.agent_run_id)}`}>Inspect source AgentOS run</a></>}
                      </li>
                    ))}
                  </ol>
                </>;
              })()}
            </section>
          )}
          {selectedProposalId && (
            <section className="panel" aria-label="Frozen proposal delivery history">
              <h3>Proposal delivery history</h3>
              {selectedProposalEvents.error && <div className="error request-error" role="alert">
                <span>Delivery history unavailable: {selectedProposalEvents.error}</span>
                <button type="button" onClick={selectedProposalEvents.retry}>Retry delivery history</button>
              </div>}
              {!selectedProposalEvents.data && !selectedProposalEvents.error && <p className="muted" role="status">Loading tenant-scoped delivery reports…</p>}
              {selectedProposalEvents.data?.length === 0 && <p className="muted">No delivery reports recorded. A queued proposal has not been validated or published by this report ledger.</p>}
              {selectedProposalEvents.data && selectedProposalEvents.data.length > 0 && (
                <ol>
                  {selectedProposalEvents.data.map((delivery) => (
                    <li key={delivery.id}>
                      <strong>{delivery.event.source === "github_signed_webhook" ? "GitHub CI" : (delivery.event.status || "publisher report").replaceAll("_", " ")} · CI {delivery.event.ci_status.replaceAll("_", " ")}</strong>
                      {delivery.event.branch && ` · ${delivery.event.branch}`}
                      {` · ${delivery.event.source === "github_signed_webhook" ? "authenticated GitHub workflow" : `reported by ${delivery.recorded_by || "unknown legacy actor"}`} · ${delivery.created_at ? new Date(delivery.created_at).toLocaleString() : "unknown time"}`}
                      {delivery.event.commit && ` · commit ${delivery.event.commit}`}
                      {delivery.event.pull_request_url && <> · <a href={delivery.event.pull_request_url}>Open reported pull request</a></>}
                      {delivery.event.workflow_url && <> · <a href={delivery.event.workflow_url}>Inspect workflow {delivery.event.workflow_run_id}</a></>}
                      {delivery.event.changed_paths && delivery.event.changed_paths.length > 0 && <div className="muted">Changed paths · {delivery.event.changed_paths.join(", ")}</div>}
                      <div className="muted">Append-only event SHA-256 {delivery.event_sha256}</div>
                      <div className="muted">Report source · {delivery.event.source === "github_signed_webhook" ? "GitHub HMAC authenticated workflow event." : "operator reported; authenticated GitHub CI events are counted separately."}</div>
                    </li>
                  ))}
                </ol>
              )}
            </section>
          )}
          <form
            onSubmit={async (ev) => {
              ev.preventDefault();
              const targetId = evalSignalId || displayRows?.[0]?.id || "";
              if (!targetId) return;
              setEvalBusy(true);
              F("");
              try {
                const result = await request<EvalResult>("/atlas/watchlist/evaluate", "POST", {
                  signal_id: targetId,
                  status: evalStatus,
                  observed_value: Number(observedMetric),
                  unit: observedUnit,
                  evidence,
                  source_url: sourceUrl,
                  evaluator,
                  ...(agentRunId.trim() ? { agent_run_id: agentRunId.trim() } : {}),
                  ...(agentReplayRunId.trim() ? { agent_replay_run_id: agentReplayRunId.trim() } : {}),
                  ...(meaningReviewId.trim() ? { meaning_review_id: meaningReviewId.trim() } : {}),
                });
                const refreshed = await request<Row[]>("/atlas/watchlist");
                setWatchlistOverride(refreshed);
                E((old) => {
                  const next = { ...old };
                  delete next[targetId];
                  return next;
                });
                setLastEval(result.evaluation || null);
                setObservationRevision((revision) => revision + 1);
                setObservedMetric("");
                setObservedUnit("");
                setEvidence("");
                setSourceUrl("");
                setEvaluator("");
                setAgentRunId("");
                setAgentReplayRunId("");
                setMeaningReviewId("");
              } catch (e) {
                F(String(e));
              } finally {
                setEvalBusy(false);
              }
            }}
          >
            <div className="columns">
              <div>
                <label>
                  Signal
                  <select
                    aria-label="Evaluate signal"
                    value={evalSignalId || displayRows?.[0]?.id || ""}
                    onChange={(e) => setEvalSignalId(e.target.value)}
                  >
                    {(displayRows || []).map((s) => (
                      <option key={s.id} value={s.id}>
                        {s.id} · {s.kpi || s.title || s.status}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Proposed outcome
                  <select
                    aria-label="Evaluation status"
                    value={evalStatus}
                    onChange={(e) =>
                      setEvalStatus(
                        e.target.value as
                          | "watching"
                          | "confirmed"
                          | "falsified"
                          | "inconclusive",
                      )
                    }
                  >
                    {(
                      [
                        "watching",
                        "confirmed",
                        "falsified",
                        "inconclusive",
                      ] as const
                    ).map((st) => (
                      <option key={st} value={st}>
                        {words(st)}
                      </option>
                    ))}
                  </select>
                </label>
              </div>
              <div>
                <label>
                  Observed value
                  <input
                    aria-label="Observed value"
                    required
                    type="number"
                    step="any"
                    placeholder="e.g. 2.77 tok/step, 14.2% pass rate"
                    value={observedMetric}
                    onChange={(e) => setObservedMetric(e.target.value)}
                  />
                </label>
                <label>
                  Unit
                  <input
                    aria-label="Observed unit"
                    required
                    placeholder="e.g. tok/step, %, ms"
                    value={observedUnit}
                    onChange={(e) => setObservedUnit(e.target.value)}
                  />
                </label>
                <label>
                  Evidence / citation
                  <input
                    aria-label="Evidence"
                    required
                    placeholder="Source URL, run ID, or measurement note"
                    value={evidence}
                    onChange={(e) => setEvidence(e.target.value)}
                  />
                </label>
                <label>
                  Evidence source URL
                  <input
                    aria-label="Evidence source URL"
                    type="url"
                    required
                    placeholder="https://…"
                    value={sourceUrl}
                    onChange={(e) => setSourceUrl(e.target.value)}
                  />
                </label>
                <label>
                  Evaluator name (operator supplied)
                  <input
                    aria-label="Evaluator name"
                    required
                    value={evaluator}
                    onChange={(e) => setEvaluator(e.target.value)}
                  />
                </label>
                <label>
                  Successful AgentOS plan-review run ID (optional)
                  <input
                    aria-label="AgentOS run ID"
                    placeholder="run ID from /agents"
                    value={agentRunId}
                    onChange={(e) => setAgentRunId(e.target.value)}
                  />
                </label>
                <label>
                  Matching replay run ID (optional)
                  <input
                    aria-label="AgentOS replay run ID"
                    placeholder="Completed matching replay ID"
                    value={agentReplayRunId}
                    onChange={(e) => setAgentReplayRunId(e.target.value)}
                  />
                </label>
                <label>
                  Accepted Meaning Review ID (requires an AgentOS run link)
                  <input
                    aria-label="Meaning Review ID"
                    placeholder="Review ID from /atlas"
                    value={meaningReviewId}
                    onChange={(e) => setMeaningReviewId(e.target.value)}
                  />
                </label>
              </div>
            </div>
            <p className="muted">
              This stores an operator-supplied candidate observation. It does not
              change the signal’s published status. When provided, AgentOS run IDs
              must identify a completed plan review and a matching replay; their
              contract hashes are retained as provenance. An optional accepted
              Meaning Review ID can bind the candidate to a reviewed source claim.
            </p>
            <button
              className="primary"
              disabled={evalBusy || !(evalSignalId || displayRows?.[0]?.id)}
            >
              {evalBusy ? "Recording…" : "Record candidate observation"}
            </button>
          </form>
        </section>
      )}
      {err && <p className="error" role="alert">{err}</p>}
      {tab !== "feedback" && rows.error && <div className="error request-error" role="alert">
        <span>Atlas records unavailable: {rows.error}</span>
        <button type="button" onClick={rows.retry}>Retry Atlas records</button>
      </div>}
      {tab === "themes" && theme.error && <div className="error request-error" role="alert">
        <span>Theme list unavailable: {theme.error}</span>
        <button type="button" onClick={theme.retry}>Retry theme list</button>
      </div>}
      {tab !== "feedback" && <div className="grid">
        {tab === "themes"
          ? theme.data?.map((t) => (
              <button
                className="card click"
                key={t.id}
                onClick={() => {
                  O(t.id);
                  setReviewThemeId(t.id);
                }}
              >
                <span
                  className="eyebrow"
                  style={{ color: colors[limits.indexOf(t.fundamental_limit)] }}
                >
                  {words(t.fundamental_limit || "")}
                </span>
                <h2>{t.title}</h2>
                <Fields
                  items={[
                    ["Academia", t.academia_signal],
                    ["Industrial lab", t.industrial_lab_signal],
                    ["Production", t.industry_signal],
                    ["Gap diagnosis", t.gap_diagnosis],
                  ]}
                />
                <small>{t.repo_id}</small>
              </button>
            ))
          : displayRows?.map((r) => (
              <section className="card" key={r.id}>
                <div className="eyebrow">{r.lens || r.id}</div>
                <h2>{r.title || r.kpi || r.claim_text}</h2>
                {tab === "papers" ? (
                  <>
                    <p>{r.quantitative_finding}</p>
                    <a
                      className="tag"
                      title={r.source_sha256}
                      href={r.source_url}
                      target="_blank"
                      rel="noreferrer"
                    >
                      SHA-256 · {r.source_sha256?.slice(0, 16)} ↗
                    </a>
                  </>
                ) : tab === "claims" ? (
                  <Fields
                    items={[
                      ["Steelman", r.supporting_evidence],
                      ["Red team", r.counter_evidence],
                      ["2027 flip condition", r.flip_condition],
                    ]}
                  />
                ) : (
                  <>
                    <Fields
                      items={[
                        ["Baseline", r.baseline_dec_2026],
                        ["Bull confirmation", r.bull_confirmation_2027],
                        ["Bear disproof", r.bear_disproof_2027],
                        ["Cadence", r.cadence],
                      ]}
                    />
                    <select
                      aria-label={"Status " + r.id}
                      value={edited[r.id] || r.status}
                      onChange={async (e) => {
                        const status = e.target.value;
                        try {
                          await request("/atlas/watchlist/" + r.id, "PATCH", {
                            status,
                          });
                          E((old) => ({ ...old, [r.id]: status }));
                          F("");
                        } catch (e) {
                          F(String(e));
                        }
                      }}
                    >
                      {!(["watch", "on_track"] as string[]).includes(r.status) && (
                        <option value={r.status} disabled>
                          {words(r.status)} · legacy state
                        </option>
                      )}
                      {["watch", "on_track"].map((v) => (
                        <option key={v} value={v}>
                          {words(v)}
                        </option>
                      ))}
                    </select>
                  </>
                )}
              </section>
            ))}
      </div>}
      {tab !== "feedback" && (tab === "themes" ? theme.data : displayRows)?.length === 0 && (
        <p className="empty">No matching records.</p>
      )}
      {open && <PaperDrawer id={open} close={() => O("")} />}
    </>
  );
}
