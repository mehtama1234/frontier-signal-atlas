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
        aria-label={d.z_label + " phase boundary"}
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
                onFocus={() => S([i, j])}
                tabIndex={0}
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
    [historyRefresh, refreshHistory] = useState(0);
  const spec = models[m],
    axis = (a: number[], int = false) =>
      Array.from({ length: 11 }, (_, i) =>
        Number((a[0] + ((a[1] - a[0]) * i) / 10).toFixed(int ? 0 : 3)),
      );
  const x = axis(spec.x, m === "hpma"),
    y = axis(spec.y),
    { data, error } = useData<Sweep>("/labs/phase-sweep", {
      model: m,
      x_values: x,
      y_values: y,
      fixed_params: { [spec.fixed]: v },
    }),
    labs = useData<Lab[]>("/labs");
  const runHistory = useData<LabRun[]>(`/labs/runs?refresh=${historyRefresh}`);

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
          ) : (
            error || "Calculating sweep…"
          )}
        </section>
      </div>
      <section className="panel">
        <h2>Repository labs</h2>
        <p className="error">{labs.error}</p>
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
                <tr key={l.id}>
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
        {runHistory.error && <p className="error">{runHistory.error}</p>}
        {!runHistory.error && !runHistory.data?.length && <p>No lab executions recorded for this tenant.</p>}
        {!!runHistory.data?.length && (
          <div className="scroll">
            <table>
              <thead><tr><th>Lab</th><th>Status</th><th>Updated</th><th>Details</th></tr></thead>
              <tbody>
                {runHistory.data.map((run) => {
                  const lastEvent = run.events[run.events.length - 1];
                  return (
                    <tr key={run.execution_id}>
                      <td>{run.lab_id}</td>
                      <td>{run.status.replaceAll("_", " ")}</td>
                      <td><time dateTime={lastEvent.at}>{new Date(lastEvent.at).toLocaleString()}</time></td>
                      <td>{run.reason || "—"}</td>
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
