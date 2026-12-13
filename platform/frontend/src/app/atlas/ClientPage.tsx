"use client";
import { useEffect, useState } from "react";
import { request, useData, colors, limits, words } from "../../lib/api";
import { WatchlistRulerBoard } from "../../components/boards/WatchlistRulerBoard";
import { AtlasFeedbackQueue, AtlasFields } from "../../components/atlas/AtlasFeedbackQueue";
import {
  AtlasDetailDrawer,
  AtlasMeaningReviewPanel,
} from "../../components/atlas/AtlasMeaningReview";
import {
  ATLAS_VIEW_LABELS,
  ATLAS_VIEWS,
  CANONICAL_WATCHLIST_STATUSES,
  WATCHLIST_EVAL_STATUSES,
  buildAtlasFilterUrl,
  buildAtlasViewUrl,
  buildObservationQueryParams,
  buildProposalDownloadHref,
  formatDeliveryEventHeadline,
  getUniqueRepositories,
  isCanonicalWatchlistStatus,
  parseAtlasLocationParams,
  type AtlasView,
  type EvalResult,
  type Row,
  type Theme,
  type WatchlistEvalStatus,
  type WatchlistObservation,
  type WatchlistProposal,
  type WatchlistProposalDeliveryEvent,
} from "../../components/atlas/atlasHelpers";

export default function Atlas() {
  const [tab, setTab] = useState<AtlasView>("themes"),
    [repo, R] = useState(""),
    [limit, L] = useState(""),
    [q, Q] = useState(""),
    [open, O] = useState(""),
    [edited, E] = useState<Record<string, string>>({}),
    [err, F] = useState(""),
    [watchlistOverride, setWatchlistOverride] = useState<Row[] | null>(null),
    [evalSignalId, setEvalSignalId] = useState(""),
    [evalStatus, setEvalStatus] = useState<WatchlistEvalStatus>("watching"),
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
    const parsed = parseAtlasLocationParams(window.location.search);
    setTab(parsed.tab);
    setLinkedObservationId(parsed.linkedObservationId);
    setSelectedProposalId(parsed.selectedProposalId);
    setEvalSignalId(parsed.evalSignalId);
    setReviewThemeId(parsed.reviewThemeId);
    R(parsed.repo);
    L(parsed.limit);
    Q(parsed.q);
  }

  useEffect(() => {
    syncAtlasLocation();
    window.addEventListener("popstate", syncAtlasLocation);
    return () => window.removeEventListener("popstate", syncAtlasLocation);
  }, []);

  function navigateAtlasView(view: AtlasView) {
    const nextUrl = buildAtlasViewUrl(window.location.href, view);
    window.history.pushState({}, "", nextUrl);
    setTab(view);
    setLinkedObservationId("");
    setSelectedProposalId("");
    setEvalSignalId("");
    setReviewThemeId("");
  }

  function updateAtlasFilter(name: "repo" | "limit" | "q", value: string, replace = false) {
    const nextUrl = buildAtlasFilterUrl(window.location.href, name, value);
    window.history[replace ? "replaceState" : "pushState"]({}, "", nextUrl);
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
  const observationQuery = buildObservationQueryParams({
    revision: observationRevision,
    linkedObservationId,
    selectedSignalId,
  });
  const observations = useData<WatchlistObservation[]>(
    "/atlas/watchlist/observations?" + observationQuery,
    undefined,
    tab === "watchlist",
  );
  const watchlistProposals = useData<WatchlistProposal[]>(
    "/atlas/watchlist/observations/proposals?limit=20",
    undefined,
    tab === "watchlist",
  );
  const selectedProposal = useData<WatchlistProposal>(
    selectedProposalId
      ? `/atlas/watchlist/observations/proposals/${encodeURIComponent(selectedProposalId)}`
      : "",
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
    document
      .getElementById(`watchlist-observation-${linkedObservationId}`)
      ?.scrollIntoView({ block: "center" });
  }, [linkedObservationId, observations.data]);

  return (
    <>
      <div className="eyebrow">AtlasOS</div>
      <h1>Evidence radar</h1>
      <p className="intro">
        Inspect source-pinned findings, competing explanations and falsifiable
        thresholds.
      </p>
      <div className="tabs">
        {ATLAS_VIEWS.map((v) => (
          <button
            className={v === tab ? "sel" : ""}
            aria-pressed={tab === v}
            onClick={() => navigateAtlasView(v)}
            key={v}
          >
            {ATLAS_VIEW_LABELS[v]}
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
              {getUniqueRepositories(all.data).map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
            {all.error && (
              <div className="error request-error" role="alert">
                <span>Repository filters unavailable: {all.error}</span>
                <button type="button" onClick={all.retry}>
                  Retry repository filters
                </button>
              </div>
            )}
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
        <AtlasMeaningReviewPanel
          themes={theme.data}
          selectedId={reviewThemeId}
          onSelectId={setReviewThemeId}
          onError={F}
        />
      )}
      {tab === "feedback" && <AtlasFeedbackQueue onError={F} />}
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
              {(observations.data || []).map((observation) => (
                <div
                  className="card"
                  id={`watchlist-observation-${observation.id}`}
                  key={observation.id}
                >
                  <strong>Candidate {words(observation.proposed_status)}</strong>{" "}
                  <code>
                    {observation.id} · {observation.signal_id}
                  </code>{" "}
                  <span className="tag">{words(observation.review_status)}</span>
                  <AtlasFields
                    items={[
                      ["Observed value", `${observation.observed_value} ${observation.unit}`],
                      ["Evidence note", observation.evidence],
                      ["Evaluator", observation.evaluator || "operator supplied"],
                      ["Recorded at", observation.created_at],
                      [
                        "Decision receipt SHA-256",
                        observation.agentos_run_link?.decision_receipt_sha256,
                      ],
                      [
                        "Replay comparison SHA-256",
                        observation.agentos_run_link?.replay_comparison_sha256 || undefined,
                      ],
                      ["Mapped reviewer ID", observation.meaning_review_link?.reviewer_id],
                      ["Meaning Review decision", observation.meaning_review_link?.decision],
                      ["Reviewed source SHA-256", observation.meaning_review_link?.source_sha256],
                    ]}
                  />
                  {observation.agentos_run_link ? (
                    <p>
                      <a
                        href={`/agents?run=${encodeURIComponent(observation.agentos_run_link.agent_run_id)}`}
                      >
                        Inspect linked AgentOS run
                      </a>
                      {observation.agentos_run_link.agent_replay_run_id && (
                        <>
                          {" "}
                          ·{" "}
                          <a
                            href={`/agents?run=${encodeURIComponent(observation.agentos_run_link.agent_replay_run_id)}`}
                          >
                            Inspect matching replay run
                          </a>
                        </>
                      )}
                    </p>
                  ) : (
                    <p className="muted">AgentOS provenance not linked</p>
                  )}
                  {observation.meaning_review_link ? (
                    <p>
                      <a
                        href={`/atlas?theme=${encodeURIComponent(observation.meaning_review_link.theme_id)}`}
                      >
                        Inspect accepted Meaning Review
                      </a>{" "}
                      · review {observation.meaning_review_link.review_id}
                    </p>
                  ) : (
                    <p className="muted">
                      Meaning Review not linked; candidate remains unverified
                    </p>
                  )}
                  {observation.source_url && (
                    <a href={observation.source_url} target="_blank" rel="noreferrer">
                      Open evidence source ↗
                    </a>
                  )}
                </div>
              ))}
            </section>
          )}
          <section aria-label="Watchlist proposal publication">
            <p>
              Create a frozen Git proposal for the visible observations. The public artifact
              contains evidence hashes, source links, and candidate statuses; raw evidence text
              and notes stay in the database. Candidates never change canonical signal status.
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
                  setProposalDownload(buildProposalDownloadHref(proposal));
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
                  SHA-256 {proposal.snapshot_sha256.slice(0, 16)}…
                </p>
              </article>
            ))}
          </section>
          {(selectedProposal.data ||
            (watchlistProposal?.id === selectedProposalId ? watchlistProposal : null)) && (
            <section className="panel" aria-label="Frozen Watchlist proposal details">
              {(() => {
                const proposal = selectedProposal.data || watchlistProposal!;
                return (
                  <>
                    <h3>Frozen proposal · {proposal.status.replaceAll("_", " ")}</h3>
                    <p>
                      Proposal {proposal.id} · base {proposal.base_revision} · created by{" "}
                      {proposal.created_by || "unknown legacy actor"}
                    </p>
                    <p className="muted">
                      Snapshot SHA-256 {proposal.snapshot_sha256} · payload SHA-256{" "}
                      {proposal.payload_sha256} · record SHA-256 {proposal.record_sha256}
                    </p>
                    <ol>
                      {proposal.payload.entries.map((entry) => (
                        <li key={entry.observation_id}>
                          <a href={`/atlas?observation=${encodeURIComponent(entry.observation_id)}`}>
                            Inspect observation {entry.observation_id}
                          </a>
                          {` · ${entry.signal_id} · ${words(entry.proposed_status)} · ${entry.observed_value} ${entry.unit} · ${entry.review_status} · ${entry.evidence_class} · evidence SHA-256 ${entry.evidence_sha256.slice(0, 16)}…`}
                          {entry.meaning_review_link &&
                            ` · Meaning Review ${entry.meaning_review_link.review_id} by ${entry.meaning_review_link.reviewer_id}`}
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
                  </>
                );
              })()}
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
                      <div className="muted">Append-only event SHA-256 {delivery.event_sha256}</div>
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
                  ...(agentReplayRunId.trim()
                    ? { agent_replay_run_id: agentReplayRunId.trim() }
                    : {}),
                  ...(meaningReviewId.trim()
                    ? { meaning_review_id: meaningReviewId.trim() }
                    : {}),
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
                    onChange={(e) => setEvalStatus(e.target.value as WatchlistEvalStatus)}
                  >
                    {WATCHLIST_EVAL_STATUSES.map((st) => (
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
              This stores an operator-supplied candidate observation. It does not change the
              signal’s published status. When provided, AgentOS run IDs must identify a completed
              plan review and a matching replay; their contract hashes are retained as provenance.
              An optional accepted Meaning Review ID can bind the candidate to a reviewed source
              claim.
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
      {err && (
        <p className="error" role="alert">
          {err}
        </p>
      )}
      {tab !== "feedback" && rows.error && (
        <div className="error request-error" role="alert">
          <span>Atlas records unavailable: {rows.error}</span>
          <button type="button" onClick={rows.retry}>
            Retry Atlas records
          </button>
        </div>
      )}
      {tab === "themes" && theme.error && (
        <div className="error request-error" role="alert">
          <span>Theme list unavailable: {theme.error}</span>
          <button type="button" onClick={theme.retry}>
            Retry theme list
          </button>
        </div>
      )}
      {tab !== "feedback" && (
        <div className="grid">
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
                  <AtlasFields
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
                    <AtlasFields
                      items={[
                        ["Steelman", r.supporting_evidence],
                        ["Red team", r.counter_evidence],
                        ["2027 flip condition", r.flip_condition],
                      ]}
                    />
                  ) : (
                    <>
                      <AtlasFields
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
                        {!isCanonicalWatchlistStatus(r.status) && (
                          <option value={r.status} disabled>
                            {words(r.status)} · legacy state
                          </option>
                        )}
                        {CANONICAL_WATCHLIST_STATUSES.map((v) => (
                          <option key={v} value={v}>
                            {words(v)}
                          </option>
                        ))}
                      </select>
                    </>
                  )}
                </section>
              ))}
        </div>
      )}
      {tab !== "feedback" && (tab === "themes" ? theme.data : displayRows)?.length === 0 && (
        <p className="empty">No matching records.</p>
      )}
      {open && <AtlasDetailDrawer id={open} close={() => O("")} />}
    </>
  );
}
