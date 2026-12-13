"use client";

import React, { useState } from "react";
import { ArrowDown, HelpCircle, ShieldAlert } from "lucide-react";

export interface WhyLadderProps {
  fundamentalLimit: string;
  whatChanged: string;
  whyItHelps: string;
  whyThatMatters: string;
  simplePicture: string;
  disproofTest: string;
}

export function WhyLadderExplorer({
  fundamentalLimit,
  whatChanged,
  whyItHelps,
  whyThatMatters,
  simplePicture,
  disproofTest,
}: WhyLadderProps) {
  const [revealedCount, setRevealedCount] = useState<number>(5);

  const rungs = [
    {
      step: 1,
      question: "Why start here — what actually changed?",
      label: "Exact Design Change",
      body: whatChanged,
      tone: "#60a5fa",
    },
    {
      step: 2,
      question: "Why does that change help?",
      label: "Direct Causal Mechanism",
      body: whyItHelps,
      tone: "#2dd4bf",
    },
    {
      step: 3,
      question: `Why does that matter at the limit (${fundamentalLimit.replaceAll("_", " ")})?`,
      label: "Fundamental Limit Removed or Tightened",
      body: whyThatMatters,
      tone: "#a78bfa",
    },
    {
      step: 4,
      question: "How can I picture this in everyday life?",
      label: "Concrete Physical Picture",
      body: simplePicture,
      tone: "#f59e0b",
    },
    {
      step: 5,
      question: "How could someone prove this explanation wrong?",
      label: "Observable Disproof Test",
      body: disproofTest,
      tone: "#f87171",
    },
  ];

  return (
    <section
      className="sd-why-ladder"
      aria-label="5-Rung Why-Ladder"
      style={{ display: "grid", gap: "10px" }}
    >
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: "8px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "6px", fontSize: "12px", textTransform: "uppercase", letterSpacing: "0.08em", fontWeight: 700, opacity: 0.85 }}>
          <HelpCircle size={14} />
          <span>5-Rung Why-Ladder · Ask &ldquo;Why?&rdquo; Until Physics or Information Stops You</span>
        </div>
        <div style={{ display: "flex", gap: "6px" }}>
          <button
            type="button"
            className="sd-board-chip"
            aria-pressed={revealedCount < 5}
            onClick={() => setRevealedCount((c) => (c >= 5 ? 1 : Math.min(5, c + 1)))}
          >
            {revealedCount >= 5 ? "Step through 1-by-1" : `Ask Why (${revealedCount}/5) →`}
          </button>
          {revealedCount < 5 && (
            <button type="button" className="sd-board-chip" onClick={() => setRevealedCount(5)}>
              Reveal all 5
            </button>
          )}
        </div>
      </div>

      <div style={{ display: "grid", gap: "6px" }}>
        {rungs.slice(0, revealedCount).map((rung, idx) => (
          <React.Fragment key={rung.step}>
            <div
              className="sd-why-rung"
              style={{
                borderLeft: `3px solid ${rung.tone}`,
                padding: "10px 14px",
                borderRadius: "8px",
                background: "rgba(255, 255, 255, 0.03)",
                borderTop: "1px solid rgba(255, 255, 255, 0.08)",
                borderRight: "1px solid rgba(255, 255, 255, 0.08)",
                borderBottom: "1px solid rgba(255, 255, 255, 0.08)",
                display: "grid",
                gap: "4px",
              }}
            >
              <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: "6px", alignItems: "baseline" }}>
                <span style={{ fontSize: "12px", fontWeight: 700, color: rung.tone }}>
                  Rung {rung.step} · {rung.question}
                </span>
                <span style={{ fontSize: "11px", opacity: 0.68, fontFamily: "var(--font-mono, monospace)" }}>
                  {rung.label}
                </span>
              </div>
              <p style={{ margin: 0, fontSize: "14px", lineHeight: 1.58 }}>
                {rung.step === 5 && <ShieldAlert size={13} style={{ display: "inline", marginRight: "6px", color: rung.tone }} />}
                {rung.body}
              </p>
            </div>
            {idx < revealedCount - 1 && (
              <div style={{ display: "flex", alignItems: "center", gap: "6px", paddingLeft: "14px", fontSize: "11px", opacity: 0.6 }}>
                <ArrowDown size={12} />
                <span>Why?</span>
              </div>
            )}
          </React.Fragment>
        ))}
      </div>
    </section>
  );
}
