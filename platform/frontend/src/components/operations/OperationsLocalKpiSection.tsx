"use client";
import { useState } from "react";
import Link from "next/link";
import { words } from "../../lib/api";
import {
  buildOutcomeLineageDetail,
  buildProposalLineageDetail,
  filterAcceptedValidPackets,
  formatBenchmarkKindPrefix,
  formatCount,
  formatTokenLabel,
  shortenDigest,
  type LabAuditPacket,
  type LocalKpiState,
} from "./operationsHelpers";

export type OperationsLocalKpiSectionProps = {
  canManageLabQueue: boolean;
  auditPackets: LabAuditPacket[] | undefined;
  localKpi: {
    data: LocalKpiState | null | undefined;
    error: string | null | undefined;
    retry: () => void;
  };
  localKpiBusy: boolean;
  localKpiError: string;
  onRunAction: (path: string, method: string, body: unknown) => Promise<void>;
};

export function OperationsLocalKpiSection({
  canManageLabQueue,
  auditPackets,
  localKpi,
  localKpiBusy,
  localKpiError,
  onRunAction,
}: OperationsLocalKpiSectionProps) {
  const [kpiLabPacketSelection, setKpiLabPacketSelection] = useState<Record<string, string>>({});
  const acceptedValidPackets = filterAcceptedValidPackets(auditPackets);

  return (
    <section className="panel" id="local-kpi-rules" style={{ marginTop: "1rem" }}>
      <h2>Tenant local KPI rules and outcomes</h2>
      <p className="muted">
        Review a rule that maps measured Fabric plan-calculation wait time to local operational thresholds.
        It cannot change public Atlas watchlist status.
      </p>
      {localKpiError && <p className="error" role="alert">Local KPI action failed: {localKpiError}</p>}
      {localKpi.error && (
        <div className="error request-error" role="alert">
          <span>Local KPI records unavailable: {localKpi.error}</span>
          <button type="button" onClick={localKpi.retry}>Retry local KPI records</button>
        </div>
      )}
      {!localKpi.data && !localKpi.error && (
        <p className="muted" role="status">Loading tenant local KPI records…</p>
      )}
      {localKpi.data && (
        <>
          <p className="tag">{localKpi.data.metric_scope}</p>
          <form
            onSubmit={(event) => {
              event.preventDefault();
              const form = new FormData(event.currentTarget);
              void onRunAction("/operations/local-kpis/rules", "POST", {
                name: form.get("local_kpi_name"),
                target_max_ms: Number(form.get("local_kpi_target")),
                breach_above_ms: Number(form.get("local_kpi_breach")),
                rationale: form.get("local_kpi_rationale"),
              });
              event.currentTarget.reset();
            }}
          >
            <fieldset disabled={localKpiBusy}>
              <legend>Propose a plan wait-time KPI rule</legend>
              <label>
                Rule name <input name="local_kpi_name" required minLength={3} maxLength={120} />
              </label>
              <label>
                On-track median ceiling (ms){" "}
                <input name="local_kpi_target" type="number" min="0.000001" max="100000" step="any" required />
              </label>
              <label>
                Breach above (ms){" "}
                <input name="local_kpi_breach" type="number" min="0.000002" max="100000" step="any" required />
              </label>
              <label>
                Why this threshold fits the local planning operation{" "}
                <textarea name="local_kpi_rationale" required minLength={10} maxLength={2000} />
              </label>
              <button className="action" type="submit">Save rule for independent review</button>
            </fieldset>
          </form>
          <h3>Rules</h3>
          {localKpi.data.rules.length === 0 && <p className="muted">No local KPI rules yet.</p>}
          {localKpi.data.rules.map((rule) => (
            <article className="card" key={rule.id} style={{ marginTop: ".7rem" }}>
              <strong>{rule.rule.name}</strong>
              <p>
                On track ≤ {formatCount(rule.rule.target_max_ms)} ms · breach &gt;{" "}
                {formatCount(rule.rule.breach_above_ms)} ms · {rule.review_status}
              </p>
              {rule.rule.interpretation_policy && (
                <p className="muted">
                  Interpretation policy {rule.rule.interpretation_policy.policy_version} ·{" "}
                  {rule.rule.interpretation_policy.measurement_statistic} · threshold equality stays in the
                  lower severity class · digest {shortenDigest(rule.rule.interpretation_policy_sha256)}
                </p>
              )}
              <p className="muted">
                Authored by {rule.authored_by} · rule {shortenDigest(rule.rule_sha256)}
              </p>
              {!rule.review && (
                <div className="row">
                  <button
                    className="action"
                    disabled={localKpiBusy}
                    onClick={() =>
                      void onRunAction(
                        `/operations/local-kpis/rules/${encodeURIComponent(rule.id)}/reviews`,
                        "POST",
                        {
                          decision: "accept",
                          rationale: "The thresholds are suitable for this local planner wait-time metric.",
                        },
                      )
                    }
                  >
                    Accept mapping
                  </button>
                  <button
                    disabled={localKpiBusy}
                    onClick={() =>
                      void onRunAction(
                        `/operations/local-kpis/rules/${encodeURIComponent(rule.id)}/reviews`,
                        "POST",
                        {
                          decision: "reject",
                          rationale: "The thresholds need a different operational rationale.",
                        },
                      )
                    }
                  >
                    Reject mapping
                  </button>
                </div>
              )}
              {rule.review && (
                <p>
                  Reviewed by {rule.review.reviewer} · {rule.review.decision} · {rule.review.rationale}
                </p>
              )}
              {rule.review?.decision === "accept" && localKpi.data && localKpi.data.benchmarks.length > 0 && (
                <form
                  onSubmit={(event) => {
                    event.preventDefault();
                    const form = new FormData(event.currentTarget);
                    void onRunAction(
                      `/operations/local-kpis/rules/${encodeURIComponent(rule.id)}/evaluate`,
                      "POST",
                      {
                        benchmark_id: form.get("benchmark_id"),
                        request_key: crypto.randomUUID(),
                      },
                    );
                  }}
                >
                  <fieldset disabled={localKpiBusy}>
                    <label>
                      Verified local benchmark{" "}
                      <select name="benchmark_id" required>
                        {localKpi.data.benchmarks.map((benchmark) => (
                          <option key={benchmark.id} value={benchmark.id}>
                            {formatBenchmarkKindPrefix(benchmark.measurement_kind)}
                            {benchmark.id} · median {benchmark.median_ms.toFixed(3)} ms ·{" "}
                            {benchmark.selected_candidate_id}
                          </option>
                        ))}
                      </select>
                    </label>
                    <button className="action" type="submit">Evaluate local KPI</button>
                  </fieldset>
                </form>
              )}
            </article>
          ))}
          <h3>Durable evaluation outcomes</h3>
          {localKpi.data.outcomes.length === 0 && <p className="muted">No local KPI outcomes yet.</p>}
          {localKpi.data.outcomes.map((outcome) => (
            <article className="card" id={`outcome-${outcome.id}`} key={outcome.id} style={{ marginTop: ".7rem" }}>
              <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                <strong>
                  {formatTokenLabel(outcome.state)} · {outcome.value.toFixed(3)} {outcome.unit}
                </strong>
                <button
                  type="button"
                  onClick={() => {
                    window.dispatchEvent(
                      new CustomEvent("signal-desk:inspect-lineage", {
                        detail: buildOutcomeLineageDetail(outcome),
                      }),
                    );
                  }}
                >
                  Inspect lineage
                </button>
              </div>
              <p>Review · {outcome.review_status} · follow-up · {outcome.follow_up_state}</p>
              {outcome.follow_up_resolution && (
                <details>
                  <summary>
                    Verified follow-up resolution · {formatTokenLabel(outcome.follow_up_resolution.resolution)}
                  </summary>
                  <p>
                    Independent review · {formatTokenLabel(outcome.follow_up_resolution.review_decision)} by{" "}
                    {outcome.follow_up_resolution.reviewer_id} · review{" "}
                    {outcome.follow_up_resolution.outcome_review_id}
                  </p>
                  <p>
                    Prior proposal ·{" "}
                    <Link href={`#proposal-${outcome.follow_up_resolution.preceding_proposal_ref}`}>
                      Inspect reviewed follow-up proposal
                    </Link>{" "}
                    · Fingerprint {shortenDigest(outcome.follow_up_resolution.preceding_proposal_sha256)}
                  </p>
                  <p>
                    Repeat measurement · {outcome.follow_up_resolution.repeat_measurement_ref} · Fingerprint{" "}
                    {shortenDigest(outcome.follow_up_resolution.repeat_measurement_sha256)}
                  </p>
                  <p>
                    Repeat measurement origin ·{" "}
                    {outcome.repeat_measurement_contract_type === "AgentLocalKpiReplanFabricMeasurement"
                      ? "reviewed Fabric replan measurement"
                      : "AgentOS follow-up measurement"}
                    {outcome.repeat_measurement_plan_ref
                      ? ` · Fabric plan ${outcome.repeat_measurement_plan_ref}`
                      : ""}
                  </p>
                  {outcome.follow_up_resolution_agentos_run && (
                    <p>
                      <Link href={`/agents?run=${encodeURIComponent(outcome.follow_up_resolution_agentos_run.id)}`}>
                        Inspect repeat measurement AgentOS run
                      </Link>
                      <span className="muted">
                        {" "}
                        · {words(outcome.follow_up_resolution_agentos_run.status)} · created by{" "}
                        {outcome.follow_up_resolution_agentos_run.created_by || "unknown legacy actor"} ·{" "}
                        {formatCount(outcome.follow_up_resolution_agentos_run.event_count)} verified events ·
                        latest {outcome.follow_up_resolution_agentos_run.latest_event_type || "none"}
                        {outcome.follow_up_resolution_agentos_run.latest_event_sequence != null
                          ? ` at sequence ${formatCount(outcome.follow_up_resolution_agentos_run.latest_event_sequence)}`
                          : ""}
                        {outcome.follow_up_resolution_agentos_run.latest_event_sha256
                          ? ` · Fingerprint ${shortenDigest(outcome.follow_up_resolution_agentos_run.latest_event_sha256)}`
                          : ""}
                      </span>
                    </p>
                  )}
                  <p>
                    Repeat benchmark ·{" "}
                    <Link href={`#benchmark-${outcome.follow_up_resolution.repeat_benchmark_ref}`}>
                      Inspect pinned local benchmark
                    </Link>{" "}
                    · Fingerprint {shortenDigest(outcome.follow_up_resolution.repeat_benchmark_sha256)}
                  </p>
                  {outcome.follow_up_resolution.continuation_proposal_ref && (
                    <p>Continuation proposal · {outcome.follow_up_resolution.continuation_proposal_ref}</p>
                  )}
                  <p>
                    Resolution contract · {outcome.follow_up_resolution.id} · evidence{" "}
                    {outcome.follow_up_resolution.evidence_class} · public claims{" "}
                    {outcome.follow_up_resolution.claims_allowed ? "allowed" : "disabled"}
                  </p>
                </details>
              )}
              {outcome.reopened_by && (
                <p>
                  Reopened by later reviewed KPI evidence · outcome{" "}
                  <Link href={`#outcome-${outcome.reopened_by.trigger_outcome_ref}`}>
                    Inspect later KPI outcome
                  </Link>{" "}
                  · follow-up proposal{" "}
                  <Link href={`#proposal-${outcome.reopened_by.follow_up_proposal_ref}`}>
                    Inspect reopened proposal
                  </Link>{" "}
                  · reviewed by {outcome.reopened_by.reviewer_id}
                </p>
              )}
              <p className="muted">
                Benchmark{" "}
                <Link href={`#benchmark-${outcome.benchmark_ref}`}>Inspect pinned local benchmark</Link> ·
                outcome {shortenDigest(outcome.outcome_sha256)}
              </p>
              {outcome.lab_provenance_links?.map((link) => (
                <p className="muted" key={link.id}>
                  Lab source record ·{" "}
                  <Link href={`#lab-audit-packet-${link.packet_id}`}>inspect accepted lab packet</Link> · lab
                  evidence {link.lab_evidence_class} · KPI evidence {link.kpi_evidence_class} · packet{" "}
                  {shortenDigest(link.packet_sha256)} · packet review{" "}
                  {shortenDigest(link.packet_review_sha256)} · KPI review{" "}
                  {shortenDigest(link.outcome_review_sha256)} · link {shortenDigest(link.link_sha256)} ·{" "}
                  {link.integrity_valid ? "verified" : "invalid"}
                </p>
              ))}
              {outcome.review &&
                ["accept_for_internal_followup", "accept_as_resolved"].includes(outcome.review.decision) &&
                canManageLabQueue && (
                  <form
                    className="row"
                    onSubmit={(event) => {
                      event.preventDefault();
                      const packetId = kpiLabPacketSelection[outcome.id];
                      if (packetId) {
                        void onRunAction(
                          `/operations/local-kpis/outcomes/${encodeURIComponent(outcome.id)}/lab-provenance-links`,
                          "POST",
                          { packet_id: packetId },
                        );
                      }
                    }}
                  >
                    <label>
                      Attach accepted lab source record
                      <select
                        value={kpiLabPacketSelection[outcome.id] || ""}
                        onChange={(event) =>
                          setKpiLabPacketSelection((current) => ({
                            ...current,
                            [outcome.id]: event.target.value,
                          }))
                        }
                      >
                        <option value="">Choose independently accepted packet</option>
                        {acceptedValidPackets.map((packet) => (
                          <option key={packet.id} value={packet.id}>
                            {packet.id.slice(0, 12)} · {packet.evidence_class} · {packet.entry_count} attempts
                          </option>
                        ))}
                      </select>
                    </label>
                    <button className="action" disabled={localKpiBusy || !kpiLabPacketSelection[outcome.id]}>
                      Link source record
                    </button>
                  </form>
                )}
              {outcome.source_agentos_run && (
                <p>
                  <Link href={`/agents?run=${encodeURIComponent(outcome.source_agentos_run.id)}`}>
                    Inspect source AgentOS run
                  </Link>
                  <span className="muted">
                    {" "}
                    · {words(outcome.source_agentos_run.status)} · created by{" "}
                    {outcome.source_agentos_run.created_by || "unknown legacy actor"} ·{" "}
                    {formatCount(outcome.source_agentos_run.event_count)} verified events · latest{" "}
                    {outcome.source_agentos_run.latest_event_type || "none"}
                    {outcome.source_agentos_run.latest_event_sequence != null
                      ? ` at sequence ${formatCount(outcome.source_agentos_run.latest_event_sequence)}`
                      : ""}
                    {outcome.source_agentos_run.latest_event_sha256
                      ? ` · Fingerprint ${shortenDigest(outcome.source_agentos_run.latest_event_sha256)}`
                      : ""}
                  </span>
                </p>
              )}
              {outcome.interpretation_policy_version && (
                <p className="muted">
                  Evaluated with interpretation policy v{outcome.interpretation_policy_version} · digest{" "}
                  {shortenDigest(outcome.interpretation_policy_sha256)}
                </p>
              )}
              {!outcome.review && (
                <form
                  onSubmit={(event) => {
                    event.preventDefault();
                    const form = new FormData(event.currentTarget);
                    void onRunAction(
                      `/operations/local-kpis/outcomes/${encodeURIComponent(outcome.id)}/reviews`,
                      "POST",
                      {
                        decision: form.get("outcome_decision"),
                        rationale: form.get("outcome_rationale"),
                      },
                    );
                  }}
                >
                  <fieldset disabled={localKpiBusy}>
                    <label>
                      Outcome review{" "}
                      <select name="outcome_decision">
                        <option value="accept_for_internal_followup" disabled={outcome.state !== "breach"}>
                          Accept for internal follow-up
                        </option>
                        {outcome.repeat_followup_measurement && outcome.state === "on_track" && (
                          <option value="accept_as_resolved">Accept as resolved</option>
                        )}
                        <option value="request_revision">Request revision</option>
                        <option value="reject">Reject</option>
                      </select>
                    </label>
                    <label>
                      Rationale{" "}
                      <textarea
                        name="outcome_rationale"
                        required
                        minLength={10}
                        maxLength={2000}
                        defaultValue="The local benchmark digest and threshold result are suitable for internal follow-up."
                      />
                    </label>
                    <button className="action" type="submit">Record independent outcome review</button>
                  </fieldset>
                </form>
              )}
              {outcome.review && (
                <p>
                  Reviewed by {outcome.review.reviewer} · {outcome.review.decision} ·{" "}
                  {outcome.review.rationale}
                </p>
              )}
            </article>
          ))}
          <h3>Pinned local KPI benchmarks</h3>
          <p className="muted">
            Tenant-scoped benchmark contracts are integrity-checked by the API before display. Results are
            local measurement evidence and do not support hardware or public performance claims.
          </p>
          {localKpi.data.benchmarks.length === 0 && (
            <p className="muted">No verified local KPI benchmarks yet.</p>
          )}
          {localKpi.data.benchmarks.map((benchmark) => (
            <article
              className="card"
              id={`benchmark-${benchmark.id}`}
              key={benchmark.id}
              style={{ marginTop: ".7rem" }}
            >
              <strong>
                {formatTokenLabel(benchmark.measurement_kind)} · {formatCount(benchmark.median_ms)} ms median
              </strong>
              <p>
                Candidate {benchmark.selected_candidate_id} · Fabric plan{" "}
                {benchmark.followup_proposal_ref ? (
                  <Link href={`#proposal-${benchmark.followup_proposal_ref}`}>
                    Inspect reviewed Fabric plan and gates
                  </Link>
                ) : (
                  benchmark.plan_ref
                )}
              </p>
              <p>
                <Link href={`/agents?run=${encodeURIComponent(benchmark.run_id)}`}>
                  Inspect benchmark AgentOS run
                </Link>
              </p>
              <p className="muted">
                Benchmark {benchmark.id} · Fingerprint {shortenDigest(benchmark.sha256)} · recorded{" "}
                {benchmark.created_at ? new Date(benchmark.created_at).toLocaleString() : "unknown time"}
              </p>
            </article>
          ))}
          <h3>AgentOS local KPI follow-up proposals</h3>
          <p className="muted">
            An accepted breach creates a digest-pinned proposal. Work-plan approval and measurement
            authorization are separate human decisions; repeat timings remain local planner evidence and
            require a separately reviewed KPI evaluation.
          </p>
          {localKpi.data.follow_up_proposals.length === 0 && (
            <p className="muted">No accepted breach has created a follow-up proposal.</p>
          )}
          {localKpi.data.follow_up_proposals.map((proposal) => (
            <article
              className="card"
              id={`proposal-${proposal.id}`}
              key={proposal.id}
              style={{ marginTop: ".7rem" }}
            >
              <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                <strong>
                  {proposal.review
                    ? formatTokenLabel(proposal.review.decision)
                    : "Awaiting review · local planner breach follow-up"}
                </strong>
                <button
                  type="button"
                  onClick={() => {
                    window.dispatchEvent(
                      new CustomEvent("signal-desk:inspect-lineage", {
                        detail: buildProposalLineageDetail(proposal),
                      }),
                    );
                  }}
                >
                  Inspect lineage
                </button>
              </div>
              <p>{proposal.objective}</p>
              {proposal.reopening && (
                <p>
                  Reopened KPI outcome · prior resolution{" "}
                  <Link href={`#outcome-${proposal.reopening.resolved_outcome_ref}`}>
                    Inspect prior resolved outcome
                  </Link>{" "}
                  · later breach{" "}
                  <Link href={`#outcome-${proposal.reopening.trigger_outcome_ref}`}>
                    Inspect later breach outcome
                  </Link>{" "}
                  · reviewed by {proposal.reopening.reviewer_id}
                </p>
              )}
              <p className="muted">
                Source KPI outcome{" "}
                <Link href={`#outcome-${proposal.outcome_ref}`}>Inspect originating outcome</Link> · proposal{" "}
                {shortenDigest(proposal.sha256)} · authored by {proposal.authored_by}
              </p>
              <ol>
                {proposal.proposed_steps.map((step) => (
                  <li key={step}>{formatTokenLabel(step)}</li>
                ))}
              </ol>
              {proposal.review ? (
                <p>
                  Reviewed by {proposal.review.reviewer_id} · {proposal.review.decision} ·{" "}
                  {proposal.review.rationale}
                </p>
              ) : (
                <form
                  onSubmit={(event) => {
                    event.preventDefault();
                    const form = new FormData(event.currentTarget);
                    void onRunAction(
                      `/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/reviews`,
                      "POST",
                      {
                        decision: form.get("followup_decision"),
                        rationale: form.get("followup_rationale"),
                      },
                    );
                  }}
                >
                  <fieldset disabled={localKpiBusy}>
                    <label>
                      Proposal review{" "}
                      <select name="followup_decision">
                        <option value="accept_for_internal_followup">Accept for internal follow-up</option>
                        <option value="request_revision">Request revision</option>
                        <option value="reject">Reject</option>
                      </select>
                    </label>
                    <label>
                      Rationale{" "}
                      <textarea
                        name="followup_rationale"
                        required
                        minLength={10}
                        maxLength={2000}
                        defaultValue="The proposed local measurement loop is bounded and preserves human control."
                      />
                    </label>
                    <button className="action" type="submit">Record independent proposal review</button>
                  </fieldset>
                </form>
              )}
              {proposal.reopening &&
                proposal.review?.decision === "accept_for_internal_followup" &&
                !proposal.replan_decision && (
                  <form
                    onSubmit={(event) => {
                      event.preventDefault();
                      const form = new FormData(event.currentTarget);
                      void onRunAction(
                        `/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/replan-decisions`,
                        "POST",
                        {
                          decision: form.get("replan_decision"),
                          comparison: form.get("replan_comparison"),
                          rationale: form.get("replan_rationale"),
                        },
                      );
                    }}
                  >
                    <fieldset disabled={localKpiBusy}>
                      <label>
                        Compare the later breach with the prior resolution
                        <textarea
                          name="replan_comparison"
                          required
                          minLength={20}
                          maxLength={2000}
                          defaultValue="The later same-rule benchmark breaches the threshold after the previous repeat measurement resolved it."
                        />
                      </label>
                      <label>
                        AgentOS replan decision{" "}
                        <select name="replan_decision">
                          <option value="accept_replan">Accept bounded replan</option>
                          <option value="request_more_evidence">Request more evidence</option>
                          <option value="reject">Reject replan</option>
                        </select>
                      </label>
                      <label>
                        Rationale{" "}
                        <textarea
                          name="replan_rationale"
                          required
                          minLength={10}
                          maxLength={2000}
                          defaultValue="The prior closure and later breach are pinned; continue only through the separate work-plan review gate."
                        />
                      </label>
                      <button className="action" type="submit">Record independent replan decision</button>
                    </fieldset>
                  </form>
                )}
              {proposal.replan_decision && (
                <p>
                  AgentOS replan · {formatTokenLabel(proposal.replan_decision.decision)} · authenticated actor{" "}
                  {proposal.replan_decision_authenticated_reviewer_id ?? "unknown"} ·{" "}
                  {proposal.replan_decision.comparison}
                </p>
              )}
              {proposal.replan_decision?.decision === "accept_replan" && !proposal.replan_fabric_plan && (
                <form
                  onSubmit={(event) => {
                    event.preventDefault();
                    const form = new FormData(event.currentTarget);
                    void onRunAction(
                      `/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/replan-fabric-plans`,
                      "POST",
                      {
                        seq_len: Number(form.get("fabric_seq_len")),
                        batch_size: Number(form.get("fabric_batch_size")),
                        output_tokens: Number(form.get("fabric_output_tokens")),
                        device_memory_gb: Number(form.get("fabric_memory_gb")),
                        ttft_sla_ms: Number(form.get("fabric_ttft_ms")),
                        tpot_sla_ms: Number(form.get("fabric_tpot_ms")),
                      },
                    );
                  }}
                >
                  <fieldset disabled={localKpiBusy}>
                    <label>
                      Revised Fabric assumptions · sequence length{" "}
                      <input name="fabric_seq_len" type="number" min="1" max="262144" defaultValue="2048" required />
                    </label>
                    <label>
                      Batch size{" "}
                      <input name="fabric_batch_size" type="number" min="1" max="8192" defaultValue="8" required />
                    </label>
                    <label>
                      Output word pieces{" "}
                      <input name="fabric_output_tokens" type="number" min="1" max="32768" defaultValue="128" required />
                    </label>
                    <label>
                      Operator memory ceiling (GB){" "}
                      <input name="fabric_memory_gb" type="number" min="1" max="512" step="any" defaultValue="80" required />
                    </label>
                    <label>
                      TTFT ceiling (ms){" "}
                      <input name="fabric_ttft_ms" type="number" min="1" step="any" defaultValue="3000" required />
                    </label>
                    <label>
                      TPOT ceiling (ms){" "}
                      <input name="fabric_tpot_ms" type="number" min="1" step="any" defaultValue="50" required />
                    </label>
                    <button className="action" type="submit">Generate pinned simulated Fabric plan</button>
                  </fieldset>
                </form>
              )}
              {proposal.replan_fabric_plan && (
                <section className="card" style={{ marginTop: ".7rem" }}>
                  <strong>
                    Fabric PlanBundle · {proposal.replan_fabric_plan.candidates.length} simulated candidates
                  </strong>
                  <p className="muted">
                    Plan {proposal.replan_fabric_plan.id} · Fingerprint{" "}
                    {shortenDigest(proposal.replan_fabric_plan_sha256, 20)} · no candidate selected; public
                    claims and simulation authorization remain disabled.
                  </p>
                  {proposal.replan_fabric_plan.candidates.slice(0, 3).map((candidate) => (
                    <p key={candidate.candidate_id}>
                      {candidate.candidate_id} ·{" "}
                      {candidate.metrics
                        .map((metric) => `${metric.metric} ${formatCount(metric.value)} ${metric.evidence_class}`)
                        .join(" · ")}
                    </p>
                  ))}
                  {proposal.replan_fabric_plan_review ? (
                    <p>
                      Plan Human Review · {formatTokenLabel(proposal.replan_fabric_plan_review.decision)} ·
                      authenticated actor{" "}
                      {proposal.replan_fabric_plan_review_authenticated_reviewer_id ?? "unknown"} · simulation
                      authorization remains false.
                    </p>
                  ) : (
                    <form
                      onSubmit={(event) => {
                        event.preventDefault();
                        const form = new FormData(event.currentTarget);
                        void onRunAction(
                          `/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/replan-fabric-plan-reviews`,
                          "POST",
                          {
                            decision: form.get("fabric_meaning_decision"),
                            rationale: form.get("fabric_meaning_rationale"),
                          },
                        );
                      }}
                    >
                      <fieldset disabled={localKpiBusy}>
                        <label>
                          Independent Plan Human Review{" "}
                          <select name="fabric_meaning_decision">
                            <option value="accept_plan_meaning">Accept plan meaning</option>
                            <option value="request_revision">Request revision</option>
                            <option value="reject">Reject</option>
                          </select>
                        </label>
                        <label>
                          Rationale{" "}
                          <textarea
                            name="fabric_meaning_rationale"
                            required
                            minLength={10}
                            maxLength={2000}
                            defaultValue="The pinned comparison, operator assumptions, and simulated estimates are clear for planning."
                          />
                        </label>
                        <button className="action" type="submit">Record independent Fabric plan review</button>
                      </fieldset>
                    </form>
                  )}
                  {proposal.replan_fabric_plan_review?.decision === "accept_plan_meaning" &&
                    !proposal.replan_simulation_authorization && (
                      <form
                        onSubmit={(event) => {
                          event.preventDefault();
                          const form = new FormData(event.currentTarget);
                          void onRunAction(
                            `/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/replan-fabric-simulations`,
                            "POST",
                            {
                              selected_candidate_id: form.get("fabric_simulation_candidate"),
                              rationale: form.get("fabric_simulation_rationale"),
                            },
                          );
                        }}
                      >
                        <fieldset disabled={localKpiBusy}>
                          <label>
                            Candidate for one local simulation{" "}
                            <select name="fabric_simulation_candidate" required defaultValue="">
                              <option value="" disabled>Select a reviewed candidate</option>
                              {proposal.replan_fabric_plan.candidates.map((candidate) => (
                                <option key={candidate.candidate_id} value={candidate.candidate_id}>
                                  {candidate.candidate_id}
                                </option>
                              ))}
                            </select>
                          </label>
                          <label>
                            Separate simulation authorization rationale{" "}
                            <textarea
                              name="fabric_simulation_rationale"
                              required
                              minLength={10}
                              maxLength={2000}
                              defaultValue="Authorize one bounded repeatable local simulation of the independently reviewed candidate."
                            />
                          </label>
                          <button className="action" type="submit">Authorize and run local simulation</button>
                        </fieldset>
                      </form>
                    )}
                  {proposal.replan_experiment && proposal.replan_simulation_authorization && (
                    <div>
                      <p>
                        Local Fabric simulation · {proposal.replan_experiment.status} · candidate{" "}
                        {proposal.replan_simulation_authorization.selected_candidate_id} · authenticated actor{" "}
                        {proposal.replan_simulation_authorization_authenticated_reviewer_id ?? "unknown"}
                      </p>
                      <p>
                        {proposal.replan_experiment.observations
                          .map((value) => `${value.metric} ${formatCount(value.value)} (${value.evidence_class})`)
                          .join(" · ")}
                      </p>
                      <p className="muted">
                        ExperimentRun {proposal.replan_experiment.id} · result fingerprint{" "}
                        {shortenDigest(proposal.replan_experiment.artifacts[0]?.sha256, 20)} · local simulation
                        only; measurement and claims remain separately gated.
                      </p>
                    </div>
                  )}
                  {proposal.replan_experiment && !proposal.replan_benchmark && (
                    <form
                      onSubmit={(event) => {
                        event.preventDefault();
                        const form = new FormData(event.currentTarget);
                        void onRunAction(
                          `/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/replan-fabric-measurements`,
                          "POST",
                          {
                            rationale: form.get("fabric_measurement_rationale"),
                          },
                        );
                      }}
                    >
                      <fieldset disabled={localKpiBusy}>
                        <label>
                          Separate local measurement authorization rationale{" "}
                          <textarea
                            name="fabric_measurement_rationale"
                            required
                            minLength={10}
                            maxLength={2000}
                            defaultValue="Authorize five bounded local planner timing samples for this reviewed plan."
                          />
                        </label>
                        <button className="action" type="submit">Authorize and measure local planner</button>
                      </fieldset>
                    </form>
                  )}
                  {proposal.replan_benchmark && proposal.replan_measurement_authorization && (
                    <div>
                      <p>
                        Local planner measurement · median{" "}
                        {formatCount(proposal.replan_benchmark.benchmark.median_ms)} ms · range{" "}
                        {formatCount(proposal.replan_benchmark.benchmark.minimum_ms)}–
                        {formatCount(proposal.replan_benchmark.benchmark.maximum_ms)} ms ·{" "}
                        {proposal.replan_benchmark.benchmark.measured_iterations} samples · authenticated actor{" "}
                        {proposal.replan_measurement_authorization_authenticated_reviewer_id ?? "unknown"}
                      </p>
                      <p className="muted">
                        {proposal.replan_benchmark.benchmark.measurement_class}:{" "}
                        {proposal.replan_benchmark.benchmark.note} No model, provider, hardware, live KPI, or
                        public Atlas claim is established.
                      </p>
                    </div>
                  )}
                </section>
              )}
              {proposal.review?.decision === "accept_for_internal_followup" &&
                !proposal.agentos_run &&
                (!proposal.reopening || proposal.replan_decision?.decision === "accept_replan") && (
                  <button
                    className="action"
                    disabled={localKpiBusy}
                    onClick={() =>
                      void onRunAction(
                        `/departments/local-kpi-followups/${encodeURIComponent(proposal.id)}/runs`,
                        "POST",
                        {},
                      )
                    }
                  >
                    Prepare AgentOS work plan
                  </button>
                )}
              {proposal.agentos_run && (
                <p>
                  AgentOS run · {proposal.agentos_run.status} · work plan{" "}
                  {proposal.agentos_run.work_plan_sha256
                    ? shortenDigest(proposal.agentos_run.work_plan_sha256)
                    : "preparing…"}{" "}
                  · human gate {proposal.agentos_run.human_gate_status || "queued"} ·{" "}
                  <a href={`/agents?run=${encodeURIComponent(proposal.agentos_run.id)}`}>
                    Open AgentOS work plan
                  </a>
                </p>
              )}
              {proposal.agentos_run?.plan_review?.decision === "accept_work_plan_for_future_measurement" &&
                !proposal.measurement && (
                  <form
                    onSubmit={(event) => {
                      event.preventDefault();
                      const form = new FormData(event.currentTarget);
                      void onRunAction(
                        `/operations/local-kpis/follow-ups/${encodeURIComponent(proposal.id)}/measurements`,
                        "POST",
                        {
                          rationale: form.get("measurement_authorization_rationale"),
                        },
                      );
                    }}
                  >
                    <fieldset disabled={localKpiBusy}>
                      <p>
                        This separate approval authorizes only one five-sample, two-second local Fabric planner
                        timing run. It grants no provider, hardware, deployment, or public-claim authority.
                      </p>
                      {proposal.measurement_authorization && (
                        <p>
                          Authorization already recorded by {proposal.measurement_authorization.reviewer_id};
                          retrying this action resumes the same bounded measurement.
                        </p>
                      )}
                      <label>
                        Measurement authorization rationale{" "}
                        <textarea
                          name="measurement_authorization_rationale"
                          required
                          minLength={10}
                          maxLength={2000}
                          defaultValue="Authorize only the pinned five-sample local Fabric planner benchmark and nothing external."
                        />
                      </label>
                      <button className="action" type="submit">Authorize and run repeat measurement</button>
                    </fieldset>
                  </form>
                )}
              {proposal.measurement && (
                <p>
                  Repeat measurement · median {proposal.measurement.measured_median_ms.toFixed(3)} ms vs
                  baseline {proposal.measurement.baseline_median_ms.toFixed(3)} ms (
                  {proposal.measurement.change_from_baseline},{" "}
                  {proposal.measurement.median_delta_ms.toFixed(3)} ms) · sample range{" "}
                  {proposal.measurement.measured_sample_range_ms[0].toFixed(3)}–
                  {proposal.measurement.measured_sample_range_ms[1].toFixed(3)} ms ·{" "}
                  {formatTokenLabel(proposal.measurement.comparison)} · independent KPI evaluation required.
                </p>
              )}
            </article>
          ))}
          <ul>
            {localKpi.data.evidence_limits.map((limit) => (
              <li key={limit}>{limit}</li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}
