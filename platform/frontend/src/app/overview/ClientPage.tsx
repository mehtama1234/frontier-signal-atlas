"use client";
import Link from "next/link";
import { useData, Overview, limits, colors, words } from "../../lib/api";
type FlywheelTelemetry = {
  runs_count: number;
  completed_runs: number;
  halted_runs: number;
  total_tokens_used: number;
  total_tokens_saved: number;
  total_fabric_ms_saved: number;
  flywheel_alerts: {
    run_id: string;
    blueprint_id: string;
    role: string;
    gate_type: string;
    reason: string;
    decision_run_id?: string | null;
  }[];
  watchlist_audits: {
    run_id: string;
    watchlist_count: number;
    watchlist_signal_ids: string[];
    fabric_ms_saved: number;
  }[];
};
export default function Home() {
  const { data: d, error, retry: retryOverview } = useData<Overview>("/atlas/overview");
  const { data: fw, error: flywheelError, retry: retryFlywheel } = useData<FlywheelTelemetry>("/departments/telemetry");
  return (
    <>
      <div className="eyebrow">Signal-Desk Studio</div>
      <h1>Workspace overview</h1>
      <p className="intro">
        Trace research evidence into serving decisions and verified department
        runs.
      </p>
      <section className="journey-map" aria-labelledby="journey-heading">
        <div className="row journey-heading">
          <div>
            <div className="eyebrow">Connected workflow</div>
            <h2 id="journey-heading">Move evidence toward action</h2>
          </div>
          <span className="muted">Each stage keeps its own review gate</span>
        </div>
        <div className="journey-steps">
          <Link className="journey-step" href="/atlas">
            <span className="journey-number">01 · RESEARCH</span>
            <strong>Inspect evidence</strong>
            <span>Review sources, claims, and open Watchlist signals.</span>
            <span className="journey-link">Open AtlasOS →</span>
          </Link>
          <Link className="journey-step" href="/fabric">
            <span className="journey-number">02 · PLAN</span>
            <strong>Compare resource choices</strong>
            <span>Explore bounded plans and inspect their assumptions.</span>
            <span className="journey-link">Open FabricOS →</span>
          </Link>
          <Link className="journey-step" href="/agents">
            <span className="journey-number">03 · RUN</span>
            <strong>Execute verified work</strong>
            <span>Track runs, human gates, replays, and outcomes.</span>
            <span className="journey-link">Open AgentOS →</span>
          </Link>
          <Link className="journey-step" href="/operations">
            <span className="journey-number">04 · LEARN</span>
            <strong>Review and recover</strong>
            <span>Follow audit history, worker health, and recovery work.</span>
            <span className="journey-link">Open Operations →</span>
          </Link>
        </div>
      </section>
      <section className="specialist-workflows" aria-labelledby="specialist-workflows-heading">
        <div>
          <div className="eyebrow">Focused workflows</div>
          <h2 id="specialist-workflows-heading">Review evidence and recover experiments</h2>
          <p className="muted">These routes handle evidence intake and durable experiment recovery alongside the main research-to-action path.</p>
        </div>
        <div className="journey-steps specialist-workflow-steps">
          <Link className="journey-step" href="/evidence">
            <span className="journey-number">EVIDENCE · INTAKE</span>
            <strong>Review hardware evidence</strong>
            <span>Verify uploaded bundles, record an independent review, and propose a private Watchlist candidate.</span>
            <span className="journey-link">Open evidence review →</span>
          </Link>
          <Link className="journey-step" href="/labs">
            <span className="journey-number">EXPERIMENTS · RECOVERY</span>
            <strong>Run and recover experiments</strong>
            <span>Inspect run history, handle queue backpressure, compare retries, and record an operator disposition.</span>
            <span className="journey-link">Open phase labs →</span>
          </Link>
        </div>
      </section>
      <div className="kpis">
        {(
          ["repos", "themes", "papers", "claims", "labs", "watchlist"] as const
        ).map((k) => (
          <div className="card" key={k}>
            <div className="muted">
              {k === "repos" ? "Repositories" : k[0].toUpperCase() + k.slice(1)}
            </div>
            <div className="big">
              {d?.[
                (k + "_count") as keyof Omit<Overview, "limit_distribution">
              ] ?? "—"}
            </div>
          </div>
        ))}
      </div>
      {!d && !error && <p className="muted" role="status">Loading overview metrics…</p>}
      {error && <div className="error request-error" role="alert">
        <span>Overview metrics unavailable: {error}</span>
        <button type="button" onClick={retryOverview}>Retry overview metrics</button>
      </div>}
      <div className="columns">
        <section className="panel hero" style={{ flex: 1.7 }}>
          <h2>North Star flywheel</h2>
          <svg
            className="chart"
            viewBox="0 0 560 270"
            aria-label="Explore the three connected workspaces"
          >
            <defs>
              <pattern
                id="dots"
                width="15"
                height="15"
                patternUnits="userSpaceOnUse"
              >
                <circle cx="2" cy="2" r="1" fill="#3a5158" />
              </pattern>
            </defs>
            <rect width="560" height="270" fill="url(#dots)" />
            <g fill="none" stroke="#517a7f">
              <ellipse
                cx="280"
                cy="148"
                rx="169"
                ry="90"
                strokeDasharray="5 5"
              />
              <path d="M258 62L134 182M166 203H398M429 182L305 65" />
            </g>
            {[
              [280, 53, "AtlasOS", "Evidence radar", "atlas", "#82d8c0"],
              [422, 203, "FabricOS", "Inference fabric", "fabric", "#b3a5ef"],
              [135, 203, "AgentOS", "Verified workflows", "agents", "#83baf0"],
            ].map(([x, y, name, sub, url, col]) => (
              <Link href={"/" + url} key={name}>
                <g transform={`translate(${x},${y})`}>
                  <rect
                    x="-76"
                    y="-29"
                    width="152"
                    height="60"
                    rx="12"
                    fill="#172632"
                    stroke={String(col)}
                  />
                  <text textAnchor="middle" fill={String(col)} fontSize="18">
                    {name}
                  </text>
                  <text y="19" textAnchor="middle" fill="#b5c5cf" fontSize="10">
                    {sub}
                  </text>
                </g>
              </Link>
            ))}
          </svg>
        </section>
        <section className="panel">
          <h2>Fundamental limits</h2>
          {limits.map((l, i) => (
            <div key={l}>
              <div className="row">
                <span>{words(l)}</span>
                <b>{d?.limit_distribution[l] ?? (d ? 0 : "—")}</b>
              </div>
              <div className="bar">
                <i
                  style={{
                    background: colors[i],
                    width:
                      (100 * (d?.limit_distribution[l] || 0)) /
                        Math.max(
                          1,
                          ...Object.values(d?.limit_distribution || {}),
                        ) +
                      "%",
                  }}
                />
              </div>
            </div>
          ))}
        </section>
      </div>
      <section className="panel" style={{ marginTop: "1rem" }}>
        <div className="row">
          <h2>Live flywheel telemetry</h2>
          <span className="tag">
            {fw ? `${fw.completed_runs}/${fw.runs_count} runs completed` : "—"}
          </span>
        </div>
        <div className="kpis" style={{ marginTop: "0.75rem" }}>
          <div className="card">
            <div className="muted">Tokens saved</div>
            <div className="big">{fw?.total_tokens_saved ?? "—"}</div>
          </div>
          <div className="card">
            <div className="muted">FabricOS ms saved</div>
            <div className="big">
              {fw ? fw.total_fabric_ms_saved.toFixed(1) : "—"}
            </div>
          </div>
          <div className="card">
            <div className="muted">Decision alerts</div>
            <div className="big">{fw?.flywheel_alerts.length ?? "—"}</div>
          </div>
          <div className="card">
            <div className="muted">Watchlist audits</div>
            <div className="big">{fw?.watchlist_audits.length ?? "—"}</div>
          </div>
        </div>
        {fw && fw.flywheel_alerts.length > 0 && (
          <div style={{ marginTop: "0.75rem" }}>
            <div className="muted">Recent halted verifier escalations</div>
            {fw.flywheel_alerts.slice(0, 3).map((a, i) => (
              <div key={i} className="mono" style={{ marginTop: "0.25rem" }}>
                {a.blueprint_id} · {a.role} ({a.gate_type}): {a.reason}
                {a.decision_run_id ? ` · shadow -> ${a.decision_run_id}` : ""}
              </div>
            ))}
          </div>
        )}
        {fw && fw.watchlist_audits.length > 0 && (
          <div style={{ marginTop: "0.75rem" }}>
            <div className="muted">Latest 2027 watchlist audit</div>
            <div className="mono" style={{ marginTop: "0.25rem" }}>
              {fw.watchlist_audits[0].watchlist_count} signals linked (
              {fw.watchlist_audits[0].watchlist_signal_ids
                .slice(0, 3)
                .join(", ")}
              {fw.watchlist_audits[0].watchlist_signal_ids.length > 3
                ? ", …"
                : ""}
              )
            </div>
          </div>
        )}
        {flywheelError && <div className="error request-error" role="alert">
          <span>Live flywheel telemetry unavailable: {flywheelError}</span>
          <button type="button" onClick={retryFlywheel}>Retry flywheel telemetry</button>
        </div>}
        {!fw && !flywheelError && <p className="muted" role="status">Loading live flywheel telemetry…</p>}
      </section>
      <Link className="action" href="/labs">
        Explore phase-transition labs →
      </Link>
    </>
  );
}
