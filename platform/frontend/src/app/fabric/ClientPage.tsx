"use client";
import Link from "next/link";
import { useState } from "react";
import { useData, words } from "../../lib/api";
import { FabricGpuBoard } from "../../components/boards/FabricGpuBoard";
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
type SpecSim = {
  simulation_mode: string;
  hardware_execution: boolean;
  draft_model: "0.5B" | "1.5B";
  target_model: "7B";
  draft_k: number;
  acceptance_alpha: number;
  prompt_tokens: number;
  output_tokens: number;
  kv_prefix_share: number;
  precision: string;
  expected_tokens_per_step: number;
  speculative_rounds: number;
  baseline_total_ms: number;
  speculative_prefill_ms: number;
  speculative_decode_ms: number;
  speculative_total_ms: number;
  total_speedup: number;
  decode_speedup: number;
  effective_tokens_per_sec: number;
  regime: string;
};
type PlanCandidate = {
  precision: string;
  kv_compression: string;
  disaggregate: boolean;
  draft_model: string;
  kl_beta: number;
  kl_safe_max_d: number;
  regime: string;
  ttft_ms: number;
  tpot_ms: number;
  total_ms: number;
  tokens_per_sec: number;
  kv_gb_per_step: number;
  decode_speedup: number;
  expected_tokens_per_step: number;
  sla_met: boolean;
};
type ClusterPlan = {
  recommended: PlanCandidate;
  sla_met: boolean;
  pareto_frontier: PlanCandidate[];
  total_candidates_evaluated: number;
  sla_passing_count: number;
  kl_safe_max_d: number;
  agent_os_planning_context: {
    purpose: string;
    enforceable: false;
    throughput_tokens_per_second_estimate: number;
    rollout_throughput_tokens_per_second_estimate: number;
    rollout_fraction: number;
    recommended_draft_model: string;
    kl_safe_max_d: number;
    ttft_sla_ms: number;
    tpot_sla_ms: number;
    kv_gb_per_step: number;
    not_a_budget_for: string[];
  };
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
    <svg
      className="chart"
      viewBox="0 0 530 220"
      role="img"
      aria-label={`Decode roofline, idealized model. Arithmetic intensity ${v.toFixed(3)} FLOP per byte, ridge point ${r.ridge_point.toFixed(2)}, regime ${r.regime}, TTFT ${r.ttft_ms.toFixed(2)} ms, TPOT ${r.tpot_ms.toFixed(2)} ms, throughput ${r.tokens_per_sec.toFixed(2)} tokens per second.`}
    >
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
  const first = d.points[0],
    last = d.points.at(-1)!;
  const max = d.points.at(-1)!.d,
    lo = Math.min(0, ...d.points.map((p) => p.gold)),
    hi = Math.max(1, max),
    x = (n: number) => 40 + (420 * n) / max,
    y = (n: number) => 160 - (140 * (n - lo)) / (hi - lo);
  return (
    <>
    <svg
      className="chart"
      viewBox="0 0 490 194"
      role="img"
      aria-label={`KL guard across ${d.points.length} points, status ${words(d.status)}. Gold utility changes from ${first.gold.toFixed(3)} to ${last.gold.toFixed(3)}; proxy reward changes from ${first.proxy.toFixed(3)} to ${last.proxy.toFixed(3)}. Peak distance ${d.peak_d.toFixed(2)}; stop threshold ${d.trigger_stop_d?.toFixed(2) ?? "not set"}.`}
    >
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
    <details className="scroll">
      <summary>Inspect all KL guard values</summary>
      <table>
        <caption>KL guard curve values ({words(d.status)}); peak distance {d.peak_d.toFixed(2)}; stop threshold {d.trigger_stop_d?.toFixed(2) ?? "not set"}</caption>
        <thead><tr><th scope="col">KL distance (√KL)</th><th scope="col">Gold utility</th><th scope="col">Proxy reward</th></tr></thead>
        <tbody>{d.points.map((point) => <tr key={point.d}><th scope="row">{point.d.toFixed(3)}</th><td>{point.gold.toFixed(4)}</td><td>{point.proxy.toFixed(4)}</td></tr>)}</tbody>
      </table>
    </details>
    </>
  );
}
function paretoKey(c: PlanCandidate) {
  return `${c.precision}-${c.kv_compression}-${c.disaggregate}-${c.draft_model}`;
}
function ParetoScatterPlot({
  frontier,
  selected,
  onSelect,
}: {
  frontier: PlanCandidate[];
  selected: PlanCandidate | null;
  onSelect: (candidate: PlanCandidate) => void;
}) {
  if (frontier.length === 0) {
    return <p className="muted">No Pareto candidates available for this configuration.</p>;
  }
  const minMs = Math.min(...frontier.map((c) => c.total_ms));
  const maxMs = Math.max(...frontier.map((c) => c.total_ms));
  const spanMs = maxMs - minMs || Math.max(1, minMs * 0.1);
  const minTok = Math.min(...frontier.map((c) => c.tokens_per_sec));
  const maxTok = Math.max(...frontier.map((c) => c.tokens_per_sec));
  const spanTok = maxTok - minTok || Math.max(1, minTok * 0.1);
  const minKv = Math.min(...frontier.map((c) => c.kv_gb_per_step));
  const maxKv = Math.max(...frontier.map((c) => c.kv_gb_per_step));
  const spanKv = maxKv - minKv || 1;
  const x = (ms: number) => 56 + ((ms - minMs) / spanMs) * 434;
  const y = (tok: number) => 172 - ((tok - minTok) / spanTok) * 140;
  const r = (kvGb: number) => 5 + ((kvGb - minKv) / spanKv) * 8;
  const sorted = [...frontier].sort((a, b) => a.total_ms - b.total_ms);
  const passCount = frontier.filter((c) => c.sla_met).length;
  const failCount = frontier.length - passCount;
  const selectedKey = selected ? paretoKey(selected) : null;
  return (
    <svg
      className="chart"
      viewBox="0 0 530 220"
      role="img"
      aria-label={`Pareto frontier scatter plot of ${frontier.length} simulated serving candidates: ${passCount} SLA pass and ${failCount} SLA fail. X-axis total latency in milliseconds from ${minMs.toFixed(1)} to ${maxMs.toFixed(1)} ms; Y-axis throughput from ${minTok.toFixed(1)} to ${maxTok.toFixed(1)} tokens per second; circle radius scaled by KV GB per step.${selected ? ` Selected candidate: ${selected.precision.toUpperCase()} ${selected.kv_compression.toUpperCase()} ${selected.disaggregate ? "disaggregated" : "colocated"} draft ${selected.draft_model}.` : ""}`}
      style={{ marginTop: 6 }}
    >
      <g stroke="#334252">
        {[0.2, 0.5, 0.8].map((frac) => (
          <path key={`h-${frac}`} d={`M52 ${172 - frac * 140} H500`} />
        ))}
        {[0.25, 0.5, 0.75].map((frac) => (
          <path key={`v-${frac}`} d={`M${56 + frac * 434} 22 V176`} />
        ))}
      </g>
      {sorted.length > 1 && (
        <polyline
          fill="none"
          stroke="#5f7388"
          strokeDasharray="4 3"
          strokeWidth="1.5"
          points={sorted.map((c) => `${x(c.total_ms)},${y(c.tokens_per_sec)}`).join(" ")}
        />
      )}
      {frontier.map((c, idx) => {
        const cx = x(c.total_ms);
        const cy = y(c.tokens_per_sec);
        const radius = r(c.kv_gb_per_step);
        const isSel = selectedKey === paretoKey(c);
        const fill = c.sla_met ? "#78e4c1" : "#fb9892";
        return (
          <g
            key={`${paretoKey(c)}-${idx}`}
            role="button"
            tabIndex={0}
            aria-pressed={isSel}
            aria-label={`Select ${c.precision.toUpperCase()} ${c.kv_compression.toUpperCase()} ${c.disaggregate ? "disaggregated" : "colocated"} draft ${c.draft_model}: ${c.total_ms.toFixed(1)} ms, ${c.tokens_per_sec.toFixed(1)} tok/s, ${c.kv_gb_per_step.toFixed(2)} GB/step, ${c.sla_met ? "SLA PASS" : "SLA FAIL"}`}
            style={{ cursor: "pointer" }}
            onClick={() => onSelect(c)}
            onKeyDown={(e) => {
              if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                onSelect(c);
              }
            }}
          >
            {isSel && (
              <circle
                cx={cx}
                cy={cy}
                r={radius + 4}
                fill="none"
                stroke="#efc98d"
                strokeWidth="2"
              />
            )}
            <circle
              cx={cx}
              cy={cy}
              r={radius}
              fill={fill}
              fillOpacity={isSel ? 1 : 0.78}
              stroke={isSel ? "#ffffff" : "#0f1720"}
              strokeWidth={isSel ? 2 : 1.2}
            />
          </g>
        );
      })}
      <g fill="#aebfcb" fontSize="10">
        <text x="6" y="16">
          Tok/s
        </text>
        <text x="6" y="34">
          {maxTok.toFixed(0)}
        </text>
        <text x="6" y="174">
          {minTok.toFixed(0)}
        </text>
        <text x="52" y="194">
          {minMs.toFixed(0)} ms
        </text>
        <text x="210" y="212">
          Total latency (ms) · size = KV GB/step
        </text>
        <text x="462" y="194">
          {maxMs.toFixed(0)} ms
        </text>
      </g>
      <g fontSize="10" fill="#aebfcb">
        <circle cx="355" cy="12" r="4" fill="#78e4c1" />
        <text x="363" y="16">
          SLA PASS
        </text>
        <circle cx="425" cy="12" r="4" fill="#fb9892" />
        <text x="433" y="16">
          SLA FAIL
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
    [noise, N] = useState(0),
    [draftModel, setDraftModel] = useState<"0.5B" | "1.5B">("0.5B"),
    [draftK, setDraftK] = useState(4),
    [acceptanceRate, setAcceptanceRate] = useState(0.7),
    [promptTokens, setPromptTokens] = useState(508),
    [outputTokens, setOutputTokens] = useState(128),
    [kvPrefixShare, setKvPrefixShare] = useState(0.5),
    [ttftSlaMs, setTtftSlaMs] = useState(3000),
    [tpotSlaMs, setTpotSlaMs] = useState(50),
    [rlRolloutFraction, setRlRolloutFraction] = useState(0.25),
    [selectedPareto, setSelectedPareto] = useState<PlanCandidate | null>(null),
    [copiedBudget, setCopiedBudget] = useState(false),
    [copyError, setCopyError] = useState("");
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
    }),
    spec = useData<SpecSim>("/fabric/speculative/simulate", {
      draft_model: draftModel,
      target_model: "7B",
      draft_k: draftK,
      acceptance_alpha: acceptanceRate,
      prompt_tokens: promptTokens,
      output_tokens: outputTokens,
      kv_prefix_share: kvPrefixShare,
    }),
    specAlt = useData<SpecSim>("/fabric/speculative/simulate", {
      draft_model: draftModel === "0.5B" ? "1.5B" : "0.5B",
      target_model: "7B",
      draft_k: draftK,
      acceptance_alpha: acceptanceRate,
      prompt_tokens: promptTokens,
      output_tokens: outputTokens,
      kv_prefix_share: kvPrefixShare,
    }),
    plan = useData<ClusterPlan>("/fabric/plan", {
      seq_len: seq,
      batch_size: batch,
      output_tokens: outputTokens,
      ttft_sla_ms: ttftSlaMs,
      tpot_sla_ms: tpotSlaMs,
      rl_rollout_fraction: rlRolloutFraction,
      reward_noise: noise,
    });
  const r = roof.data;
  const sp = spec.data;
  const spAlt = specAlt.data;
  const cp = plan.data;
  async function copyPlanningContext() {
    setCopiedBudget(false);
    setCopyError("");
    if (!cp) return;
    try {
      if (!navigator.clipboard?.writeText) throw new Error("Clipboard access is unavailable.");
      await navigator.clipboard.writeText(JSON.stringify(cp.agent_os_planning_context, null, 2));
      setCopiedBudget(true);
    } catch {
      setCopyError("Clipboard access is unavailable. Select and copy the planning JSON shown below.");
    }
  }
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
          {roof.error && <div className="error request-error" role="alert">
            <span>Decode roofline unavailable: {roof.error}</span>
            <button type="button" onClick={roof.retry}>Retry decode roofline</button>
          </div>}
          {!r && !roof.error && <p className="muted" role="status">Calculating decode roofline…</p>}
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
      <FabricGpuBoard roof={r} precision={prec} kv_compression={kv} />
      <section className="panel">
        <div className="row">
          <h2>GRPO / KL guard</h2>
          <span className="tag">
            {words(curve.data?.status || "Calculating")}
          </span>
        </div>
        {curve.error && <div className="error request-error" role="alert">
          <span>KL guard simulation unavailable: {curve.error}</span>
          <button type="button" onClick={curve.retry}>Retry KL guard simulation</button>
        </div>}
        {!curve.data && !curve.error && <p className="muted" role="status">Calculating KL guard simulation…</p>}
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
      <section className="panel">
        <div className="row">
          <h2>Speculative decoding (0.5B→7B vs 1.5B→7B)</h2>
          <span className="tag">{words(sp?.regime || "Calculating")}</span>
        </div>
        {spec.error && <div className="error request-error" role="alert">
          <span>Selected draft simulation unavailable: {spec.error}</span>
          <button type="button" onClick={spec.retry}>Retry selected draft simulation</button>
        </div>}
        {specAlt.error && <div className="error request-error" role="alert">
          <span>Comparison draft simulation unavailable: {specAlt.error}</span>
          <button type="button" onClick={specAlt.retry}>Retry comparison draft simulation</button>
        </div>}
        {!sp && !spec.error && <p className="muted" role="status">Calculating selected draft simulation…</p>}
        {!spAlt && !specAlt.error && <p className="muted" role="status">Calculating comparison draft simulation…</p>}
        <div className="columns">
          <div>
            <div className="pills">
              <small>Draft model</small>
              {(["0.5B", "1.5B"] as const).map((m) => (
                <button
                  key={m}
                  onClick={() => setDraftModel(m)}
                  className={draftModel === m ? "sel" : ""}
                >
                  {m}→7B
                </button>
              ))}
            </div>
            <Range
              label="Draft steps k"
              v={draftK}
              set={setDraftK}
              min={1}
              max={16}
              step={1}
            />
            <Range
              label="Acceptance rate α"
              v={acceptanceRate}
              set={setAcceptanceRate}
              min={0}
              max={0.95}
              step={0.05}
            />
            <Range
              label="Prompt tokens"
              v={promptTokens}
              set={setPromptTokens}
              min={64}
              max={8192}
              step={64}
            />
            <Range
              label="Output tokens"
              v={outputTokens}
              set={setOutputTokens}
              min={1}
              max={1024}
              step={1}
            />
            <Range
              label="KV prefix share"
              v={kvPrefixShare}
              set={setKvPrefixShare}
              min={0}
              max={0.95}
              step={0.05}
            />
          </div>
          <div style={{ flex: 1.4 }}>
            <div className="kpis">
              {(
                [
                  ["Decode speedup", sp ? `${sp.decode_speedup.toFixed(2)}×` : "—"],
                  ["Total speedup", sp ? `${sp.total_speedup.toFixed(2)}×` : "—"],
                  [
                    "Expected tokens / step",
                    sp ? sp.expected_tokens_per_step.toFixed(2) : "—",
                  ],
                  ["Total (ms)", sp ? sp.speculative_total_ms.toFixed(1) : "—"],
                ] as const
              ).map(([k, v]) => (
                <div className="card" key={k}>
                  <small>{k}</small>
                  <div className="metric">{v}</div>
                </div>
              ))}
            </div>
            <small>
              {sp && spAlt
                ? `${draftModel}→7B: ${sp.total_speedup.toFixed(2)}× (${sp.speculative_total_ms.toFixed(1)} ms) vs ${spAlt.draft_model}→7B: ${spAlt.total_speedup.toFixed(2)}× (${spAlt.speculative_total_ms.toFixed(1)} ms) · baseline 7B: ${sp.baseline_total_ms.toFixed(1)} ms · deterministic v3-calibrated`
                : "Deterministic v3-calibrated speculative decoding simulator"}
            </small>
          </div>
        </div>
      </section>
      <section className="panel">
        <div className="row">
          <h2>Unified Pareto Cluster &amp; Serving Planner</h2>
          <span
            className="tag"
            style={{
              background: cp
                ? cp.sla_met
                  ? "rgba(110, 212, 178, 0.18)"
                  : "rgba(251, 152, 146, 0.18)"
                : undefined,
              color: cp ? (cp.sla_met ? "#78e4c1" : "#fb9892") : undefined,
            }}
          >
            {cp ? (cp.sla_met ? "SLA PASS" : "SLA FAIL") : "Calculating"}
          </span>
        </div>
        {plan.error && <div className="error request-error" role="alert">
          <span>Serving plan unavailable: {plan.error}</span>
          <button type="button" onClick={plan.retry}>Retry serving plan</button>
        </div>}
        {!cp && !plan.error && <p className="muted" role="status">Calculating the unified serving plan…</p>}
        <div className="columns">
          <div>
            <Range
              label="TTFT SLA (ms)"
              v={ttftSlaMs}
              set={setTtftSlaMs}
              min={50}
              max={5000}
              step={50}
            />
            <Range
              label="TPOT SLA (ms)"
              v={tpotSlaMs}
              set={setTpotSlaMs}
              min={1}
              max={200}
              step={1}
            />
            <Range
              label="RL rollout fraction"
              v={rlRolloutFraction}
              set={setRlRolloutFraction}
              min={0}
              max={1}
              step={0.05}
            />
            {cp && (
              <div style={{ marginTop: 12 }}>
                <small>Recommended stack</small>
                <div className="kpis" style={{ marginTop: 6 }}>
                  {(
                    [
                      ["Precision", cp.recommended.precision.toUpperCase()],
                      ["KV cache", cp.recommended.kv_compression.toUpperCase()],
                      [
                        "Disaggregate",
                        cp.recommended.disaggregate ? "DistServe" : "Colocated",
                      ],
                      ["Draft model", cp.recommended.draft_model],
                    ] as const
                  ).map(([k, v]) => (
                    <div className="card" key={k}>
                      <small>{k}</small>
                      <div className="metric" style={{ fontSize: "1.1rem" }}>
                        {v}
                      </div>
                    </div>
                  ))}
                </div>
                <small>
                  {cp.sla_passing_count}/{cp.total_candidates_evaluated} configs
                  meet SLA · KL safe max d: {cp.kl_safe_max_d.toFixed(2)}
                </small>
              </div>
            )}
          </div>
          <div style={{ flex: 1.6 }}>
            <small>Pareto frontier (total ms vs tokens/sec vs KV GB/step)</small>
            {cp && (() => {
              const activePareto = selectedPareto
                ? cp.pareto_frontier.find((row) => paretoKey(row) === paretoKey(selectedPareto)) ?? null
                : null;
              const togglePareto = (candidate: PlanCandidate) => {
                setSelectedPareto((current) =>
                  current && paretoKey(current) === paretoKey(candidate) ? null : candidate
                );
              };
              const linkPrec = activePareto ? activePareto.precision : prec;
              const linkKv = activePareto ? activePareto.kv_compression : kv;
              const linkDis = activePareto ? activePareto.disaggregate : dis;
              const linkEagle = activePareto ? activePareto.draft_model !== "none" : eagle;
              return (
                <>
                  <ParetoScatterPlot
                    frontier={cp.pareto_frontier}
                    selected={activePareto}
                    onSelect={togglePareto}
                  />
                  {activePareto && (
                    <div className="row" style={{ marginTop: 6, gap: 8, alignItems: "center" }}>
                      <small style={{ color: "#efc98d" }}>
                        Selected Pareto policy: {activePareto.precision.toUpperCase()} · {activePareto.kv_compression.toUpperCase()} · {activePareto.disaggregate ? "DistServe" : "Colocated"} · draft {activePareto.draft_model} ({activePareto.sla_met ? "SLA PASS" : "SLA FAIL"})
                      </small>
                      <button type="button" onClick={() => setSelectedPareto(null)}>
                        Clear selection
                      </button>
                    </div>
                  )}
                  <div style={{ overflowX: "auto", marginTop: 6 }}>
                    <table
                      style={{
                        width: "100%",
                        borderCollapse: "collapse",
                        fontSize: "0.85rem",
                      }}
                    >
                      <thead>
                        <tr style={{ textAlign: "left", borderBottom: "1px solid #334252" }}>
                          <th style={{ padding: "6px 8px" }}>Prec</th>
                          <th style={{ padding: "6px 8px" }}>KV</th>
                          <th style={{ padding: "6px 8px" }}>Disagg</th>
                          <th style={{ padding: "6px 8px" }}>Draft</th>
                          <th style={{ padding: "6px 8px" }}>Total ms</th>
                          <th style={{ padding: "6px 8px" }}>Tok/s</th>
                          <th style={{ padding: "6px 8px" }}>KV GB</th>
                          <th style={{ padding: "6px 8px" }}>SLA</th>
                        </tr>
                      </thead>
                      <tbody>
                        {cp.pareto_frontier.map((row, idx) => {
                          const isSel = activePareto ? paretoKey(activePareto) === paretoKey(row) : false;
                          return (
                            <tr
                              key={`${paretoKey(row)}-${idx}`}
                              onClick={() => togglePareto(row)}
                              style={{
                                borderBottom: "1px solid #24303c",
                                background: isSel ? "rgba(239, 201, 141, 0.14)" : undefined,
                                cursor: "pointer",
                              }}
                            >
                              <td style={{ padding: "6px 8px" }}>
                                {row.precision.toUpperCase()}
                              </td>
                              <td style={{ padding: "6px 8px" }}>
                                {row.kv_compression.toUpperCase()}
                              </td>
                              <td style={{ padding: "6px 8px" }}>
                                {row.disaggregate ? "Yes" : "No"}
                              </td>
                              <td style={{ padding: "6px 8px" }}>{row.draft_model}</td>
                              <td style={{ padding: "6px 8px" }}>
                                {row.total_ms.toFixed(1)}
                              </td>
                              <td style={{ padding: "6px 8px" }}>
                                {row.tokens_per_sec.toFixed(1)}
                              </td>
                              <td style={{ padding: "6px 8px" }}>
                                {row.kv_gb_per_step.toFixed(2)}
                              </td>
                              <td style={{ padding: "6px 8px" }}>
                                {row.sla_met ? "PASS" : "FAIL"}
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                  <div style={{ marginTop: 14 }}>
                    <div className="row">
                      <small>Simulated RL rollout planning context (not an execution budget)</small>
                      <div className="row" style={{ gap: 8 }}>
                        <button
                          type="button"
                          onClick={() => {
                            const target = activePareto ?? cp.recommended;
                            window.dispatchEvent(
                              new CustomEvent("signal-desk:inspect-lineage", {
                                detail: {
                                  title: `Simulated Fabric Plan (${target.precision.toUpperCase()} · ${target.kv_compression.toUpperCase()})`,
                                  evidenceClass: "simulated_planning_only",
                                  payload: cp.agent_os_planning_context,
                                  chain: [
                                    {
                                      stage: "Workload & SLA Inputs",
                                      label: `Batch ${batch}, seq ${seq}, output ${outputTokens}, TTFT ≤ ${ttftSlaMs} ms, TPOT ≤ ${tpotSlaMs} ms`,
                                    },
                                    {
                                      stage: "Roofline & Speculative Model",
                                      label: `Precision ${target.precision.toUpperCase()}, KV ${target.kv_compression.toUpperCase()}, ${target.disaggregate ? "DistServe disaggregated" : "Colocated"}, draft ${target.draft_model}`,
                                    },
                                    {
                                      stage: "KL Guardrail",
                                      label: `KL safe max d = ${cp.kl_safe_max_d.toFixed(2)}, RL rollout fraction = ${rlRolloutFraction}`,
                                    },
                                    {
                                      stage: "Pareto Candidate",
                                      label: `${target.total_ms.toFixed(1)} ms total, ${target.tokens_per_sec.toFixed(1)} tok/s, ${target.kv_gb_per_step.toFixed(2)} GB/step`,
                                      status: target.sla_met ? "SLA PASS" : "SLA FAIL",
                                    },
                                    {
                                      stage: "AgentOS Planning Handoff",
                                      label: `blueprint=roofline-plan-review (precision=${linkPrec}, kv=${linkKv}, disaggregate=${linkDis}, eagle3=${linkEagle})`,
                                      href: `/agents?blueprint=roofline-plan-review&batch_size=${batch}&seq_len=${seq}&kv=${encodeURIComponent(linkKv)}&precision=${encodeURIComponent(linkPrec)}&disaggregate=${linkDis}&eagle3=${linkEagle}&output_tokens=${outputTokens}&ttft_sla_ms=${ttftSlaMs}&tpot_sla_ms=${tpotSlaMs}&rl_rollout_fraction=${rlRolloutFraction}&reward_noise=${noise}`,
                                      status: "non-enforceable",
                                    },
                                  ],
                                },
                              })
                            );
                          }}
                        >
                          Inspect lineage
                        </button>
                        <button
                          aria-label="Copy planning context"
                          onClick={() => void copyPlanningContext()}
                        >
                          {copiedBudget ? "Copied JSON" : "Copy planning context"}
                        </button>
                        <Link
                          className="action"
                          href={`/agents?blueprint=roofline-plan-review&batch_size=${batch}&seq_len=${seq}&kv=${encodeURIComponent(linkKv)}&precision=${encodeURIComponent(linkPrec)}&disaggregate=${linkDis}&eagle3=${linkEagle}&output_tokens=${outputTokens}&ttft_sla_ms=${ttftSlaMs}&tpot_sla_ms=${tpotSlaMs}&rl_rollout_fraction=${rlRolloutFraction}&reward_noise=${noise}`}
                        >
                          Review plan in AgentOS →
                        </Link>
                      </div>
                    </div>
                    <p className="muted" role="status" aria-live="polite">
                      {copiedBudget ? "Planning context copied to clipboard." : copyError}
                    </p>
                  </div>
                </>
              );
            })()}
            {cp && (
              <div style={{ marginTop: 6 }}>
                <pre
                  style={{
                    marginTop: 6,
                    padding: 10,
                    background: "#0f1720",
                    borderRadius: 6,
                    fontSize: "0.78rem",
                    overflowX: "auto",
                  }}
                >
                  {JSON.stringify(cp.agent_os_planning_context, null, 2)}
                </pre>
              </div>
            )}
          </div>
        </div>
      </section>
    </>
  );
}
