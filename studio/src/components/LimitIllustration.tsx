import type { FundamentalLimit } from "../types";

type Props = {
  limit: FundamentalLimit;
  title: string;
};

const CAPTIONS: Record<FundamentalLimit, string> = {
  information:
    "Information limit: what is measured and pinned vs. what stays hidden behind noise",
  waiting_or_movement:
    "Waiting & movement limit: fast work queues behind one narrow transfer or handoff gate",
  feedback_or_delay:
    "Feedback & delay limit: late error signals arrive after the system has already drifted",
  sample_support:
    "Sample support limit: thick evidence in common cases, thin or missing evidence in the tail",
  boundary_constraint:
    "Boundary constraint limit: a hard physical, legal, or math wall that cannot be crossed",
  incentive_or_proxy_gap:
    "Incentive & proxy gap: what the easy score rewards vs. what the real outcome needs",
};

export function LimitIllustration({ limit, title }: Props) {
  const caption = CAPTIONS[limit] ?? CAPTIONS.boundary_constraint;
  const label = limit.replace(/_/g, " ");

  return (
    <figure className="sd-os-plate" aria-label={`Conceptual diagram for ${title} (${label})`}>
      {limit === "information" && (
        <svg
          viewBox="0 0 640 150"
          role="img"
          aria-label={`Information limit diagram for ${title}: noisy raw claims pass through a verification check into pinned signal while unobserved facts stay in a dashed rust box.`}
        >
          <rect
            x="24"
            y="28"
            width="140"
            height="94"
            rx="6"
            fill="var(--sand)"
            stroke="var(--line-strong)"
            strokeWidth="1.5"
          />
          <text x="94" y="54" textAnchor="middle" fill="var(--muted)" fontSize="11" fontFamily="var(--font-mono)">
            RAW CLAIMS
          </text>
          <path
            d="M44 76 L62 66 L78 86 L96 68 L114 88 L134 72 L146 80"
            fill="none"
            stroke="var(--muted)"
            strokeWidth="2"
          />
          <path d="M168 75 L234 75" stroke="var(--line-strong)" strokeWidth="2" strokeDasharray="4 3" />
          <polygon
            points="244,24 316,52 316,98 244,126"
            fill="var(--paper)"
            stroke="var(--rust)"
            strokeWidth="2"
          />
          <text
            x="278"
            y="79"
            textAnchor="middle"
            fill="var(--rust)"
            fontSize="11"
            fontWeight="700"
            fontFamily="var(--font-mono)"
          >
            CHECK
          </text>
          <path d="M320 62 L384 62" stroke="var(--ink)" strokeWidth="2" />
          <rect
            x="390"
            y="34"
            width="110"
            height="54"
            rx="6"
            fill="var(--paper)"
            stroke="var(--ink)"
            strokeWidth="1.5"
          />
          <text
            x="445"
            y="58"
            textAnchor="middle"
            fill="var(--ink)"
            fontSize="11"
            fontWeight="700"
            fontFamily="var(--font-mono)"
          >
            PINNED SIGNAL
          </text>
          <text x="445" y="75" textAnchor="middle" fill="var(--muted)" fontSize="10" fontFamily="var(--font-mono)">
            verified bytes
          </text>
          <rect
            x="518"
            y="34"
            width="100"
            height="82"
            rx="6"
            fill="none"
            stroke="var(--rust)"
            strokeWidth="2"
            strokeDasharray="6 4"
          />
          <text
            x="568"
            y="68"
            textAnchor="middle"
            fill="var(--rust)"
            fontSize="11"
            fontWeight="700"
            fontFamily="var(--font-mono)"
          >
            UNOBSERVED
          </text>
          <text x="568" y="86" textAnchor="middle" fill="var(--muted)" fontSize="10" fontFamily="var(--font-mono)">
            held out
          </text>
        </svg>
      )}

      {limit === "waiting_or_movement" && (
        <svg
          viewBox="0 0 640 150"
          role="img"
          aria-label={`Waiting and movement limit diagram for ${title}: three work blocks queue behind one narrow rust bottleneck gate before throughput output.`}
        >
          <rect x="28" y="36" width="54" height="78" rx="4" fill="var(--sand)" stroke="var(--line-strong)" strokeWidth="1.5" />
          <rect x="92" y="36" width="54" height="78" rx="4" fill="var(--sand)" stroke="var(--line-strong)" strokeWidth="1.5" />
          <rect x="156" y="36" width="54" height="78" rx="4" fill="var(--paper)" stroke="var(--ink)" strokeWidth="1.5" />
          <text x="119" y="132" textAnchor="middle" fill="var(--muted)" fontSize="11" fontFamily="var(--font-mono)">
            QUEUED WORK / CAPITAL
          </text>
          <path d="M214 75 L268 75" stroke="var(--rust)" strokeWidth="2.5" />
          <rect x="272" y="22" width="108" height="32" rx="4" fill="var(--rust)" />
          <rect x="272" y="96" width="108" height="32" rx="4" fill="var(--rust)" />
          <rect
            x="272"
            y="60"
            width="108"
            height="30"
            rx="4"
            fill="none"
            stroke="var(--rust)"
            strokeWidth="2"
            strokeDasharray="5 3"
          />
          <text
            x="326"
            y="79"
            textAnchor="middle"
            fill="var(--rust)"
            fontSize="11"
            fontWeight="700"
            fontFamily="var(--font-mono)"
          >
            NARROW GATE
          </text>
          <path d="M386 75 L452 75" stroke="var(--ink)" strokeWidth="2" />
          <rect x="460" y="48" width="152" height="54" rx="6" fill="var(--paper)" stroke="var(--ink)" strokeWidth="1.5" />
          <text
            x="536"
            y="72"
            textAnchor="middle"
            fill="var(--ink)"
            fontSize="11"
            fontWeight="700"
            fontFamily="var(--font-mono)"
          >
            ACTUAL THROUGHPUT
          </text>
          <text x="536" y="89" textAnchor="middle" fill="var(--muted)" fontSize="10" fontFamily="var(--font-mono)">
            paced by slowest move
          </text>
        </svg>
      )}

      {limit === "feedback_or_delay" && (
        <svg
          viewBox="0 0 640 150"
          role="img"
          aria-label={`Feedback and delay limit diagram for ${title}: a decision box drives real-world effect while a dashed rust return loop shows late correction.`}
        >
          <rect x="34" y="34" width="136" height="52" rx="6" fill="var(--paper)" stroke="var(--ink)" strokeWidth="1.5" />
          <text x="102" y="64" textAnchor="middle" fill="var(--ink)" fontSize="11" fontWeight="700" fontFamily="var(--font-mono)">
            DECISION (t = 0)
          </text>
          <path d="M170 60 L276 60" stroke="var(--ink)" strokeWidth="2" />
          <rect x="280" y="34" width="142" height="52" rx="6" fill="var(--sand)" stroke="var(--line-strong)" strokeWidth="1.5" />
          <text x="351" y="64" textAnchor="middle" fill="var(--ink)" fontSize="11" fontWeight="700" fontFamily="var(--font-mono)">
            REAL-WORLD EFFECT
          </text>
          <path d="M422 60 L506 60" stroke="var(--ink)" strokeWidth="2" />
          <rect x="510" y="34" width="102" height="52" rx="6" fill="var(--paper)" stroke="var(--rust)" strokeWidth="2" />
          <text x="561" y="57" textAnchor="middle" fill="var(--rust)" fontSize="11" fontWeight="700" fontFamily="var(--font-mono)">
            LATE SIGNAL
          </text>
          <text x="561" y="73" textAnchor="middle" fill="var(--muted)" fontSize="10" fontFamily="var(--font-mono)">
            t = +delay
          </text>
          <path
            d="M561 86 L561 124 L102 124 L102 88"
            fill="none"
            stroke="var(--rust)"
            strokeWidth="2"
            strokeDasharray="6 4"
          />
          <text x="332" y="117" textAnchor="middle" fill="var(--rust)" fontSize="11" fontWeight="700" fontFamily="var(--font-mono)">
            DELAY GAP → OVERSHOOT IF UNCHECKED
          </text>
        </svg>
      )}

      {limit === "sample_support" && (
        <svg
          viewBox="0 0 640 150"
          role="img"
          aria-label={`Sample support limit diagram for ${title}: tall observed bars on the left drop into a dashed rust empty zone in the rare tail.`}
        >
          <line x1="36" y1="118" x2="604" y2="118" stroke="var(--line-strong)" strokeWidth="1.5" />
          <rect x="64" y="78" width="48" height="40" rx="3" fill="var(--sand)" stroke="var(--line-strong)" />
          <rect x="124" y="42" width="48" height="76" rx="3" fill="var(--paper)" stroke="var(--ink)" />
          <rect x="184" y="28" width="48" height="90" rx="3" fill="var(--paper)" stroke="var(--ink)" />
          <rect x="244" y="48" width="48" height="70" rx="3" fill="var(--sand)" stroke="var(--line-strong)" />
          <rect x="304" y="84" width="48" height="34" rx="3" fill="var(--sand)" stroke="var(--line-strong)" />
          <rect
            x="384"
            y="44"
            width="198"
            height="74"
            rx="6"
            fill="none"
            stroke="var(--rust)"
            strokeWidth="2"
            strokeDasharray="6 4"
          />
          <text x="208" y="138" textAnchor="middle" fill="var(--muted)" fontSize="11" fontFamily="var(--font-mono)">
            DENSE OBSERVED CASES
          </text>
          <text x="483" y="77" textAnchor="middle" fill="var(--rust)" fontSize="11" fontWeight="700" fontFamily="var(--font-mono)">
            THIN / UNSEEN TAIL
          </text>
          <text x="483" y="95" textAnchor="middle" fill="var(--muted)" fontSize="10" fontFamily="var(--font-mono)">
            averages hide rare breaks
          </text>
        </svg>
      )}

      {limit === "boundary_constraint" && (
        <svg
          viewBox="0 0 640 150"
          role="img"
          aria-label={`Boundary constraint limit diagram for ${title}: feasible zone sits behind a solid vertical rust wall separating it from the blocked breach zone.`}
        >
          <rect x="36" y="34" width="320" height="86" rx="6" fill="var(--sand)" stroke="var(--line-strong)" strokeWidth="1.5" />
          <text x="196" y="68" textAnchor="middle" fill="var(--ink)" fontSize="12" fontWeight="700" fontFamily="var(--font-mono)">
            FEASIBLE ZONE
          </text>
          <text x="196" y="88" textAnchor="middle" fill="var(--muted)" fontSize="10" fontFamily="var(--font-mono)">
            budget, power, covenant, or conservation holds
          </text>
          <line x1="382" y1="20" x2="382" y2="132" stroke="var(--rust)" strokeWidth="4" />
          <text x="382" y="14" textAnchor="middle" fill="var(--rust)" fontSize="10" fontWeight="700" fontFamily="var(--font-mono)">
            HARD WALL
          </text>
          <rect
            x="404"
            y="34"
            width="200"
            height="86"
            rx="6"
            fill="none"
            stroke="var(--rust)"
            strokeWidth="2"
            strokeDasharray="6 4"
          />
          <text x="504" y="68" textAnchor="middle" fill="var(--rust)" fontSize="11" fontWeight="700" fontFamily="var(--font-mono)">
            BLOCKED / BREACH
          </text>
          <text x="504" y="88" textAnchor="middle" fill="var(--muted)" fontSize="10" fontFamily="var(--font-mono)">
            must hold, reserve, or stop
          </text>
        </svg>
      )}

      {limit === "incentive_or_proxy_gap" && (
        <svg
          viewBox="0 0 640 150"
          role="img"
          aria-label={`Incentive or proxy gap diagram for ${title}: a tall measured-proxy bar rises above a shorter real-outcome bar with a dashed rust uncovered gap.`}
        >
          <line x1="48" y1="122" x2="592" y2="122" stroke="var(--line-strong)" strokeWidth="1.5" />
          <rect x="96" y="28" width="150" height="94" rx="5" fill="var(--paper)" stroke="var(--ink)" strokeWidth="1.5" />
          <text x="171" y="68" textAnchor="middle" fill="var(--ink)" fontSize="11" fontWeight="700" fontFamily="var(--font-mono)">
            MEASURED PROXY
          </text>
          <text x="171" y="86" textAnchor="middle" fill="var(--muted)" fontSize="10" fontFamily="var(--font-mono)">
            what gets paid or scored
          </text>
          <rect x="394" y="72" width="150" height="50" rx="5" fill="var(--sand)" stroke="var(--line-strong)" strokeWidth="1.5" />
          <text x="469" y="96" textAnchor="middle" fill="var(--ink)" fontSize="11" fontWeight="700" fontFamily="var(--font-mono)">
            REAL OUTCOME
          </text>
          <text x="469" y="111" textAnchor="middle" fill="var(--muted)" fontSize="10" fontFamily="var(--font-mono)">
            what owners actually need
          </text>
          <rect
            x="394"
            y="28"
            width="150"
            height="40"
            rx="5"
            fill="none"
            stroke="var(--rust)"
            strokeWidth="2"
            strokeDasharray="6 4"
          />
          <text x="469" y="52" textAnchor="middle" fill="var(--rust)" fontSize="11" fontWeight="700" fontFamily="var(--font-mono)">
            UNCOVERED GAP
          </text>
          <path d="M254 48 L386 48" stroke="var(--rust)" strokeWidth="2" strokeDasharray="4 3" />
        </svg>
      )}

      <figcaption className="sd-os-plate__cap">
        <span>{caption}</span>
        <span>Limit · {label}</span>
      </figcaption>
    </figure>
  );
}
