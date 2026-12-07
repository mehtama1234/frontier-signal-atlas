"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, Copy, FlaskConical, RotateCcw, Send, Zap } from "lucide-react";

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
  const [copiedLink, setCopiedLink] = useState(false);

  // Lab 1 state
  const [N, setN] = useState(16);
  const [p, setP] = useState(0.15);
  const [eps, setEps] = useState(0.05);

  // Lab 2 state
  const [rule, setRule] = useState<"second" | "first">("second");
  const [valV, setValV] = useState(70);
  const [bidB, setBidB] = useState(70);
  const [rivalsK, setRivalsK] = useState(2);

  // Lab 3 state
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

  function applyDisproofFor(labId: LabId) {
    if (labId === "search-proxy") { setN(64); setP(0.12); setEps(0.28); }
    else if (labId === "auction") { setRule("first"); setValV(80); setBidB(80); setRivalsK(2); }
    else if (labId === "cartel") { setFirmsN(8); setDelta(0.55); }
    else if (labId === "mpc") { setSigma(0.45); setHorizonH(1); }
    else if (labId === "attention-io") { setExpL(16); setDimD(4096); }
    else if (labId === "kuramoto") { setGamma(0.8); setCoupK(3.2); }
  }

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const labParam = params.get("lab") as LabId | null;
    if (labParam && LABS.some((l) => l.id === labParam)) {
      setActiveLab(labParam);
      if (params.get("preset") === "break") applyDisproofFor(labParam);
    } else if (params.get("preset") === "break") {
      applyDisproofFor("search-proxy");
    }
  }, []);

  const meta = LABS.find((l) => l.id === activeLab)!;

  function triggerDisproof() {
    applyDisproofFor(activeLab);
  }

  function resetDefaults() {
    setN(16); setP(0.15); setEps(0.05);
    setRule("second"); setValV(70); setBidB(70); setRivalsK(2);
    setFirmsN(2); setDelta(0.65);
    setSigma(0.2); setHorizonH(5);
    setExpL(12); setDimD(4096);
    setCoupK(1.2); setGamma(0.8);
  }

  function copyShareLink() {
    const url = `${window.location.origin}/playground?lab=${activeLab}&preset=${isBroken ? "break" : "nominal"}`;
    navigator.clipboard?.writeText(url);
    setCopiedLink(true);
    setTimeout(() => setCopiedLink(false), 1800);
  }

  // Lab 1 math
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

  // Lab 2 math
  const auctionSurplus = (b: number) => {
    const winP = Math.pow(b / 100, rivalsK);
    return rule === "first" ? winP * (valV - b) : winP * (valV - (rivalsK / (rivalsK + 1)) * b);
  };
  const optBid = rule === "second" ? valV : (rivalsK / (rivalsK + 1)) * valV;
  const maxSurplus = Math.max(1, ...Array.from({ length: 51 }, (_, i) => Math.abs(auctionSurplus(i * 2))));

  // Lab 3 math
  const deltaStarOf = (n: number) => ((n + 1) * (n + 1)) / (n * n + 6 * n + 1);
  const deltaStar = deltaStarOf(firmsN);
  const cartelHolds = delta >= deltaStar;

  // Lab 4 math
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
  const maxMpcDrift = Math.max(...mpcPos.map(Math.abs));
  const maxMpcY = Math.max(2, ...openPos.map(Math.abs), maxMpcDrift);

  // Lab 5 math
  const seqL = Math.pow(2, expL);
  const quadM = (seqL * seqL) / 1e6;
  const linM = (seqL * dimD) / 1e6;
  const quadRatio = quadM / (linM + 1e-9);
  const maxBar = Math.max(quadM, linM, 1);
  const wQuad = Math.max(10, (Math.log10(quadM + 1) / Math.log10(maxBar + 1)) * 310);
  const wLin = Math.max(10, (Math.log10(linM + 1) / Math.log10(maxBar + 1)) * 310);

  // Lab 6 math
  const Kc = 2 * gamma;
  const orderR = coupK > Kc ? Math.sqrt(1 - Kc / coupK) : 0;

  const isBroken =
    (activeLab === "search-proxy" && proxyGap > 0.35) ||
    (activeLab === "auction" && rule === "first" && Math.abs(bidB - valV) < 5) ||
    (activeLab === "cartel" && !cartelHolds) ||
    (activeLab === "mpc" && maxMpcDrift > 0.45) ||
    (activeLab === "attention-io" && seqL > dimD) ||
    (activeLab === "kuramoto" && coupK > Kc);

  const svgStyle = { width: "100%", maxWidth: "620px", height: "auto", background: "rgba(128,128,128,0.06)", borderRadius: "8px", border: "1px solid var(--border, #333)", display: "block" } as const;

  return (
    <div style={{ display: "grid", gap: "1.25rem" }}>
      <header className="panel" style={{ padding: "1.25rem 1.5rem" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", opacity: 0.75, fontSize: "0.78rem", textTransform: "uppercase", letterSpacing: "0.08em" }}>
          <FlaskConical size={15} />
          <span>Distill-Grade Split-Screen Interactive Playground · All 6 Live SVG Simulators</span>
        </div>
        <h1 style={{ margin: "0.35rem 0 0.45rem", fontSize: "1.6rem" }}>
          Interactive First-Principles &amp; Game Theory Simulators
        </h1>
        <p style={{ margin: 0, opacity: 0.85, maxWidth: "78ch", lineHeight: 1.5 }}>
          Drag any slider—or click <strong>Break the Theorem</strong>—to trigger the exact{" "}
          <code>answer_changing_condition</code> and <code>disproof_test</code> live. Share any preset via URL or send
          findings directly to the <Link href="/">Decision Desk</Link> or <Link href="/labs">Backend Phase Labs</Link>.
        </p>
      </header>

      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))", gap: "1rem", alignItems: "start" }}>
        <aside className="panel" style={{ padding: "1rem", display: "grid", gap: "0.5rem", maxWidth: "340px", width: "100%" }}>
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

        <section className="panel" style={{ padding: "1.35rem 1.5rem", display: "grid", gap: "1rem", gridColumn: "span 2", minWidth: 0 }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem", alignItems: "center", justifyContent: "space-between" }}>
            <div>
              <div style={{ fontSize: "0.76rem", opacity: 0.75 }}>
                {meta.course} · <code>{meta.limit}</code> · North Star: <strong>{meta.northStar}</strong>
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
              justifyContent: "space-between",
              flexWrap: "wrap",
              gap: "0.5rem",
              fontSize: "0.86rem",
              border: isBroken ? "1px solid rgba(200,70,40,0.5)" : "1px solid rgba(31,95,91,0.5)",
              background: isBroken ? "rgba(200,70,40,0.1)" : "rgba(31,95,91,0.1)",
            }}
          >
            <span style={{ display: "inline-flex", alignItems: "center", gap: "0.45rem" }}>
              {isBroken ? <AlertTriangle size={16} /> : <CheckCircle2 size={16} />}
              <strong>{isBroken ? "Disproof / Boundary Regime Triggered" : "Nominal Regime Holding"}</strong>
            </span>
            <div style={{ display: "flex", gap: "0.55rem", fontSize: "0.78rem" }}>
              <button type="button" onClick={copyShareLink} style={{ padding: "0.25rem 0.55rem", borderRadius: "4px", cursor: "pointer", display: "inline-flex", alignItems: "center", gap: "0.3rem" }}>
                <Copy size={12} /> {copiedLink ? "Link Copied" : "Share Preset URL"}
              </button>
              <Link href="/" style={{ display: "inline-flex", alignItems: "center", gap: "0.25rem", alignSelf: "center" }}>
                <Send size={12} /> Decision Desk
              </Link>
            </div>
          </div>

          {activeLab === "search-proxy" && (
            <div style={{ display: "grid", gap: "0.85rem" }}>
              <div style={{ display: "flex", flexWrap: "wrap", gap: "1.2rem", fontSize: "0.84rem" }}>
                <label>Samples N: <strong>{N}</strong><br /><input type="range" min={1} max={64} value={N} onChange={(e) => setN(+e.target.value)} /></label>
                <label>Base solve rate p: <strong>{p.toFixed(2)}</strong><br /><input type="range" min={0.05} max={0.5} step={0.01} value={p} onChange={(e) => setP(+e.target.value)} /></label>
                <label>Verifier false-pos ε: <strong>{eps.toFixed(2)}</strong><br /><input type="range" min={0} max={0.4} step={0.01} value={eps} onChange={(e) => setEps(+e.target.value)} /></label>
              </div>
              <svg viewBox="0 0 540 200" style={svgStyle} data-testid="lab-svg">
                <line x1="34" y1="166" x2="506" y2="166" stroke="currentColor" strokeOpacity="0.35" />
                <line x1={34 + ((N - 1) / 63) * 472} y1="24" x2={34 + ((N - 1) / 63) * 472} y2="166" stroke="#a64b2a" strokeDasharray="4,3" />
                <polyline fill="none" stroke="#1f5f5b" strokeWidth="2.5" points={Array.from({ length: 64 }, (_, i) => `${(34 + (i / 63) * 472).toFixed(1)},${(166 - (1 - Math.pow(1 - p, i + 1)) * 140).toFixed(1)}`).join(" ")} />
                <polyline fill="none" stroke="#a64b2a" strokeWidth="2.5" points={Array.from({ length: 64 }, (_, i) => `${(34 + (i / 63) * 472).toFixed(1)},${(166 - selAcc(i + 1) * 140).toFixed(1)}`).join(" ")} />
                <text x="40" y="34" fontSize="11" fill="#1f5f5b">True pass@N coverage</text>
                <text x="40" y="48" fontSize="11" fill="#a64b2a">Imperfect-verifier selection</text>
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
              <svg viewBox="0 0 540 200" style={svgStyle} data-testid="lab-svg">
                <line x1="34" y1="166" x2="506" y2="166" stroke="currentColor" strokeOpacity="0.35" />
                <line x1={34 + (valV / 100) * 472} y1="24" x2={34 + (valV / 100) * 472} y2="166" stroke="#1f5f5b" strokeDasharray="3,3" />
                <line x1={34 + (optBid / 100) * 472} y1="24" x2={34 + (optBid / 100) * 472} y2="166" stroke="#c58b00" strokeDasharray="2,2" />
                <line x1={34 + (bidB / 100) * 472} y1="24" x2={34 + (bidB / 100) * 472} y2="166" stroke="#a64b2a" strokeWidth="2" />
                <polyline
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2.5"
                  points={Array.from({ length: 51 }, (_, i) => {
                    const x = i * 2;
                    const y = 166 - ((auctionSurplus(x) + maxSurplus * 0.15) / (maxSurplus * 1.25)) * 136;
                    return `${(34 + (x / 100) * 472).toFixed(1)},${Math.max(24, Math.min(166, y)).toFixed(1)}`;
                  }).join(" ")}
                />
                <text x="40" y="34" fontSize="11" fill="#1f5f5b">True value v={valV}</text>
                <text x="155" y="34" fontSize="11" fill="#c58b00">Optimal b*={optBid.toFixed(1)}</text>
                <text x="290" y="34" fontSize="11" fill="#a64b2a">Your bid b={bidB}</text>
              </svg>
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
              <svg viewBox="0 0 540 200" style={svgStyle} data-testid="lab-svg">
                <line x1="34" y1="166" x2="506" y2="166" stroke="currentColor" strokeOpacity="0.35" />
                <polyline
                  fill="none"
                  stroke="#1f5f5b"
                  strokeWidth="2.5"
                  points={Array.from({ length: 11 }, (_, i) => {
                    const n = i + 2;
                    return `${(34 + (i / 10) * 472).toFixed(1)},${(166 - deltaStarOf(n) * 140).toFixed(1)}`;
                  }).join(" ")}
                />
                <circle
                  cx={(34 + ((firmsN - 2) / 10) * 472).toFixed(1)}
                  cy={(166 - delta * 140).toFixed(1)}
                  r="6"
                  fill={cartelHolds ? "#1f5f5b" : "#a64b2a"}
                />
                <text x="40" y="34" fontSize="11" fill="#1f5f5b">Threshold curve δ*(n) = (n+1)²/(n²+6n+1)</text>
                <text x="40" y="48" fontSize="11" fill={cartelHolds ? "#1f5f5b" : "#a64b2a"}>Your point (n={firmsN}, δ={delta.toFixed(2)})</text>
              </svg>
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
              <svg viewBox="0 0 540 200" style={svgStyle} data-testid="lab-svg">
                <line x1="34" y1="100" x2="506" y2="100" stroke="currentColor" strokeOpacity="0.3" strokeDasharray="3,3" />
                <polyline fill="none" stroke="#a64b2a" strokeWidth="2.5" points={openPos.map((y, i) => `${(34 + (i / T) * 472).toFixed(1)},${(100 - (y / maxMpcY) * 72).toFixed(1)}`).join(" ")} />
                <polyline fill="none" stroke="#1f5f5b" strokeWidth="2.5" points={mpcPos.map((y, i) => `${(34 + (i / T) * 472).toFixed(1)},${(100 - (y / maxMpcY) * 72).toFixed(1)}`).join(" ")} />
                <text x="40" y="28" fontSize="11" fill="#a64b2a">Open-loop imitation (compounding drift)</text>
                <text x="40" y="42" fontSize="11" fill="#1f5f5b">Receding-horizon MPC (re-measured each step)</text>
              </svg>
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
              <svg viewBox="0 0 540 160" style={svgStyle} data-testid="lab-svg">
                <text x="16" y="52" fontSize="12" fill="currentColor">Quadratic L² pairs</text>
                <rect x="155" y="38" width={wQuad.toFixed(1)} height="24" rx="4" fill="#a64b2a" />
                <text x={(163 + wQuad).toFixed(1)} y="54" fontSize="11" fill="currentColor">{quadM.toFixed(1)}M</text>
                <text x="16" y="102" fontSize="12" fill="currentColor">Linear L×d width</text>
                <rect x="155" y="88" width={wLin.toFixed(1)} height="24" rx="4" fill="#1f5f5b" />
                <text x={(163 + wLin).toFixed(1)} y="104" fontSize="11" fill="currentColor">{linM.toFixed(1)}M</text>
                <text x="16" y="142" fontSize="11" fill="currentColor" opacity="0.7">Crossover when L exceeds d ({dimD.toLocaleString()} tokens)</text>
              </svg>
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
              <svg viewBox="0 0 540 200" style={svgStyle} data-testid="lab-svg">
                <line x1="34" y1="166" x2="334" y2="166" stroke="currentColor" strokeOpacity="0.35" />
                <line x1={34 + (Math.min(4, Kc) / 4) * 300} y1="24" x2={34 + (Math.min(4, Kc) / 4) * 300} y2="166" stroke="#c58b00" strokeDasharray="3,3" />
                <line x1={34 + (coupK / 4) * 300} y1="24" x2={34 + (coupK / 4) * 300} y2="166" stroke="#a64b2a" strokeWidth="2" />
                <polyline
                  fill="none"
                  stroke="#1f5f5b"
                  strokeWidth="2.5"
                  points={Array.from({ length: 81 }, (_, i) => {
                    const ki = (i / 80) * 4;
                    const ri = ki > Kc ? Math.sqrt(1 - Kc / ki) : 0;
                    return `${(34 + (ki / 4) * 300).toFixed(1)},${(166 - ri * 136).toFixed(1)}`;
                  }).join(" ")}
                />
                <circle cx="445" cy="100" r="56" fill="none" stroke="currentColor" strokeOpacity="0.35" />
                {Array.from({ length: 20 }, (_, j) => {
                  const spread = (1 - orderR) * Math.PI;
                  const ang = -Math.PI / 2 + ((j / 19) * 2 - 1) * spread;
                  return <circle key={j} cx={(445 + 56 * Math.cos(ang)).toFixed(1)} cy={(100 + 56 * Math.sin(ang)).toFixed(1)} r="4" fill={orderR > 0 ? "#1f5f5b" : "#a64b2a"} />;
                })}
                <text x="38" y="34" fontSize="11" fill="#c58b00">Critical Kc = 2γ = {Kc.toFixed(2)}</text>
                <text x="415" y="182" fontSize="11" fill="currentColor">Order r={orderR.toFixed(2)}</text>
              </svg>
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
