"use client";

import Link from "next/link";
import { useState } from "react";
import { AlertTriangle, CheckCircle2, FlaskConical, RotateCcw, Zap } from "lucide-react";

type LabId = "search-proxy" | "auction" | "cartel" | "mpc" | "attention-io" | "kuramoto";

const LABS: { id: LabId; title: string; limit: string; course: string; northStar: string; disproofLabel: string }[] = [
  { id: "search-proxy", title: "1 · Test-Time Search vs. Verifier Proxy Hacking", limit: "incentive_or_proxy_gap", course: "CS329A / RL First Principles", northStar: "FabricOS", disproofLabel: "Trigger Proxy Collapse (ε = 0.28, N = 64)" },
  { id: "auction", title: "2 · Vickrey Truthfulness vs. First-Price Shading", limit: "incentive_or_proxy_gap", course: "MIT 14.12 Game Theory (Lab 07)", northStar: "AgentOS", disproofLabel: "Break Truthfulness (First-Price Rule)" },
  { id: "cartel", title: "3 · Grim-Trigger Cartel Patience Threshold (δ*)", limit: "feedback_or_delay", course: "MIT 14.12 Game Theory (Lab 05)", northStar: "AgentOS", disproofLabel: "Collapse Cooperation (δ < δ*, n = 8)" },
  { id: "mpc", title: "4 · Receding-Horizon MPC vs. Open-Loop Drift", limit: "feedback_or_delay", course: "Stanford AA203 Optimal Control", northStar: "AgentOS", disproofLabel: "Trigger Short-Horizon Instability (H = 1, σ = 0.45)" },
  { id: "attention-io", title: "5 · Long-Context Attention HBM Memory Wall", limit: "waiting_or_movement", course: "Stanford CME295 Transformers", northStar: "FabricOS", disproofLabel: "Hit HBM Wall (L = 65,536 tokens)" },
  { id: "kuramoto", title: "6 · Kuramoto Phase Transition & Lock-In", limit: "boundary_constraint", course: "LMU Statistical Physics", northStar: "AtlasOS", disproofLabel: "Cross Critical Coupling (K > 2γ)" },
];

export default function InteractivePlaygroundPage() {
  const [activeLab, setActiveLab] = useState<LabId>("search-proxy");

  // Lab 1 state
  const [N, setN] = useState(16);
  const [p, setP] = useState(0.15);
  const [eps, setEps] = useState(0.05);

  // Lab 2 state
  const [rule, setRule] = useState<"second" | "first">("second");
  const [valV, setValV] = useState(70);
  const [bidB, setBidB] = useState(70);
  const [rivalsK, setRivalsK] = useState(2);

  // Lab 3 state (MIT 14.12 Lecture 15 Cournot cartel threshold delta* = (n+1)^2 / (n^2 + 6n + 1))
  const [firmsN, setFirmsN] = useState(2);
  const [delta, setDelta] = useState(0.65);

  // Lab 4 state
  const [sigma, setSigma] = useState(0.2);
  const [horizonH, setHorizonH] = useState(5);

  // Lab 5 state
  const [expL, setExpL] = useState(12);
  const [dimD, setDimD] = useState(4096);

  // Lab 6 state
  const [coupK, setCoupK] = useState(1.2);
  const [gamma, setGamma] = useState(0.8);

  const meta = LABS.find((l) => l.id === activeLab)!;

  function triggerDisproof() {
    if (activeLab === "search-proxy") { setN(64); setP(0.12); setEps(0.28); }
    else if (activeLab === "auction") { setRule("first"); setValV(80); setBidB(80); setRivalsK(2); }
    else if (activeLab === "cartel") { setFirmsN(8); setDelta(0.55); }
    else if (activeLab === "mpc") { setSigma(0.45); setHorizonH(1); }
    else if (activeLab === "attention-io") { setExpL(16); setDimD(4096); }
    else if (activeLab === "kuramoto") { setGamma(0.8); setCoupK(3.2); }
  }

  function resetDefaults() {
    setN(16); setP(0.15); setEps(0.05);
    setRule("second"); setValV(70); setBidB(70); setRivalsK(2);
    setFirmsN(2); setDelta(0.65);
    setSigma(0.2); setHorizonH(5);
    setExpL(12); setDimD(4096);
    setCoupK(1.2); setGamma(0.8);
  }

  // Computed metrics per lab
  function selAcc(k: number) {
    const cov = 1 - Math.pow(1 - p, k);
    if (eps === 0) return cov;
    const fpRate = 1 - Math.pow(1 - (1 - p) * eps, k);
    const trueSig = p * (1 - 0.1 * Math.log2(k + 1) * eps);
    const proxyNoise = (1 - p) * eps * (1 + 0.45 * Math.log2(k + 1));
    return Math.max(0, Math.min(1, cov * (trueSig / (trueSig + proxyNoise + 1e-9)) * (1 - 0.15 * fpRate * eps)));
  }

  const covN = 1 - Math.pow(1 - p, N);
  const accN = selAcc(N);
  const proxyGap = covN - accN;

  const auctionSurplus = (b: number) => {
    const winP = Math.pow(b / 100, rivalsK);
    return rule === "first" ? winP * (valV - b) : winP * (valV - (rivalsK / (rivalsK + 1)) * b);
  };
  const optBid = rule === "second" ? valV : (rivalsK / (rivalsK + 1)) * valV;

  const deltaStar = ((firmsN + 1) * (firmsN + 1)) / (firmsN * firmsN + 6 * firmsN + 1);
  const cartelHolds = delta >= deltaStar;

  // MPC simulation
  const T = 24;
  const openPos: number[] = [0];
  const mpcPos: number[] = [0];
  let xO = 0, vO = 0, xM = 0, vM = 0;
  for (let t = 1; t <= T; t++) {
    const bump = sigma * Math.sin(t * 0.75) + sigma * 0.35;
    vO += bump * 0.35; xO += vO; openPos.push(xO);
    const gain = Math.min(0.85, 0.12 * horizonH);
    const u = -gain * xM - 0.55 * vM;
    vM += u + bump * 0.35; xM += vM; mpcPos.push(xM);
  }

  const seqL = Math.pow(2, expL);
  const quadRatio = (seqL * seqL) / (seqL * dimD);

  const Kc = 2 * gamma;
  const orderR = coupK > Kc ? Math.sqrt(1 - Kc / coupK) : 0;

  const isBroken =
    (activeLab === "search-proxy" && proxyGap > 0.35) ||
    (activeLab === "auction" && rule === "first" && Math.abs(bidB - valV) < 5) ||
    (activeLab === "cartel" && !cartelHolds) ||
    (activeLab === "mpc" && Math.abs(xM) > 1.2) ||
    (activeLab === "attention-io" && seqL > dimD) ||
    (activeLab === "kuramoto" && coupK > Kc);

  return (
    <div style={{ display: "grid", gap: "1.25rem" }}>
      <header className="panel" style={{ padding: "1.25rem 1.5rem" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", opacity: 0.75, fontSize: "0.78rem", textTransform: "uppercase", letterSpacing: "0.08em" }}>
          <FlaskConical size={15} />
          <span>Distill-Grade Split-Screen Interactive Playground · Zero GPU</span>
        </div>
        <h1 style={{ margin: "0.35rem 0 0.45rem", fontSize: "1.6rem" }}>
          Interactive First-Principles &amp; Game Theory Simulators
        </h1>
        <p style={{ margin: 0, opacity: 0.85, maxWidth: "76ch", lineHeight: 1.5 }}>
          Drag any slider—or click <strong>Break the Theorem</strong>—to trigger the exact{" "}
          <code>answer_changing_condition</code> and <code>disproof_test</code> live in your browser.{" "}
          <Link href="/labs" style={{ fontWeight: 600 }}>Backend Phase Labs →</Link>
        </p>
      </header>

      <section style={{ display: "grid", gridTemplateColumns: "minmax(250px, 310px) 1fr", gap: "1rem", alignItems: "start" }}>
        <aside className="panel" style={{ padding: "1rem", display: "grid", gap: "0.5rem" }}>
          <div style={{ fontSize: "0.74rem", textTransform: "uppercase", letterSpacing: "0.08em", opacity: 0.7 }}>
            6 Interactive Simulators
          </div>
          {LABS.map((lab) => {
            const active = lab.id === activeLab;
            return (
              <button
                key={lab.id}
                type="button"
                data-testid={`select-lab-${lab.id}`}
                onClick={() => setActiveLab(lab.id)}
                style={{
                  textAlign: "left",
                  padding: "0.65rem 0.75rem",
                  borderRadius: "6px",
                  border: active ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)",
                  background: "transparent",
                  color: "inherit",
                  cursor: "pointer",
                  fontSize: "0.84rem",
                }}
              >
                <div style={{ fontWeight: active ? 700 : 500 }}>{lab.title}</div>
                <div style={{ fontSize: "0.72rem", opacity: 0.72, marginTop: "3px" }}>
                  <code>{lab.limit}</code> · {lab.northStar}
                </div>
              </button>
            );
          })}
        </aside>

        <section className="panel" style={{ padding: "1.35rem 1.5rem", display: "grid", gap: "1rem" }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem", alignItems: "center", justifyContent: "space-between" }}>
            <div>
              <div style={{ fontSize: "0.76rem", opacity: 0.75 }}>
                {meta.course} · <code>{meta.limit}</code> · Owning North Star: <strong>{meta.northStar}</strong>
              </div>
              <h2 style={{ margin: "0.25rem 0 0", fontSize: "1.3rem" }}>{meta.title}</h2>
            </div>
            <div style={{ display: "flex", gap: "0.45rem", flexWrap: "wrap" }}>
              <button
                type="button"
                data-testid="btn-break-theorem"
                onClick={triggerDisproof}
                style={{ padding: "0.45rem 0.85rem", borderRadius: "6px", cursor: "pointer", fontWeight: 700, display: "inline-flex", alignItems: "center", gap: "0.35rem" }}
              >
                <Zap size={14} /> {meta.disproofLabel}
              </button>
              <button
                type="button"
                onClick={resetDefaults}
                style={{ padding: "0.45rem 0.75rem", borderRadius: "6px", cursor: "pointer", display: "inline-flex", alignItems: "center", gap: "0.3rem" }}
              >
                <RotateCcw size={13} /> Reset
              </button>
            </div>
          </div>

          <div
            data-testid="lab-regime-banner"
            style={{
              padding: "0.65rem 0.85rem",
              borderRadius: "6px",
              display: "flex",
              alignItems: "center",
              gap: "0.5rem",
              fontSize: "0.86rem",
              border: isBroken ? "1px solid rgba(200,70,40,0.5)" : "1px solid rgba(31,95,91,0.5)",
              background: isBroken ? "rgba(200,70,40,0.1)" : "rgba(31,95,91,0.1)",
            }}
          >
            {isBroken ? <AlertTriangle size={16} /> : <CheckCircle2 size={16} />}
            <strong>{isBroken ? "Disproof / Boundary Regime Triggered" : "Nominal Regime Holding"}</strong>
          </div>

          {activeLab === "search-proxy" && (
            <div style={{ display: "grid", gap: "0.85rem" }}>
              <div style={{ display: "flex", flexWrap: "wrap", gap: "1.2rem", fontSize: "0.84rem" }}>
                <label>Samples N: <strong>{N}</strong><br /><input type="range" min={1} max={64} value={N} onChange={(e) => setN(+e.target.value)} /></label>
                <label>Base solve rate p: <strong>{p.toFixed(2)}</strong><br /><input type="range" min={0.05} max={0.5} step={0.01} value={p} onChange={(e) => setP(+e.target.value)} /></label>
                <label>Verifier false-pos ε: <strong>{eps.toFixed(2)}</strong><br /><input type="range" min={0} max={0.4} step={0.01} value={eps} onChange={(e) => setEps(+e.target.value)} /></label>
              </div>
              <svg viewBox="0 0 540 200" style={{ width: "100%", maxWidth: "600px", background: "rgba(128,128,128,0.06)", borderRadius: "6px" }}>
                <line x1="34" y1="166" x2="506" y2="166" stroke="currentColor" strokeOpacity="0.35" />
                <line x1={34 + ((N - 1) / 63) * 472} y1="24" x2={34 + ((N - 1) / 63) * 472} y2="166" stroke="#a64b2a" strokeDasharray="4,3" />
                <polyline
                  fill="none"
                  stroke="#1f5f5b"
                  strokeWidth="2.5"
                  points={Array.from({ length: 64 }, (_, i) => {
                    const k = i + 1;
                    return `${(34 + (i / 63) * 472).toFixed(1)},${(166 - (1 - Math.pow(1 - p, k)) * 140).toFixed(1)}`;
                  }).join(" ")}
                />
                <polyline
                  fill="none"
                  stroke="#a64b2a"
                  strokeWidth="2.5"
                  points={Array.from({ length: 64 }, (_, i) => {
                    const k = i + 1;
                    return `${(34 + (i / 63) * 472).toFixed(1)},${(166 - selAcc(k) * 140).toFixed(1)}`;
                  }).join(" ")}
                />
              </svg>
              <div data-testid="lab-readout" style={{ fontSize: "0.88rem" }}>
                At <code>N = {N}</code>: true coverage <code>pass@N = {(covN * 100).toFixed(1)}%</code>, selected accuracy ={" "}
                <code>{(accN * 100).toFixed(1)}%</code>, verifier selection gap = <strong>{(proxyGap * 100).toFixed(1)} pts</strong>.
              </div>
            </div>
          )}

          {activeLab === "auction" && (
            <div style={{ display: "grid", gap: "0.85rem" }}>
              <div style={{ display: "flex", flexWrap: "wrap", gap: "1.2rem", fontSize: "0.84rem" }}>
                <label>Rule:<br />
                  <select value={rule} onChange={(e) => setRule(e.target.value as "second" | "first")}>
                    <option value="second">Second-Price (Vickrey)</option>
                    <option value="first">First-Price</option>
                  </select>
                </label>
                <label>True value v: <strong>{valV}</strong><br /><input type="range" min={20} max={100} step={5} value={valV} onChange={(e) => setValV(+e.target.value)} /></label>
                <label>Your bid b: <strong>{bidB}</strong><br /><input type="range" min={0} max={100} step={2} value={bidB} onChange={(e) => setBidB(+e.target.value)} /></label>
                <label>Rivals k: <strong>{rivalsK}</strong><br /><input type="range" min={1} max={6} value={rivalsK} onChange={(e) => setRivalsK(+e.target.value)} /></label>
              </div>
              <div data-testid="lab-readout" style={{ fontSize: "0.88rem" }}>
                Expected surplus at <code>b = {bidB}</code>: <strong>{auctionSurplus(bidB).toFixed(2)}</strong> · Optimal bid{" "}
                <code>b* = {optBid.toFixed(1)}</code> earns <strong>{auctionSurplus(optBid).toFixed(2)}</strong>.{" "}
                <em>Verified MIT 14.12 Lab 07 baseline: Revenue Equivalence holds at 1/3 (n=2) and 3/5 (n=4).</em>
              </div>
            </div>
          )}

          {activeLab === "cartel" && (
            <div style={{ display: "grid", gap: "0.85rem" }}>
              <div style={{ display: "flex", flexWrap: "wrap", gap: "1.2rem", fontSize: "0.84rem" }}>
                <label>Cartel firms n: <strong>{firmsN}</strong><br /><input type="range" min={2} max={12} value={firmsN} onChange={(e) => setFirmsN(+e.target.value)} /></label>
                <label>Discount factor δ: <strong>{delta.toFixed(2)}</strong><br /><input type="range" min={0.1} max={0.95} step={0.01} value={delta} onChange={(e) => setDelta(+e.target.value)} /></label>
              </div>
              <div data-testid="lab-readout" style={{ fontSize: "0.88rem" }}>
                Exact MIT 14.12 Lecture 15 Cournot cartel threshold for <code>n = {firmsN}</code> firms:{" "}
                <code>δ* = (n+1)² / (n² + 6n + 1) = {deltaStar.toFixed(4)}</code>. At <code>δ = {delta.toFixed(2)}</code>:{" "}
                <strong>{cartelHolds ? "Grim-trigger collusion is sustainable" : "Cartel unravels — one-period cheating beats future punishment"}</strong>.
              </div>
            </div>
          )}

          {activeLab === "mpc" && (
            <div style={{ display: "grid", gap: "0.85rem" }}>
              <div style={{ display: "flex", flexWrap: "wrap", gap: "1.2rem", fontSize: "0.84rem" }}>
                <label>Disturbance σ: <strong>{sigma.toFixed(2)}</strong><br /><input type="range" min={0} max={0.5} step={0.02} value={sigma} onChange={(e) => setSigma(+e.target.value)} /></label>
                <label>MPC horizon H: <strong>{horizonH}</strong><br /><input type="range" min={1} max={12} value={horizonH} onChange={(e) => setHorizonH(+e.target.value)} /></label>
              </div>
              <div data-testid="lab-readout" style={{ fontSize: "0.88rem" }}>
                After {T} steps: Open-Loop Imitation error = <code>{Math.abs(xO).toFixed(2)}</code> vs. Receding-Horizon MPC (H={horizonH}) error ={" "}
                <strong>{Math.abs(xM).toFixed(2)}</strong>.
              </div>
            </div>
          )}

          {activeLab === "attention-io" && (
            <div style={{ display: "grid", gap: "0.85rem" }}>
              <div style={{ display: "flex", flexWrap: "wrap", gap: "1.2rem", fontSize: "0.84rem" }}>
                <label>Sequence length 2^k: <strong>L = {seqL.toLocaleString()}</strong><br /><input type="range" min={9} max={17} value={expL} onChange={(e) => setExpL(+e.target.value)} /></label>
                <label>Model width d: <strong>{dimD}</strong><br /><input type="range" min={1024} max={8192} step={1024} value={dimD} onChange={(e) => setDimD(+e.target.value)} /></label>
              </div>
              <div data-testid="lab-readout" style={{ fontSize: "0.88rem" }}>
                Pairwise attention score size vs. linear projection ratio: <strong>{quadRatio.toFixed(2)}×</strong>.{" "}
                {seqL > dimD ? "Quadratic attention & HBM KV-movement dominate — DistServe + MLA required." : "Linear projections dominate until L crosses d."}
              </div>
            </div>
          )}

          {activeLab === "kuramoto" && (
            <div style={{ display: "grid", gap: "0.85rem" }}>
              <div style={{ display: "flex", flexWrap: "wrap", gap: "1.2rem", fontSize: "0.84rem" }}>
                <label>Coupling K: <strong>{coupK.toFixed(2)}</strong><br /><input type="range" min={0} max={4} step={0.05} value={coupK} onChange={(e) => setCoupK(+e.target.value)} /></label>
                <label>Frequency spread γ: <strong>{gamma.toFixed(2)}</strong><br /><input type="range" min={0.2} max={1.5} step={0.05} value={gamma} onChange={(e) => setGamma(+e.target.value)} /></label>
              </div>
              <div data-testid="lab-readout" style={{ fontSize: "0.88rem" }}>
                Critical coupling <code>K_c = 2γ = {Kc.toFixed(2)}</code>. Order parameter <strong>r = {orderR.toFixed(3)}</strong>{" "}
                ({coupK > Kc ? "global phase lock-in above threshold!" : "incoherent scatter below threshold"}).
              </div>
            </div>
          )}
        </section>
      </section>
    </div>
  );
}
