"use client";
import Link from "next/link";
import { useData, Overview, limits, colors, words } from "../../lib/api";
import { StudioFloorPlan } from "../../components/boards/StudioFloorPlan";
import { CrossPlaneHealthMatrix } from "../../components/overview/CrossPlaneHealthMatrix";
import {
  computeLimitBarWidth,
  formatOverviewKpiLabel,
  getOverviewKpiCount,
  OVERVIEW_KPI_KEYS,
  summarizeOperationsAttention,
  type FlywheelTelemetry,
  type OperationsAttention,
} from "../../components/overview/overviewHelpers";
export default function Home() {
  const { data: d, error, retry: retryOverview } = useData<Overview>("/atlas/overview");
  const { data: fw, error: flywheelError, retry: retryFlywheel } = useData<FlywheelTelemetry>("/departments/telemetry");
  const { data: ops, error: operationsError, retry: retryOperations } = useData<OperationsAttention>("/operations/summary?view=overview");
  const {
    missingReports,
    publisherFailures,
    ciPending,
    ciFailures,
    integrityFailures,
    agentNeedsReview,
    labNeedsReview,
    publicationNeedsReview,
    attentionAreas,
    statusMessage,
  } = summarizeOperationsAttention(ops);
  return (
    <>
      <div className="eyebrow">Signal-Desk Studio · Plain-Language Guide</div>
      <h1>Workspace overview</h1>
      <p className="intro">
        Follow research facts from source files to hardware plans and checked team runs.
        Every step stays a draft waiting for human approval.
      </p>
      <section className="journey-map" aria-labelledby="journey-heading">
        <div className="row journey-heading">
          <div>
            <div className="eyebrow">Four-step workflow</div>
            <h2 id="journey-heading">Move evidence toward action</h2>
          </div>
          <span className="muted">A human reviews each stage before the next stage starts</span>
        </div>
        <div className="journey-steps">
          <Link className="journey-step" href="/atlas">
            <span className="journey-number">01 · RESEARCH</span>
            <strong>Inspect evidence</strong>
            <span>Read pinned source files, plain-language claims, and active alerts.</span>
            <span className="journey-link">Open AtlasOS →</span>
          </Link>
          <Link className="journey-step" href="/fabric">
            <span className="journey-number">02 · PLAN</span>
            <strong>Compare resource choices</strong>
            <span>Compare computer chip speed and cost before choosing a plan.</span>
            <span className="journey-link">Open FabricOS →</span>
          </Link>
          <Link className="journey-step" href="/agents">
            <span className="journey-number">03 · RUN</span>
            <strong>Execute verified work</strong>
            <span>Run checked tasks with human approval stops and full replay logs.</span>
            <span className="journey-link">Open AgentOS →</span>
          </Link>
          <Link className="journey-step" href="/operations">
            <span className="journey-number">04 · LEARN</span>
            <strong>Review and recover</strong>
            <span>Check audit logs, fix stalled workers, and inspect past recoveries.</span>
            <span className="journey-link">Open Operations →</span>
          </Link>
        </div>
      </section>
      <StudioFloorPlan overview={d} flywheel={fw} operations={ops} />
      <section className="specialist-workflows" aria-labelledby="specialist-workflows-heading">
        <div>
          <div className="eyebrow">Focused workflows</div>
          <h2 id="specialist-workflows-heading">Review evidence and recover experiments</h2>
          <p className="muted">Use these two tools to check uploaded hardware proof and restart stalled tests.</p>
        </div>
        <div className="journey-steps specialist-workflow-steps">
          <Link className="journey-step" href="/evidence">
            <span className="journey-number">EVIDENCE · INTAKE</span>
            <strong>Review hardware evidence</strong>
            <span>Check uploaded hardware files, record an independent review, and suggest a new alert.</span>
            <span className="journey-link">Open evidence review →</span>
          </Link>
          <Link className="journey-step" href="/labs">
            <span className="journey-number">EXPERIMENTS · RECOVERY</span>
            <strong>Run and recover experiments</strong>
            <span>Inspect past test runs, clear busy queues, compare retries, and log your decision.</span>
            <span className="journey-link">Open phase labs →</span>
          </Link>
        </div>
      </section>
      <section className="overview-attention" aria-labelledby="overview-attention-heading">
        <div className="row overview-attention-heading">
          <div>
            <div className="eyebrow">Team workspace status</div>
          <h2 id="overview-attention-heading">Tenant operations</h2>
          </div>
          <Link className="journey-link" href="/operations">Open full Operations →</Link>
        </div>
        {operationsError && <div className="error request-error" role="alert">
          <span>Tenant operations unavailable: {operationsError}</span>
          <button type="button" onClick={retryOperations}>Retry tenant operations</button>
        </div>}
        {!ops && !operationsError && <p className="muted" role="status">Loading tenant operations…</p>}
        {ops && <>
          <p className={`overview-operations-state ${attentionAreas ? "needs-attention" : "all-clear"}`} role="status" data-testid="overview-operations-status">
            {statusMessage}
          </p>
          <div className="attention-grid">
          <article className="attention-card">
            <div className="row attention-card-label"><div className="eyebrow">AgentOS · recovery</div><span className={`attention-state ${agentNeedsReview ? "needs-attention" : "all-clear"}`}>{agentNeedsReview ? "Needs review" : "Clear"}</span></div>
            <h3>{ops.agent_jobs.expired_leases} expired leases</h3>
            <p>{ops.agent_jobs.failed} failed runs in this team snapshot. Open the list to inspect the verified run history.</p>
            <Link href="/operations#expired-leases">Review AgentOS recovery →</Link>
          </article>
          <article className="attention-card">
            <div className="row attention-card-label"><div className="eyebrow">Labs · worker</div><span className={`attention-state ${labNeedsReview ? "needs-attention" : "all-clear"}`}>{labNeedsReview ? "Needs review" : "Healthy"}</span></div>
            <h3>{ops.lab_worker.queue.recovery_items.length} recovery items</h3>
            <p>Worker {ops.lab_worker.status.replaceAll("_", " ")}. Check stalled queue items and recent attempts before retrying work.</p>
            <Link href="/operations#lab-worker-recovery">Review lab recovery →</Link>
          </article>
          <article className="attention-card">
            <div className="row attention-card-label"><div className="eyebrow">Atlas · publication</div><span className={`attention-state ${publicationNeedsReview ? "needs-attention" : ciPending ? "in-progress" : "all-clear"}`}>{publicationNeedsReview ? "Needs review" : ciPending ? "In progress" : "Clear"}</span></div>
            <h3>Delivery and automated check status</h3>
            <dl>
              <div><dt>Missing delivery reports</dt><dd>{missingReports}</dd></div>
              <div><dt>Publisher failures</dt><dd>{publisherFailures}</dd></div>
              <div><dt>Automated checks (CI) pending / failed</dt><dd>{ciPending} / {ciFailures}</dd></div>
              <div><dt>File fingerprint failures</dt><dd>{integrityFailures}</dd></div>
            </dl>
            <Link href="/operations#publication-flow">Review publication activity →</Link>
          </article>
          </div>
        </>}
      </section>
      <CrossPlaneHealthMatrix />
      <div className="kpis">
        {OVERVIEW_KPI_KEYS.map((k) => (
          <div className="card" key={k}>
            <div className="muted">
              {formatOverviewKpiLabel(k)}
            </div>
            <div className="big">
              {getOverviewKpiCount(d, k)}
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
          <h2>How the three workspaces connect</h2>
          <p className="muted" style={{ marginTop: 0 }}>
            Evidence flows from research reading to chip planning and checked runs.
          </p>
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
              [280, 53, "AtlasOS", "Research & evidence", "atlas", "#82d8c0"],
              [422, 203, "FabricOS", "Chip speed & cost", "fabric", "#b3a5ef"],
              [135, 203, "AgentOS", "Checked team runs", "agents", "#83baf0"],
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
          <h2>Six physical and data limits</h2>
          <p className="muted" style={{ marginTop: 0 }}>
            Every research finding hits one of six real-world walls, such as missing data or slow wires.
          </p>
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
                    width: computeLimitBarWidth(
                      d?.limit_distribution[l],
                      d?.limit_distribution,
                    ),
                  }}
                />
              </div>
            </div>
          ))}
        </section>
      </div>
      <section className="panel" style={{ marginTop: "1rem" }}>
        <div className="row">
          <h2>Live savings and safety checks</h2>
          <span className="tag">
            {fw ? `${fw.completed_runs}/${fw.runs_count} runs completed` : "—"}
          </span>
        </div>
        <div className="kpis" style={{ marginTop: "0.75rem" }}>
          <div className="card">
            <div className="muted">Word pieces saved</div>
            <div className="big">{fw?.total_tokens_saved ?? "—"}</div>
          </div>
          <div className="card">
            <div className="muted">Chip wait time saved (ms)</div>
            <div className="big">
              {fw ? fw.total_fabric_ms_saved.toFixed(1) : "—"}
            </div>
          </div>
          <div className="card">
            <div className="muted">Paused safety alerts</div>
            <div className="big">{fw?.flywheel_alerts.length ?? "—"}</div>
          </div>
          <div className="card">
            <div className="muted">Watchlist audits</div>
            <div className="big">{fw?.watchlist_audits.length ?? "—"}</div>
          </div>
        </div>
        {fw && fw.flywheel_alerts.length > 0 && (
          <div style={{ marginTop: "0.75rem" }}>
            <div className="muted">Recent runs paused for human check</div>
            {fw.flywheel_alerts.slice(0, 3).map((a, i) => (
              <div key={i} className="mono" style={{ marginTop: "0.25rem" }}>
                <Link href={`/agents?run=${encodeURIComponent(a.run_id)}`}>Inspect {a.blueprint_id} run</Link> · {a.role} ({a.gate_type}): {a.reason}
                {a.decision_run_id ? <> · Shadow decision <Link href={`/?run=${encodeURIComponent(a.decision_run_id)}`}>open {a.decision_run_id.slice(0, 8)}</Link></> : ""}
              </div>
            ))}
          </div>
        )}
        {fw && fw.watchlist_audits.length > 0 && (
          <div style={{ marginTop: "0.75rem" }}>
            <div className="muted">Latest 2027 watchlist audit</div>
            <div className="mono" style={{ marginTop: "0.25rem" }}>
              <Link href={`/agents?run=${encodeURIComponent(fw.watchlist_audits[0].run_id)}`}>Inspect source AgentOS run</Link> · {" "}
              {fw.watchlist_audits[0].watchlist_count} signals linked (
              {fw.watchlist_audits[0].watchlist_signal_ids
                .slice(0, 3)
                .map((signalId, index) => <span key={signalId}>{index > 0 ? ", " : ""}<Link href={`/atlas?signal=${encodeURIComponent(signalId)}`}>{signalId}</Link></span>)}
              {fw.watchlist_audits[0].watchlist_signal_ids.length > 3
                ? ", …"
                : ""}
              )
            </div>
          </div>
        )}
        {flywheelError && <div className="error request-error" role="alert">
          <span>Compounding loop live readings unavailable: {flywheelError}</span>
          <button type="button" onClick={retryFlywheel}>Retry live readings</button>
        </div>}
        {!fw && !flywheelError && <p className="muted" role="status">Loading compounding loop live readings…</p>}
      </section>
      <Link className="action" href="/labs">
        Explore hands-on test labs →
      </Link>
    </>
  );
}
