"use client";

import React from "react";

export type FundamentalLimitKey =
  | "information"
  | "waiting_or_movement"
  | "feedback_or_delay"
  | "sample_support"
  | "boundary_constraint"
  | "incentive_or_proxy_gap";

interface LimitMeta {
  label: string;
  headline: string;
  caption: string;
  accent: string;
  wash: string;
}

const LIMIT_META: Record<FundamentalLimitKey, LimitMeta> = {
  information: {
    label: "Information Bottleneck",
    headline: "You cannot recover what never crossed the wire.",
    caption: "Noise, compression, or missing measurements erase signal before the model ever sees it.",
    accent: "#60a5fa",
    wash: "rgba(96, 165, 250, 0.10)",
  },
  waiting_or_movement: {
    label: "Waiting & Movement Wall",
    headline: "Moving bytes across memory costs far more than doing math.",
    caption: "Arithmetic units sit idle whenever data is stuck waiting on memory wire speed or network hops.",
    accent: "#2dd4bf",
    wash: "rgba(45, 212, 191, 0.10)",
  },
  feedback_or_delay: {
    label: "Feedback & Delay Loop",
    headline: "Stale feedback turns gentle corrections into wild swings.",
    caption: "When measurements arrive late, acting harder overshoots the target before the loop sees it.",
    accent: "#f59e0b",
    wash: "rgba(245, 158, 11, 0.10)",
  },
  sample_support: {
    label: "Sample Support Envelope",
    headline: "Guessing outside the data you actually saw breaks silently.",
    caption: "No clever formula can manufacture certainty in regions with zero observed examples.",
    accent: "#a78bfa",
    wash: "rgba(167, 139, 250, 0.10)",
  },
  boundary_constraint: {
    label: "Hard Boundary Constraint",
    headline: "Physical, safety, and geometry walls cannot be averaged away.",
    caption: "True optima often sit right on the fence; pushing past it triggers failure or infeasibility.",
    accent: "#f87171",
    wash: "rgba(248, 113, 113, 0.10)",
  },
  incentive_or_proxy_gap: {
    label: "Incentive & Proxy Gap",
    headline: "Optimizing a cheap scorecard splits away from the real goal.",
    caption: "Once a proxy metric becomes the target, agents find shortcuts that score high and fail in reality.",
    accent: "#fb923c",
    wash: "rgba(251, 146, 60, 0.10)",
  },
};

function renderDiagram(limit: FundamentalLimitKey, accent: string) {
  switch (limit) {
    case "information":
      return (
        <svg viewBox="0 0 420 150" role="img" aria-label="Information bottleneck diagram" className="sd-limit-svg">
          <rect x="12" y="34" width="96" height="82" rx="8" fill="none" stroke="currentColor" strokeOpacity="0.35" strokeWidth="1.5" />
          <text x="60" y="56" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">Source Truth</text>
          <path d="M 28 84 Q 44 66, 60 84 T 92 84" fill="none" stroke={accent} strokeWidth="2.2" />
          <text x="60" y="104" textAnchor="middle" fontSize="9.5" fill="currentColor" opacity="0.7">High entropy</text>

          <path d="M 114 75 L 158 75" stroke={accent} strokeWidth="2" strokeDasharray="4 3" />
          <polygon points="158,70 168,75 158,80" fill={accent} />

          <polygon points="172,42 248,60 248,90 172,108" fill={accent} fillOpacity="0.14" stroke={accent} strokeWidth="1.6" />
          <text x="210" y="79" textAnchor="middle" fontSize="10.5" fontWeight="700" fill={accent}>Channel Cap</text>
          <text x="210" y="124" textAnchor="middle" fontSize="9.5" fill="currentColor" opacity="0.72">Noise / lossy cut</text>

          <path d="M 254 75 L 296 75" stroke={accent} strokeWidth="2" />
          <polygon points="296,70 306,75 296,80" fill={accent} />

          <rect x="310" y="34" width="98" height="82" rx="8" fill="none" stroke="currentColor" strokeOpacity="0.35" strokeWidth="1.5" />
          <text x="359" y="56" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">Recovered</text>
          <path d="M 326 84 L 392 84" fill="none" stroke="currentColor" strokeOpacity="0.3" strokeWidth="1.2" strokeDasharray="2 2" />
          <path d="M 326 84 Q 342 74, 358 84 T 390 84" fill="none" stroke={accent} strokeWidth="2" />
          <text x="359" y="104" textAnchor="middle" fontSize="9.5" fill="currentColor" opacity="0.7">Bounded by I(X;Y)</text>
        </svg>
      );
    case "waiting_or_movement":
      return (
        <svg viewBox="0 0 420 150" role="img" aria-label="Hardware speed ceiling memory movement diagram" className="sd-limit-svg">
          <line x1="42" y1="122" x2="394" y2="122" stroke="currentColor" strokeOpacity="0.45" strokeWidth="1.5" />
          <line x1="42" y1="122" x2="42" y2="18" stroke="currentColor" strokeOpacity="0.45" strokeWidth="1.5" />
          <text x="218" y="140" textAnchor="middle" fontSize="9.5" fill="currentColor" opacity="0.75">Work per byte moved (Arithmetic Intensity)</text>
          <text x="24" y="72" textAnchor="middle" fontSize="9.5" fill="currentColor" opacity="0.75" transform="rotate(-90 24 72)">Speed</text>

          <polyline points="48,116 190,34 388,34" fill="none" stroke={accent} strokeWidth="2.6" />
          <circle cx="190" cy="34" r="5" fill={accent} />
          <line x1="190" y1="34" x2="190" y2="122" stroke={accent} strokeWidth="1.2" strokeDasharray="3 3" />

          <text x="115" y="64" textAnchor="middle" fontSize="10" fontWeight="600" fill={accent}>Memory-bound</text>
          <text x="115" y="77" textAnchor="middle" fontSize="9" fill="currentColor" opacity="0.72">(waiting on bytes)</text>
          <text x="292" y="26" textAnchor="middle" fontSize="10" fontWeight="600" fill="currentColor">Compute ceiling (peak math)</text>
          <text x="190" y="133" textAnchor="middle" fontSize="9" fontWeight="700" fill={accent}>Ridge knee</text>
        </svg>
      );
    case "feedback_or_delay":
      return (
        <svg viewBox="0 0 420 150" role="img" aria-label="Feedback delay oscillation diagram" className="sd-limit-svg">
          <rect x="24" y="28" width="94" height="44" rx="8" fill={accent} fillOpacity="0.14" stroke={accent} strokeWidth="1.6" />
          <text x="71" y="54" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">Controller</text>

          <path d="M 118 50 L 296 50" stroke={accent} strokeWidth="2" />
          <polygon points="294,45 304,50 294,55" fill={accent} />
          <text x="210" y="42" textAnchor="middle" fontSize="9.5" fill="currentColor" opacity="0.75">Action</text>

          <rect x="306" y="28" width="90" height="44" rx="8" fill="none" stroke="currentColor" strokeOpacity="0.4" strokeWidth="1.5" />
          <text x="351" y="54" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">System</text>

          <path d="M 351 72 L 351 112 L 266 112" stroke="currentColor" strokeOpacity="0.55" strokeWidth="1.8" fill="none" />
          <rect x="160" y="94" width="104" height="36" rx="18" fill="none" stroke={accent} strokeWidth="1.6" strokeDasharray="4 2" />
          <text x="212" y="116" textAnchor="middle" fontSize="10.5" fontWeight="700" fill={accent}>Delay τ</text>
          <path d="M 160 112 L 71 112 L 71 78" stroke="currentColor" strokeOpacity="0.55" strokeWidth="1.8" fill="none" />
          <polygon points="66,80 71,70 76,80" fill="currentColor" opacity="0.7" />
        </svg>
      );
    case "sample_support":
      return (
        <svg viewBox="0 0 420 150" role="img" aria-label="Sample support envelope diagram" className="sd-limit-svg">
          <rect x="34" y="22" width="210" height="100" rx="8" fill={accent} fillOpacity="0.10" stroke={accent} strokeWidth="1.4" />
          <text x="139" y="38" textAnchor="middle" fontSize="10" fontWeight="700" fill={accent}>Observed Support Region</text>
          {[
            [62, 86], [84, 72], [102, 78], [126, 62], [148, 68], [172, 54], [198, 60], [220, 48],
          ].map(([cx, cy], i) => (
            <circle key={i} cx={cx} cy={cy} r="4" fill={accent} />
          ))}
          <path d="M 52 92 L 232 48" stroke="currentColor" strokeWidth="2" />

          <rect x="256" y="22" width="142" height="100" rx="8" fill="none" stroke="#f87171" strokeWidth="1.4" strokeDasharray="4 3" />
          <text x="327" y="38" textAnchor="middle" fontSize="10" fontWeight="700" fill="#f87171">Zero-Support Tail</text>
          <path d="M 256 48 Q 315 36, 384 96" stroke="#f87171" strokeWidth="2" strokeDasharray="4 3" fill="none" />
          <text x="327" y="110" textAnchor="middle" fontSize="9.5" fill="currentColor" opacity="0.75">Silent extrapolation error</text>
        </svg>
      );
    case "boundary_constraint":
      return (
        <svg viewBox="0 0 420 150" role="img" aria-label="Boundary constraint feasible region diagram" className="sd-limit-svg">
          <polygon points="48,122 48,40 212,40 278,122" fill={accent} fillOpacity="0.14" stroke={accent} strokeWidth="2" />
          <text x="142" y="88" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">Safe / Feasible Set</text>
          <line x1="212" y1="20" x2="296" y2="128" stroke="#f87171" strokeWidth="2.4" />
          <circle cx="238" cy="72" r="6" fill="#f87171" />
          <text x="322" y="68" textAnchor="middle" fontSize="10" fontWeight="700" fill="#f87171">Active Wall</text>
          <text x="322" y="83" textAnchor="middle" fontSize="9.2" fill="currentColor" opacity="0.75">Shadow price &gt; 0</text>
          <text x="322" y="98" textAnchor="middle" fontSize="9.2" fill="currentColor" opacity="0.75">Past here: failure</text>
        </svg>
      );
    case "incentive_or_proxy_gap":
      return (
        <svg viewBox="0 0 420 150" role="img" aria-label="Goodhart proxy gap diagram" className="sd-limit-svg">
          <line x1="42" y1="124" x2="390" y2="124" stroke="currentColor" strokeOpacity="0.45" strokeWidth="1.5" />
          <line x1="42" y1="124" x2="42" y2="20" stroke="currentColor" strokeOpacity="0.45" strokeWidth="1.5" />
          <text x="216" y="140" textAnchor="middle" fontSize="9.5" fill="currentColor" opacity="0.75">Optimization pressure</text>

          <path d="M 48 112 Q 190 66, 380 24" fill="none" stroke={accent} strokeWidth="2.4" />
          <text x="328" y="24" fontSize="10" fontWeight="700" fill={accent}>Proxy Score ↑</text>

          <path d="M 48 112 Q 175 44, 240 52 T 380 108" fill="none" stroke="#34d399" strokeWidth="2.4" strokeDasharray="5 3" />
          <text x="324" y="102" fontSize="10" fontWeight="700" fill="#34d399">True Goal ↓</text>
          <line x1="215" y1="24" x2="215" y2="124" stroke="currentColor" strokeOpacity="0.35" strokeDasharray="3 3" />
          <text x="215" y="18" textAnchor="middle" fontSize="9" fill="currentColor" opacity="0.75">Goodhart split</text>
        </svg>
      );
  }
}

export function LimitIllustration({
  limit,
  simplePicture,
  flipCondition,
}: {
  limit: string;
  simplePicture?: string;
  flipCondition?: string;
}) {
  const key: FundamentalLimitKey =
    limit in LIMIT_META ? (limit as FundamentalLimitKey) : "information";
  const meta = LIMIT_META[key];

  return (
    <figure
      className="sd-illustration"
      style={{
        margin: 0,
        padding: "14px 16px",
        borderRadius: "10px",
        border: `1px solid ${meta.accent}44`,
        background: meta.wash,
        display: "grid",
        gap: "10px",
      }}
    >
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "baseline", gap: "8px" }}>
        <div>
          <div style={{ fontSize: "11px", textTransform: "uppercase", letterSpacing: "0.08em", color: meta.accent, fontWeight: 700 }}>
            Mechanism Picture · {meta.label}
          </div>
          <div style={{ fontSize: "15px", fontWeight: 600, marginTop: "2px" }}>{meta.headline}</div>
        </div>
        <span style={{ fontSize: "11.5px", opacity: 0.78 }}>{meta.caption}</span>
      </div>

      <div style={{ background: "rgba(10, 14, 22, 0.45)", borderRadius: "8px", padding: "8px 10px" }}>
        {renderDiagram(key, meta.accent)}
      </div>

      {(simplePicture || flipCondition) && (
        <figcaption style={{ display: "grid", gap: "6px", fontSize: "13px", lineHeight: 1.5 }}>
          {simplePicture && (
            <div>
              <strong>Everyday picture:</strong> {simplePicture}
            </div>
          )}
          {flipCondition && (
            <div style={{ color: meta.accent }}>
              <strong>What flips the answer:</strong> {flipCondition}
            </div>
          )}
        </figcaption>
      )}
    </figure>
  );
}
