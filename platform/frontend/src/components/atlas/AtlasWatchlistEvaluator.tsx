"use client";
import { useEffect, useState } from "react";
import { request, useData, words } from "../../lib/api";
import { WatchlistRulerBoard } from "../boards/WatchlistRulerBoard";
import { AtlasFields } from "./AtlasFeedbackQueue";
import { AtlasWatchlistProposals } from "./AtlasWatchlistProposals";
import {
  WATCHLIST_EVAL_STATUSES,
  buildObservationQueryParams,
  type EvalResult,
  type Row,
  type WatchlistEvalStatus,
  type WatchlistObservation,
} from "./atlasHelpers";

export function AtlasWatchlistEvaluator({
  displayRows,
  edited,
  evalSignalId,
  onSelectSignalId,
  linkedObservationId,
  selectedProposalId,
  onSelectProposalId,
  onClearEdited,
  onWatchlistRefresh,
  onError,
}: {
  displayRows: Row[] | undefined;
  edited: Record<string, string>;
  evalSignalId: string;
  onSelectSignalId: (id: string) => void;
  linkedObservationId: string;
  selectedProposalId: string;
  onSelectProposalId: (id: string) => void;
  onClearEdited: (signalId: string) => void;
  onWatchlistRefresh: (rows: Row[]) => void;
  onError: (msg: string) => void;
}) {
  const [evalStatus, setEvalStatus] = useState<WatchlistEvalStatus>("watching");
  const [observedMetric, setObservedMetric] = useState("");
  const [observedUnit, setObservedUnit] = useState("");
  const [evidence, setEvidence] = useState("");
  const [sourceUrl, setSourceUrl] = useState("");
  const [evaluator, setEvaluator] = useState("");
  const [agentRunId, setAgentRunId] = useState("");
  const [agentReplayRunId, setAgentReplayRunId] = useState("");
  const [meaningReviewId, setMeaningReviewId] = useState("");
  const [evalBusy, setEvalBusy] = useState(false);
  const [observationRevision, setObservationRevision] = useState(0);
  const [lastEval, setLastEval] = useState<EvalResult["evaluation"] | null>(null);

  const selectedSignalId = evalSignalId || displayRows?.[0]?.id || "";
  const observationQuery = buildObservationQueryParams({
    revision: observationRevision,
    linkedObservationId,
    selectedSignalId,
  });
  const observations = useData<WatchlistObservation[]>(
    "/atlas/watchlist/observations?" + observationQuery,
  );

  useEffect(() => {
    if (!linkedObservationId || !observations.data) return;
    document
      .getElementById(`watchlist-observation-${linkedObservationId}`)
      ?.scrollIntoView({ block: "center" });
  }, [linkedObservationId, observations.data]);

  return (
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
        onSelectSignal={(id) => onSelectSignalId(id)}
      />
      {(observations.data || []).length > 0 && (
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
                    "Decision receipt fingerprint",
                    observation.agentos_run_link?.decision_receipt_sha256,
                  ],
                  [
                    "Replay comparison fingerprint",
                    observation.agentos_run_link?.replay_comparison_sha256 || undefined,
                  ],
                  ["Mapped reviewer ID", observation.meaning_review_link?.reviewer_id],
                  ["Human Review decision", observation.meaning_review_link?.decision],
                  ["Reviewed verified source fingerprint", observation.meaning_review_link?.source_sha256],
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
                <p className="muted">AgentOS source record not linked</p>
              )}
              {observation.meaning_review_link ? (
                <p>
                  <a
                    href={`/atlas?theme=${encodeURIComponent(observation.meaning_review_link.theme_id)}`}
                  >
                    Inspect accepted Human Review
                  </a>{" "}
                  · review {observation.meaning_review_link.review_id}
                </p>
              ) : (
                <p className="muted">
                  Human Review not linked; candidate remains unverified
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
      <AtlasWatchlistProposals
        observations={observations.data || []}
        selectedProposalId={selectedProposalId}
        onSelectProposalId={onSelectProposalId}
        onError={onError}
      />
      <form
        onSubmit={async (ev) => {
          ev.preventDefault();
          const targetId = evalSignalId || displayRows?.[0]?.id || "";
          if (!targetId) return;
          setEvalBusy(true);
          onError("");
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
            onWatchlistRefresh(refreshed);
            onClearEdited(targetId);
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
            onError(String(e));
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
                onChange={(e) => onSelectSignalId(e.target.value)}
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
              Accepted Human Review ID (requires an AgentOS run link)
              <input
                aria-label="Human Review ID"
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
          plan review and a matching replay; their contract hashes are retained as source record.
          An optional accepted Human Review ID can bind the candidate to a reviewed source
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
  );
}
