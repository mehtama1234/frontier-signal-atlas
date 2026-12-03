"use client";
import { useState } from "react";
import { useData, words } from "../../lib/api";
type Roof = {
  arithmetic_intensity: number;
  ridge_point: number;
  regime: string;
  ttft_ms: number;
  tpot_ms: number;
  tokens_per_sec: number;
  kv_gb_per_step: number;
  eagle3_active: boolean;
  peak_tflops: number;
  bandwidth_tb_s: number;
};
type Curve = {
  points: { d: number; gold: number; proxy: number }[];
  peak_d: number;
  trigger_stop_d: number | null;
  status: string;
};
function Range({
  label,
  v,
  set,
  min,
  max,
  step = 1,
}: {
  label: string;
  v: number;
  set: (v: number) => void;
  min: number;
  max: number;
  step?: number;
}) {
  return (
    <label>
      {label} <b>{v}</b>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={v}
        onChange={(e) => set(+e.target.value)}
      />
    </label>
  );
}
function RooflinePlot({ r }: { r: Roof }) {
  const x = (n: number) => 47 + 65 * (Math.log10(n) + 3),
    y = (n: number) => 180 - 25 * (Math.log10(n) + 3);
  const v = r.arithmetic_intensity;
  return (
    <svg className="chart" viewBox="0 0 530 220">
      <g stroke="#334252">
        {[0.001, 0.1, 10, 1000].map((v) => (
          <path key={v} d={`M47 ${y(v)} H505`} />
        ))}
      </g>
      <path
        d={`M47 ${y(0.001 * r.bandwidth_tb_s)} L${x(r.ridge_point)} ${y(r.peak_tflops)} H502`}
        fill="none"
        stroke="#78e4c1"
        strokeWidth="3"
      />
      <path
        d={`M${x(r.ridge_point)} 20 V183`}
        stroke="#8998a8"
        strokeDasharray="4 4"
      />
      <circle
        cx={x(v)}
        cy={y(Math.min(r.peak_tflops, v * r.bandwidth_tb_s))}
        r="6"
        fill="#efc98d"
      />
      <g fill="#aebfcb" fontSize="10">
        <text x="6" y="14">
          TFLOP/s
        </text>
        {[0.001, 1, 100, 10000].map((v) => (
          <text key={v} x={x(v)} y="197">
            {v}
          </text>
        ))}
        <text x="130" y="216">
          Arithmetic intensity · FLOP/byte (log)
        </text>
        <text x={x(r.ridge_point) - 46} y="16">
          Ridge {r.ridge_point.toFixed(1)}
        </text>
      </g>
    </svg>
  );
}
function KLPlot({ d }: { d: Curve }) {
  const max = d.points.at(-1)!.d,
    lo = Math.min(0, ...d.points.map((p) => p.gold)),
    hi = Math.max(1, max),
    x = (n: number) => 40 + (420 * n) / max,
    y = (n: number) => 160 - (140 * (n - lo)) / (hi - lo);
  return (
    <svg className="chart" viewBox="0 0 490 194">
      <path d={`M40 ${y(0)}H464`} stroke="#526176" />
      {(["gold", "proxy"] as const).map((k) => (
        <polyline
          key={k}
          fill="none"
          stroke={k === "gold" ? "#78e4c1" : "#b19ae2"}
          strokeWidth="3"
          points={d.points.map((p) => x(p.d) + "," + y(p[k])).join(" ")}
        />
      ))}
      {d.trigger_stop_d !== null && (
        <path
          d={`M${x(d.trigger_stop_d)} 12V165`}
          stroke="#edbd79"
          strokeDasharray="4 3"
        />
      )}
      <g fontSize="10" fill="#b1c1d1">
        <text x="37" y="180">
          0
        </text>
        <text x="165" y="180">
          KL distance (√KL)
        </text>
        <text x="455" y="180">
          {max}
        </text>
        <text x="2" y="24">
          {hi.toFixed(1)}
        </text>
        <text x="2" y="160">
          {lo.toFixed(1)}
        </text>
      </g>
    </svg>
  );
}
export default function Fabric() {
  const [batch, A] = useState(8),
    [seq, S] = useState(2048),
    [kv, K] = useState("gqa"),
    [prec, P] = useState("bf16"),
    [dis, D] = useState(true),
    [eagle, E] = useState(true),
    [beta, B] = useState(0.55),
    [distance, T] = useState(6),
    [noise, N] = useState(0);
  const roof = useData<Roof>("/fabric/roofline/simulate", {
      batch_size: batch,
      seq_len: seq,
      kv_compression: kv,
      precision: prec,
      disaggregate: dis,
      eagle3_enabled: eagle,
    }),
    curve = useData<Curve>("/fabric/rl/kl-guard", {
      beta,
      kl_steps: Array.from({ length: 61 }, (_, i) => (distance * i) / 60),
      reward_noise: noise,
    });
  const r = roof.data;
  return (
    <>
      <div className="eyebrow">FabricOS</div>
      <h1>Inference & rollout fabric</h1>
      <p className="intro">
        Explore memory traffic, speculative verification and reward
        over-optimization.
      </p>
      <div className="columns">
        <section className="panel">
          <h2>Inference policy</h2>
          <Range label="Batch size" v={batch} set={A} min={1} max={1024} />
          <Range
            label="Context length"
            v={seq}
            set={S}
            min={16}
            max={32768}
            step={16}
          />
          {[
            ["KV cache", ["mha", "gqa", "mla"], kv, K],
            ["Precision", ["bf16", "fp8"], prec, P],
          ].map((v, i) => {
            const [label, opts, value, set] = v as [
              string,
              string[],
              string,
              (s: string) => void,
            ];
            return (
              <div className="pills" key={i}>
                <small>{label}</small>
                {opts.map((o) => (
                  <button
                    key={o}
                    onClick={() => set(o)}
                    className={value === o ? "sel" : ""}
                  >
                    {o.toUpperCase()}
                  </button>
                ))}
              </div>
            );
          })}
          <label>
            <input
              type="checkbox"
              checked={dis}
              onChange={(e) => D(e.target.checked)}
            />
            DistServe disaggregation
          </label>
          <label>
            <input
              type="checkbox"
              checked={eagle}
              onChange={(e) => E(e.target.checked)}
            />
            EAGLE-3 below ridge
          </label>
        </section>
        <section className="panel" style={{ flex: 1.65 }}>
          <div className="row">
            <h2>Decode roofline</h2>
            <span className="tag">{words(r?.regime || "Calculating")}</span>
          </div>
          {r && <RooflinePlot r={r} />}
          <small>
            70B model · 989 TFLOP/s · 3.35 TB/s · idealized latency estimates
          </small>
        </section>
      </div>
      <div className="kpis">
        {(
          [
            ["TTFT (ms)", r?.ttft_ms],
            ["TPOT (ms)", r?.tpot_ms],
            ["Tokens / sec", r?.tokens_per_sec],
            ["KV GB / step", r?.kv_gb_per_step],
          ] as const
        ).map(([k, v]) => (
          <div className="card" key={k}>
            <small>{k}</small>
            <div className="metric">{v?.toFixed(2) ?? "—"}</div>
          </div>
        ))}
      </div>
      <section className="panel">
        <div className="row">
          <h2>GRPO / KL guard</h2>
          <span className="tag">
            {words(curve.data?.status || "Calculating")}
          </span>
        </div>
        <div className="columns">
          <div>
            <Range
              label="Over-optimization coefficient β"
              v={beta}
              set={B}
              min={0.1}
              max={1}
              step={0.05}
            />
            <Range
              label="KL distance"
              v={distance}
              set={T}
              min={0.25}
              max={15}
              step={0.25}
            />
            <Range
              label="Reward noise"
              v={noise}
              set={N}
              min={0}
              max={1}
              step={0.05}
            />
          </div>
          <div>
            {curve.data && <KLPlot d={curve.data} />}
            <small style={{ color: "#78e4c1" }}>Gold utility</small> ·{" "}
            <small style={{ color: "#b19ae2" }}>Proxy reward</small> ·{" "}
            <small>
              Brake at {curve.data?.trigger_stop_d?.toFixed(2) ?? "—"}
            </small>
          </div>
        </div>
      </section>
      <p className="error">{roof.error || curve.error}</p>
    </>
  );
}
