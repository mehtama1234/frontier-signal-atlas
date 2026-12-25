"use client";
import { useState } from "react";
import { useData, words } from "../../lib/api";
import { FabricGpuBoard } from "../../components/boards/FabricGpuBoard";
import { KLPlot, Range, RooflinePlot } from "../../components/fabric/FabricCharts";
import { ParetoClusterPlanner } from "../../components/fabric/ParetoClusterPlanner";
import {
  DRAFT_MODEL_OPTIONS,
  FABRIC_DEFAULTS,
  KV_CACHE_OPTIONS,
  PRECISION_OPTIONS,
  buildClusterPlanPayload,
  buildKlGuardPayload,
  buildRooflinePayload,
  buildSpeculativePayload,
  formatSpeculativeComparison,
  getComparisonDraftModel,
  type ClusterPlan,
  type Curve,
  type DraftModel,
  type PlanCandidate,
  type Roof,
  type SpecSim,
} from "../../components/fabric/fabricHelpers";

export default function Fabric() {
  const [batch, A] = useState<number>(FABRIC_DEFAULTS.batch),
    [seq, S] = useState<number>(FABRIC_DEFAULTS.seq),
    [kv, K] = useState<string>(FABRIC_DEFAULTS.kv),
    [prec, P] = useState<string>(FABRIC_DEFAULTS.prec),
    [dis, D] = useState<boolean>(FABRIC_DEFAULTS.dis),
    [eagle, E] = useState<boolean>(FABRIC_DEFAULTS.eagle),
    [beta, B] = useState<number>(FABRIC_DEFAULTS.beta),
    [distance, T] = useState<number>(FABRIC_DEFAULTS.distance),
    [noise, N] = useState<number>(FABRIC_DEFAULTS.noise),
    [draftModel, setDraftModel] = useState<DraftModel>(FABRIC_DEFAULTS.draftModel),
    [draftK, setDraftK] = useState<number>(FABRIC_DEFAULTS.draftK),
    [acceptanceRate, setAcceptanceRate] = useState<number>(FABRIC_DEFAULTS.acceptanceRate),
    [promptTokens, setPromptTokens] = useState<number>(FABRIC_DEFAULTS.promptTokens),
    [outputTokens, setOutputTokens] = useState<number>(FABRIC_DEFAULTS.outputTokens),
    [kvPrefixShare, setKvPrefixShare] = useState<number>(FABRIC_DEFAULTS.kvPrefixShare),
    [ttftSlaMs, setTtftSlaMs] = useState<number>(FABRIC_DEFAULTS.ttftSlaMs),
    [tpotSlaMs, setTpotSlaMs] = useState<number>(FABRIC_DEFAULTS.tpotSlaMs),
    [rlRolloutFraction, setRlRolloutFraction] = useState<number>(
      FABRIC_DEFAULTS.rlRolloutFraction
    ),
    [selectedPareto, setSelectedPareto] = useState<PlanCandidate | null>(null),
    [copiedBudget, setCopiedBudget] = useState(false),
    [copyError, setCopyError] = useState("");

  const roof = useData<Roof>(
      "/fabric/roofline/simulate",
      buildRooflinePayload({ batch, seq, kv, prec, dis, eagle })
    ),
    curve = useData<Curve>(
      "/fabric/rl/kl-guard",
      buildKlGuardPayload({ beta, distance, noise })
    ),
    spec = useData<SpecSim>(
      "/fabric/speculative/simulate",
      buildSpeculativePayload({
        draftModel,
        draftK,
        acceptanceRate,
        promptTokens,
        outputTokens,
        kvPrefixShare,
      })
    ),
    specAlt = useData<SpecSim>(
      "/fabric/speculative/simulate",
      buildSpeculativePayload({
        draftModel: getComparisonDraftModel(draftModel),
        draftK,
        acceptanceRate,
        promptTokens,
        outputTokens,
        kvPrefixShare,
      })
    ),
    plan = useData<ClusterPlan>(
      "/fabric/plan",
      buildClusterPlanPayload({
        seq,
        batch,
        outputTokens,
        ttftSlaMs,
        tpotSlaMs,
        rlRolloutFraction,
        noise,
      })
    );

  const r = roof.data;
  const sp = spec.data;
  const spAlt = specAlt.data;
  const cp = plan.data;

  async function copyPlanningContext() {
    setCopiedBudget(false);
    setCopyError("");
    if (!cp) return;
    try {
      if (!navigator.clipboard?.writeText)
        throw new Error("Clipboard access is unavailable.");
      await navigator.clipboard.writeText(
        JSON.stringify(cp.agent_os_planning_context, null, 2)
      );
      setCopiedBudget(true);
    } catch {
      setCopyError(
        "Clipboard access is unavailable. Select and copy the planning JSON shown below."
      );
    }
  }

  return (
    <>
      <div className="eyebrow">FabricOS</div>
      <h1>Running a trained model &amp; rollout fabric</h1>
      <p className="intro">
        Explore memory traffic, speculative verification and reward
        over-optimization.
      </p>
      <div className="columns">
        <section className="panel">
          <h2>Model-running policy</h2>
          <Range label="Batch size" v={batch} set={A} min={1} max={1024} />
          <Range
            label="Context length"
            v={seq}
            set={S}
            min={16}
            max={32768}
            step={16}
          />
          {(
            [
              ["KV cache", KV_CACHE_OPTIONS, kv, K],
              ["Precision", PRECISION_OPTIONS, prec, P],
            ] as const
          ).map(([label, opts, value, set], i) => (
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
          ))}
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
            <h2>Word-by-word writing hardware speed ceiling</h2>
            <span className="tag">{words(r?.regime || "Calculating")}</span>
          </div>
          {r && <RooflinePlot r={r} />}
          {roof.error && (
            <div className="error request-error" role="alert">
              <span>Word-by-word writing hardware speed ceiling unavailable: {roof.error}</span>
              <button type="button" onClick={roof.retry}>
                Retry hardware speed ceiling
              </button>
            </div>
          )}
          {!r && !roof.error && (
            <p className="muted" role="status">
              Calculating hardware speed ceiling…
            </p>
          )}
          <small>
            70B model · 989 TFLOP/s · 3.35 TB/s · idealized wait time estimates
          </small>
        </section>
      </div>
      <div className="kpis">
        {(
          [
            ["TTFT (ms)", r?.ttft_ms],
            ["TPOT (ms)", r?.tpot_ms],
            ["Word pieces / sec", r?.tokens_per_sec],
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
        {curve.error && (
          <div className="error request-error" role="alert">
            <span>KL guard simulation unavailable: {curve.error}</span>
            <button type="button" onClick={curve.retry}>
              Retry KL guard simulation
            </button>
          </div>
        )}
        {!curve.data && !curve.error && (
          <p className="muted" role="status">
            Calculating KL guard simulation…
          </p>
        )}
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
        {spec.error && (
          <div className="error request-error" role="alert">
            <span>Selected draft simulation unavailable: {spec.error}</span>
            <button type="button" onClick={spec.retry}>
              Retry selected draft simulation
            </button>
          </div>
        )}
        {specAlt.error && (
          <div className="error request-error" role="alert">
            <span>
              Comparison draft simulation unavailable: {specAlt.error}
            </span>
            <button type="button" onClick={specAlt.retry}>
              Retry comparison draft simulation
            </button>
          </div>
        )}
        {!sp && !spec.error && (
          <p className="muted" role="status">
            Calculating selected draft simulation…
          </p>
        )}
        {!spAlt && !specAlt.error && (
          <p className="muted" role="status">
            Calculating comparison draft simulation…
          </p>
        )}
        <div className="columns">
          <div>
            <div className="pills">
              <small>Draft model</small>
              {DRAFT_MODEL_OPTIONS.map((m) => (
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
              label="Prompt word pieces"
              v={promptTokens}
              set={setPromptTokens}
              min={64}
              max={8192}
              step={64}
            />
            <Range
              label="Output word pieces"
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
                  [
                    "Word-by-word writing speedup",
                    sp ? `${sp.decode_speedup.toFixed(2)}×` : "—",
                  ],
                  [
                    "Total speedup",
                    sp ? `${sp.total_speedup.toFixed(2)}×` : "—",
                  ],
                  [
                    "Expected word pieces / step",
                    sp ? sp.expected_tokens_per_step.toFixed(2) : "—",
                  ],
                  [
                    "Total (ms)",
                    sp ? sp.speculative_total_ms.toFixed(1) : "—",
                  ],
                ] as const
              ).map(([k, v]) => (
                <div className="card" key={k}>
                  <small>{k}</small>
                  <div className="metric">{v}</div>
                </div>
              ))}
            </div>
            <small>{formatSpeculativeComparison(draftModel, sp, spAlt)}</small>
          </div>
        </div>
      </section>
      <ParetoClusterPlanner
        plan={cp}
        error={plan.error}
        onRetry={plan.retry}
        batch={batch}
        seq={seq}
        kv={kv}
        prec={prec}
        dis={dis}
        eagle={eagle}
        outputTokens={outputTokens}
        noise={noise}
        ttftSlaMs={ttftSlaMs}
        setTtftSlaMs={setTtftSlaMs}
        tpotSlaMs={tpotSlaMs}
        setTpotSlaMs={setTpotSlaMs}
        rlRolloutFraction={rlRolloutFraction}
        setRlRolloutFraction={setRlRolloutFraction}
        selectedPareto={selectedPareto}
        setSelectedPareto={setSelectedPareto}
        copiedBudget={copiedBudget}
        copyError={copyError}
        onCopyPlanningContext={copyPlanningContext}
      />
    </>
  );
}
