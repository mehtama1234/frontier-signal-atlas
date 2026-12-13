"use client";

import React from "react";

const LIMIT_META: Record<
  string,
  { heading: string; deepWhy: string; everydayLabel: string }
> = {
  information: {
    heading: "Information Limit · Signal vs. Random Noise",
    deepWhy: "Why does reacting to a tiny sample fool you?",
    everydayLabel: "Pooling weak slices separates real change from coin-flip swings.",
  },
  waiting_or_movement: {
    heading: "Waiting & Movement Limit · The Roofline Wall",
    deepWhy: "Why does a faster calculator still sit idle?",
    everydayLabel: "Hauling bytes from a distant shelf takes far longer than doing the math.",
  },
  feedback_or_delay: {
    heading: "Feedback & Delay Limit · Soft Spring vs. Rigid Jam",
    deepWhy: "Why do stiff plans snap when reality bumps them?",
    everydayLabel: "Small errors compound fast over long horizons unless feedback stays soft and short.",
  },
  sample_support: {
    heading: "Sample Support Limit · Symmetry & Failure Pruning",
    deepWhy: "Why does baking in a physical law beat blind scraping?",
    everydayLabel: "Symmetry folds rotated copies into one lesson; failed runs prune dead space.",
  },
  boundary_constraint: {
    heading: "Boundary Constraint Limit · Hard Lock vs. Soft Guard",
    deepWhy: "Why does a 95% detector still get bypassed?",
    everydayLabel: "A deterministic permission lock blocks every unauthorized action; a soft alarm only guesses.",
  },
  incentive_or_proxy_gap: {
    heading: "Incentive & Proxy Gap · Goodhart Collapse vs. Hard Check",
    deepWhy: "Why does trying harder on a flawed scoreboard make the real result worse?",
    everydayLabel: "Extra guesses hunt loopholes in a soft judge unless a hard pass/fail check gates them.",
  },
};

function renderDiagram(limit: string) {
  switch (limit) {
    case "waiting_or_movement":
      return (
        <svg viewBox="0 0 640 170" className="sd-illust-svg" role="img" aria-label="Roofline memory movement diagram">
          <rect x="16" y="28" width="140" height="114" rx="10" fill="rgba(217,119,87,0.14)" stroke="#d97757" strokeWidth="1.8" />
          <text x="86" y="68" textAnchor="middle" fontSize="13" fontWeight="700" fill="currentColor">Distant Shelf</text>
          <text x="86" y="88" textAnchor="middle" fontSize="11" fill="currentColor" opacity="0.78">(Slow Off-Chip HBM)</text>
          <text x="86" y="114" textAnchor="middle" fontSize="10.5" fill="#d97757" fontWeight="600">Bottleneck: Byte Trips</text>

          <path d="M 164 68 L 430 68" stroke="#d97757" strokeWidth="2.5" strokeDasharray="6 5" />
          <polygon points="430,63 442,68 430,73" fill="#d97757" />
          <text x="300" y="56" textAnchor="middle" fontSize="11" fill="#d97757" fontWeight="600">1 word at a time → 95% waiting</text>

          <path d="M 164 114 L 430 114" stroke="var(--teal, #78e4c1)" strokeWidth="4" />
          <polygon points="430,108 444,114 430,120" fill="var(--teal, #78e4c1)" />
          <text x="300" y="102" textAnchor="middle" fontSize="11" fill="var(--teal, #78e4c1)" fontWeight="700">Fused tile + Batch → reuse every trip</text>

          <rect x="452" y="28" width="172" height="114" rx="10" fill="rgba(120,228,193,0.12)" stroke="var(--teal, #78e4c1)" strokeWidth="1.8" />
          <text x="538" y="68" textAnchor="middle" fontSize="13" fontWeight="700" fill="currentColor">Fast Counter</text>
          <text x="538" y="88" textAnchor="middle" fontSize="11" fill="currentColor" opacity="0.78">(On-Chip Compute)</text>
          <text x="538" y="114" textAnchor="middle" fontSize="10.5" fill="var(--teal, #78e4c1)" fontWeight="600">Math finishes in ns</text>
        </svg>
      );

    case "incentive_or_proxy_gap":
      return (
        <svg viewBox="0 0 640 170" className="sd-illust-svg" role="img" aria-label="Goodhart proxy collapse versus hard verifier curve">
          <line x1="56" y1="142" x2="600" y2="142" stroke="currentColor" strokeOpacity="0.35" strokeWidth="1.5" />
          <line x1="56" y1="22" x2="56" y2="142" stroke="currentColor" strokeOpacity="0.35" strokeWidth="1.5" />
          <text x="330" y="162" textAnchor="middle" fontSize="11" fill="currentColor" opacity="0.75">More Search Guesses / Optimization Pressure →</text>
          <text x="20" y="84" textAnchor="middle" fontSize="11" fill="currentColor" opacity="0.75" transform="rotate(-90 20 84)">True Quality</text>

          <path d="M 64 128 C 190 95, 360 54, 588 30" fill="none" stroke="var(--teal, #78e4c1)" strokeWidth="3" />
          <text x="488" y="26" fontSize="11" fontWeight="700" fill="var(--teal, #78e4c1)">Hard Binary Check (keeps rising)</text>

          <path d="M 64 128 C 170 68, 260 58, 340 76 C 430 96, 510 124, 588 136" fill="none" stroke="#d97757" strokeWidth="3" strokeDasharray="6 4" />
          <circle cx="258" cy="64" r="5" fill="#f59e0b" />
          <text x="268" y="54" fontSize="11" fontWeight="700" fill="#d97757">Soft Proxy Judge peaks, then collapses</text>
        </svg>
      );

    case "boundary_constraint":
      return (
        <svg viewBox="0 0 640 170" className="sd-illust-svg" role="img" aria-label="Hard capability lock versus leaky probabilistic guard">
          <rect x="20" y="34" width="130" height="102" rx="10" fill="rgba(217,119,87,0.12)" stroke="#d97757" strokeWidth="1.6" />
          <text x="85" y="78" textAnchor="middle" fontSize="12.5" fontWeight="700" fill="currentColor">Adversarial</text>
          <text x="85" y="96" textAnchor="middle" fontSize="11" fill="currentColor" opacity="0.8">or Edge Input</text>

          <rect x="205" y="22" width="165" height="52" rx="8" fill="rgba(245,158,11,0.12)" stroke="#f59e0b" strokeWidth="1.6" strokeDasharray="5 4" />
          <text x="287" y="45" textAnchor="middle" fontSize="11.5" fontWeight="700" fill="#f59e0b">Soft Prompt Alarm</text>
          <text x="287" y="62" textAnchor="middle" fontSize="10.5" fill="currentColor" opacity="0.78">Leaky (~18% bypass)</text>

          <rect x="205" y="96" width="165" height="52" rx="8" fill="rgba(120,228,193,0.14)" stroke="var(--teal, #78e4c1)" strokeWidth="2.2" />
          <text x="287" y="119" textAnchor="middle" fontSize="11.5" fontWeight="700" fill="var(--teal, #78e4c1)">Hard Permission Lock</text>
          <text x="287" y="136" textAnchor="middle" fontSize="10.5" fill="currentColor" opacity="0.85">0% unauthorized calls</text>

          <path d="M 150 62 L 202 48" stroke="#f59e0b" strokeWidth="2" />
          <path d="M 370 48 L 456 48" stroke="#d97757" strokeWidth="2" strokeDasharray="4 4" />
          <path d="M 150 108 L 202 122" stroke="var(--teal, #78e4c1)" strokeWidth="2.5" />
          <line x1="398" y1="108" x2="398" y2="136" stroke="var(--teal, #78e4c1)" strokeWidth="3.5" />

          <rect x="462" y="24" width="158" height="48" rx="8" fill="rgba(217,119,87,0.16)" stroke="#d97757" strokeWidth="1.5" />
          <text x="541" y="52" textAnchor="middle" fontSize="11.5" fontWeight="700" fill="#d97757">Unauthorized Tool Run</text>

          <rect x="462" y="98" width="158" height="48" rx="8" fill="rgba(120,228,193,0.14)" stroke="var(--teal, #78e4c1)" strokeWidth="1.8" />
          <text x="541" y="126" textAnchor="middle" fontSize="11.5" fontWeight="700" fill="var(--teal, #78e4c1)">Blocked by Boundary</text>
        </svg>
      );

    case "feedback_or_delay":
      return (
        <svg viewBox="0 0 640 170" className="sd-illust-svg" role="img" aria-label="Compounding horizon drift versus soft short feedback loop">
          <line x1="48" y1="90" x2="606" y2="90" stroke="currentColor" strokeOpacity="0.28" strokeDasharray="4 4" />
          <text x="54" y="82" fontSize="10.5" fill="currentColor" opacity="0.65">Safe Target Path</text>

          <path d="M 52 90 Q 170 78, 280 56 T 596 22" fill="none" stroke="#d97757" strokeWidth="2.8" strokeDasharray="6 4" />
          <text x="450" y="34" fontSize="11" fontWeight="700" fill="#d97757">Long Open Horizon (drift explodes)</text>

          <path d="M 52 90 C 110 82, 140 98, 200 90 C 260 82, 290 98, 350 90 C 410 83, 450 96, 596 90" fill="none" stroke="var(--teal, #78e4c1)" strokeWidth="3" />
          <circle cx="200" cy="90" r="4.5" fill="var(--teal, #78e4c1)" />
          <circle cx="350" cy="90" r="4.5" fill="var(--teal, #78e4c1)" />
          <circle cx="500" cy="90" r="4.5" fill="var(--teal, #78e4c1)" />
          <text x="380" y="136" textAnchor="middle" fontSize="11.5" fontWeight="700" fill="var(--teal, #78e4c1)">Short Replan Horizon + Soft Spring absorbs every bump</text>
        </svg>
      );

    case "sample_support":
      return (
        <svg viewBox="0 0 640 170" className="sd-illust-svg" role="img" aria-label="Blind sampling versus symmetry and negative-label pruning">
          <rect x="20" y="24" width="265" height="122" rx="10" fill="rgba(217,119,87,0.08)" stroke="#d97757" strokeWidth="1.5" />
          <text x="152" y="46" textAnchor="middle" fontSize="12" fontWeight="700" fill="#d97757">Blind Sampling (Sparse Hits)</text>
          {[55, 95, 130, 175, 220, 250, 80, 160, 210].map((cx, i) => (
            <circle key={cx + i} cx={cx} cy={72 + (i % 3) * 24} r="5" fill={i === 4 ? "var(--teal, #78e4c1)" : "#d97757"} opacity={i === 4 ? 1 : 0.45} />
          ))}
          <text x="152" y="136" textAnchor="middle" fontSize="10.5" fill="currentColor" opacity="0.72">Repeats dead angles &amp; failed recipes</text>

          <path d="M 298 85 L 342 85" stroke="var(--teal, #78e4c1)" strokeWidth="2.5" />
          <polygon points="342,80 354,85 342,90" fill="var(--teal, #78e4c1)" />

          <rect x="362" y="24" width="258" height="122" rx="10" fill="rgba(120,228,193,0.1)" stroke="var(--teal, #78e4c1)" strokeWidth="1.8" />
          <text x="491" y="46" textAnchor="middle" fontSize="12" fontWeight="700" fill="var(--teal, #78e4c1)">Symmetry + Pass/Fail Pruning</text>
          <rect x="392" y="64" width="198" height="44" rx="22" fill="rgba(120,228,193,0.18)" stroke="var(--teal, #78e4c1)" strokeWidth="1.4" />
          {[428, 464, 496, 532, 560].map((cx) => (
            <circle key={cx} cx={cx} cy={86} r="6" fill="var(--teal, #78e4c1)" />
          ))}
          <text x="491" y="136" textAnchor="middle" fontSize="10.5" fill="currentColor" opacity="0.82">&gt;2x realized hits from same lab budget</text>
        </svg>
      );

    default:
      // information
      return (
        <svg viewBox="0 0 640 170" className="sd-illust-svg" role="img" aria-label="Noisy small slices versus hierarchical partial pooling">
          <rect x="20" y="24" width="265" height="122" rx="10" fill="rgba(217,119,87,0.08)" stroke="#d97757" strokeWidth="1.5" />
          <text x="152" y="46" textAnchor="middle" fontSize="12" fontWeight="700" fill="#d97757">Tiny Slices (n=6) Swing Wildly</text>
          <rect x="52" y="64" width="24" height="58" rx="3" fill="#d97757" opacity="0.85" />
          <rect x="92" y="96" width="24" height="26" rx="3" fill="#d97757" opacity="0.85" />
          <rect x="132" y="58" width="24" height="64" rx="3" fill="#d97757" opacity="0.85" />
          <rect x="172" y="102" width="24" height="20" rx="3" fill="#d97757" opacity="0.85" />
          <rect x="212" y="68" width="24" height="54" rx="3" fill="#d97757" opacity="0.85" />
          <text x="152" y="138" textAnchor="middle" fontSize="10.5" fill="currentColor" opacity="0.72">Random dips trigger false alarms</text>

          <path d="M 298 85 L 342 85" stroke="var(--teal, #78e4c1)" strokeWidth="2.5" />
          <polygon points="342,80 354,85 342,90" fill="var(--teal, #78e4c1)" />

          <rect x="362" y="24" width="258" height="122" rx="10" fill="rgba(120,228,193,0.1)" stroke="var(--teal, #78e4c1)" strokeWidth="1.8" />
          <text x="491" y="46" textAnchor="middle" fontSize="12" fontWeight="700" fill="var(--teal, #78e4c1)">Pooled Signal + Exact Receipts</text>
          <line x1="388" y1="84" x2="594" y2="84" stroke="var(--teal, #78e4c1)" strokeWidth="2" strokeDasharray="5 4" />
          {[404, 444, 484, 524, 564].map((x, i) => (
            <rect key={x} x={x} y={76 + (i % 2) * 8} width="24" height={46 - (i % 2) * 8} rx="3" fill="var(--teal, #78e4c1)" opacity="0.9" />
          ))}
          <text x="491" y="138" textAnchor="middle" fontSize="10.5" fill="currentColor" opacity="0.82">True signal stands out cleanly</text>
        </svg>
      );
  }
}

export function ConceptIllustration({
  limit,
  caption,
  title,
  simplePicture,
  whatChanged,
}: {
  limit: string;
  caption?: string;
  title?: string;
  simplePicture?: string;
  whatChanged?: string;
}) {
  const meta = LIMIT_META[limit] ?? LIMIT_META.information;
  const resolvedCaption = caption || simplePicture || whatChanged || meta.everydayLabel;
  return (
    <figure
      className="sd-illust-frame"
      data-testid={`concept-illustration-${limit}`}
      aria-label={title ? `Conceptual illustration for ${title}: ${meta.heading}` : meta.heading}
    >
      <div className="sd-illust-head">
        <span className="eyebrow">{meta.heading}</span>
        <span className="sd-illust-why">{meta.deepWhy}</span>
      </div>
      {renderDiagram(limit)}
      <figcaption className="sd-illust-caption">
        <strong>Everyday mental picture:</strong> {resolvedCaption}
      </figcaption>
    </figure>
  );
}

export default ConceptIllustration;
