"use client";
import { useEffect, useState } from "react";
import { useData, request, Lab, LabRun, ApiRequestError } from "../../lib/api";
import { LabExecutionHistorySection } from "../../components/labs/LabExecutionHistorySection";
import { PhaseHeatmap } from "../../components/labs/PhaseHeatmap";
import {
  buildDispositionPayload,
  buildPhaseSweepRequest,
  buildRepositoryLabRowId,
  formatWorkerBusyMessage,
  hasActiveLabRuns,
  hasLinkedLabInCatalog,
  matchesLinkedLab,
  parseRetryAfterSeconds,
  PHASE_MODELS,
  type DispositionDraft,
  type LinkedLabRef,
  type PhaseModelId,
  type PhaseSweep,
} from "../../components/labs/labsHelpers";

export default function Labs() {
  const [m, setModel] = useState<PhaseModelId>("rsi");
  const [v, setFixedValue] = useState(50);
  const [result, setResult] = useState("");
  const [busy, setBusy] = useState("");
  const [executionError, setExecutionError] = useState("");
  const [retryLab, setRetryLab] = useState<Lab>();
  const [retryUntil, setRetryUntil] = useState(0);
  const [retryClock, setRetryClock] = useState(0);
  const [linkedLab, setLinkedLab] = useState<LinkedLabRef | null>(null);
  const [historyRefresh, refreshHistory] = useState(0);
  const [dispositionDrafts, setDispositionDrafts] = useState<
    Record<string, DispositionDraft>
  >({});
  const [dispositionBusy, setDispositionBusy] = useState("");
  const [dispositionError, setDispositionError] = useState("");

  const spec = PHASE_MODELS[m];
  const sweepRequest = buildPhaseSweepRequest(m, v);
  const {
    data,
    error,
    retry: retrySweep,
  } = useData<PhaseSweep>("/labs/phase-sweep", sweepRequest);
  const labs = useData<Lab[]>("/labs");
  const runHistory = useData<LabRun[]>(`/labs/runs?refresh=${historyRefresh}`);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const repo = params.get("repo");
    const lab = params.get("lab");
    if (repo && lab) setLinkedLab({ repo, lab });
  }, []);

  useEffect(() => {
    if (!linkedLab || !labs.data) return;
    const rowId = buildRepositoryLabRowId(linkedLab.repo, linkedLab.lab);
    const row = document.getElementById(rowId);
    if (row) row.scrollIntoView({ behavior: "smooth", block: "center" });
  }, [linkedLab, labs.data]);

  useEffect(() => {
    if (!retryUntil) return;
    const timer = window.setInterval(() => {
      const now = Date.now();
      setRetryClock(now);
      if (now >= retryUntil) window.clearInterval(timer);
    }, 100);
    return () => window.clearInterval(timer);
  }, [retryUntil]);

  useEffect(() => {
    if (!hasActiveLabRuns(runHistory.data)) return;
    const timer = window.setTimeout(
      () => refreshHistory((current) => current + 1),
      1000,
    );
    return () => window.clearTimeout(timer);
  }, [runHistory.data, historyRefresh]);

  async function runLab(lab: Lab) {
    setBusy(lab.id);
    setResult("");
    setExecutionError("");
    try {
      setResult(
        JSON.stringify(
          await request(
            "/labs/" + lab.repo_id + "/" + lab.lab_id + "/run",
            "POST",
          ),
          null,
          2,
        ),
      );
      setRetryLab(undefined);
      setRetryUntil(0);
    } catch (error) {
      if (error instanceof ApiRequestError && error.status === 429) {
        const retrySeconds = parseRetryAfterSeconds(error.retryAfter);
        setRetryLab(lab);
        setRetryUntil(Date.now() + retrySeconds * 1000);
        setRetryClock(Date.now());
        setExecutionError(formatWorkerBusyMessage(retrySeconds));
      } else {
        setRetryLab(undefined);
        setRetryUntil(0);
        setExecutionError(String(error));
      }
    } finally {
      setBusy("");
      refreshHistory((current) => current + 1);
    }
  }

  async function recordDisposition(executionId: string) {
    const payload = buildDispositionPayload(dispositionDrafts[executionId]);
    if (!payload) return;
    setDispositionBusy(executionId);
    setDispositionError("");
    try {
      await request(
        `/labs/${encodeURIComponent(executionId)}/disposition`,
        "POST",
        payload,
      );
      refreshHistory((current) => current + 1);
    } catch (error) {
      setDispositionError(String(error));
    } finally {
      setDispositionBusy("");
    }
  }

  const linkedLabFound = hasLinkedLabInCatalog(labs.data, linkedLab);

  return (
    <>
      <div className="eyebrow">AtlasOS / Labs</div>
      <h1>Phase-transition sandbox</h1>
      <p className="intro">
        Find the parameter combinations where a thesis crosses its threshold.
      </p>
      <div className="columns">
        <section className="panel">
          <h2>Experiment controls</h2>
          <label>
            Model{" "}
            <select
              value={m}
              onChange={(e) => {
                const k = e.target.value as PhaseModelId;
                setModel(k);
                setFixedValue(PHASE_MODELS[k].range[3]);
              }}
            >
              {Object.entries(PHASE_MODELS).map(([k, o]) => (
                <option key={k} value={k}>
                  {o.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            {spec.label} · {v}
            <input
              type="range"
              min={spec.range[0]}
              max={spec.range[1]}
              step={spec.range[2]}
              value={v}
              onChange={(e) => setFixedValue(+e.target.value)}
            />
          </label>
        </section>
        <section className="panel" style={{ flex: 2 }}>
          <h2>Phase boundary</h2>
          {data ? (
            <PhaseHeatmap
              d={data}
              x={sweepRequest.x_values}
              y={sweepRequest.y_values}
            />
          ) : error ? (
            <div className="error request-error" role="alert">
              <span>Phase sweep unavailable: {error}</span>
              <button type="button" onClick={retrySweep}>
                Retry phase sweep
              </button>
            </div>
          ) : (
            <p className="muted" role="status">
              Calculating sweep…
            </p>
          )}
        </section>
      </div>
      <section className="panel">
        <h2>Repository labs</h2>
        {linkedLab && linkedLabFound && (
          <p className="linked-lab-status" role="status">
            Opened from Atlas. The associated lab is highlighted below; review
            its repository and topic before running it.
          </p>
        )}
        {linkedLab && labs.data && !linkedLabFound && (
          <p className="muted" role="status">
            This lab is no longer in the catalog. Browse the available
            repository labs below.
          </p>
        )}
        {labs.error && (
          <div className="error request-error" role="alert">
            <span>Lab catalog unavailable: {labs.error}</span>
            <button type="button" onClick={labs.retry}>
              Retry lab catalog
            </button>
          </div>
        )}
        {!labs.data && !labs.error && (
          <p className="muted" role="status">
            Loading repository labs…
          </p>
        )}
        {executionError && (
          <div className="error" role="alert">
            <p>{executionError}</p>
            {retryLab && (
              <button
                disabled={!!busy || retryClock < retryUntil}
                onClick={() => void runLab(retryLab)}
              >
                {retryClock < retryUntil
                  ? "Retry in a moment"
                  : "Retry lab run"}
              </button>
            )}
          </div>
        )}
        {result && (
          <details open>
            <summary>Execution result</summary>
            <pre>{result}</pre>
          </details>
        )}
        <div className="scroll">
          <table>
            <thead>
              <tr>
                <th>Lab</th>
                <th>Repository</th>
                <th>Execution</th>
              </tr>
            </thead>
            <tbody>
              {labs.data?.map((l) => (
                <tr
                  key={l.id}
                  id={buildRepositoryLabRowId(l.repo_id, l.lab_id)}
                  className={
                    matchesLinkedLab(l, linkedLab) ? "linked-lab" : undefined
                  }
                >
                  <td>{l.topic || l.lab_id}</td>
                  <td>{l.repo_id}</td>
                  <td>
                    <button
                      disabled={!!busy}
                      onClick={() => void runLab(l)}
                    >
                      {busy === l.id ? "Running…" : "Run lab"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <LabExecutionHistorySection
        runs={runHistory.data}
        error={runHistory.error}
        onRetry={runHistory.retry}
        dispositionDrafts={dispositionDrafts}
        dispositionBusy={dispositionBusy}
        dispositionError={dispositionError}
        onDraftChange={(executionId, draft) =>
          setDispositionDrafts((current) => ({
            ...current,
            [executionId]: draft,
          }))
        }
        onRecordDisposition={recordDisposition}
      />
    </>
  );
}
