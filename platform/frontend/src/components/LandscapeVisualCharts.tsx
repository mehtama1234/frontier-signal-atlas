"use client";

import React from "react";

export function LandscapeSlideVisual({ kind }: { kind: string }) {
  if (kind === "wipo_patents") return <WipoPatentChart />;
  if (kind === "capital_rotation") return <CapitalRotationChart />;
  if (kind === "whitespace_quadrant") return <WhitespaceQuadrantChart />;
  if (kind === "horizon_timeline") return <HorizonTimelineChart />;
  if (kind === "moat_matrix") return <MoatMatrixChart />;
  if (kind === "energy_sensing_scene") return <EnergySensingDiagram />;
  if (kind === "diligence_flow") return <DiligenceFlowChart />;
  return null;
}

function WipoPatentChart() {
  const rows = [
    { label: "2023 Total GenAI Patent Families", val: 14000, text: "~14,000", focus: false },
    { label: "2025 Total GenAI Patent Families", val: 37000, text: ">37,000", focus: true },
    { label: "2023 Text-Mode Patent Families", val: 3400, text: "3,400", focus: false },
    { label: "2025 Text-Mode Patent Families", val: 11800, text: "11,800", focus: false },
    { label: "2024–2025 Combined New Families", val: 56000, text: ">56,000", focus: true },
  ];
  return (
    <div style={{ background: "#fbf8f2", border: "1px solid #dccfba", borderRadius: "10px", padding: "16px" }}>
      <div style={{ fontSize: "11px", fontWeight: 700, color: "#9b4019", textTransform: "uppercase", letterSpacing: "0.06em" }}>
        Measured · WIPO SPARK Report (July 2026)
      </div>
      <div style={{ fontFamily: ""Source Serif 4", Georgia, serif", fontWeight: 700, fontSize: "15px", color: "#211a16", margin: "4px 0 12px" }}>
        Global GenAI Patent Families Nearly Tripled (2023 → 2025)
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
        {rows.map((r) => (
          <div key={r.label}>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: "12px", color: "#211a16", marginBottom: "3px" }}>
              <span>{r.label}</span>
              <strong>{r.text}</strong>
            </div>
            <div style={{ height: "10px", background: "#ece3d3", borderRadius: "999px", overflow: "hidden" }}>
              <div
                style={{
                  width: `${Math.max(6, (r.val / 56000) * 100)}%`,
                  height: "100%",
                  background: r.focus ? "#9b4019" : "#54493f",
                  borderRadius: "999px",
                }}
              />
            </div>
          </div>
        ))}
      </div>
      <div style={{ fontSize: "11px", color: "#6b5f54", marginTop: "10px" }}>
        Source: WIPO Patent Trends Update in GenAI (July 2026); ~18-month filing-to-publication lag.
      </div>
    </div>
  );
}

function CapitalRotationChart() {
  return (
    <div style={{ background: "#fbf8f2", border: "1px solid #dccfba", borderRadius: "10px", padding: "16px" }}>
      <div style={{ fontSize: "11px", fontWeight: 700, color: "#9b4019", textTransform: "uppercase", letterSpacing: "0.06em" }}>
        Measured · Crunchbase Global Venture Data (Dec 2026)
      </div>
      <div style={{ fontFamily: ""Source Serif 4", Georgia, serif", fontWeight: 700, fontSize: "15px", color: "#211a16", margin: "4px 0 14px" }}>
        Foundational AI Funding (Ex Top 2 Labs): $29B → $97B
      </div>
      <svg viewBox="0 0 460 180" style={{ width: "100%", height: "auto", display: "block" }} role="img" aria-label="2025 vs 2026 AI funding bar chart">
        <rect x="20" y="24" width="120" height="36" rx="6" fill="#54493f" />
        <text x="150" y="47" fontSize="13" fontWeight="700" fill="#211a16">$29B (2025)</text>
        <rect x="20" y="80" width="380" height="36" rx="6" fill="#9b4019" />
        <text x="32" y="103" fontSize="13" fontWeight="700" fill="#fbf8f2">$97B (2026 · +234% YoY)</text>
        <text x="20" y="148" fontSize="11.5" fill="#54493f">Physical AI (robotics, drones, aerospace): &gt;100% YoY growth</text>
        <text x="20" y="168" fontSize="11.5" fill="#54493f">AI infrastructure, semiconductors &amp; energy: &gt;100% YoY growth</text>
      </svg>
    </div>
  );
}

function WhitespaceQuadrantChart() {
  return (
    <svg viewBox="0 0 640 340" role="img" aria-label="2x2 Startup Whitespace Quadrant Map" style={{ width: "100%", height: "auto", display: "block", borderRadius: "10px", background: "#fbf8f2", border: "1px solid #dccfba" }}>
      <rect x="330" y="28" width="286" height="132" rx="6" fill="#9b4019" fillOpacity="0.11" stroke="#9b4019" strokeWidth="1.4" strokeDasharray="5 4" />
      <text x="473" y="47" textAnchor="middle" fontSize="11" fontWeight="700" fill="#9b4019">UNCLAIMED WHITESPACE (HIGH MOAT · LOW CROWDING)</text>
      <line x1="64" y1="168" x2="616" y2="168" stroke="#b9a98f" strokeWidth="1.2" />
      <line x1="330" y1="24" x2="330" y2="304" stroke="#b9a98f" strokeWidth="1.2" />
      <text x="330" y="328" textAnchor="middle" fontSize="11" fontWeight="700" fill="#211a16">Thin Wrapper ← Hard Wall Solved → Deep Technical Moat</text>
      <text x="20" y="168" textAnchor="middle" fontSize="11" fontWeight="700" fill="#211a16" transform="rotate(-90 20 168)">Crowded → Unclaimed</text>
      <text x="195" y="192" textAnchor="middle" fontSize="10.5" fill="#6b5f54">CROWDED COMMODITIES</text>
      <circle cx="128" cy="224" r="6" fill="#b9a98f" /><text x="140" y="228" fontSize="11.5" fill="#54493f">Generic Chat Wrappers</text>
      <circle cx="152" cy="252" r="6" fill="#b9a98f" /><text x="164" y="256" fontSize="11.5" fill="#54493f">Basic Prompt Filters</text>
      <circle cx="136" cy="280" r="6" fill="#b9a98f" /><text x="148" y="284" fontSize="11.5" fill="#54493f">Raw GPU Rental &amp; Autocomplete</text>
      <circle cx="382" cy="74" r="7" fill="#9b4019" /><text x="394" y="78" fontSize="11.5" fontWeight="700" fill="#211a16">Domain Pass-Fail Checkers</text>
      <circle cx="496" cy="96" r="7" fill="#9b4019" /><text x="508" y="100" fontSize="11.5" fontWeight="700" fill="#211a16">Memory Routers</text>
      <circle cx="372" cy="116" r="7" fill="#9b4019" /><text x="384" y="120" fontSize="11.5" fontWeight="700" fill="#211a16">Change-Authority Maps</text>
      <circle cx="486" cy="138" r="7" fill="#9b4019" /><text x="498" y="142" fontSize="11.5" fontWeight="700" fill="#211a16">Tool Locks &amp; Audits</text>
      <circle cx="376" cy="148" r="7" fill="#9b4019" /><text x="388" y="152" fontSize="11.5" fontWeight="700" fill="#211a16">Contact-Safe Robots</text>
      <circle cx="458" cy="64" r="7" fill="#211a16" /><text x="470" y="68" fontSize="11.5" fontWeight="700" fill="#211a16">Failed-Run Lab Loops</text>
    </svg>
  );
}

function HorizonTimelineChart() {
  const cols = [
    { head: "2026–2027 · Now", accent: false, items: ["4-bit serving & split prompt/word routing", "Exact pass-fail checks & locked tool badges", "Soft-spring robots & symmetry bio models"] },
    { head: "2028–2029 · Next Wall", accent: true, items: ["Grid power, cooling & inter-chip wire limits", "Multi-agent handoffs & tamper-proof specs", "Rare physical contact & wet-lab throughput"] },
    { head: "2030–2031 · Mature Stack", accent: false, items: ["Smart power-grid AI routing per watt & task", "Checked software OS & signed audit logs", "Closed-loop labs trained on real failures"] },
  ];
  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: "8px", background: "#fbf8f2", border: "1px solid #dccfba", borderRadius: "10px", padding: "12px" }}>
      {cols.map((c) => (
        <div key={c.head} style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
          <div style={{ padding: "6px 8px", borderRadius: "6px", textAlign: "center", fontWeight: 700, fontSize: "12px", fontFamily: ""Source Serif 4", Georgia, serif", background: c.accent ? "#f6e9dc" : "#ece3d3", color: c.accent ? "#9b4019" : "#211a16", border: `1px solid ${c.accent ? "#9b4019" : "#dccfba"}` }}>
            {c.head}
          </div>
          {c.items.map((it) => (
            <div key={it} style={{ padding: "8px", borderRadius: "6px", background: "#f4ede1", border: `1px solid ${c.accent ? "#9b4019" : "#dccfba"}`, fontSize: "11.5px", lineHeight: 1.4, color: "#211a16" }}>
              {it}
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}

function MoatMatrixChart() {
  const rows = [
    { name: "Verification & Reasoning", scores: ["Primary", "Low", "Primary", "Support"] },
    { name: "Memory, Silicon & Energy", scores: ["Support", "Primary", "Low", "Primary"] },
    { name: "Checked Software Factories", scores: ["Primary", "Low", "Support", "Support"] },
    { name: "Agent Safety & Tool Locks", scores: ["Primary", "Low", "Support", "Support"] },
    { name: "Physical AI & Sensing", scores: ["Support", "Primary", "Primary", "Primary"] },
    { name: "Autonomous Science & Bio", scores: ["Support", "Support", "Primary", "Primary"] },
  ];
  return (
    <div style={{ background: "#fbf8f2", border: "1px solid #dccfba", borderRadius: "10px", padding: "12px", overflowX: "auto" }}>
      <div style={{ fontSize: "11px", fontWeight: 700, color: "#9b4019", textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: "8px" }}>
        Defensibility &amp; Patent / IP Scorecard
      </div>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "11.5px", color: "#211a16" }}>
        <thead>
          <tr style={{ borderBottom: "1px solid #dccfba", color: "#6b5f54" }}>
            <th style={{ textAlign: "left", padding: "5px 4px" }}>Startup Arena</th>
            <th style={{ padding: "5px 4px" }}>Checker</th>
            <th style={{ padding: "5px 4px" }}>Hardware</th>
            <th style={{ padding: "5px 4px" }}>Fail Data</th>
            <th style={{ padding: "5px 4px" }}>Patent/IP</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.name} style={{ borderBottom: "1px solid #ece3d3" }}>
              <td style={{ padding: "6px 4px", fontWeight: 700 }}>{r.name}</td>
              {r.scores.map((s, idx) => (
                <td key={idx} style={{ textAlign: "center", padding: "6px 4px" }}>
                  <span style={{ padding: "2px 7px", borderRadius: "999px", fontSize: "10.5px", fontWeight: 700, background: s === "Primary" ? "#f6e9dc" : s === "Support" ? "#ece3d3" : "#ece3d3", color: s === "Primary" ? "#9b4019" : "#211a16" }}>
                    {s}
                  </span>
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function EnergySensingDiagram() {
  return (
    <svg viewBox="0 0 580 260" role="img" aria-label="Energy, Sensing, and Closed-Loop Verification Flow" style={{ width: "100%", height: "auto", display: "block", borderRadius: "10px", background: "#fbf8f2", border: "1px solid #dccfba" }}>
      <text x="20" y="28" fontSize="10.5" fontWeight="700" fill="#9b4019">CROSS-DOMAIN CONVERGENCE · 2027–2031</text>
      <text x="20" y="48" fontSize="14" fontWeight="700" fill="#211a16" fontFamily=""Source Serif 4", Georgia, serif">Power &amp; Silicon → Live Sensors → Verified Field &amp; Lab Loop</text>
      <rect x="20" y="76" width="155" height="120" rx="8" fill="#f4ede1" stroke="#b9a98f" strokeWidth="1.2" />
      <text x="97" y="106" textAnchor="middle" fontSize="12" fontWeight="700" fill="#211a16">A. Power &amp; Silicon</text>
      <text x="97" y="128" textAnchor="middle" fontSize="11" fill="#54493f">Grid watts, cooling,</text>
      <text x="97" y="146" textAnchor="middle" fontSize="11" fill="#54493f">4-bit memory wires</text>
      <line x1="175" y1="136" x2="210" y2="136" stroke="#211a16" strokeWidth="1.8" />
      <rect x="212" y="76" width="156" height="120" rx="8" fill="#9b4019" fillOpacity="0.14" stroke="#9b4019" strokeWidth="1.8" />
      <text x="290" y="106" textAnchor="middle" fontSize="12" fontWeight="700" fill="#9b4019">1. Live Sensors (Focus)</text>
      <text x="290" y="128" textAnchor="middle" fontSize="11" fill="#211a16">3D cameras, tactile,</text>
      <text x="290" y="146" textAnchor="middle" fontSize="11" fill="#211a16">neural &amp; bio assays</text>
      <line x1="368" y1="136" x2="403" y2="136" stroke="#211a16" strokeWidth="1.8" />
      <rect x="405" y="76" width="155" height="120" rx="8" fill="#f4ede1" stroke="#54493f" strokeWidth="1.4" />
      <text x="482" y="106" textAnchor="middle" fontSize="12" fontWeight="700" fill="#211a16">B. Closed-Loop Check</text>
      <text x="482" y="128" textAnchor="middle" fontSize="11" fill="#54493f">Logs both pass &amp; fail</text>
      <text x="482" y="146" textAnchor="middle" fontSize="11" fill="#54493f">runs into training data</text>
      <path d="M 482 196 L 482 228 L 97 228 L 97 196" fill="none" stroke="#b9a98f" strokeWidth="1.3" strokeDasharray="5 4" />
      <text x="290" y="246" textAnchor="middle" fontSize="10.5" fill="#6b5f54">Feedback loop: real-world failures become hard-to-copy training records</text>
    </svg>
  );
}

function DiligenceFlowChart() {
  const steps = [
    { n: "1", title: "Name the Hard Wall", desc: "Which limit does it fix? Missing facts, memory speed, or bad rules?", focus: false },
    { n: "2", title: "Ask for a Pass-Fail Checker", desc: "Can a clear rule grade the answer, or does a human have to guess?", focus: true },
    { n: "3", title: "Check How It Survives Smarter Base Models", desc: "Does it get better or get wiped out when a bigger model ships?", focus: false },
    { n: "4", title: "Check the Failure Log", desc: "Does the product save real failed runs that nobody else has?", focus: true },
    { n: "5", title: "Check the Tool Lock & Cost", desc: "Can it run under a hard stop rule and a clear dollar-per-task cap?", focus: false },
  ];
  return (
    <div style={{ background: "#fbf8f2", border: "1px solid #dccfba", borderRadius: "10px", padding: "14px" }}>
      <div style={{ fontSize: "11px", fontWeight: 700, color: "#9b4019", textTransform: "uppercase", letterSpacing: "0.06em" }}>
        5-Step Buyer &amp; Investor Check
      </div>
      <div style={{ fontFamily: ""Source Serif 4", Georgia, serif", fontWeight: 700, fontSize: "15px", color: "#211a16", margin: "4px 0 10px" }}>
        How to Test Any AI Company in 5 Minutes
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: "7px" }}>
        {steps.map((s) => (
          <div
            key={s.n}
            style={{
              display: "flex",
              gap: "10px",
              alignItems: "center",
              padding: "7px 10px",
              borderRadius: "8px",
              background: s.focus ? "#f6e9dc" : "#f4ede1",
              border: `1px solid ${s.focus ? "#9b4019" : "#dccfba"}`,
            }}
          >
            <span
              style={{
                width: "24px",
                height: "24px",
                borderRadius: "999px",
                display: "inline-flex",
                alignItems: "center",
                justifyContent: "center",
                fontWeight: 700,
                fontSize: "12px",
                flexShrink: 0,
                background: s.focus ? "#9b4019" : "#54493f",
                color: "#fbf8f2",
              }}
            >
              {s.n}
            </span>
            <div>
              <div style={{ fontSize: "12px", fontWeight: 700, color: "#211a16" }}>{s.title}</div>
              <div style={{ fontSize: "11px", color: "#54493f" }}>{s.desc}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
