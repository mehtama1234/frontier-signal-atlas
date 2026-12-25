"use client";

import { useState } from "react";
import { ApiRequestError, request, requestWithBearer, words } from "../../lib/api";
import {
  DEFAULT_GATE_RATIONALE,
  LOCAL_KPI_FOLLOWUP_BLUEPRINT,
  ROOFLINE_PLAN_REVIEW_BLUEPRINT,
  computeRoutingSavingsPercent,
  extractRunContracts,
  formatFeedbackSubmissionError,
  type AgentNode,
  type FeedbackProposal,
  type Run,
} from "./agentsHelpers";

type RunReviewAndTelemetrySectionProps = {
  runId: string;
  run?: Run;
  selected?: AgentNode;
  human?: AgentNode;
  busy: boolean;
  onSetBusy: (busy: boolean) => void;
  onSetRun: (run: Run) => void;
  onBumpRevision: () => void;
  onError: (message: string) => void;
};

export function RunReviewAndTelemetrySection({
  runId,
  run,
  selected,
  human,
  busy,
  onSetBusy,
  onSetRun,
  onBumpRevision,
  onError,
}: RunReviewAndTelemetrySectionProps) {
  const [candidateId, setCandidateId] = useState("");
  const [gateRationale, setGateRationale] = useState(DEFAULT_GATE_RATIONALE);
  const [feedbackToken, setFeedbackToken] = useState("");
  const [feedbackBusy, setFeedbackBusy] = useState(false);
  const [feedbackProposal, setFeedbackProposal] = useState<FeedbackProposal>();
  const [feedbackError, setFeedbackError] = useState("");

  const savings = computeRoutingSavingsPercent(run);
  const {
    planCandidates,
    simulation,
    localBenchmark,
    localKpiWorkPlan,
    localKpiWorkPlanReview,
  } = extractRunContracts(run);

  const isCompletedRooflinePlanReview =
    run?.blueprint_id === ROOFLINE_PLAN_REVIEW_BLUEPRINT && run.status === "completed";

  return (
    <>
      {isCompletedRooflinePlanReview && (
        <section className="panel">
          <h2>Plan decision and local simulation</h2>
          {run.plan_review_decision ? (
            <>
              <p>
                Decision · {run.plan_review_decision.decision} · reviewer{" "}
                {run.plan_review_decision.reviewer_id}
              </p>
              <p>{run.plan_review_decision.rationale}</p>
              {simulation ? (
                <>
                  <p>
                    Bounded local repeatable simulation completed. Every result is classified simulated; hardware and live KPI evidence are unknown.
                  </p>
                  <div className="mono">
                    {simulation.observations
                      .map((o: any) => `${o.metric}: ${o.value} ${o.unit}`)
                      .join(" · ")}
                  </div>
                  {localBenchmark && (
                    <>
                      <p>
                        Measured local plan calculation · median{" "}
                        {localBenchmark.benchmark.median_ms.toFixed(3)} ms across{" "}
                        {localBenchmark.benchmark.measured_iterations} samples · range{" "}
                        {localBenchmark.benchmark.minimum_ms.toFixed(3)}–
                        {localBenchmark.benchmark.maximum_ms.toFixed(3)} ms.
                      </p>
                      <p>
                        This times Fabric candidate enumeration in this process only. It is not model performance, hardware evidence, or a live KPI; those remain unknown.
                      </p>
                    </>
                  )}
                </>
              ) : (
                <p>This decision did not authorize a local simulation.</p>
              )}
            </>
          ) : (
            <form
              onSubmit={async (ev) => {
                ev.preventDefault();
                if (busy) return;
                onSetBusy(true);
                onError("");
                const data = new FormData(ev.currentTarget);
                if (
                  data.get("plan_decision") === "accept_for_local_simulation" &&
                  !candidateId
                ) {
                  onSetBusy(false);
                  onError("Select a candidate before accepting the local simulation.");
                  return;
                }
                try {
                  await request(
                    `/departments/runs/${encodeURIComponent(runId)}/plan-review-decisions`,
                    "POST",
                    {
                      decision: data.get("plan_decision"),
                      selected_candidate_id:
                        data.get("plan_decision") === "accept_for_local_simulation"
                          ? candidateId
                          : null,
                      rationale: data.get("plan_rationale"),
                    },
                  );
                  onSetRun(await request<Run>(`/departments/runs/${encodeURIComponent(runId)}`));
                  onBumpRevision();
                } catch (e) {
                  onError(String(e));
                } finally {
                  onSetBusy(false);
                }
              }}
            >
              <fieldset disabled={busy || planCandidates.length === 0}>
                <p>
                  A reviewer different from the run starter can approve one candidate for repeatable local simulation. This does not authorize deployment, hardware execution, or claims.
                </p>
                <label>
                  Decision{" "}
                  <select
                    name="plan_decision"
                    onChange={(ev) =>
                      setCandidateId(
                        ev.target.value === "accept_for_local_simulation"
                          ? planCandidates[0]?.candidate_id || ""
                          : "",
                      )
                    }
                  >
                    <option value="accept_for_local_simulation">
                      Accept for local simulation
                    </option>
                    <option value="request_revision">Request revision</option>
                    <option value="reject">Reject</option>
                  </select>
                </label>
                <label>
                  Candidate{" "}
                  <select
                    value={candidateId || planCandidates[0]?.candidate_id || ""}
                    onChange={(ev) => setCandidateId(ev.target.value)}
                  >
                    {planCandidates.map((candidate: any) => (
                      <option key={candidate.candidate_id} value={candidate.candidate_id}>
                        {candidate.candidate_id} · {candidate.components?.[0]?.precision} ·{" "}
                        {candidate.components?.[0]?.kv_compression}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Rationale <textarea required minLength={10} name="plan_rationale" />
                </label>
                <button className="action" disabled={!planCandidates.length}>
                  Record independent plan decision
                </button>
              </fieldset>
            </form>
          )}
        </section>
      )}
      {isCompletedRooflinePlanReview && (
        <section className="panel" aria-label="Atlas feedback handoff">
          <h2>Send completed run to Atlas review</h2>
          <p>
            Submit the verified run contracts and pinned source evidence to the Atlas curator queue.
            Submission does not publish claims, promote an Atlas signal, or authorize execution.
          </p>
          {feedbackProposal ? (
            <p className="success" role="status">
              Proposal submitted for independent curator review ·{" "}
              <code>{feedbackProposal.id}</code> · verified source fingerprint{" "}
              <code>{feedbackProposal.proposal_sha256}</code>
            </p>
          ) : (
            <form
              className="columns"
              onSubmit={async (event) => {
                event.preventDefault();
                const credential = feedbackToken.trim();
                if (!credential || feedbackBusy) return;
                setFeedbackBusy(true);
                setFeedbackError("");
                try {
                  const submitted = await requestWithBearer<FeedbackProposal>(
                    `/platform/feedback/runs/${encodeURIComponent(run.id)}/proposals`,
                    credential,
                    "POST",
                  );
                  setFeedbackProposal(submitted);
                  setFeedbackToken("");
                } catch (error) {
                  const status =
                    error instanceof ApiRequestError ? error.status : undefined;
                  setFeedbackError(formatFeedbackSubmissionError(error, status));
                } finally {
                  setFeedbackBusy(false);
                }
              }}
            >
              <label>
                Atlas proposal access key
                <input
                  aria-label="Atlas proposal access key"
                  type="password"
                  autoComplete="off"
                  required
                  value={feedbackToken}
                  onChange={(event) => setFeedbackToken(event.target.value)}
                />
                <small className="muted">
                  Requires a signed operator or agent service identity with Atlas feedback proposal permission. Used for this submission only.
                </small>
              </label>
              <button className="action" disabled={feedbackBusy || !feedbackToken.trim()}>
                {feedbackBusy ? "Submitting verified run…" : "Submit to Atlas curator queue"}
              </button>
            </form>
          )}
          {feedbackError && (
            <p role="alert" className="error">
              {feedbackError}
            </p>
          )}
        </section>
      )}
      {run?.blueprint_id === LOCAL_KPI_FOLLOWUP_BLUEPRINT && localKpiWorkPlan && (
        <section className="panel">
          <h2>Local KPI follow-up work plan</h2>
          <p>
            Verified against the accepted proposal and its outcome, rule, and benchmark digests. The five-sample, two-second benchmark remains unauthorized until a later explicit operator action.
          </p>
          <ul>
            {localKpiWorkPlan.work_items.map((item: string) => (
              <li key={item}>{words(item)}</li>
            ))}
          </ul>
          <p>
            Budget · {localKpiWorkPlan.budget.sample_count} samples ·{" "}
            {localKpiWorkPlan.budget.max_wall_time_seconds}s ·{" "}
            {localKpiWorkPlan.budget.provider_calls} provider calls ·{" "}
            {localKpiWorkPlan.budget.external_writes} external writes
          </p>
          <p className="muted">
            Proposal {localKpiWorkPlan.proposal_ref} · outcome verified source fingerprint{" "}
            {localKpiWorkPlan.outcome_sha256}
          </p>
          {localKpiWorkPlanReview && (
            <p>
              Work plan review · {localKpiWorkPlanReview.decision} ·{" "}
              {localKpiWorkPlanReview.reviewer_id} · measurement authorization{" "}
              {String(localKpiWorkPlanReview.measurement_authorized)}
            </p>
          )}
        </section>
      )}
      <div className="columns">
        <section className="panel">
          <h2>Gate log</h2>
          {selected && (
            <>
              <div className="mono">
                {words(selected.role)} · {selected.gate_type} · {selected.retries} retries
              </div>
              <pre>{selected.gate_log || "Awaiting execution."}</pre>
            </>
          )}
          {human && (
            <>
              {run?.blueprint_id === LOCAL_KPI_FOLLOWUP_BLUEPRINT && (
                <>
                  <p>
                    A second reviewer must approve this digest-verified work plan. Approval completes plan preparation only; it does not run the benchmark.
                  </p>
                  <label>
                    Review rationale{" "}
                    <textarea
                      value={gateRationale}
                      onChange={(event) => setGateRationale(event.target.value)}
                      minLength={10}
                      maxLength={2000}
                    />
                  </label>
                </>
              )}
              <button
                className="action"
                disabled={
                  run?.blueprint_id === LOCAL_KPI_FOLLOWUP_BLUEPRINT &&
                  gateRationale.trim().length < 10
                }
                onClick={async () => {
                  try {
                    await request(
                      "/departments/runs/" + runId + "/gates/" + human.id + "/approve",
                      "POST",
                      run?.blueprint_id === LOCAL_KPI_FOLLOWUP_BLUEPRINT
                        ? { rationale: gateRationale }
                        : undefined,
                    );
                    onBumpRevision();
                  } catch (e) {
                    onError(String(e));
                  }
                }}
              >
                Approve human gate
              </button>
            </>
          )}
        </section>
        <section className="panel">
          <h2>Compounding loop &amp; routing live readings</h2>
          <div className="metric">{savings.toFixed(1)}% word pieces saved</div>
          <div className="bar">
            <i style={{ width: savings + "%" }} />
          </div>
          <small>
            Estimated word pieces · {run?.total_tokens_used || 0} routed ·{" "}
            {run?.tokens_saved_by_routing || 0} saved against always /think
          </small>
          <div className="row" style={{ marginTop: "1rem" }}>
            <span className="muted">FabricOS speculative savings</span>
            <b>{(run?.fabric_ms_saved ?? 0).toFixed(2)} ms</b>
          </div>
          {run?.flywheel_alerts && run.flywheel_alerts.length > 0 && (
            <div style={{ marginTop: "0.75rem" }}>
              <div className="muted">Decision outcome alerts</div>
              {run.flywheel_alerts.map((a, idx) => (
                <div key={idx} className="mono" style={{ marginTop: "0.25rem" }}>
                  [{a.role}/{a.gate_type}] {a.reason}
                  {a.decision_run_id ? (
                    <>
                      {" "}
                      · Shadow decision{" "}
                      <a href={`/?run=${encodeURIComponent(a.decision_run_id)}`}>
                        open {a.decision_run_id.slice(0, 8)}
                      </a>
                    </>
                  ) : (
                    ""
                  )}
                </div>
              ))}
            </div>
          )}
          {run?.watchlist_audits && run.watchlist_audits.length > 0 && (
            <div style={{ marginTop: "0.75rem" }}>
              <div className="muted">2027 Watchlist audit</div>
              {run.watchlist_audits.map((w, idx) => (
                <div key={idx} className="mono" style={{ marginTop: "0.25rem" }}>
                  Linked {w.watchlist_count} signals (
                  {w.watchlist_signal_ids.slice(0, 3).map((signalId, signalIndex) => (
                    <span key={signalId}>
                      {signalIndex > 0 ? ", " : ""}
                      <a href={`/atlas?signal=${encodeURIComponent(signalId)}`}>
                        {signalId}
                      </a>
                    </span>
                  ))}
                  {w.watchlist_signal_ids.length > 3 ? ", …" : ""})
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </>
  );
}
