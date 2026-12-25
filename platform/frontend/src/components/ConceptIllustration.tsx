"use client";

interface ConceptIllustrationProps {
  title?: string;
  limit: string;
  simplePicture?: string;
  whatChanged?: string;
  caption?: string;
}

const LIMIT_META: Record<string, { label: string; subtitle: string }> = {
  waiting_or_movement: {
    label: "Waiting or Movement Limit",
    subtitle: "Work stalls while bytes travel across a narrow memory or network wire.",
  },
  information: {
    label: "Information Limit",
    subtitle: "What is discarded before the bottleneck cannot be recovered afterward.",
  },
  feedback_or_delay: {
    label: "Feedback or Delay Limit",
    subtitle: "Acting on stale measurements causes overshoot and oscillation.",
  },
  sample_support: {
    label: "Sample Support Limit",
    subtitle: "Predictions hold inside observed coverage and fail beyond the support cliff.",
  },
  boundary_constraint: {
    label: "Boundary Constraint",
    subtitle: "A hard physical ceiling (chip memory, storage, time, or power) rejects anything over budget.",
  },
  incentive_or_proxy_gap: {
    label: "Incentive or Proxy Gap",
    subtitle: "Optimizing a measurable proxy diverges from the true goal once pushed hard.",
  },
};

function clip(text: string | undefined, max = 72): string {
  const clean = (text || "").trim().replace(/\s+/g, " ");
  if (!clean) return "";
  return clean.length > max ? `${clean.slice(0, max - 1)}…` : clean;
}

export function ConceptIllustration({ title, limit, simplePicture, whatChanged, caption: captionProp }: ConceptIllustrationProps) {
  const meta = LIMIT_META[limit] || LIMIT_META.boundary_constraint;
  const caption = clip(captionProp || simplePicture || whatChanged, 110);

  return (
    <figure className="concept-illustration" data-testid="concept-illustration" aria-label={`Conceptual illustration for ${title || meta.label}: ${meta.label}`}>
      <div className="concept-illustration-head">
        <span className="eyebrow" style={{ color: "var(--teal)" }}>
          Visual Mental Model · {meta.label}
        </span>
        <span className="muted" style={{ fontSize: "12px" }}>
          {meta.subtitle}
        </span>
      </div>

      <svg
        viewBox="0 0 720 190"
        role="img"
        aria-label={`${meta.label} schematic for ${title}`}
        className="concept-svg"
      >
        <title>{`${title} — ${meta.label}`}</title>
        <defs>
          <marker id="sd-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="currentColor" />
          </marker>
        </defs>

        {limit === "waiting_or_movement" && (
          <g>
            <rect x="24" y="42" width="170" height="96" rx="8" className="svg-box-muted" />
            <text x="109" y="76" textAnchor="middle" className="svg-title">Slow Bulk Memory</text>
            <text x="109" y="98" textAnchor="middle" className="svg-sub">HBM / Disk / Network</text>
            <text x="109" y="118" textAnchor="middle" className="svg-sub">High travel cost</text>

            <line x1="198" y1="90" x2="310" y2="90" className="svg-edge-warn" markerEnd="url(#sd-arrow)" />
            <rect x="218" y="60" width="76" height="22" rx="4" className="svg-pill-warn" />
            <text x="256" y="75" textAnchor="middle" className="svg-pill-txt">Bottleneck</text>

            <rect x="316" y="42" width="160" height="96" rx="8" className="svg-box-accent" />
            <text x="396" y="76" textAnchor="middle" className="svg-title">Fast Local Cache</text>
            <text x="396" y="98" textAnchor="middle" className="svg-sub">SRAM / Paged Blocks</text>
            <text x="396" y="118" textAnchor="middle" className="svg-sub">Reuse before moving</text>

            <line x1="480" y1="90" x2="546" y2="90" className="svg-edge-ok" markerEnd="url(#sd-arrow)" />

            <rect x="552" y="42" width="144" height="96" rx="8" className="svg-box-muted" />
            <text x="624" y="76" textAnchor="middle" className="svg-title">Compute Core</text>
            <text x="624" y="98" textAnchor="middle" className="svg-sub">Stays busy instead</text>
            <text x="624" y="118" textAnchor="middle" className="svg-sub">of waiting idle</text>
          </g>
        )}

        {limit === "information" && (
          <g>
            <rect x="24" y="38" width="175" height="104" rx="8" className="svg-box-muted" />
            <text x="111" y="74" textAnchor="middle" className="svg-title">Raw Input Signal</text>
            <text x="111" y="96" textAnchor="middle" className="svg-sub">High entropy + noise</text>
            <text x="111" y="118" textAnchor="middle" className="svg-sub">Many redundant bits</text>

            <polygon points="216,42 356,72 356,108 216,138" className="svg-box-accent" />
            <text x="280" y="88" textAnchor="middle" className="svg-title">Channel /</text>
            <text x="280" y="106" textAnchor="middle" className="svg-sub">Representation</text>

            <line x1="360" y1="90" x2="438" y2="90" className="svg-edge-ok" markerEnd="url(#sd-arrow)" />

            <rect x="444" y="42" width="250" height="96" rx="8" className="svg-box-muted" />
            <text x="569" y="76" textAnchor="middle" className="svg-title">Recoverable Decision Signal</text>
            <text x="569" y="98" textAnchor="middle" className="svg-sub">Preserves distinguishing bits;</text>
            <text x="569" y="118" textAnchor="middle" className="svg-sub">dropped info is gone forever</text>
          </g>
        )}

        {limit === "feedback_or_delay" && (
          <g>
            <rect x="28" y="42" width="150" height="62" rx="8" className="svg-box-accent" />
            <text x="103" y="69" textAnchor="middle" className="svg-title">Controller / Policy</text>
            <text x="103" y="89" textAnchor="middle" className="svg-sub">Chooses next action</text>

            <line x1="182" y1="73" x2="262" y2="73" className="svg-edge-ok" markerEnd="url(#sd-arrow)" />

            <rect x="268" y="42" width="160" height="62" rx="8" className="svg-box-muted" />
            <text x="348" y="69" textAnchor="middle" className="svg-title">World / Plant</text>
            <text x="348" y="89" textAnchor="middle" className="svg-sub">State evolves in time</text>

            <line x1="432" y1="73" x2="510" y2="73" className="svg-edge-ok" markerEnd="url(#sd-arrow)" />

            <rect x="516" y="42" width="176" height="62" rx="8" className="svg-box-muted" />
            <text x="604" y="69" textAnchor="middle" className="svg-title">Measured Outcome</text>
            <text x="604" y="89" textAnchor="middle" className="svg-sub">Noisy or delayed</text>

            <path d="M 604 108 L 604 148 L 103 148 L 103 110" fill="none" className="svg-edge-warn" markerEnd="url(#sd-arrow)" />
            <rect x="278" y="134" width="170" height="24" rx="4" className="svg-pill-warn" />
            <text x="363" y="150" textAnchor="middle" className="svg-pill-txt">Feedback Lag / Delay</text>
          </g>
        )}

        {limit === "sample_support" && (
          <g>
            <rect x="28" y="34" width="360" height="114" rx="8" className="svg-box-accent" />
            <text x="208" y="62" textAnchor="middle" className="svg-title">Observed Data Support (Dense)</text>
            <circle cx="88" cy="104" r="6" className="svg-dot" />
            <circle cx="122" cy="94" r="6" className="svg-dot" />
            <circle cx="158" cy="112" r="6" className="svg-dot" />
            <circle cx="195" cy="96" r="6" className="svg-dot" />
            <circle cx="240" cy="108" r="6" className="svg-dot" />
            <circle cx="288" cy="92" r="6" className="svg-dot" />
            <circle cx="332" cy="106" r="6" className="svg-dot" />
            <text x="208" y="136" textAnchor="middle" className="svg-sub">Estimates calibrated by real samples</text>

            <line x1="406" y1="26" x2="406" y2="156" className="svg-edge-warn" strokeDasharray="6 4" />
            <text x="406" y="172" textAnchor="middle" className="svg-sub">Support Cliff</text>

            <rect x="424" y="34" width="268" height="114" rx="8" className="svg-box-muted" strokeDasharray="6 4" />
            <text x="558" y="76" textAnchor="middle" className="svg-title">Unseen / Sparse Region</text>
            <text x="558" y="100" textAnchor="middle" className="svg-sub">Zero or thin sample coverage;</text>
            <text x="558" y="120" textAnchor="middle" className="svg-sub">extrapolation fails without new data</text>
          </g>
        )}

        {limit === "incentive_or_proxy_gap" && (
          <g>
            <rect x="24" y="42" width="165" height="96" rx="8" className="svg-box-muted" />
            <text x="106" y="76" textAnchor="middle" className="svg-title">True Human Goal</text>
            <text x="106" y="98" textAnchor="middle" className="svg-sub">Hard to measure</text>
            <text x="106" y="118" textAnchor="middle" className="svg-sub">directly at scale</text>

            <line x1="194" y1="68" x2="395" y2="52" className="svg-edge-ok" markerEnd="url(#sd-arrow)" />
            <line x1="194" y1="112" x2="395" y2="128" className="svg-edge-warn" markerEnd="url(#sd-arrow)" />

            <rect x="402" y="24" width="290" height="54" rx="8" className="svg-box-accent" />
            <text x="547" y="48" textAnchor="middle" className="svg-title">Aligned / Verified Outcome</text>
            <text x="547" y="66" textAnchor="middle" className="svg-sub">Checked by independent test or mechanism</text>

            <rect x="402" y="102" width="290" height="54" rx="8" className="svg-box-muted" strokeDasharray="5 4" />
            <text x="547" y="126" textAnchor="middle" className="svg-title">Gamed Proxy Metric (Goodhart)</text>
            <text x="547" y="144" textAnchor="middle" className="svg-sub">Score rises while real quality drops</text>
          </g>
        )}

        {(limit === "boundary_constraint" || !LIMIT_META[limit]) && (
          <g>
            <line x1="40" y1="42" x2="680" y2="42" className="svg-edge-warn" strokeDasharray="7 4" />
            <text x="676" y="34" textAnchor="end" className="svg-sub">Hard Physical Ceiling (SRAM / Wait Time / Power Budget)</text>

            <rect x="70" y="24" width="230" height="122" rx="8" className="svg-box-muted" strokeDasharray="5 4" />
            <text x="185" y="76" textAnchor="middle" className="svg-title">Naive Design</text>
            <text x="185" y="98" textAnchor="middle" className="svg-sub">Crosses hard ceiling →</text>
            <text x="185" y="118" textAnchor="middle" className="svg-sub">OOM / SLA violation</text>

            <line x1="312" y1="95" x2="396" y2="95" className="svg-edge-ok" markerEnd="url(#sd-arrow)" />

            <rect x="406" y="58" width="244" height="88" rx="8" className="svg-box-accent" />
            <text x="528" y="92" textAnchor="middle" className="svg-title">Constrained Mechanism</text>
            <text x="528" y="114" textAnchor="middle" className="svg-sub">Stays strictly inside budget</text>
            <text x="528" y="132" textAnchor="middle" className="svg-sub">with verifiable headroom</text>
          </g>
        )}
      </svg>

      {caption && (
        <figcaption className="concept-illustration-caption">
          <strong>Everyday picture:</strong> {caption}
        </figcaption>
      )}
    </figure>
  );
}

export default ConceptIllustration;
