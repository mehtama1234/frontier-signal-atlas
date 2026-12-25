"use client";
import { useEffect, useState } from "react";
import { AgentGovernancePanel } from "../../components/AgentGovernancePanel";
import { HandoffLanesBoard } from "../../components/boards/HandoffLanesBoard";
import { PlanReviewInputSection } from "../../components/agents/PlanReviewInputSection";
import { RunReviewAndTelemetrySection } from "../../components/agents/RunReviewAndTelemetrySection";
import {
  DEFAULT_BLUEPRINT_ID,
  DEFAULT_FABRIC_PARAMS,
  ROOFLINE_PLAN_REVIEW_BLUEPRINT,
  applyLiveRunEvent,
  buildPlanReviewLaunchBody,
  canRequestCancellation,
  findPendingHumanGate,
  formatLedgerEventMetadata,
  formatLedgerEventSummary,
  formatWorkerBudgetSummary,
  getNodeStatusColor,
  isTerminalRunStatus,
  parseFabricParamsFromSearch,
  resolveRunNodes,
  selectFocusedNode,
  shouldClearCancelConfirm,
  type AgentNode,
  type AtlasTheme,
  type EvidenceBundle,
  type LiveRunEvent,
  type Plan,
  type Run,
} from "../../components/agents/agentsHelpers";
import { request, streamEvents, useData, words } from "../../lib/api";

function DagCanvas({
  nodes,
  select,
}: {
  nodes: AgentNode[];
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
          c = getNodeStatusColor(n.status);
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
  const plans = useData<Plan[]>("/departments/blueprints");
  const atlasThemes = useData<AtlasTheme[]>("/atlas/themes");
  const [plan, setPlan] = useState(DEFAULT_BLUEPRINT_ID);
  const [inject, setInject] = useState(false);
  const [inputContractJson, setInputContractJson] = useState("");
  const [atlasThemeId, setAtlasThemeId] = useState("");
  const [atlasEvidence, setAtlasEvidence] = useState<EvidenceBundle>();
  const [evidenceLoading, setEvidenceLoading] = useState(false);
  const [evidenceError, setEvidenceError] = useState("");
  const [id, setId] = useState("");
  const [rev, setRev] = useState(0);
  const [run, setRun] = useState<Run>();
  const [focus, setFocus] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const [cancelConfirm, setCancelConfirm] = useState(false);
  const [cancelBusy, setCancelBusy] = useState(false);
  const [evidenceRequestVersion, setEvidenceRequestVersion] = useState(0);
  const [fabricParams, setFabricParams] = useState(DEFAULT_FABRIC_PARAMS);
  const [fabricContractBusy, setFabricContractBusy] = useState(false);
  const [fabricContractStatus, setFabricContractStatus] = useState("");

  useEffect(() => {
    const syncFromUrl = () => {
      const parsed = parseFabricParamsFromSearch(window.location.search);
      if (parsed.runId) setId(parsed.runId);
      if (parsed.blueprintId) setPlan(parsed.blueprintId);
      if (parsed.fabricParams) setFabricParams(parsed.fabricParams);
    };
    syncFromUrl();
    window.addEventListener("popstate", syncFromUrl);
    return () => window.removeEventListener("popstate", syncFromUrl);
  }, []);

  const bp = plans.data?.find((p) => p.id === plan);
  const isPlanReview = plan === ROOFLINE_PLAN_REVIEW_BLUEPRINT;

  async function buildFabricContract(themeId: string) {
    if (!themeId) return;
    setFabricContractBusy(true);
    setFabricContractStatus("");
    setErr("");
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
        setAtlasEvidence(payload.evidence_bundles[0] as EvidenceBundle);
      }
      setInputContractJson(JSON.stringify(payload, null, 2));
      setFabricContractStatus(
        `Built digest-pinned simulated Fabric plan contract for ${themeId}.`,
      );
    } catch (e) {
      setErr(String(e));
    } finally {
      setFabricContractBusy(false);
    }
  }

  useEffect(() => {
    if (!isPlanReview || !atlasThemeId) {
      setAtlasEvidence(undefined);
      setEvidenceLoading(false);
      setEvidenceError("");
      return;
    }
    const controller = new AbortController();
    setEvidenceLoading(true);
    setAtlasEvidence(undefined);
    setEvidenceError("");
    request<EvidenceBundle>(
      "/atlas/contracts/evidence-bundles/" + encodeURIComponent(atlasThemeId),
      "GET",
      undefined,
      controller.signal,
    )
      .then(setAtlasEvidence)
      .catch((e) => {
        if (!controller.signal.aborted) setEvidenceError(String(e));
      })
      .finally(() => {
        if (!controller.signal.aborted) setEvidenceLoading(false);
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
            setRun(r);
            if (shouldClearCancelConfirm(r)) setCancelConfirm(false);
            if (isTerminalRunStatus(r.status)) stopUpdates();
          }
        })
        .catch((e) => {
          if (live) setErr(String(e));
        });
    void sync();
    timer = window.setInterval(() => {
      if (!settled) void sync();
    }, 1500);
    void streamEvents(
      url + "/stream",
      (event) => {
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
          setErr(
            "The live AgentOS event could not be read. Run status will continue to refresh.",
          );
          return;
        }
        setRun((old) => applyLiveRunEvent(old, msg));
      },
      streamController.signal,
    ).catch((e) => {
      if (live && !streamController.signal.aborted) setErr(String(e));
    });
    return () => {
      live = false;
      stopUpdates();
    };
  }, [id, rev]);

  const nodes = resolveRunNodes(run, bp);
  const selected = selectFocusedNode(nodes, focus);
  const human = findPendingHumanGate(nodes);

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
              setPlan(e.target.value);
              setId("");
              setRun(undefined);
            }}
          >
            {plans.data?.map((p) => (
              <option key={p.id}>{p.id}</option>
            ))}
          </select>
        </label>
        {plans.error && (
          <div className="error request-error" role="alert">
            <span>Blueprint catalog unavailable: {plans.error}</span>
            <button type="button" onClick={plans.retry}>
              Retry blueprint catalog
            </button>
          </div>
        )}
        {!plans.data && !plans.error && (
          <p className="muted" role="status">
            Loading AgentOS blueprints…
          </p>
        )}
        {!isPlanReview && (
          <label>
            <input
              type="checkbox"
              checked={inject}
              onChange={(e) => setInject(e.target.checked)}
            />
            Inject Gate Failure (Test Retry)
          </label>
        )}
        <button
          className="action"
          disabled={
            !bp ||
            busy ||
            run?.status === "running" ||
            (isPlanReview && (!inputContractJson.trim() || !atlasEvidence || evidenceLoading))
          }
          onClick={async () => {
            setBusy(true);
            setErr("");
            try {
              const launchBody: Record<string, unknown> = isPlanReview
                ? buildPlanReviewLaunchBody(plan, inputContractJson, atlasEvidence)
                : {
                    blueprint_id: plan,
                    inject_failure_on_node: inject ? bp?.nodes[0].id : undefined,
                  };
              const r = await request<{ id: string }>(
                "/departments/runs",
                "POST",
                launchBody,
              );
              setRun(undefined);
              setId(r.id);
              window.history.pushState(null, "", `?run=${encodeURIComponent(r.id)}`);
              setCancelConfirm(false);
              setFocus("");
            } catch (e) {
              setErr(String(e));
            } finally {
              setBusy(false);
            }
          }}
        >
          Launch virtual department
        </button>
      </section>
      {isPlanReview && (
        <PlanReviewInputSection
          atlasThemeId={atlasThemeId}
          onSelectAtlasTheme={setAtlasThemeId}
          atlasThemesData={atlasThemes.data}
          atlasThemesError={atlasThemes.error}
          onRetryAtlasThemes={atlasThemes.retry}
          atlasEvidence={atlasEvidence}
          evidenceLoading={evidenceLoading}
          evidenceError={evidenceError}
          onRetryEvidence={() => setEvidenceRequestVersion((version) => version + 1)}
          inputContractJson={inputContractJson}
          onChangeInputContractJson={setInputContractJson}
          fabricParams={fabricParams}
          fabricContractBusy={fabricContractBusy}
          fabricContractStatus={fabricContractStatus}
          onBuildFabricContract={(themeId) => void buildFabricContract(themeId)}
        />
      )}
      {err && (
        <p className="error" role="alert">
          {err}
        </p>
      )}
      <section className="panel">
        <div className="row">
          <h2>Department DAG</h2>
          <span className="tag">{run?.status || "Blueprint"}</span>
        </div>
        {run?.agent_job && (
          <p className="muted">{formatWorkerBudgetSummary(run.agent_job)}</p>
        )}
        {run?.agent_job && (
          <section className="panel" aria-label="Durable AgentOS job history">
            <h3>Durable job history</h3>
            <p>Run created by · {run.created_by || "unknown legacy actor"}</p>
            <p>Job status · {words(run.agent_job.status)}</p>
            <p>Attempts · {run.agent_job.attempts}</p>
            <p className="muted">Execution context verified source fingerprint · {run.agent_job.context_sha256}</p>
            <p className="muted">Event history integrity · verified</p>
            <p>
              {run.event_ledger?.length || 0} verified events · ordered from run start through current state
            </p>
            <ol
              aria-label="Verified AgentOS run events"
              style={{ maxHeight: "24rem", overflowY: "auto" }}
            >
              {(run.event_ledger || []).map((entry) => (
                <li
                  key={`${entry.event_json.event_type}-${entry.event_json.job_attempt}-${entry.sequence}`}
                >
                  {formatLedgerEventSummary(entry.event_json)}
                  <div className="muted">{formatLedgerEventMetadata(entry)}</div>
                </li>
              ))}
            </ol>
          </section>
        )}
        {canRequestCancellation(run) && (
          <div className="panel" role="group" aria-label="AgentOS run cancellation">
            {!cancelConfirm ? (
              <button
                className="action"
                disabled={cancelBusy}
                onClick={() => setCancelConfirm(true)}
              >
                Request run cancellation
              </button>
            ) : (
              <>
                <p>
                  Cancel this run? It will stop progressing. If a provider request is active, the local transport will stop, but remote completion and billing will remain unknown.
                </p>
                <div className="row">
                  <button
                    className="action"
                    disabled={cancelBusy}
                    onClick={async () => {
                      setCancelBusy(true);
                      setErr("");
                      try {
                        await request(
                          `/departments/runs/${encodeURIComponent(id)}/cancel`,
                          "POST",
                        );
                        setRun(
                          await request<Run>(
                            `/departments/runs/${encodeURIComponent(id)}`,
                          ),
                        );
                        setCancelConfirm(false);
                      } catch (error) {
                        setErr(String(error));
                      } finally {
                        setCancelBusy(false);
                      }
                    }}
                  >
                    {cancelBusy ? "Requesting cancellation…" : "Confirm cancellation"}
                  </button>
                  <button
                    type="button"
                    disabled={cancelBusy}
                    onClick={() => setCancelConfirm(false)}
                  >
                    Keep run active
                  </button>
                </div>
              </>
            )}
          </div>
        )}
        {run?.cancellation_requested && (
          <p className="muted" role="status">
            Cancellation requested by{" "}
            {run.cancellation_requested_by || "an unknown legacy actor"}
            {run.cancellation_requested_at ? ` at ${run.cancellation_requested_at}` : ""}. Waiting for the worker to acknowledge it.
          </p>
        )}
        <DagCanvas nodes={nodes} select={setFocus} />
        <HandoffLanesBoard
          nodes={nodes}
          onSelectNode={setFocus}
          selectedNodeId={selected?.id}
        />
      </section>
      <RunReviewAndTelemetrySection
        runId={id}
        run={run}
        selected={selected}
        human={human}
        busy={busy}
        onSetBusy={setBusy}
        onSetRun={setRun}
        onBumpRevision={() => setRev((value) => value + 1)}
        onError={setErr}
      />
      <AgentGovernancePanel runId={run?.id} planId={plan} runState={run?.status} />
    </>
  );
}
