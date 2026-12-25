"use client";

import Link from "next/link";
import { Range } from "./FabricCharts";
import {
  buildAgentOsHandoffHref,
  buildFabricLineageDetail,
  computeParetoScales,
  formatParetoSelectionSummary,
  paretoKey,
  resolveActivePareto,
  resolveHandoffPolicy,
  toggleParetoCandidate,
  type ClusterPlan,
  type PlanCandidate,
} from "./fabricHelpers";

export function ParetoScatterPlot({
  frontier,
  selected,
  onSelect,
}: {
  frontier: PlanCandidate[];
  selected: PlanCandidate | null;
  onSelect: (candidate: PlanCandidate) => void;
}) {
  if (frontier.length === 0) {
    return (
      <p className="muted">
        No Pareto candidates available for this configuration.
      </p>
    );
  }
  const { minMs, maxMs, minTok, maxTok, x, y, r, sorted, passCount, failCount } =
    computeParetoScales(frontier);
  const selectedKey = selected ? paretoKey(selected) : null;

  return (
    <svg
      className="chart"
      viewBox="0 0 530 220"
      role="img"
      aria-label={`Pareto frontier scatter plot of ${frontier.length} simulated serving candidates: ${passCount} SLA pass and ${failCount} SLA fail. X-axis total wait time in milliseconds from ${minMs.toFixed(1)} to ${maxMs.toFixed(1)} ms; Y-axis work per second from ${minTok.toFixed(1)} to ${maxTok.toFixed(1)} word pieces per second; circle radius scaled by KV GB per step.${selected ? ` Selected candidate: ${selected.precision.toUpperCase()} ${selected.kv_compression.toUpperCase()} ${selected.disaggregate ? "disaggregated" : "colocated"} draft ${selected.draft_model}.` : ""}`}
      style={{ marginTop: 6 }}
    >
      <g stroke="#334252">
        {[0.2, 0.5, 0.8].map((frac) => (
          <path key={`h-${frac}`} d={`M52 ${172 - frac * 140} H500`} />
        ))}
        {[0.25, 0.5, 0.75].map((frac) => (
          <path key={`v-${frac}`} d={`M${56 + frac * 434} 22 V176`} />
        ))}
      </g>
      {sorted.length > 1 && (
        <polyline
          fill="none"
          stroke="#5f7388"
          strokeDasharray="4 3"
          strokeWidth="1.5"
          points={sorted
            .map((c) => `${x(c.total_ms)},${y(c.tokens_per_sec)}`)
            .join(" ")}
        />
      )}
      {frontier.map((c, idx) => {
        const cx = x(c.total_ms);
        const cy = y(c.tokens_per_sec);
        const radius = r(c.kv_gb_per_step);
        const isSel = selectedKey === paretoKey(c);
        const fill = c.sla_met ? "#78e4c1" : "#fb9892";
        return (
          <g
            key={`${paretoKey(c)}-${idx}`}
            role="button"
            tabIndex={0}
            aria-pressed={isSel}
            aria-label={`Select ${c.precision.toUpperCase()} ${c.kv_compression.toUpperCase()} ${c.disaggregate ? "disaggregated" : "colocated"} draft ${c.draft_model}: ${c.total_ms.toFixed(1)} ms, ${c.tokens_per_sec.toFixed(1)} tok/s, ${c.kv_gb_per_step.toFixed(2)} GB/step, ${c.sla_met ? "SLA PASS" : "SLA FAIL"}`}
            style={{ cursor: "pointer" }}
            onClick={() => onSelect(c)}
            onKeyDown={(e) => {
              if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                onSelect(c);
              }
            }}
          >
            {isSel && (
              <circle
                cx={cx}
                cy={cy}
                r={radius + 4}
                fill="none"
                stroke="#efc98d"
                strokeWidth="2"
              />
            )}
            <circle
              cx={cx}
              cy={cy}
              r={radius}
              fill={fill}
              fillOpacity={isSel ? 1 : 0.78}
              stroke={isSel ? "#fbf8f2" : "#0f1720"}
              strokeWidth={isSel ? 2 : 1.2}
            />
          </g>
        );
      })}
      <g fill="#aebfcb" fontSize="10">
        <text x="6" y="16">
          Tok/s
        </text>
        <text x="6" y="34">
          {maxTok.toFixed(0)}
        </text>
        <text x="6" y="174">
          {minTok.toFixed(0)}
        </text>
        <text x="52" y="194">
          {minMs.toFixed(0)} ms
        </text>
        <text x="210" y="212">
          Total wait time (ms) · size = KV GB/step
        </text>
        <text x="462" y="194">
          {maxMs.toFixed(0)} ms
        </text>
      </g>
      <g fontSize="10" fill="#aebfcb">
        <circle cx="355" cy="12" r="4" fill="#78e4c1" />
        <text x="363" y="16">
          SLA PASS
        </text>
        <circle cx="425" cy="12" r="4" fill="#fb9892" />
        <text x="433" y="16">
          SLA FAIL
        </text>
      </g>
    </svg>
  );
}

export type ParetoClusterPlannerProps = {
  plan: ClusterPlan | undefined;
  error: string | null | undefined;
  onRetry: () => void;
  batch: number;
  seq: number;
  kv: string;
  prec: string;
  dis: boolean;
  eagle: boolean;
  outputTokens: number;
  noise: number;
  ttftSlaMs: number;
  setTtftSlaMs: (v: number) => void;
  tpotSlaMs: number;
  setTpotSlaMs: (v: number) => void;
  rlRolloutFraction: number;
  setRlRolloutFraction: (v: number) => void;
  selectedPareto: PlanCandidate | null;
  setSelectedPareto: React.Dispatch<React.SetStateAction<PlanCandidate | null>>;
  copiedBudget: boolean;
  copyError: string;
  onCopyPlanningContext: () => Promise<void>;
};

export function ParetoClusterPlanner({
  plan: cp,
  error,
  onRetry,
  batch,
  seq,
  kv,
  prec,
  dis,
  eagle,
  outputTokens,
  noise,
  ttftSlaMs,
  setTtftSlaMs,
  tpotSlaMs,
  setTpotSlaMs,
  rlRolloutFraction,
  setRlRolloutFraction,
  selectedPareto,
  setSelectedPareto,
  copiedBudget,
  copyError,
  onCopyPlanningContext,
}: ParetoClusterPlannerProps) {
  const activePareto = cp
    ? resolveActivePareto(cp.pareto_frontier, selectedPareto)
    : null;
  const togglePareto = (candidate: PlanCandidate) => {
    setSelectedPareto((current) => toggleParetoCandidate(current, candidate));
  };
  const handoffPolicy = resolveHandoffPolicy(activePareto, {
    precision: prec,
    kv,
    disaggregate: dis,
    eagle3: eagle,
  });
  const handoffParams = {
    batchSize: batch,
    seqLen: seq,
    kv: handoffPolicy.kv,
    precision: handoffPolicy.precision,
    disaggregate: handoffPolicy.disaggregate,
    eagle3: handoffPolicy.eagle3,
    outputTokens,
    ttftSlaMs,
    tpotSlaMs,
    rlRolloutFraction,
    rewardNoise: noise,
  };
  const handoffHref = buildAgentOsHandoffHref(handoffParams);

  return (
    <section className="panel">
      <div className="row">
        <h2>Unified Pareto Cluster &amp; Serving Planner</h2>
        <span
          className="tag"
          style={{
            background: cp
              ? cp.sla_met
                ? "rgba(110, 212, 178, 0.18)"
                : "rgba(251, 152, 146, 0.18)"
              : undefined,
            color: cp ? (cp.sla_met ? "#78e4c1" : "#fb9892") : undefined,
          }}
        >
          {cp ? (cp.sla_met ? "SLA PASS" : "SLA FAIL") : "Calculating"}
        </span>
      </div>
      {error && (
        <div className="error request-error" role="alert">
          <span>Serving plan unavailable: {error}</span>
          <button type="button" onClick={onRetry}>
            Retry serving plan
          </button>
        </div>
      )}
      {!cp && !error && (
        <p className="muted" role="status">
          Calculating the unified serving plan…
        </p>
      )}
      <div className="columns">
        <div>
          <Range
            label="TTFT SLA (ms)"
            v={ttftSlaMs}
            set={setTtftSlaMs}
            min={50}
            max={5000}
            step={50}
          />
          <Range
            label="TPOT SLA (ms)"
            v={tpotSlaMs}
            set={setTpotSlaMs}
            min={1}
            max={200}
            step={1}
          />
          <Range
            label="RL rollout fraction"
            v={rlRolloutFraction}
            set={setRlRolloutFraction}
            min={0}
            max={1}
            step={0.05}
          />
          {cp && (
            <div style={{ marginTop: 12 }}>
              <small>Recommended stack</small>
              <div className="kpis" style={{ marginTop: 6 }}>
                {(
                  [
                    ["Precision", cp.recommended.precision.toUpperCase()],
                    ["KV cache", cp.recommended.kv_compression.toUpperCase()],
                    [
                      "Disaggregate",
                      cp.recommended.disaggregate ? "DistServe" : "Colocated",
                    ],
                    ["Draft model", cp.recommended.draft_model],
                  ] as const
                ).map(([k, v]) => (
                  <div className="card" key={k}>
                    <small>{k}</small>
                    <div className="metric" style={{ fontSize: "1.1rem" }}>
                      {v}
                    </div>
                  </div>
                ))}
              </div>
              <small>
                {cp.sla_passing_count}/{cp.total_candidates_evaluated} configs
                meet SLA · KL safe max d: {cp.kl_safe_max_d.toFixed(2)}
              </small>
            </div>
          )}
        </div>
        <div style={{ flex: 1.6 }}>
          <small>Pareto frontier (total ms vs word pieces/sec vs KV GB/step)</small>
          {cp && (
            <>
              <ParetoScatterPlot
                frontier={cp.pareto_frontier}
                selected={activePareto}
                onSelect={togglePareto}
              />
              {activePareto && (
                <div
                  className="row"
                  style={{ marginTop: 6, gap: 8, alignItems: "center" }}
                >
                  <small style={{ color: "#efc98d" }}>
                    {formatParetoSelectionSummary(activePareto)}
                  </small>
                  <button
                    type="button"
                    onClick={() => setSelectedPareto(null)}
                  >
                    Clear selection
                  </button>
                </div>
              )}
              <div style={{ overflowX: "auto", marginTop: 6 }}>
                <table
                  style={{
                    width: "100%",
                    borderCollapse: "collapse",
                    fontSize: "0.85rem",
                  }}
                >
                  <thead>
                    <tr
                      style={{
                        textAlign: "left",
                        borderBottom: "1px solid #334252",
                      }}
                    >
                      <th style={{ padding: "6px 8px" }}>Prec</th>
                      <th style={{ padding: "6px 8px" }}>KV</th>
                      <th style={{ padding: "6px 8px" }}>Disagg</th>
                      <th style={{ padding: "6px 8px" }}>Draft</th>
                      <th style={{ padding: "6px 8px" }}>Total ms</th>
                      <th style={{ padding: "6px 8px" }}>Tok/s</th>
                      <th style={{ padding: "6px 8px" }}>KV GB</th>
                      <th style={{ padding: "6px 8px" }}>SLA</th>
                    </tr>
                  </thead>
                  <tbody>
                    {cp.pareto_frontier.map((row, idx) => {
                      const isSel = activePareto
                        ? paretoKey(activePareto) === paretoKey(row)
                        : false;
                      return (
                        <tr
                          key={`${paretoKey(row)}-${idx}`}
                          onClick={() => togglePareto(row)}
                          style={{
                            borderBottom: "1px solid #24303c",
                            background: isSel
                              ? "rgba(239, 201, 141, 0.14)"
                              : undefined,
                            cursor: "pointer",
                          }}
                        >
                          <td style={{ padding: "6px 8px" }}>
                            {row.precision.toUpperCase()}
                          </td>
                          <td style={{ padding: "6px 8px" }}>
                            {row.kv_compression.toUpperCase()}
                          </td>
                          <td style={{ padding: "6px 8px" }}>
                            {row.disaggregate ? "Yes" : "No"}
                          </td>
                          <td style={{ padding: "6px 8px" }}>
                            {row.draft_model}
                          </td>
                          <td style={{ padding: "6px 8px" }}>
                            {row.total_ms.toFixed(1)}
                          </td>
                          <td style={{ padding: "6px 8px" }}>
                            {row.tokens_per_sec.toFixed(1)}
                          </td>
                          <td style={{ padding: "6px 8px" }}>
                            {row.kv_gb_per_step.toFixed(2)}
                          </td>
                          <td style={{ padding: "6px 8px" }}>
                            {row.sla_met ? "PASS" : "FAIL"}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
              <div style={{ marginTop: 14 }}>
                <div className="row">
                  <small>
                    Simulated RL rollout planning context (not an execution
                    budget)
                  </small>
                  <div className="row" style={{ gap: 8 }}>
                    <button
                      type="button"
                      onClick={() => {
                        window.dispatchEvent(
                          new CustomEvent("signal-desk:inspect-lineage", {
                            detail: buildFabricLineageDetail({
                              plan: cp,
                              activePareto,
                              handoff: handoffParams,
                            }),
                          })
                        );
                      }}
                    >
                      Inspect lineage
                    </button>
                    <button
                      aria-label="Copy planning context"
                      onClick={() => void onCopyPlanningContext()}
                    >
                      {copiedBudget ? "Copied JSON" : "Copy planning context"}
                    </button>
                    <Link className="action" href={handoffHref}>
                      Review plan in AgentOS →
                    </Link>
                  </div>
                </div>
                <p className="muted" role="status" aria-live="polite">
                  {copiedBudget
                    ? "Planning context copied to clipboard."
                    : copyError}
                </p>
              </div>
              <div style={{ marginTop: 6 }}>
                <pre
                  style={{
                    marginTop: 6,
                    padding: 10,
                    background: "#0f1720",
                    borderRadius: 6,
                    fontSize: "0.78rem",
                    overflowX: "auto",
                  }}
                >
                  {JSON.stringify(cp.agent_os_planning_context, null, 2)}
                </pre>
              </div>
            </>
          )}
        </div>
      </div>
    </section>
  );
}
