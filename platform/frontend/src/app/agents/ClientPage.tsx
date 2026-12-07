"use client";
import { useEffect, useState } from "react";
import { AgentGovernancePanel } from "../../components/AgentGovernancePanel";
import { ApiRequestError, useData, request, requestWithBearer, streamEvents, words } from "../../lib/api";
import { HandoffLanesBoard } from "../../components/boards/HandoffLanesBoard";
type Node = {
  id: string;
  role: string;
  reasoning_mode: string;
  status: string;
  gate_type: string;
  gate_log: string;
  retries: number;
  output_json?: Record<string, any>;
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
type RunEvent = {
  event_type?: string;
  job_attempt?: number;
  recovered_from_attempt?: number;
  run_status?: string;
};
type LiveRunEvent = RunEvent & {
  status?: string;
  node_id?: string;
  tokens_used?: number;
  fabric_ms_saved?: number;
  retries?: number;
  gate_log?: string;
  role?: string;
  gate_type?: string;
  reason?: string;
  decision_run_id?: string | null;
  watchlist_count?: number;
  watchlist_signal_ids?: string[];
};
type LedgerEvent = {
  sequence: number;
  event_json: RunEvent;
  previous_sha256: string;
  event_sha256: string;
  created_at: string;
};
type Run = {
  id: string;
  blueprint_id: string;
  status: string;
  created_by?: string | null;
  can_cancel?: boolean;
  cancellation_requested?: boolean;
  cancellation_requested_at?: string | null;
  cancellation_requested_by?: string | null;
  nodes: Node[];
  tokens_saved_by_routing: number;
  total_tokens_used: number;
  fabric_ms_saved?: number;
  flywheel_alerts?: FlywheelAlert[];
  watchlist_audits?: WatchlistAudit[];
  events?: RunEvent[];
  event_ledger?: LedgerEvent[];
  platform_contracts?: { id: string; contract_type: string; contract: Record<string, any> }[];
  plan_review_decision?: Record<string, any> | null;
  agent_job?: {
    status: string;
    attempts: number;
    context_sha256: string;
    max_run_wall_time_seconds: number;
    active_wall_time_seconds: number;
    remaining_wall_time_seconds: number;
    wall_time_budget_exhausted: boolean;
  } | null;
};
type Plan = {
  id: string;
  nodes: { id: string; gate_type: string; reasoning_mode: string }[];
};
type AtlasTheme = { id: string; repo_id: string; title: string };
type EvidenceBundle = {
  id: string;
  sources: { source_ref: string; sha256: string; revision: string; revision_kind: string }[];
  claims: {
    text: string;
    disproof_test: string;
    review_status: string;
    claims_allowed: boolean;
  }[];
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
    atlasThemes = useData<AtlasTheme[]>("/atlas/themes"),
    [plan, P] = useState("research-paper-to-mml"),
    [inject, I] = useState(false),
    [inputContractJson, C] = useState(""),
    [atlasThemeId, AT] = useState(""),
    [atlasEvidence, AE] = useState<EvidenceBundle>(),
    [evidenceLoading, EL] = useState(false),
    [evidenceError, EE] = useState(""),
    [id, ID] = useState(""),
    [rev, V] = useState(0),
    [run, R] = useState<Run>(),
    [focus, F] = useState(""),
    [err, E] = useState(""),
    [busy, B] = useState(false),
    [cancelConfirm, CancelConfirm] = useState(false),
    [cancelBusy, CancelBusy] = useState(false),
    [gateRationale, GateRationale] = useState("The pinned source digests and five-sample local budget are suitable for a future operator-reviewed measurement.");
  const [candidateId, Candidate] = useState("");
  const [evidenceRequestVersion, setEvidenceRequestVersion] = useState(0);
  const [feedbackToken, FeedbackToken] = useState("");
  const [feedbackBusy, FeedbackBusy] = useState(false);
  const [feedbackProposal, FeedbackProposal] = useState<{ id: string; proposal_sha256: string }>();
  const [feedbackError, FeedbackError] = useState("");
  const [fabricParams, setFabricParams] = useState({
    fromFabric: false,
    batch_size: 8,
    seq_len: 2048,
    kv_compression: "gqa",
    precision: "bf16",
    disaggregate: true,
    eagle3_enabled: true,
    output_tokens: 128,
    ttft_sla_ms: 3000,
    tpot_sla_ms: 50,
    rl_rollout_fraction: 0.25,
    reward_noise: 0,
  });
  const [fabricContractBusy, setFabricContractBusy] = useState(false);
  const [fabricContractStatus, setFabricContractStatus] = useState("");
  useEffect(() => {
    const syncFromUrl = () => {
      const sp = new URLSearchParams(window.location.search);
      const runId = sp.get("run");
      if (runId) ID(runId);
      const bpParam = sp.get("blueprint");
      if (bpParam) P(bpParam);
      if (sp.has("batch_size") || sp.has("seq_len") || sp.has("kv")) {
        setFabricParams({
          fromFabric: true,
          batch_size: Number(sp.get("batch_size")) || 8,
          seq_len: Number(sp.get("seq_len")) || 2048,
          kv_compression: sp.get("kv") || "gqa",
          precision: sp.get("precision") || "bf16",
          disaggregate: sp.get("disaggregate") !== "false",
          eagle3_enabled: sp.get("eagle3") !== "false",
          output_tokens: Number(sp.get("output_tokens")) || 128,
          ttft_sla_ms: Number(sp.get("ttft_sla_ms")) || 3000,
          tpot_sla_ms: Number(sp.get("tpot_sla_ms")) || 50,
          rl_rollout_fraction: Number(sp.get("rl_rollout_fraction")) || 0.25,
          reward_noise: Number(sp.get("reward_noise")) || 0,
        });
      }
    };
    syncFromUrl();
    window.addEventListener("popstate", syncFromUrl);
    return () => window.removeEventListener("popstate", syncFromUrl);
  }, []);
  const bp = plans.data?.find((p) => p.id === plan);
  const isPlanReview = plan === "roofline-plan-review";
  async function buildFabricContract(themeId: string) {
    if (!themeId) return;
    setFabricContractBusy(true);
    setFabricContractStatus("");
    E("");
    try {
      const payload = await request<Record<string, unknown>>(
        "/fabric/plan-review-contract",
        "POST",
        {
          theme_id: themeId,
          batch_size: fabricParams.batch_size,
          seq_len: fabricParams.seq_len,
          kv_compression: fabricParams.kv_compression,
          precision: fabricParams.precision,
          disaggregate: fabricParams.disaggregate,
          eagle3_enabled: fabricParams.eagle3_enabled,
          output_tokens: fabricParams.output_tokens,
          ttft_sla_ms: fabricParams.ttft_sla_ms,
          tpot_sla_ms: fabricParams.tpot_sla_ms,
          rl_rollout_fraction: fabricParams.rl_rollout_fraction,
          reward_noise: fabricParams.reward_noise,
        },
      );
      if (Array.isArray(payload.evidence_bundles) && payload.evidence_bundles[0]) {
        AE(payload.evidence_bundles[0] as EvidenceBundle);
      }
      C(JSON.stringify(payload, null, 2));
      setFabricContractStatus(
        `Built digest-pinned simulated Fabric plan contract for ${themeId}.`,
      );
    } catch (e) {
      E(String(e));
    } finally {
      setFabricContractBusy(false);
    }
  }
  useEffect(() => {
    if (!isPlanReview || !atlasThemeId) {
      AE(undefined);
      EL(false);
      EE("");
      return;
    }
    const controller = new AbortController();
    EL(true);
    AE(undefined);
    EE("");
    request<EvidenceBundle>(
      "/atlas/contracts/evidence-bundles/" + encodeURIComponent(atlasThemeId),
      "GET", undefined, controller.signal,
    ).then(AE).catch((e) => {
      if (!controller.signal.aborted) EE(String(e));
    }).finally(() => {
      if (!controller.signal.aborted) EL(false);
    });
    return () => controller.abort();
  }, [atlasThemeId, isPlanReview, evidenceRequestVersion]);
  useEffect(() => {
    if (!id) return;
    let live = true;
    let settled = false;
    let timer: number | undefined;
    const streamController = new AbortController();
    const stopUpdates = () => {
      settled = true;
      if (timer !== undefined) window.clearInterval(timer);
      streamController.abort();
    };
    const url = "/departments/runs/" + id;
    const sync = () =>
      request<Run>(url)
        .then((r) => {
          if (live) {
            R(r);
            if (r.cancellation_requested || r.status !== "running") CancelConfirm(false);
            if (r.status !== "running" && r.status !== "queued") stopUpdates();
          }
        })
        .catch((e) => {
          if (live) E(String(e));
        });
    void sync();
    timer = window.setInterval(() => { if (!settled) void sync(); }, 1500);
    void streamEvents(url + "/stream", (event) => {
      if (event.type === "settled") {
        void sync();
        stopUpdates();
        return;
      }
      if (event.type !== "message") return;
      let msg: LiveRunEvent;
      try {
        msg = JSON.parse(event.data);
      } catch {
        E("The live AgentOS event could not be read. Run status will continue to refresh.");
        return;
      }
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
              msg.event_type === "flywheel_alert" && msg.role && msg.gate_type && msg.reason
                ? [...(old.flywheel_alerts || []), {
                  role: msg.role, gate_type: msg.gate_type, reason: msg.reason,
                  decision_run_id: msg.decision_run_id,
                }]
                : old.flywheel_alerts,
            watchlist_audits:
              msg.event_type === "watchlist_audit" && msg.watchlist_count !== undefined && msg.watchlist_signal_ids && msg.fabric_ms_saved !== undefined
                ? [...(old.watchlist_audits || []), {
                  watchlist_count: msg.watchlist_count,
                  watchlist_signal_ids: msg.watchlist_signal_ids,
                  fabric_ms_saved: msg.fabric_ms_saved,
                }]
                : old.watchlist_audits,
            nodes: msg.node_id
              ? old.nodes.map((n) =>
                  n.id === msg.node_id
                    ? {
                        ...n,
                        status: msg.status ?? n.status,
                        retries: msg.retries ?? n.retries,
                        gate_log: msg.gate_log ? n.gate_log + "\n" + msg.gate_log : n.gate_log,
                      }
                    : n,
                )
              : old.nodes,
          },
      );
    }, streamController.signal).catch((e) => {
      if (live && !streamController.signal.aborted) E(String(e));
    });
    return () => {
      live = false;
      stopUpdates();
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
  const importedPlan = run?.nodes.find((node) => node.role === "import_plan")?.output_json?.plan_bundle;
  const planCandidates = importedPlan?.candidates || [];
  const simulation = run?.platform_contracts?.find((item) => item.contract_type === "ExperimentRun" && item.contract.id?.startsWith("agentos:local-simulation:"))?.contract;
  const localBenchmark = run?.platform_contracts?.find((item) => item.contract_type === "LocalBenchmarkRun")?.contract;
  const localKpiWorkPlan = run?.platform_contracts?.find((item) => item.contract_type === "AgentLocalKpiFollowupWorkPlan")?.contract;
  const localKpiWorkPlanReview = run?.platform_contracts?.find((item) => item.contract_type === "AgentLocalKpiFollowupPlanReview")?.contract;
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
        {plans.error && <div className="error request-error" role="alert">
          <span>Blueprint catalog unavailable: {plans.error}</span>
          <button type="button" onClick={plans.retry}>Retry blueprint catalog</button>
        </div>}
        {!plans.data && !plans.error && <p className="muted" role="status">Loading AgentOS blueprints…</p>}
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
            (isPlanReview && (!inputContractJson.trim() || !atlasEvidence || evidenceLoading))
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
                const contract = parsed as Record<string, unknown>;
                const evidenceBundles = contract.evidence_bundles as EvidenceBundle[];
                if (!atlasEvidence) throw Error("Select a source-pinned Atlas evidence bundle first.");
                if (!evidenceBundles.some((bundle) => bundle.id === atlasEvidence.id)) {
                  throw Error("The contract must reference the selected Atlas evidence bundle ID.");
                }
                const mission = contract.mission_spec as Record<string, unknown>;
                if (
                  !Array.isArray(mission.evidence_bundle_refs) ||
                  !mission.evidence_bundle_refs.includes(atlasEvidence.id)
                ) {
                  throw Error("MissionSpec evidence_bundle_refs must include the selected Atlas bundle.");
                }
                launchBody.input_contract = {
                  ...contract,
                  evidence_bundles: evidenceBundles.every((bundle) => "sources" in bundle && "claims" in bundle)
                    ? evidenceBundles
                    : [atlasEvidence],
                };
                delete launchBody.inject_failure_on_node;
              }
              const r = await request<{ id: string }>(
                "/departments/runs",
                "POST",
                launchBody,
              );
              R(undefined);
              ID(r.id);
              window.history.pushState(null, "", `?run=${encodeURIComponent(r.id)}`);
              CancelConfirm(false);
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
        <section className="panel columns" style={{ marginTop: "1rem" }}>
          <div>
            <h2>Atlas evidence</h2>
            <label>
              Select a source packet
              <select
                aria-label="Atlas evidence source"
                value={atlasThemeId}
                onChange={(e) => AT(e.target.value)}
              >
                <option value="">Choose a reviewed or draft packet</option>
                {atlasThemes.data?.map((theme) => (
                  <option value={theme.id} key={theme.id}>
                    {theme.title} ({theme.repo_id})
                  </option>
                ))}
              </select>
            </label>
            {atlasThemes.error && <div className="error request-error" role="alert">
              <span>Atlas themes unavailable: {atlasThemes.error}</span>
              <button type="button" onClick={atlasThemes.retry}>Retry Atlas themes</button>
            </div>}
            <p className="muted">
              Atlas reads the packet bytes and exports their source hash, revision, review state, and disproof test.
            </p>
            {evidenceLoading && <p role="status">Loading source-pinned bundle…</p>}
            {evidenceError && <div className="error request-error" role="alert">
              <span>{evidenceError}</span>
              <button type="button" disabled={evidenceLoading} onClick={() => setEvidenceRequestVersion((version) => version + 1)}>Retry source evidence</button>
            </div>}
            {atlasEvidence && (
              <div className="mono" aria-label="Selected Atlas evidence bundle">
                <div>Bundle: {atlasEvidence.id}</div>
                {atlasEvidence.sources.map((source) => (
                  <div key={source.source_ref}>
                    {source.source_ref} · {source.revision_kind} · {source.revision}
                    <br />SHA-256: {source.sha256}
                  </div>
                ))}
                {atlasEvidence.claims.map((claim, index) => (
                  <div key={index} style={{ marginTop: "0.75rem" }}>
                    <div>{claim.review_status}; claims {claim.claims_allowed ? "allowed" : "blocked"}</div>
                    <div>Claim: {claim.text}</div>
                    <div>Disproof test: {claim.disproof_test}</div>
                  </div>
                ))}
                <div style={{ marginTop: "0.75rem" }}>
                  <a
                    data-testid="btn-open-rooflineos-handoff"
                    target="_blank"
                    rel="noopener noreferrer"
                    href={(() => {
                      const origin = (process.env.NEXT_PUBLIC_ROOFLINEOS_ORIGIN || "http://127.0.0.1:8090").replace(/\/$/, "");
                      let missionSpec: Record<string, unknown> = {
                        contract_type: "MissionSpec",
                        contract_version: "1.0.0",
                        id: `mission:atlas-${atlasEvidence.id.replace(/[^a-zA-Z0-9_-]/g, "-")}`,
                        title: `RooflineOS handoff from ${atlasEvidence.id}`,
                        evidence_bundle_refs: [atlasEvidence.id],
                        risk_class: "analysis",
                      };
                      try {
                        const parsed = JSON.parse(inputContractJson);
                        if (parsed && typeof parsed === "object" && "mission_spec" in parsed) {
                          missionSpec = parsed.mission_spec as Record<string, unknown>;
                        }
                      } catch {
                        // Use minimal source-bound MissionSpec shell when textarea is empty
                      }
                      const raw = JSON.stringify({ mission_spec: missionSpec, evidence_bundles: [atlasEvidence] });
                      const b64 = typeof window !== "undefined"
                        ? window.btoa(unescape(encodeURIComponent(raw))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "")
                        : "";
                      return `${origin}/?handoff_b64=${encodeURIComponent(b64)}`;
                    })()}
                    style={{
                      display: "inline-block",
                      padding: "0.4rem 0.7rem",
                      borderRadius: "6px",
                      border: "1px solid #3b82f6",
                      color: "#93c5fd",
                      textDecoration: "none",
                      fontSize: "0.82rem",
                    }}
                  >
                    Open in RooflineOS Mission Control →
                  </a>
                </div>
              </div>
            )}
          </div>
          <div>
            <div className="row" style={{ gap: 8, alignItems: "center", justifyContent: "space-between" }}>
              <label htmlFor="plan-review-input-contract">
                Mission review input (JSON)
              </label>
              <button
                type="button"
                disabled={!atlasThemeId || !atlasEvidence || evidenceLoading || fabricContractBusy}
                onClick={() => void buildFabricContract(atlasThemeId)}
              >
                {fabricContractBusy ? "Building contract…" : "Build Fabric plan contract"}
              </button>
            </div>
            {fabricParams.fromFabric && (
              <p className="muted" style={{ marginTop: "0.4rem" }}>
                Fabric policy (simulated) · batch {fabricParams.batch_size} · seq {fabricParams.seq_len} · {fabricParams.kv_compression.toUpperCase()} · {fabricParams.precision.toUpperCase()} · {fabricParams.disaggregate ? "DistServe" : "Colocated"} · TTFT ≤ {fabricParams.ttft_sla_ms} ms
              </p>
            )}
            {fabricContractStatus && (
              <p className="muted" role="status" aria-live="polite" style={{ marginTop: "0.4rem" }}>
                {fabricContractStatus}
              </p>
            )}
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
              MissionSpec and PlanBundle must reference the selected bundle. This local, read-only review checks the handoff and ends in a hold for human decision; it does not call a provider or deploy a plan.
            </small>
          </div>
        </section>
      )}
      {err && <p className="error" role="alert">{err}</p>}
      <section className="panel">
        <div className="row">
          <h2>Department DAG</h2>
          <span className="tag">{run?.status || "Blueprint"}</span>
        </div>
        {run?.agent_job && (
          <p className="muted">
            Active worker budget · {run.agent_job.max_run_wall_time_seconds}s total · {run.agent_job.active_wall_time_seconds.toFixed(2)}s used · {run.agent_job.remaining_wall_time_seconds.toFixed(2)}s remaining
            {run.agent_job.wall_time_budget_exhausted ? " · exhausted and escalated" : ""}
          </p>
        )}
        {run?.agent_job && (
          <section className="panel" aria-label="Durable AgentOS job history">
            <h3>Durable job history</h3>
            <p>Run created by · {run.created_by || "unknown legacy actor"}</p>
            <p>Job status · {words(run.agent_job.status)}</p>
            <p>Attempts · {run.agent_job.attempts}</p>
            <p className="muted">Execution context SHA-256 · {run.agent_job.context_sha256}</p>
            <p className="muted">Event history integrity · verified</p>
            <p>{run.event_ledger?.length || 0} verified events · ordered from run start through current state</p>
            <ol aria-label="Verified AgentOS run events" style={{ maxHeight: "24rem", overflowY: "auto" }}>
              {(run.event_ledger || []).map(({ sequence, event_json: event, event_sha256: digest, previous_sha256: previous, created_at }) => (
                <li key={`${event.event_type}-${event.job_attempt}-${sequence}`}>
                  {event.event_type ? words(event.event_type) : "Legacy event"}
                  {event.job_attempt !== undefined ? ` · attempt ${event.job_attempt}` : ""}
                  {event.recovered_from_attempt !== undefined ? ` · recovered after attempt ${event.recovered_from_attempt}` : ""}
                  {event.run_status ? ` · run ${words(event.run_status)}` : ""}
                  <div className="muted">Recorded {created_at} · ledger sequence {sequence} · event SHA-256 {digest} · previous SHA-256 {previous}</div>
                </li>
              ))}
            </ol>
          </section>
        )}
        {run?.status === "running" && run.can_cancel && !run.cancellation_requested && (
          <div className="panel" role="group" aria-label="AgentOS run cancellation">
            {!cancelConfirm ? (
              <button className="action" disabled={cancelBusy} onClick={() => CancelConfirm(true)}>
                Request run cancellation
              </button>
            ) : (
              <>
                <p>Cancel this run? It will stop progressing. If a provider request is active, the local transport will stop, but remote completion and billing will remain unknown.</p>
                <div className="row">
                  <button className="action" disabled={cancelBusy} onClick={async () => {
                    CancelBusy(true); E("");
                    try {
                      await request(`/departments/runs/${encodeURIComponent(id)}/cancel`, "POST");
                      R(await request<Run>(`/departments/runs/${encodeURIComponent(id)}`));
                      CancelConfirm(false);
                    } catch (error) { E(String(error)); } finally { CancelBusy(false); }
                  }}>{cancelBusy ? "Requesting cancellation…" : "Confirm cancellation"}</button>
                  <button type="button" disabled={cancelBusy} onClick={() => CancelConfirm(false)}>Keep run active</button>
                </div>
              </>
            )}
          </div>
        )}
        {run?.cancellation_requested && (
          <p className="muted" role="status">
            Cancellation requested by {run.cancellation_requested_by || "an unknown legacy actor"}
            {run.cancellation_requested_at ? ` at ${run.cancellation_requested_at}` : ""}. Waiting for the worker to acknowledge it.
          </p>
        )}
        <DagCanvas nodes={nodes} select={F} />
        <HandoffLanesBoard
          nodes={nodes}
          onSelectNode={F}
          selectedNodeId={selected?.id}
        />
      </section>
      {run?.blueprint_id === "roofline-plan-review" && run.status === "completed" && (
        <section className="panel">
          <h2>Plan decision and local simulation</h2>
          {run.plan_review_decision ? (
            <>
              <p>Decision · {run.plan_review_decision.decision} · reviewer {run.plan_review_decision.reviewer_id}</p>
              <p>{run.plan_review_decision.rationale}</p>
              {simulation ? (
                <>
                  <p>Bounded local deterministic simulation completed. Every result is classified simulated; hardware and live KPI evidence are unknown.</p>
                  <div className="mono">{simulation.observations.map((o: any) => `${o.metric}: ${o.value} ${o.unit}`).join(" · ")}</div>
                  {localBenchmark && (
                    <>
                      <p>Measured local plan calculation · median {localBenchmark.benchmark.median_ms.toFixed(3)} ms across {localBenchmark.benchmark.measured_iterations} samples · range {localBenchmark.benchmark.minimum_ms.toFixed(3)}–{localBenchmark.benchmark.maximum_ms.toFixed(3)} ms.</p>
                      <p>This times Fabric candidate enumeration in this process only. It is not model performance, hardware evidence, or a live KPI; those remain unknown.</p>
                    </>
                  )}
                </>
              ) : <p>This decision did not authorize a local simulation.</p>}
            </>
          ) : (
            <form onSubmit={async (ev) => {
              ev.preventDefault();
              if (busy) return;
              B(true); E("");
              const data = new FormData(ev.currentTarget);
              if (data.get("plan_decision") === "accept_for_local_simulation" && !candidateId) {
                B(false); E("Select a candidate before accepting the local simulation."); return;
              }
              try {
                await request(`/departments/runs/${encodeURIComponent(id)}/plan-review-decisions`, "POST", {
                  decision: data.get("plan_decision"),
                  selected_candidate_id: data.get("plan_decision") === "accept_for_local_simulation" ? candidateId : null,
                  rationale: data.get("plan_rationale"),
                });
                R(await request<Run>(`/departments/runs/${encodeURIComponent(id)}`));
                V(rev + 1);
              } catch (e) { E(String(e)); } finally { B(false); }
            }}>
              <fieldset disabled={busy || planCandidates.length === 0}>
                <p>A reviewer different from the run starter can approve one candidate for deterministic local simulation. This does not authorize deployment, hardware execution, or claims.</p>
                <label>Decision <select name="plan_decision" onChange={(ev) => Candidate(ev.target.value === "accept_for_local_simulation" ? (planCandidates[0]?.candidate_id || "") : "")}>
                  <option value="accept_for_local_simulation">Accept for local simulation</option>
                  <option value="request_revision">Request revision</option>
                  <option value="reject">Reject</option>
                </select></label>
                <label>Candidate <select value={candidateId || planCandidates[0]?.candidate_id || ""} onChange={(ev) => Candidate(ev.target.value)}>
                  {planCandidates.map((candidate: any) => <option key={candidate.candidate_id} value={candidate.candidate_id}>{candidate.candidate_id} · {candidate.components?.[0]?.precision} · {candidate.components?.[0]?.kv_compression}</option>)}
                </select></label>
                <label>Rationale <textarea required minLength={10} name="plan_rationale" /></label>
                <button className="action" disabled={!planCandidates.length}>Record independent plan decision</button>
              </fieldset>
            </form>
          )}
        </section>
      )}
      {run?.blueprint_id === "roofline-plan-review" && run.status === "completed" && (
        <section className="panel" aria-label="Atlas feedback handoff">
          <h2>Send completed run to Atlas review</h2>
          <p>
            Submit the verified run contracts and pinned source evidence to the Atlas curator queue.
            Submission does not publish claims, promote an Atlas signal, or authorize execution.
          </p>
          {feedbackProposal ? (
            <p className="success" role="status">
              Proposal submitted for independent curator review · <code>{feedbackProposal.id}</code> · SHA-256 <code>{feedbackProposal.proposal_sha256}</code>
            </p>
          ) : (
            <form className="columns" onSubmit={async (event) => {
              event.preventDefault();
              const credential = feedbackToken.trim();
              if (!credential || feedbackBusy) return;
              FeedbackBusy(true); FeedbackError("");
              try {
                const submitted = await requestWithBearer<{ id: string; proposal_sha256: string }>(
                  `/platform/feedback/runs/${encodeURIComponent(run.id)}/proposals`, credential, "POST",
                );
                FeedbackProposal(submitted);
                FeedbackToken("");
              } catch (error) {
                FeedbackError(error instanceof ApiRequestError && error.status === 401
                  ? "This signed proposer identity is invalid or expired. Connect a current operator or agent service identity."
                  : error instanceof ApiRequestError && error.status === 403
                    ? "This identity cannot submit Atlas proposals. It needs the operator or agent_service role and atlas:feedback:propose permission."
                    : error instanceof Error ? error.message : String(error));
              } finally { FeedbackBusy(false); }
            }}>
              <label>
                Atlas proposal bearer token
                <input aria-label="Atlas proposal bearer token" type="password" autoComplete="off" required
                  value={feedbackToken} onChange={(event) => FeedbackToken(event.target.value)} />
                <small className="muted">Requires a signed operator or agent service identity with Atlas feedback proposal permission. Used for this submission only.</small>
              </label>
              <button className="action" disabled={feedbackBusy || !feedbackToken.trim()}>
                {feedbackBusy ? "Submitting verified run…" : "Submit to Atlas curator queue"}
              </button>
            </form>
          )}
          {feedbackError && <p role="alert" className="error">{feedbackError}</p>}
        </section>
      )}
      {run?.blueprint_id === "local-kpi-followup" && localKpiWorkPlan && (
        <section className="panel">
          <h2>Local KPI follow-up work plan</h2>
          <p>Verified against the accepted proposal and its outcome, rule, and benchmark digests. The five-sample, two-second benchmark remains unauthorized until a later explicit operator action.</p>
          <ul>{localKpiWorkPlan.work_items.map((item: string) => <li key={item}>{words(item)}</li>)}</ul>
          <p>Budget · {localKpiWorkPlan.budget.sample_count} samples · {localKpiWorkPlan.budget.max_wall_time_seconds}s · {localKpiWorkPlan.budget.provider_calls} provider calls · {localKpiWorkPlan.budget.external_writes} external writes</p>
          <p className="muted">Proposal {localKpiWorkPlan.proposal_ref} · outcome SHA-256 {localKpiWorkPlan.outcome_sha256}</p>
          {localKpiWorkPlanReview && <p>Work plan review · {localKpiWorkPlanReview.decision} · {localKpiWorkPlanReview.reviewer_id} · measurement authorization {String(localKpiWorkPlanReview.measurement_authorized)}</p>}
        </section>
      )}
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
            <>
              {run?.blueprint_id === "local-kpi-followup" && (
                <>
                  <p>A second reviewer must approve this digest-verified work plan. Approval completes plan preparation only; it does not run the benchmark.</p>
                  <label>Review rationale <textarea value={gateRationale} onChange={(event) => GateRationale(event.target.value)} minLength={10} maxLength={2000} /></label>
                </>
              )}
              <button
                className="action"
                disabled={run?.blueprint_id === "local-kpi-followup" && gateRationale.trim().length < 10}
                onClick={async () => {
                  try {
                    await request(
                      "/departments/runs/" + id + "/gates/" + human.id + "/approve",
                      "POST",
                      run?.blueprint_id === "local-kpi-followup" ? { rationale: gateRationale } : undefined,
                    );
                    V(rev + 1);
                  } catch (e) {
                    E(String(e));
                  }
                }}
              >
                Approve human gate
              </button>
            </>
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
                  {a.decision_run_id ? <> · Shadow decision <a href={`/?run=${encodeURIComponent(a.decision_run_id)}`}>open {a.decision_run_id.slice(0, 8)}</a></> : ""}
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
                      <a href={`/atlas?signal=${encodeURIComponent(signalId)}`}>{signalId}</a>
                    </span>
                  ))}
                  {w.watchlist_signal_ids.length > 3 ? ", …" : ""})
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
      <AgentGovernancePanel runId={run?.id} planId={plan} runState={run?.status} />
    </>
  );
}
