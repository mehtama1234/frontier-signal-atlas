"use client";
import { useEffect, useState } from "react";
import { base, useData, request, words } from "../../lib/api";
type Node = {
  id: string;
  role: string;
  reasoning_mode: string;
  status: string;
  gate_type: string;
  gate_log: string;
  retries: number;
};
type FlywheelAlert = {
  role: string;
  gate_type: string;
  reason: string;
  decision_run_id?: string | null;
};
type WatchlistAudit = {
  watchlist_count: number;
  watchlist_signal_ids: string[];
  fabric_ms_saved: number;
};
type Run = {
  id: string;
  status: string;
  nodes: Node[];
  tokens_saved_by_routing: number;
  total_tokens_used: number;
  fabric_ms_saved?: number;
  flywheel_alerts?: FlywheelAlert[];
  watchlist_audits?: WatchlistAudit[];
};
type Plan = {
  id: string;
  nodes: { id: string; gate_type: string; reasoning_mode: string }[];
};
const palette: Record<string, string> = {
  passed: "#7bdfba",
  pending: "#8190a4",
  running: "#85cafa",
  verifying: "#d1b5fd",
  retrying: "#edbd79",
  escalated: "#fb9a98",
};
function DagCanvas({
  nodes,
  select,
}: {
  nodes: Node[];
  select: (n: string) => void;
}) {
  return (
    <svg
      className="chart"
      viewBox={`0 0 690 ${Math.ceil(nodes.length / 3) * 97}`}
      role="img"
      aria-label="Verifier-gated department DAG"
    >
      {nodes.map((n, i) => {
        const row = Math.floor(i / 3),
          x = (row % 2 ? 2 - (i % 3) : i % 3) * 230 + 6,
          y = row * 96 + 7,
          c = palette[n.status] || palette.pending;
        return (
          <g
            key={n.id}
            transform={`translate(${x},${y})`}
            onClick={() => select(n.id)}
            onKeyDown={(e) => {
              if (e.key === "Enter") select(n.id);
            }}
            role="button"
            tabIndex={0}
            aria-label={n.role + " gate log"}
          >
            {i < nodes.length - 1 && (
              <path
                d={
                  i % 3 === 2
                    ? "M94 64v33 m-4 -5 4 5 4 -5"
                    : row % 2
                      ? "M0 34h-40 m5 -4 -5 4 5 4"
                      : "M188 34h41 m-5 -4 5 4 -5 4"
                }
                stroke="#69938e"
                fill="none"
              />
            )}
            <rect width="188" height="64" rx="8" stroke={c} fill="#192431" />
            <text x="13" y="25" fill="#e3edf8" fontSize="14">
              {words(n.role)}
            </text>
            <text x="13" y="47" fill={c} fontSize="11">
              {n.status} · /{n.reasoning_mode}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
export default function Agents() {
  const plans = useData<Plan[]>("/departments/blueprints"),
    [plan, P] = useState("research-paper-to-mml"),
    [inject, I] = useState(false),
    [inputContractJson, C] = useState(""),
    [id, ID] = useState(""),
    [rev, V] = useState(0),
    [run, R] = useState<Run>(),
    [focus, F] = useState(""),
    [err, E] = useState(""),
    [busy, B] = useState(false);
  const bp = plans.data?.find((p) => p.id === plan);
  const isPlanReview = plan === "roofline-plan-review";
  useEffect(() => {
    if (!id) return;
    let live = true;
    const url = "/departments/runs/" + id;
    const sync = () =>
      request<Run>(url)
        .then((r) => {
          if (live) R(r);
        })
        .catch((e) => {
          if (live) E(String(e));
        });
    void sync();
    const s = new EventSource(base + url + "/stream");
    s.onmessage = (e) => {
      const msg = JSON.parse(e.data);
      R(
        (old) =>
          old && {
            ...old,
            total_tokens_used: msg.tokens_used ?? old.total_tokens_used,
            fabric_ms_saved:
              msg.status === "passed" && msg.fabric_ms_saved
                ? Number(
                    ((old.fabric_ms_saved || 0) + msg.fabric_ms_saved).toFixed(
                      2,
                    ),
                  )
                : old.fabric_ms_saved,
            flywheel_alerts:
              msg.event_type === "flywheel_alert"
                ? [...(old.flywheel_alerts || []), msg]
                : old.flywheel_alerts,
            watchlist_audits:
              msg.event_type === "watchlist_audit"
                ? [...(old.watchlist_audits || []), msg]
                : old.watchlist_audits,
            nodes: msg.node_id
              ? old.nodes.map((n) =>
                  n.id === msg.node_id
                    ? {
                        ...n,
                        status: msg.status,
                        retries: msg.retries,
                        gate_log: n.gate_log + "\n" + msg.gate_log,
                      }
                    : n,
                )
              : old.nodes,
          },
      );
    };
    s.addEventListener("settled", () => {
      s.close();
      void sync();
    });
    return () => {
      live = false;
      s.close();
    };
  }, [id, rev]);
  const nodes =
      run?.nodes ||
      bp?.nodes.map((n) => ({
        ...n,
        role: n.id,
        status: "pending",
        gate_log: "",
        retries: 0,
      })) ||
      [],
    selected =
      nodes.find((n) => n.id === focus) ||
      nodes.find((n) => n.status === "verifying") ||
      nodes[0],
    human = nodes.find(
      (n) => n.gate_type === "human" && n.status === "verifying",
    ),
    savings = run
      ? (100 * run.tokens_saved_by_routing) /
        Math.max(1, run.tokens_saved_by_routing + run.total_tokens_used)
      : 0;
  return (
    <>
      <div className="eyebrow">AgentOS</div>
      <h1>Virtual departments</h1>
      <p className="intro">
        Run a department blueprint and inspect the evidence at each handoff.
      </p>
      <section className="panel row">
        <label>
          Blueprint{" "}
          <select
            value={plan}
            onChange={(e) => {
              P(e.target.value);
              ID("");
              R(undefined);
            }}
          >
            {plans.data?.map((p) => (
              <option key={p.id}>{p.id}</option>
            ))}
          </select>
        </label>
        {!isPlanReview && (
          <label>
            <input
              type="checkbox"
              checked={inject}
              onChange={(e) => I(e.target.checked)}
            />
            Inject Gate Failure (Test Retry)
          </label>
        )}
        <button
          className="action"
          disabled={
            !bp || busy || run?.status === "running" ||
            (isPlanReview && !inputContractJson.trim())
          }
          onClick={async () => {
            B(true);
            E("");
            try {
              const launchBody: Record<string, unknown> = {
                blueprint_id: plan,
                inject_failure_on_node: inject ? bp?.nodes[0].id : undefined,
              };
              if (isPlanReview) {
                const parsed: unknown = JSON.parse(inputContractJson);
                if (
                  !parsed || typeof parsed !== "object" || Array.isArray(parsed) ||
                  !("mission_spec" in parsed) || !("plan_bundle" in parsed) ||
                  !("evidence_bundles" in parsed) || !Array.isArray(parsed.evidence_bundles)
                ) {
                  throw Error("Provide a MissionSpec, PlanBundle, and EvidenceBundle list.");
                }
                launchBody.input_contract = parsed;
                delete launchBody.inject_failure_on_node;
              }
              const r = await request<{ id: string }>(
                "/departments/runs",
                "POST",
                launchBody,
              );
              R(undefined);
              ID(r.id);
              F("");
            } catch (e) {
              E(String(e));
            } finally {
              B(false);
            }
          }}
        >
          Launch virtual department
        </button>
      </section>
      {isPlanReview && (
        <section className="panel" style={{ marginTop: "1rem" }}>
          <label htmlFor="plan-review-input-contract">
            Mission review input (JSON)
          </label>
          <textarea
            id="plan-review-input-contract"
            aria-label="Mission review input JSON"
            rows={12}
            value={inputContractJson}
            onChange={(e) => C(e.target.value)}
            placeholder={'{"mission_spec": {}, "evidence_bundles": [], "plan_bundle": {}}'}
            spellCheck={false}
            style={{
              display: "block", width: "100%", marginTop: "0.5rem", padding: "0.75rem",
              color: "#e6edf5", background: "#0b0f17", border: "1px solid #293341",
              borderRadius: "7px", font: "12px/1.5 ui-monospace, Consolas, monospace",
            }}
          />
          <small>
            Supply a source-pinned EvidenceBundle with its MissionSpec and PlanBundle. This local, read-only review checks the handoff and ends in a hold for human decision; it does not call a provider or deploy a plan.
          </small>
        </section>
      )}
      <p className="error">{err || plans.error}</p>
      <section className="panel">
        <div className="row">
          <h2>Department DAG</h2>
          <span className="tag">{run?.status || "Blueprint"}</span>
        </div>
        <DagCanvas nodes={nodes} select={F} />
      </section>
      <div className="columns">
        <section className="panel">
          <h2>Gate log</h2>
          {selected && (
            <>
              <div className="mono">
                {words(selected.role)} · {selected.gate_type} ·{" "}
                {selected.retries} retries
              </div>
              <pre>{selected.gate_log || "Awaiting execution."}</pre>
            </>
          )}
          {human && (
            <button
              className="action"
              onClick={async () => {
                try {
                  await request(
                    "/departments/runs/" +
                      id +
                      "/gates/" +
                      human.id +
                      "/approve",
                    "POST",
                  );
                  V(rev + 1);
                } catch (e) {
                  E(String(e));
                }
              }}
            >
              Approve human gate
            </button>
          )}
        </section>
        <section className="panel">
          <h2>Flywheel &amp; routing telemetry</h2>
          <div className="metric">{savings.toFixed(1)}% tokens saved</div>
          <div className="bar">
            <i style={{ width: savings + "%" }} />
          </div>
          <small>
            Estimated tokens · {run?.total_tokens_used || 0} routed ·{" "}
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
                  {a.decision_run_id ? ` · shadow -> ${a.decision_run_id}` : ""}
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
                  {w.watchlist_signal_ids.slice(0, 3).join(", ")}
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
