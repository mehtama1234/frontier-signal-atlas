"use client";

import React from "react";

interface ConceptMechanismDiagramProps {
  limit: string;
  title: string;
  everydayWords: string[];
  flipCondition: string;
  editorialCream?: boolean;
}

const LIMIT_META: Record<
  string,
  { label: string; color: string; caption: string }
> = {
  information: {
    label: "INFORMATION LIMIT",
    color: "#2a9d8f",
    caption: "Signal must survive noise and compression before a decision is made.",
  },
  waiting_or_movement: {
    label: "WAITING OR MOVEMENT LIMIT",
    color: "#d97706",
    caption: "Moving data across memory or queues costs more time than raw math.",
  },
  feedback_or_delay: {
    label: "FEEDBACK OR DELAY LIMIT",
    color: "#e76f51",
    caption: "Late correction lets small errors compound into drift or collapse.",
  },
  sample_support: {
    label: "SAMPLE SUPPORT LIMIT",
    color: "#3b82f6",
    caption: "Few observations leave wide uncertainty outside tested regions.",
  },
  boundary_constraint: {
    label: "BOUNDARY CONSTRAINT",
    color: "#8b5cf6",
    caption: "Hard physical, geometric, or budget walls cap what any rule can reach.",
  },
  incentive_or_proxy_gap: {
    label: "INCENTIVE OR PROXY GAP",
    color: "#a64b2a",
    caption: "When the score diverges from the real goal, pushing harder breaks the goal.",
  },
};

export default function ConceptMechanismDiagram({
  limit,
  title,
  everydayWords,
  flipCondition,
  editorialCream = false,
}: ConceptMechanismDiagramProps) {
  const meta = LIMIT_META[limit] ?? {
    label: limit.replaceAll("_", " ").toUpperCase(),
    color: "#2a9d8f",
    caption: "First-principles causal mechanism.",
  };

  const bg = editorialCream ? "#f4eee4" : "rgba(17, 25, 35, 0.72)";
  const fg = editorialCream ? "#261e1a" : "#e6edf5";
  const muted = editorialCream ? "#6b5d52" : "#93a3b5";
  const stroke = editorialCream ? "#cfc2b0" : "#2b3b4e";

  return (
    <figure
      data-testid="concept-mechanism-diagram"
      style={{
        margin: 0,
        padding: "0.85rem 1rem",
        borderRadius: "10px",
        border: `1px solid ${stroke}`,
        background: bg,
        display: "grid",
        gap: "0.5rem",
      }}
    >
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "0.4rem",
          fontFamily: "ui-monospace, Consolas, monospace",
          fontSize: "0.72rem",
          letterSpacing: "0.06em",
          color: muted,
        }}
      >
        <span style={{ color: meta.color, fontWeight: 700 }}>
          FIG. · {meta.label}
        </span>
        <span>{title.slice(0, 56)}</span>
      </div>

      <svg
        viewBox="0 0 680 164"
        role="img"
        aria-label={`First-principles visual diagram for ${title}`}
        style={{ width: "100%", height: "auto", display: "block" }}
      >
        <defs>
          <marker
            id="arrow-mech"
            viewBox="0 0 10 10"
            refX="8"
            refY="5"
            markerWidth="6"
            markerHeight="6"
            orient="auto-start-reverse"
          >
            <path d="M 0 1 L 10 5 L 0 9 z" fill={meta.color} />
          </marker>
        </defs>

        {/* Left box: Everyday Words / Inputs */}
        <rect x="14" y="20" width="168" height="118" rx="8" fill="none" stroke={stroke} strokeWidth="1.4" />
        <text x="26" y="40" fontSize="10" fontWeight="700" fill={muted} fontFamily="monospace">
          EVERYDAY BUILDING BLOCKS
        </text>
        {everydayWords.slice(0, 4).map((w, i) => (
          <g key={w} transform={`translate(26, ${54 + i * 20})`}>
            <circle cx="4" cy="-3" r="3" fill={meta.color} />
            <text x="14" y="0" fontSize="11.5" fill={fg} fontFamily="sans-serif">
              {w.slice(0, 20)}
            </text>
          </g>
        ))}

        {/* Arrow into center mechanism */}
        <line x1="186" y1="79" x2="226" y2="79" stroke={meta.color} strokeWidth="2" markerEnd="url(#arrow-mech)" />

        {/* Center custom illustration per fundamental limit */}
        <rect x="232" y="14" width="216" height="130" rx="10" fill="none" stroke={meta.color} strokeWidth="1.6" strokeDasharray="4 3" />
        <text x="340" y="33" textAnchor="middle" fontSize="9.5" fontWeight="700" fill={meta.color} fontFamily="monospace">
          CAUSAL MECHANISM
        </text>

        {limit === "incentive_or_proxy_gap" && (
          <g>
            {/* True goal curve vs Proxy curve diverging */}
            <line x1="254" y1="126" x2="428" y2="126" stroke={stroke} strokeWidth="1.2" />
            <line x1="254" y1="48" x2="254" y2="126" stroke={stroke} strokeWidth="1.2" />
            <path d="M 258 118 Q 330 56 422 50" fill="none" stroke="#2a9d8f" strokeWidth="2.4" />
            <path d="M 258 118 Q 320 68 355 82 T 422 114" fill="none" stroke="#a64b2a" strokeWidth="2.4" />
            <line x1="340" y1="48" x2="340" y2="126" stroke={meta.color} strokeWidth="1.2" strokeDasharray="3 3" />
            <text x="262" y="60" fontSize="9.5" fill="#2a9d8f" fontFamily="monospace">Test score</text>
            <text x="346" y="106" fontSize="9.5" fill="#a64b2a" fontFamily="monospace">Real goal</text>
          </g>
        )}

        {limit === "feedback_or_delay" && (
          <g>
            {/* Closed feedback loop with delay block */}
            <rect x="252" y="54" width="66" height="32" rx="6" fill="none" stroke={fg} strokeWidth="1.4" />
            <text x="285" y="74" textAnchor="middle" fontSize="10" fill={fg} fontFamily="sans-serif">Action</text>
            <rect x="358" y="54" width="70" height="32" rx="6" fill="none" stroke={meta.color} strokeWidth="1.6" />
            <text x="393" y="74" textAnchor="middle" fontSize="10" fill={meta.color} fontFamily="sans-serif">Wait / Lag</text>
            <line x1="318" y1="70" x2="354" y2="70" stroke={meta.color} strokeWidth="1.8" markerEnd="url(#arrow-mech)" />
            <path d="M 393 86 L 393 116 L 285 116 L 285 90" fill="none" stroke={meta.color} strokeWidth="1.8" markerEnd="url(#arrow-mech)" />
            <text x="340" y="131" textAnchor="middle" fontSize="9.5" fill={muted} fontFamily="monospace">Late news → drift</text>
          </g>
        )}

        {limit === "waiting_or_movement" && (
          <g>
            {/* Wide memory tank -> narrow wire -> fast math */}
            <rect x="248" y="52" width="54" height="58" rx="5" fill="none" stroke={fg} strokeWidth="1.4" />
            <text x="275" y="84" textAnchor="middle" fontSize="9.5" fill={fg} fontFamily="monospace">Memory</text>
            <path d="M 302 68 L 330 76 L 358 76 L 374 68 M 302 94 L 330 86 L 358 86 L 374 94" fill="none" stroke={meta.color} strokeWidth="2" />
            <text x="344" y="64" textAnchor="middle" fontSize="9" fill={meta.color} fontFamily="monospace">Narrow wire</text>
            <rect x="374" y="52" width="58" height="58" rx="5" fill="none" stroke="#2a9d8f" strokeWidth="1.4" />
            <text x="403" y="84" textAnchor="middle" fontSize="9.5" fill="#2a9d8f" fontFamily="monospace">Math</text>
            <text x="340" y="128" textAnchor="middle" fontSize="9.5" fill={muted} fontFamily="monospace">Moving data takes longest</text>
          </g>
        )}

        {limit === "information" && (
          <g>
            {/* Signal wave through noisy channel */}
            <path d="M 248 84 Q 262 54 276 84 T 304 84" fill="none" stroke="#2a9d8f" strokeWidth="2.2" />
            <rect x="316" y="54" width="48" height="58" rx="6" fill="none" stroke={meta.color} strokeWidth="1.5" />
            <text x="340" y="80" textAnchor="middle" fontSize="9.5" fill={meta.color} fontFamily="monospace">Squeeze</text>
            <text x="340" y="94" textAnchor="middle" fontSize="8.5" fill={muted} fontFamily="monospace">+ Noise</text>
            <path d="M 374 84 Q 388 64 402 84 T 430 84" fill="none" stroke={fg} strokeWidth="2" strokeDasharray="3 2" />
            <text x="340" y="128" textAnchor="middle" fontSize="9.5" fill={muted} fontFamily="monospace">Lost details stay lost</text>
          </g>
        )}

        {limit === "sample_support" && (
          <g>
            {/* Dense dots on left, wide confidence cone on right */}
            <path d="M 254 90 Q 320 84 426 52 L 426 122 Q 320 96 254 90 Z" fill={meta.color} opacity="0.16" />
            <line x1="254" y1="90" x2="426" y2="87" stroke={meta.color} strokeWidth="2" />
            {[264, 276, 286, 298, 310].map((cx, i) => (
              <circle key={cx} cx={cx} cy={88 + ((i % 2) * 6 - 3)} r="3.2" fill={fg} />
            ))}
            <text x="386" y="76" textAnchor="middle" fontSize="9" fill={meta.color} fontFamily="monospace">Unseen area</text>
            <text x="340" y="131" textAnchor="middle" fontSize="9.5" fill={muted} fontFamily="monospace">Few examples → wide guess</text>
          </g>
        )}

        {limit === "boundary_constraint" && (
          <g>
            {/* Feasible region hitting hard curved/straight boundary */}
            <polygon points="256,120 256,64 344,54 396,92 396,120" fill={meta.color} opacity="0.16" stroke={meta.color} strokeWidth="1.8" />
            <line x1="344" y1="46" x2="422" y2="104" stroke="#e76f51" strokeWidth="2.2" />
            <circle cx="344" cy="54" r="4.5" fill="#e76f51" />
            <text x="388" y="64" fontSize="9" fill="#e76f51" fontFamily="monospace">Hard wall</text>
            <text x="340" y="133" textAnchor="middle" fontSize="9.5" fill={muted} fontFamily="monospace">Best choice sits on the edge</text>
          </g>
        )}

        {/* Arrow out to Answer-Changing Condition */}
        <line x1="454" y1="79" x2="492" y2="79" stroke={meta.color} strokeWidth="2" markerEnd="url(#arrow-mech)" />

        {/* Right box: What flips the answer */}
        <rect x="498" y="20" width="168" height="118" rx="8" fill="none" stroke={stroke} strokeWidth="1.4" />
        <text x="510" y="40" fontSize="10" fontWeight="700" fill="#a64b2a" fontFamily="monospace">
          WHAT FLIPS THE ANSWER
        </text>
        <foreignObject x="510" y="48" width="146" height="82">
          <div
            style={{
              fontSize: "10.5px",
              lineHeight: 1.38,
              color: fg,
              fontFamily: "sans-serif",
              overflow: "hidden",
            }}
          >
            {flipCondition.slice(0, 125)}
            {flipCondition.length > 125 ? "…" : ""}
          </div>
        </foreignObject>
      </svg>

      <figcaption style={{ fontSize: "0.78rem", color: muted, fontFamily: "sans-serif" }}>
        {meta.caption}
      </figcaption>
    </figure>
  );
}
