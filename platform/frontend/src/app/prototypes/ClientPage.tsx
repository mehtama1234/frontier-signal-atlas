"use client";

import { useMemo, useState } from "react";
import { Terminal, ShieldCheck, Cpu, CheckCircle2, Copy } from "lucide-react";
import { Iso25DIllustration } from "../../components/Iso25DIllustration";
import { Badge, BoundaryNote, OpeningBand, XrLimitBoard } from "../../components/signal-desk-ui/StudioPrimitives";
import { EvSealedBoard } from "../../components/signal-desk-ui/EvSealedBoard";

export interface PrototypeRecord {
  prototype_id: string;
  north_star: string;
  bet_slug: string;
  fundamental_limit: string;
  cli_command: string;
  status: string;
  takeaway: string;
  receipt_sha256: string;
}

export interface PrototypePayload {
  prototype_count: number;
  passed: number;
  north_stars_covered: string[];
  review_status: string;
  claims_allowed: boolean;
  prototypes: PrototypeRecord[];
}

const NS_TO_PILLAR: Record<string, string> = {
  "atlas-os": "information-convexity-causality-and-quorum-ops",
  "fabric-os": "memory-bandwidth-serving-and-hardware-codesign",
  "agent-os": "ai-native-software-factories-and-vericoding",
  "world-action-os": "world-models-and-embodied-physical-control",
  "autonomous-science-os": "geometry-invariants-and-scientific-discovery",
};

export default function PrototypesClientPage({ payload }: { payload: PrototypePayload }) {
  const [filterNs, setFilterNs] = useState<string>("all");
  const [copiedId, setCopiedId] = useState<string>("");

  // Live Interactive FabricOS Roofline Sandbox state
  const [paramsB, setParamsB] = useState<number>(70);
  const [bytesPerParam, setBytesPerParam] = useState<number>(0.5);
  const [batchSize, setBatchSize] = useState<number>(16);
  const [specAlpha, setSpecAlpha] = useState<number>(0.78);

  const roofline = useMemo(() => {
    const gpuBwTbS = 3.35;
    const gpuTflops = 989;
    const weightGb = paramsB * bytesPerParam;
    const kvPerReqGb = (8192 * 320) / (1024 * 1024);
    const bytesMoved = (weightGb + batchSize * kvPerReqGb) * 1e9;
    const flops = 2 * paramsB * 1e9 * batchSize;
    const memMs = (bytesMoved / (gpuBwTbS * 1e12)) * 1000;
    const cmpMs = (flops / (gpuTflops * 1e12)) * 1000;
    const stepMs = Math.max(memMs, cmpMs);
    const tokS = (batchSize / stepMs) * 1000;
    const expTok = specAlpha < 0.99 ? (1 - Math.pow(specAlpha, 5)) / (1 - specAlpha) : 5;
    const specGain = expTok / (1 + 0.12 * 4);
    return {
      weightGb: weightGb.toFixed(1),
      stepMs: stepMs.toFixed(2),
      tokS: tokS.toFixed(0),
      regime: memMs >= cmpMs ? "memory_bound" : "compute_bound",
      specGain: specGain.toFixed(2),
    };
  }, [paramsB, bytesPerParam, batchSize, specAlpha]);

  const filtered = useMemo(
    () =>
      filterNs === "all"
        ? payload.prototypes
        : payload.prototypes.filter((p) => p.north_star === filterNs),
    [payload.prototypes, filterNs]
  );

  const copyCli = (id: string, cmd: string) => {
    navigator.clipboard?.writeText(cmd).catch(() => {});
    setCopiedId(id);
    setTimeout(() => setCopiedId(""), 1500);
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
      <OpeningBand
        kicker={`Executable Collision Bet Reference Tools · ${payload.passed}/${payload.prototype_count} PASS · ${payload.north_stars_covered.length}/5 North Stars`}
        title="Platform OS Reference Prototypes & Interactive Sandbox"
        dek="Every Platform OS North Star ships with a real, runnable Python CLI tool verified by pytest and sealed with deterministic SHA-256 execution receipts. Test the FabricOS Roofline planner live below or run any CLI locally in under one second."
      />

      <BoundaryNote>
        <strong>Zero-GPU Local Verification:</strong> Run <code>python3 prototypes/run_all_prototypes.py</code> and{" "}
        <code>pytest platform/backend/tests/test_prototypes.py</code> locally. All drafts remain at{" "}
        <code>claims_allowed: false</code> until Human Meaning Review.
      </BoundaryNote>

      <section className="panel" style={{ padding: "18px 20px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "8px", marginBottom: "10px" }}>
          <Cpu size={17} />
          <strong>Live Browser Sandbox: FabricOS Roofline &amp; Speculative Serving Planner</strong>
          <Badge kind="limit">{roofline.regime}</Badge>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))", gap: "12px", marginBottom: "14px" }}>
          <label style={{ fontSize: "12.5px", display: "flex", flexDirection: "column", gap: "4px" }}>
            <span>Model Size: <strong>{paramsB}B params</strong></span>
            <input type="range" min={7} max={405} step={1} value={paramsB} onChange={(e) => setParamsB(Number(e.target.value))} />
          </label>
          <label style={{ fontSize: "12.5px", display: "flex", flexDirection: "column", gap: "4px" }}>
            <span>Precision: <strong>{bytesPerParam === 0.5 ? "INT4 (0.5B)" : bytesPerParam === 1 ? "FP8 (1B)" : "FP16 (2B)"}</strong></span>
            <select value={bytesPerParam} onChange={(e) => setBytesPerParam(Number(e.target.value))} style={{ padding: "5px 8px", borderRadius: "6px" }}>
              <option value={0.5}>INT4 (0.5 bytes/param)</option>
              <option value={1.0}>FP8 (1.0 bytes/param)</option>
              <option value={2.0}>FP16 (2.0 bytes/param)</option>
            </select>
          </label>
          <label style={{ fontSize: "12.5px", display: "flex", flexDirection: "column", gap: "4px" }}>
            <span>Concurrent Batch: <strong>{batchSize} users</strong></span>
            <input type="range" min={1} max={64} step={1} value={batchSize} onChange={(e) => setBatchSize(Number(e.target.value))} />
          </label>
          <label style={{ fontSize: "12.5px", display: "flex", flexDirection: "column", gap: "4px" }}>
            <span>Speculative Accept Rate: <strong>{Math.round(specAlpha * 100)}%</strong></span>
            <input type="range" min={0.3} max={0.95} step={0.01} value={specAlpha} onChange={(e) => setSpecAlpha(Number(e.target.value))} />
          </label>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: "10px" }}>
          <div className="panel" style={{ padding: "10px 12px" }}><div className="eyebrow">Weights</div><strong>{roofline.weightGb} GB</strong></div>
          <div className="panel" style={{ padding: "10px 12px" }}><div className="eyebrow">Decode Latency</div><strong>{roofline.stepMs} ms/tok</strong></div>
          <div className="panel" style={{ padding: "10px 12px" }}><div className="eyebrow">Throughput</div><strong>{roofline.tokS} tok/s</strong></div>
          <div className="panel" style={{ padding: "10px 12px" }}><div className="eyebrow">Speculative Gain</div><strong>{roofline.specGain}x</strong></div>
        </div>
      </section>

      <section style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
        <button type="button" className={filterNs === "all" ? "btn primary" : "btn"} onClick={() => setFilterNs("all")}>
          All North Stars ({payload.prototypes.length})
        </button>
        {payload.north_stars_covered.map((ns) => (
          <button key={ns} type="button" className={filterNs === ns ? "btn primary" : "btn"} onClick={() => setFilterNs(ns)}>
            {ns}
          </button>
        ))}
      </section>

      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(330px, 1fr))", gap: "14px" }}>
        {filtered.map((p) => (
          <article key={p.prototype_id} className="panel" style={{ padding: "16px 18px", display: "flex", flexDirection: "column", gap: "10px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "6px" }}>
              <Badge kind="status">{p.north_star}</Badge>
              <span style={{ display: "inline-flex", alignItems: "center", gap: "4px", fontSize: "12px", color: "#5eead4", fontWeight: 700 }}>
                <CheckCircle2 size={14} /> {p.status}
              </span>
            </div>
            <h3 style={{ margin: 0, fontSize: "16px" }}>{p.prototype_id.replace(/_/g, " ")}</h3>
            <p className="muted" style={{ margin: 0, fontSize: "13px", lineHeight: 1.5 }}>{p.takeaway}</p>
            <Iso25DIllustration mode="pillar" topicKey={NS_TO_PILLAR[p.north_star] ?? "verifiable-reasoning-and-data-flywheels"} />
            <div style={{ display: "flex", alignItems: "center", gap: "6px", background: "#0d1320", padding: "8px 10px", borderRadius: "6px", fontFamily: "ui-monospace,monospace", fontSize: "12px", color: "#7dd3fc" }}>
              <Terminal size={13} />
              <code style={{ flex: 1, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{p.cli_command}</code>
              <button type="button" className="btn" style={{ padding: "3px 7px", fontSize: "11px" }} onClick={() => copyCli(p.prototype_id, p.cli_command)}>
                <Copy size={12} /> {copiedId === p.prototype_id ? "Copied" : "Copy"}
              </button>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: "11.5px", fontFamily: "ui-monospace,monospace", color: "var(--muted)" }}>
              <span><ShieldCheck size={12} style={{ verticalAlign: "-2px" }} /> {p.fundamental_limit}</span>
              <span>sha256: {p.receipt_sha256}</span>
            </div>
          </article>
        ))}
      </section>

      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(290px, 1fr))", gap: "12px" }}>
        <XrLimitBoard />
        <EvSealedBoard />
      </section>
    </div>
  );
}
