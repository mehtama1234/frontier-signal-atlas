"use client";
import { useEffect, useState } from "react";
import { useData, request, Lab, LabRun, ApiRequestError } from "../../lib/api";
const models = {
  rsi: {
    name: "RSI · Amdahl ceiling",
    x: [0.05, 0.95],
    y: [1, 4],
    fixed: "cog_speedup",
    label: "Cognitive speedup",
    range: [1, 100, 1, 50],
  },
  hpma: {
    name: "HPMA · Error cascades",
    x: [1, 60],
    y: [0.5, 1],
    fixed: "p_step",
    label: "Per-step accuracy",
    range: [0.5, 1, 0.01, 0.94],
  },
  spot_compute: {
    name: "Spot compute · Clearing price",
    x: [1, 7],
    y: [1, 6],
    fixed: "repl",
    label: "Replacement price ($/hr)",
    range: [1, 10, 0.25, 2.5],
  },
  kelly_survival: {
    name: "Kelly · Non-ergodic survival",
    x: [0, 3],
    y: [0.1, 0.9],
    fixed: "mu",
    label: "Annual drift",
    range: [0.05, 1, 0.01, 0.35],
  },
};
type Model = keyof typeof models;
type Sweep = {
  matrix: number[][];
  threshold: number;
  x_label: string;
  y_label: string;
  z_label: string;
};
function PhaseHeatmap({ d, x, y }: { d: Sweep; x: number[]; y: number[] }) {
  const [cell, S] = useState([0, 0]);
  const n = x.length,
    w = 370 / n,
    h = 180 / n;
  return (
    <>
      <svg
        className="chart"
        viewBox="0 0 470 240"
        role="img"
        aria-label={`${d.z_label} phase sweep across ${d.x_label} and ${d.y_label}. Threshold ${d.threshold}; selected point ${x[cell[0]]} by ${y[cell[1]]} is ${d.matrix[cell[1]][cell[0]] >= d.threshold ? "bull" : "bear"} at ${d.matrix[cell[1]][cell[0]].toFixed(3)}.`}
      >
        {d.matrix.map((row, j) =>
          row.map((v, i) => {
            const bull = v >= d.threshold,
              px = 65 + i * w,
              py = 12 + (n - 1 - j) * h;
            return (
              <g
                key={i + "-" + j}
                onMouseEnter={() => S([i, j])}
              >
                <rect
                  x={px}
                  y={py}
                  width={w}
                  height={h}
                  fill={bull ? "#347d71" : "#503e50"}
                  stroke="#17222c"
                />
                {i > 0 && row[i - 1] >= d.threshold !== bull && (
                  <path
                    d={`M ${px} ${py} v ${h}`}
                    stroke="#f4dc9b"
                    strokeWidth="3"
                  />
                )}
                {j > 0 && d.matrix[j - 1][i] >= d.threshold !== bull && (
                  <path
                    d={`M ${px} ${py + h} h ${w}`}
                    stroke="#f4dc9b"
                    strokeWidth="3"
                  />
                )}
              </g>
            );
          }),
        )}
        <g fill="#bbccda" fontSize="10">
          <text x="62" y="207">
            {x[0]}
          </text>
          <text x="432" y="207" textAnchor="end">
            {x[n - 1]}
          </text>
          <text x="245" y="227" textAnchor="middle">
            {d.x_label}
          </text>
          <text x="54" y="22" textAnchor="end">
            {y[n - 1]}
          </text>
          <text x="54" y="190" textAnchor="end">
            {y[0]}
          </text>
          <text transform="translate(18 109) rotate(-90)" textAnchor="middle">
            {d.y_label}
          </text>
        </g>
      </svg>
      <div className="row">
        <small>
          Bear ▪ <span style={{ color: "#74d4b0" }}>Bull ≥ {d.threshold}</span>
        </small>
        <small>
          {x[cell[0]]}, {y[cell[1]]} → {d.matrix[cell[1]][cell[0]].toFixed(3)}{" "}
          {d.z_label}
        </small>
      </div>
      <details className="scroll">
        <summary>Inspect all phase-sweep values</summary>
        <table>
          <caption>{d.z_label} values over {d.x_label} and {d.y_label}; bullish threshold {d.threshold}</caption>
          <thead><tr><th scope="col">{d.y_label} / {d.x_label}</th>{x.map((value) => <th scope="col" key={value}>{value}</th>)}</tr></thead>
          <tbody>{d.matrix.map((row, j) => (
            <tr key={y[j]}><th scope="row">{y[j]}</th>{row.map((value, i) => (
              <td key={`${j}-${i}`}>{value.toFixed(3)} · {value >= d.threshold ? "Bull" : "Bear"}</td>
            ))}</tr>
          ))}</tbody>
        </table>
      </details>
    </>
  );
}
export default function Labs() {
  const [m, M] = useState<Model>("rsi"),
    [v, V] = useState(50),
    [result, S] = useState(""),
    [busy, B] = useState(""),
    [executionError, setExecutionError] = useState(""),
    [retryLab, setRetryLab] = useState<Lab>(),
    [retryUntil, setRetryUntil] = useState(0),
    [retryClock, setRetryClock] = useState(0),
    [linkedLab, setLinkedLab] = useState<{ repo: string; lab: string } | null>(null),
    [historyRefresh, refreshHistory] = useState(0),
    [dispositionDrafts, setDispositionDrafts] = useState<Record<string, { outcome: string; rationale: string }>>({}),
    [dispositionBusy, setDispositionBusy] = useState(""),
    [dispositionError, setDispositionError] = useState("");
  const spec = models[m],
    axis = (a: number[], int = false) =>
      Array.from({ length: 11 }, (_, i) =>
        Number((a[0] + ((a[1] - a[0]) * i) / 10).toFixed(int ? 0 : 3)),
      );
  const x = axis(spec.x, m === "hpma"),
    y = axis(spec.y),
    { data, error, retry: retrySweep } = useData<Sweep>("/labs/phase-sweep", {
      model: m,
      x_values: x,
      y_values: y,
      fixed_params: { [spec.fixed]: v },
    }),
    labs = useData<Lab[]>("/labs");
  const runHistory = useData<LabRun[]>(`/labs/runs?refresh=${historyRefresh}`);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const repo = params.get("repo"), lab = params.get("lab");
    if (repo && lab) setLinkedLab({ repo, lab });
  }, []);

  useEffect(() => {
    if (!linkedLab || !labs.data) return;
    const rowId = `repository-lab-${encodeURIComponent(linkedLab.repo)}-${encodeURIComponent(linkedLab.lab)}`;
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
    if (!runHistory.data?.some((run) => run.status === "queued" || run.status === "running")) return;
    const timer = window.setTimeout(() => refreshHistory((current) => current + 1), 1000);
    return () => window.clearTimeout(timer);
  }, [runHistory.data, historyRefresh]);

  async function runLab(lab: Lab) {
    B(lab.id);
    S("");
    setExecutionError("");
    try {
      S(
        JSON.stringify(
          await request("/labs/" + lab.repo_id + "/" + lab.lab_id + "/run", "POST"),
          null,
          2,
        ),
      );
      setRetryLab(undefined);
      setRetryUntil(0);
    } catch (error) {
      if (error instanceof ApiRequestError && error.status === 429) {
        const hintedSeconds = Number(error.retryAfter);
        const retrySeconds = Number.isFinite(hintedSeconds)
          ? Math.max(1, Math.min(60, hintedSeconds))
          : 1;
        setRetryLab(lab);
        setRetryUntil(Date.now() + retrySeconds * 1000);
        setRetryClock(Date.now());
        setExecutionError(
          `The lab worker is busy. Try again in ${retrySeconds} second${retrySeconds === 1 ? "" : "s"}. Your selected lab is saved.`,
        );
      } else {
        setRetryLab(undefined);
        setRetryUntil(0);
        setExecutionError(String(error));
      }
    } finally {
      B("");
      refreshHistory((current) => current + 1);
    }
  }

  async function recordDisposition(executionId: string) {
    const draft = dispositionDrafts[executionId];
    if (!draft || draft.rationale.trim().length < 8) return;
    setDispositionBusy(executionId);
    setDispositionError("");
    try {
      await request(`/labs/${encodeURIComponent(executionId)}/disposition`, "POST", {
        outcome: draft.outcome,
        rationale: draft.rationale.trim(),
      });
      refreshHistory((current) => current + 1);
    } catch (error) {
      setDispositionError(String(error));
    } finally {
      setDispositionBusy("");
    }
  }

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
                const k = e.target.value as Model;
                M(k);
                V(models[k].range[3]);
              }}
            >
              {Object.entries(models).map(([k, o]) => (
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
              onChange={(e) => V(+e.target.value)}
            />
          </label>
        </section>
        <section className="panel" style={{ flex: 2 }}>
          <h2>Phase boundary</h2>
          {data ? (
            <PhaseHeatmap d={data} x={x} y={y} />
          ) : error ? (
            <div className="error request-error" role="alert">
              <span>Phase sweep unavailable: {error}</span>
              <button type="button" onClick={retrySweep}>Retry phase sweep</button>
            </div>
          ) : (
            <p className="muted" role="status">Calculating sweep…</p>
          )}
        </section>
      </div>
      <section className="panel">
        <h2>Repository labs</h2>
        {linkedLab && labs.data?.some((lab) => lab.repo_id === linkedLab.repo && lab.lab_id === linkedLab.lab) && <p className="linked-lab-status" role="status">Opened from Atlas. The associated lab is highlighted below; review its repository and topic before running it.</p>}
        {linkedLab && labs.data && !labs.data.some((lab) => lab.repo_id === linkedLab.repo && lab.lab_id === linkedLab.lab) && <p className="muted" role="status">This lab is no longer in the catalog. Browse the available repository labs below.</p>}
        {labs.error && <div className="error request-error" role="alert">
          <span>Lab catalog unavailable: {labs.error}</span>
          <button type="button" onClick={labs.retry}>Retry lab catalog</button>
        </div>}
        {!labs.data && !labs.error && <p className="muted" role="status">Loading repository labs…</p>}
        {executionError && (
          <div className="error" role="alert">
            <p>{executionError}</p>
            {retryLab && (
              <button
                disabled={!!busy || retryClock < retryUntil}
                onClick={() => void runLab(retryLab)}
              >
                {retryClock < retryUntil ? "Retry in a moment" : "Retry lab run"}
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
                <tr key={l.id} id={`repository-lab-${encodeURIComponent(l.repo_id)}-${encodeURIComponent(l.lab_id)}`} className={linkedLab?.repo === l.repo_id && linkedLab.lab === l.lab_id ? "linked-lab" : undefined}>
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
      <section className="panel" aria-label="Lab execution history">
        <h2>Recent lab executions</h2>
        {dispositionError ? <p className="error" role="alert">{dispositionError}</p> : null}
        {runHistory.error && <div className="error request-error" role="alert">
          <span>Recent lab executions unavailable: {runHistory.error}</span>
          <button type="button" onClick={runHistory.retry}>Retry lab history</button>
        </div>}
        {!runHistory.data && !runHistory.error && <p className="muted" role="status">Loading recent lab executions…</p>}
        {runHistory.data?.length === 0 && <p className="empty" role="status">No lab executions recorded for this tenant.</p>}
        {!!runHistory.data?.length && (
          <div className="scroll">
            <table>
            <thead><tr><th>Lab / lineage</th><th>Status</th><th>Updated</th><th>Details and disposition</th></tr></thead>
              <tbody>
                {runHistory.data.map((run) => {
                  const lastEvent = run.events[run.events.length - 1];
                  return (
                    <tr key={run.execution_id} id={`lab-run-${run.execution_id}`}>
                      <td>
                        {run.lab_id}
                        {run.replay_of_execution_id ? <div>Replay of <a href={`#lab-run-${run.replay_of_execution_id}`}>{run.replay_of_execution_id}</a></div> : null}
                        {run.replay_children?.map((child) => <div key={child.execution_id}>Replay → <a href={`#lab-run-${child.execution_id}`}>{child.execution_id}</a> · {child.status.replaceAll("_", " ")}</div>)}
                      </td>
                      <td>{run.status.replaceAll("_", " ")}</td>
                      <td><time dateTime={lastEvent.at}>{new Date(lastEvent.at).toLocaleString()}</time></td>
                      <td>
                        {run.reason || "—"}
                        {run.result ? <details><summary>Recorded result · {run.result.evidence_class.replaceAll("_", " ")}</summary><p>{run.result.takeaway || "No takeaway recorded."}</p><pre>{JSON.stringify(run.result.metrics, null, 2)}</pre></details> : null}
                        {run.replay_children?.length ? run.replay_children.map((child) => {
                          const replay = runHistory.data?.find((candidate) => candidate.execution_id === child.execution_id);
                          return <details key={`compare-${child.execution_id}`}><summary>Compare original with replay</summary>
                            <p>Original: {run.status.replaceAll("_", " ")} · replay: {child.status.replaceAll("_", " ")}</p>
                            <p>Original result: {run.result?.takeaway || "No result was recorded."}</p>
                            <p>Replay result: {replay?.result?.takeaway || "No result was recorded."}</p>
                            <details><summary>Recorded metric comparison</summary><pre>{JSON.stringify({
                              evidence_class: "deterministic_local_lab_simulation",
                              original: run.result?.metrics ?? null,
                              replay: replay?.result?.metrics ?? null,
                            }, null, 2)}</pre></details>
                          </details>;
                        }) : null}
                        {run.disposition ? <section aria-label={`Final disposition for ${run.execution_id}`}>
                          <strong>Final disposition · {run.disposition.outcome.replaceAll("_", " ")}</strong>
                          <p>{run.disposition.rationale}</p>
                          <p className="muted">Recorded by {run.disposition.created_by} · {new Date(run.disposition.created_at).toLocaleString()}</p>
                          <p className="muted">Evidence digests · source {run.disposition.source_metrics_sha256 || "none"} · replay {run.disposition.replay_metrics_sha256 || "none"}</p>
                          {run.audit_packet_links?.map((link) => <details key={link.link_id}>
                            <summary>Verified audit packet provenance · {link.integrity_valid ? "integrity valid" : "integrity failed"}</summary>
                            <p><a href={link.review_href}>Inspect reviewed packet {link.packet_id} in Operations</a></p>
                            <p>Packet SHA-256 · {link.packet_sha256}</p>
                            <p>Payload · {link.payload_sha256} · manifest · {link.manifest_sha256}</p>
                            <p>Independent review · {link.review_decision_id} by {link.reviewer} · {link.review_decision_sha256}</p>
                            <p>Disposition · {link.disposition_id} · {link.disposition_sha256}</p>
                            <p>Link · {link.link_sha256} · evidence class · {link.evidence_class}</p>
                          </details>)}
                        </section> : null}
                        {run.recovery_state === "terminal_outcome_unknown" && run.replay_children?.length && !run.disposition ? (() => {
                          const child = run.replay_children[0];
                          const terminal = ["completed", "failed", "rejected", "timed_out"].includes(child.status);
                          const draft = dispositionDrafts[run.execution_id] || { outcome: "prior_outcome_remains_unknown", rationale: "" };
                          return terminal ? <section aria-label={`Resolve replay pair ${run.execution_id}`}>
                            <h3>Record final disposition</h3>
                            <label>Outcome <select value={draft.outcome} onChange={(event) => setDispositionDrafts((current) => ({ ...current, [run.execution_id]: { ...draft, outcome: event.target.value } }))}>
                              <option value="replay_result_accepted">Accept the replay result</option>
                              <option value="replay_result_rejected">Reject the replay result</option>
                              <option value="prior_outcome_remains_unknown">Leave the prior outcome unresolved</option>
                            </select></label>
                            <label>Rationale <textarea minLength={8} maxLength={1000} value={draft.rationale} onChange={(event) => setDispositionDrafts((current) => ({ ...current, [run.execution_id]: { ...draft, rationale: event.target.value } }))} /></label>
                            <button className="action" disabled={dispositionBusy === run.execution_id || draft.rationale.trim().length < 8} onClick={() => void recordDisposition(run.execution_id)}>
                              {dispositionBusy === run.execution_id ? "Recording…" : "Record final disposition"}
                            </button>
                          </section> : <p className="muted">Disposition is available after replay {child.execution_id} reaches a terminal state.</p>;
                        })() : null}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  );
}
