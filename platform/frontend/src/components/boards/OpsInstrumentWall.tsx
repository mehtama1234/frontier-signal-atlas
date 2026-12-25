"use client";

import { useState } from "react";

export type EvidenceKind = "local_measured" | "needs_live_check" | "not_measured";
export type EvidenceFilter = "all" | EvidenceKind;

export interface OpsSummaryData {
  as_of: string;
  evidence_class: string;
  agent_jobs: {
    queued: number;
    running: number;
    failed: number;
    expired_leases: number;
    verifier_failures: number;
    budget_exhaustions: number;
    oldest_queued_age_seconds: number;
  };
  lab_worker: {
    status: "healthy" | "unavailable" | "misconfigured" | "not_configured";
    admission: "available" | "busy" | "unknown";
    active_executions: number | null;
    concurrency_limit: number | null;
    queue: {
      queued: number;
      running: number;
      execution_limit: number;
      drain_mode: "serving" | "draining" | "unknown";
      recovery_items: unknown[];
      replay_disposition_items: unknown[];
    };
  };
  publication: {
    tenant_watchlist_proposals: number;
    proposals_without_delivery_report: number;
    publisher_failures: number;
    publisher_successes: number;
    ci_failures: number;
    ci_pending: number;
    ci_successes: number;
    authenticated_ci_event_count: number;
    event_integrity_failures: number;
  };
  evidence: {
    tenant_candidate_observations: number;
    observations_with_source_and_evidence: number;
    observations_with_run_or_hardware_link: number;
    latest_activity_age_seconds: number | null;
  };
}

interface GaugeSpec {
  id: string;
  label: string;
  valueText: string;
  kind: EvidenceKind;
  ratio?: number; // 0..1 for local_measured dial arc
  tone?: "ok" | "warn" | "alert" | "empty";
}

interface PanelSpec {
  id: string;
  title: string;
  subtitle: string;
  gauges: GaugeSpec[];
}

function DialGaugeSvg({
  kind,
  ratio = 0.5,
  tone = "ok",
}: {
  kind: EvidenceKind;
  ratio?: number;
  tone?: "ok" | "warn" | "alert" | "empty";
}) {
  const strokeColor =
    kind === "not_measured"
      ? "#475665"
      : tone === "alert"
        ? "#fb9892"
        : tone === "warn" || kind === "needs_live_check"
          ? "#efc98d"
          : "#78e4c1";

  const clamped = Math.max(0, Math.min(1, ratio));
  const r = 30;
  const cx = 44;
  const cy = 44;
  const circumference = 2 * Math.PI * r;
  const dashArc = clamped * circumference;
  // Needle angle from -135 deg to +135 deg
  const angleDeg = -135 + clamped * 270;
  const angleRad = ((angleDeg - 90) * Math.PI) / 180;
  const nx = cx + 20 * Math.cos(angleRad);
  const ny = cy + 20 * Math.sin(angleRad);

  return (
    <svg width="84" height="84" viewBox="0 0 88 88" aria-hidden="true">
      {/* Outer bezel */}
      <circle
        cx={cx}
        cy={cy}
        r={r}
        fill={kind === "local_measured" ? "#111b27" : "none"}
        stroke={kind === "local_measured" ? "#2d4052" : strokeColor}
        strokeWidth={kind === "not_measured" ? 1.5 : 2}
        strokeDasharray={
          kind === "needs_live_check" ? "5 4" : kind === "not_measured" ? "2 4" : undefined
        }
      />

      {kind === "local_measured" && (
        <>
          {/* Solid measured arc */}
          <circle
            cx={cx}
            cy={cy}
            r={r}
            fill="none"
            stroke={strokeColor}
            strokeWidth="3.5"
            strokeLinecap="round"
            strokeDasharray={`${dashArc} ${circumference}`}
            transform={`rotate(-90 ${cx} ${cy})`}
          />
          {/* Needle */}
          <line
            x1={cx}
            y1={cy}
            x2={nx}
            y2={ny}
            stroke={strokeColor}
            strokeWidth="2"
            strokeLinecap="round"
          />
          <circle cx={cx} cy={cy} r="3.5" fill={strokeColor} />
        </>
      )}

      {kind === "needs_live_check" && (
        <>
          <circle cx={cx} cy={cy} r="14" fill="none" stroke={strokeColor} strokeWidth="1.25" strokeDasharray="3 3" />
          <text
            x={cx}
            y={cy + 4}
            textAnchor="middle"
            fill={strokeColor}
            fontSize="13"
            fontFamily="IBM Plex Mono, monospace"
            fontWeight="500"
          >
            ?
          </text>
        </>
      )}

      {kind === "not_measured" && (
        <text
          x={cx}
          y={cy + 4}
          textAnchor="middle"
          fill="#6f8092"
          fontSize="14"
          fontFamily="IBM Plex Mono, monospace"
        >
          —
        </text>
      )}
    </svg>
  );
}

export function OpsInstrumentWall({ summary }: { summary: OpsSummaryData }) {
  const [filter, setFilter] = useState<EvidenceFilter>("all");

  const { agent_jobs: jobs, lab_worker: worker, publication: pub, evidence } = summary;

  const slotLimit = Math.max(1, worker.queue.execution_limit || worker.concurrency_limit || 1);
  const workerHealthy = worker.status === "healthy";
  const hasSandboxCounts = worker.active_executions != null && worker.concurrency_limit != null;
  const activeRatio = hasSandboxCounts
    ? (worker.active_executions ?? 0) / Math.max(1, worker.concurrency_limit ?? 1)
    : 0;

  const totalAgentActive = Math.max(1, jobs.queued + jobs.running + jobs.failed + jobs.expired_leases);
  const recoveryCount = worker.queue.recovery_items.length;
  const replayCount = worker.queue.replay_disposition_items.length;
  const verifierOrBudget = jobs.verifier_failures + jobs.budget_exhaustions;

  const ciTotal = pub.ci_successes + pub.ci_pending + pub.ci_failures + pub.authenticated_ci_event_count;
  const pubTotal = pub.tenant_watchlist_proposals;

  const panels: PanelSpec[] = [
    {
      id: "health",
      title: "Health",
      subtitle: "Worker & sandbox readiness",
      gauges: [
        {
          id: "worker-status",
          label: "Worker status",
          valueText: worker.status.replaceAll("_", " "),
          kind: workerHealthy ? "local_measured" : "needs_live_check",
          ratio: workerHealthy ? 1 : 0.25,
          tone: workerHealthy ? "ok" : "warn",
        },
        {
          id: "sandbox-slots",
          label: "Sandbox slots",
          valueText: hasSandboxCounts ? `${worker.active_executions}/${worker.concurrency_limit}` : "Live check needed",
          kind: hasSandboxCounts ? "local_measured" : "needs_live_check",
          ratio: activeRatio,
          tone: activeRatio >= 0.9 ? "warn" : "ok",
        },
        {
          id: "admission",
          label: "Admission",
          valueText: worker.admission,
          kind: worker.admission === "unknown" ? "needs_live_check" : "local_measured",
          ratio: worker.admission === "available" ? 0.85 : worker.admission === "busy" ? 0.5 : 0.2,
          tone: worker.admission === "available" ? "ok" : "warn",
        },
      ],
    },
    {
      id: "queue-leases",
      title: "Queue & Leases",
      subtitle: "AgentOS & Lab slot pressure",
      gauges: [
        {
          id: "agent-queue",
          label: "AgentOS queue",
          valueText: `${jobs.queued}q · ${jobs.running}r`,
          kind: "local_measured",
          ratio: Math.min(1, (jobs.queued + jobs.running) / totalAgentActive),
          tone: jobs.queued > 10 ? "warn" : "ok",
        },
        {
          id: "expired-leases",
          label: "Expired leases",
          valueText: `${jobs.expired_leases} expired`,
          kind: "local_measured",
          ratio: jobs.expired_leases > 0 ? Math.min(1, jobs.expired_leases / totalAgentActive) : 0.08,
          tone: jobs.expired_leases > 0 ? "alert" : "ok",
        },
        {
          id: "lab-slot-load",
          label: "Lab slot load",
          valueText: `${worker.queue.running}/${slotLimit} (${worker.queue.drain_mode})`,
          kind: "local_measured",
          ratio: Math.min(1, worker.queue.running / slotLimit),
          tone: worker.queue.drain_mode === "draining" ? "warn" : "ok",
        },
      ],
    },
    {
      id: "recovery-replay",
      title: "Recovery & Replay",
      subtitle: "Durable retry & disposition queue",
      gauges: [
        {
          id: "lab-recovery",
          label: "Lab recovery",
          valueText: `${recoveryCount} ${recoveryCount === 1 ? "item" : "items"}`,
          kind: "local_measured",
          ratio: recoveryCount > 0 ? Math.min(1, recoveryCount / 5) : 0.08,
          tone: recoveryCount > 0 ? "warn" : "ok",
        },
        {
          id: "replay-reviews",
          label: "Replay pairs",
          valueText: `${replayCount} ${replayCount === 1 ? "pair" : "pairs"}`,
          kind: "local_measured",
          ratio: replayCount > 0 ? Math.min(1, replayCount / 5) : 0.08,
          tone: replayCount > 0 ? "warn" : "ok",
        },
        {
          id: "verifier-budget",
          label: "Verifier / budget",
          valueText: `${verifierOrBudget} flags`,
          kind: "local_measured",
          ratio: verifierOrBudget > 0 ? Math.min(1, verifierOrBudget / 10) : 0.08,
          tone: verifierOrBudget > 0 ? "alert" : "ok",
        },
      ],
    },
    {
      id: "backups-provenance",
      title: "Backups & Source Record",
      subtitle: "Publication, CI & restore coverage",
      gauges: [
        {
          id: "delivery-reports",
          label: "Delivery reports",
          valueText:
            pubTotal > 0
              ? `${pub.proposals_without_delivery_report} missing / ${pubTotal}`
              : "No proposals",
          kind: pubTotal > 0 ? "local_measured" : "not_measured",
          ratio:
            pubTotal > 0
              ? Math.max(0.08, 1 - pub.proposals_without_delivery_report / pubTotal)
              : 0,
          tone: pub.proposals_without_delivery_report > 0 ? "warn" : pubTotal > 0 ? "ok" : "empty",
        },
        {
          id: "ci-integrity",
          label: "CI & integrity",
          valueText:
            ciTotal > 0
              ? pub.ci_pending > 0
                ? `${pub.ci_pending} pending`
                : `${pub.ci_failures + pub.event_integrity_failures} failures`
              : "Awaiting live CI",
          kind: ciTotal === 0 || pub.ci_pending > 0 ? "needs_live_check" : "local_measured",
          ratio: ciTotal > 0 ? Math.max(0.1, pub.ci_successes / ciTotal) : 0,
          tone:
            pub.ci_failures + pub.event_integrity_failures > 0
              ? "alert"
              : pub.ci_pending > 0 || ciTotal === 0
                ? "warn"
                : "ok",
        },
        {
          id: "managed-restore",
          label: "Managed restore",
          valueText: "Not measured",
          kind: "not_measured",
          ratio: 0,
          tone: "empty",
        },
      ],
    },
  ];

  const allGauges = panels.flatMap((p) => p.gauges);
  const countKind = (k: EvidenceKind) => allGauges.filter((g) => g.kind === k).length;

  return (
    <section className="sd-board" aria-labelledby="ops-instrument-wall-heading">
      <div className="sd-board-head">
        <div>
          <div className="eyebrow">Control-room instrument wall</div>
          <h2 id="ops-instrument-wall-heading">Four-panel operational dial wall</h2>
          <p className="muted" style={{ margin: 0, fontSize: "13px" }}>
            Dial shape encodes evidence class: {countKind("local_measured")} solid local-measured,{" "}
            {countKind("needs_live_check")} dashed live-check, {countKind("not_measured")} empty bezel.
            {" "}Observations linked: {evidence.observations_with_source_and_evidence}/{evidence.tenant_candidate_observations}.
          </p>
        </div>
        <div className="sd-board-controls" role="group" aria-label="Filter gauges by evidence shape">
          {(
            [
              ["all", `All (${allGauges.length})`],
              ["local_measured", `Local measured (${countKind("local_measured")})`],
              ["needs_live_check", `Needs live check (${countKind("needs_live_check")})`],
              ["not_measured", `Not measured (${countKind("not_measured")})`],
            ] as const
          ).map(([val, label]) => (
            <button
              key={val}
              type="button"
              className="sd-board-chip"
              aria-pressed={filter === val}
              onClick={() => setFilter(val)}
            >
              {label}
            </button>
          ))}
        </div>
      </div>

      <div className="sd-instrument-wall">
        {panels.map((panel) => (
          <section key={panel.id} className="sd-instrument-panel" aria-label={`${panel.title} instrument panel`}>
            <div className="sd-instrument-panel-head">
              <h3>{panel.title}</h3>
              <span className="mono muted" style={{ fontSize: "10px" }}>{panel.subtitle}</span>
            </div>
            <div className="sd-instrument-gauges">
              {panel.gauges.map((g) => {
                const dimmed = filter !== "all" && g.kind !== filter;
                const valClass =
                  g.tone === "alert"
                    ? "is-alert"
                    : g.tone === "warn"
                      ? "is-warn"
                      : g.tone === "empty"
                        ? "is-empty"
                        : "";
                return (
                  <div
                    key={g.id}
                    className={`sd-instrument-gauge${dimmed ? " is-dimmed" : ""}`}
                    data-evidence-kind={g.kind}
                  >
                    <DialGaugeSvg kind={g.kind} ratio={g.ratio} tone={g.tone} />
                    <span className="sd-instrument-gauge-label">{g.label}</span>
                    <span className={`sd-instrument-gauge-val ${valClass}`}>{g.valueText}</span>
                  </div>
                );
              })}
            </div>
          </section>
        ))}
      </div>

      <div className="sd-instrument-key" aria-label="Gauge shape legend">
        <span className="sd-instrument-key-item">
          <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">
            <circle cx="8" cy="8" r="6" fill="#111b27" stroke="#78e4c1" strokeWidth="2" />
            <circle cx="8" cy="8" r="2" fill="#78e4c1" />
          </svg>
          Solid dial · local_measured
        </span>
        <span className="sd-instrument-key-item">
          <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">
            <circle cx="8" cy="8" r="6" fill="none" stroke="#efc98d" strokeWidth="1.5" strokeDasharray="3 2" />
          </svg>
          Dashed face · needs_live_check
        </span>
        <span className="sd-instrument-key-item">
          <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">
            <circle cx="8" cy="8" r="6" fill="none" stroke="#475665" strokeWidth="1.5" strokeDasharray="1.5 2.5" />
          </svg>
          Empty bezel · not_measured
        </span>
      </div>
    </section>
  );
}
