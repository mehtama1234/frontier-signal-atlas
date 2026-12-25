"use client";

import type { ReactNode } from "react";

export function OpeningBand({
  kicker,
  title,
  dek,
}: {
  kicker?: string;
  title: ReactNode;
  dek?: string;
}) {
  return (
    <section className="sd-opening-band panel" style={{ padding: "18px 20px" }}>
      {kicker ? (
        <div
          style={{
            fontSize: "11px",
            textTransform: "uppercase",
            letterSpacing: "0.08em",
            color: "var(--teal, #78e4c1)",
            fontWeight: 700,
            marginBottom: "6px",
          }}
        >
          {kicker}
        </div>
      ) : null}
      <h1 style={{ margin: "0 0 8px", fontSize: "24px", lineHeight: 1.25 }}>{title}</h1>
      {dek ? (
        <p className="muted" style={{ margin: 0, maxWidth: "80ch", lineHeight: 1.55 }}>
          {dek}
        </p>
      ) : null}
    </section>
  );
}

export function BoundaryNote({ children }: { children: ReactNode }) {
  return (
    <div
      role="note"
      className="sd-boundary-note"
      style={{
        padding: "10px 14px",
        borderRadius: "8px",
        borderLeft: "3px solid var(--teal, #78e4c1)",
        background: "rgba(120, 228, 193, 0.08)",
        fontSize: "13px",
        lineHeight: 1.5,
      }}
    >
      {children}
    </div>
  );
}

export function Badge({
  kind = "count",
  label,
  children,
}: {
  kind?: string;
  label?: string;
  children?: ReactNode;
}) {
  return (
    <span
      className={`sd-badge sd-badge-${kind}`}
      aria-label={label}
      title={label}
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: "4px",
        padding: "3px 9px",
        borderRadius: "999px",
        fontSize: "12px",
        fontWeight: 600,
        border: "1px solid var(--line, #2a3441)",
        background: "rgba(120, 228, 193, 0.12)",
        color: "var(--teal, #78e4c1)",
      }}
    >
      {children ?? label}
    </span>
  );
}

export function StatusTag({
  kind = "reading",
  children,
}: {
  kind?: "company" | "reading" | string;
  children?: ReactNode;
}) {
  const isVerified = kind === "company";
  return (
    <span
      className={`sd-status-tag sd-status-${kind}`}
      style={{
        display: "inline-flex",
        alignItems: "center",
        padding: "2px 8px",
        borderRadius: "6px",
        fontSize: "11.5px",
        fontWeight: 600,
        border: "1px solid var(--line, #2a3441)",
        background: isVerified ? "rgba(120, 228, 193, 0.16)" : "rgba(245, 158, 11, 0.14)",
        color: isVerified ? "var(--teal, #78e4c1)" : "#f59e0b",
      }}
    >
      {children}
    </span>
  );
}

export interface ArchBlock {
  id: string;
  name: string;
  kind: "outside" | "service" | "store" | "role" | string;
  does: string;
  x: number;
  y: number;
}

export interface ArchFlow {
  from: string;
  to: string;
  what: string;
}

export interface TrustZone {
  id: string;
  name: string;
  trust: "untrusted" | "staff" | "published" | string;
  blocks: string[];
}

export function ArchitectureDiagram({
  title,
  system,
  blocks,
  flows,
  zones,
  height = 420,
}: {
  title: string;
  system?: string;
  blocks: ArchBlock[];
  flows: ArchFlow[];
  zones?: TrustZone[];
  example?: boolean;
  height?: number;
}) {
  const blockMap = new Map(blocks.map((b) => [b.id, b]));
  const bw = 200;
  const bh = 96;

  return (
    <div className="sd-arch-diagram">
      <div style={{ marginBottom: "10px" }}>
        {system ? (
          <div style={{ fontSize: "11px", textTransform: "uppercase", letterSpacing: "0.08em", color: "var(--muted)" }}>
            {system}
          </div>
        ) : null}
        <h3 style={{ margin: "2px 0 0", fontSize: "16px" }}>{title}</h3>
      </div>
      <div className="sd-board-svg-wrap">
        <svg
          className="sd-board-svg"
          viewBox={`0 0 840 ${height}`}
          role="img"
          aria-label={title}
        >
          <defs>
            <marker id="sd-arch-arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
              <path d="M0,0 L8,4 L0,8 Z" fill="#78e4c1" />
            </marker>
          </defs>
          {(zones ?? []).map((zone) => {
            const zBlocks = zone.blocks.map((id) => blockMap.get(id)).filter((b): b is ArchBlock => Boolean(b));
            if (!zBlocks.length) return null;
            const minX = Math.min(...zBlocks.map((b) => b.x)) - 14;
            const minY = Math.min(...zBlocks.map((b) => b.y)) - 26;
            const maxX = Math.max(...zBlocks.map((b) => b.x + bw)) + 14;
            const maxY = Math.max(...zBlocks.map((b) => b.y + bh)) + 14;
            return (
              <g key={zone.id}>
                <rect
                  x={minX}
                  y={minY}
                  width={maxX - minX}
                  height={maxY - minY}
                  rx="10"
                  fill="rgba(120, 228, 193, 0.04)"
                  stroke="#314155"
                  strokeDasharray="5 4"
                />
                <text x={minX + 10} y={minY + 16} fill="#93a4b8" fontSize="11" fontWeight="600">
                  {zone.name} ({zone.trust})
                </text>
              </g>
            );
          })}
          {flows.map((flow, idx) => {
            const src = blockMap.get(flow.from);
            const dst = blockMap.get(flow.to);
            if (!src || !dst) return null;
            const x1 = src.x + bw / 2;
            const y1 = src.y + bh / 2;
            const x2 = dst.x + bw / 2;
            const y2 = dst.y + bh / 2;
            const mx = (x1 + x2) / 2;
            const my = (y1 + y2) / 2;
            return (
              <g key={`${flow.from}-${flow.to}-${idx}`}>
                <line
                  x1={x1}
                  y1={y1}
                  x2={x2}
                  y2={y2}
                  stroke="#78e4c1"
                  strokeOpacity="0.55"
                  strokeWidth="1.6"
                  markerEnd="url(#sd-arch-arrow)"
                />
                <text x={mx} y={my - 4} textAnchor="middle" fill="#cbd5e1" fontSize="10">
                  {flow.what}
                </text>
              </g>
            );
          })}
          {blocks.map((block) => (
            <g key={block.id} transform={`translate(${block.x}, ${block.y})`}>
              <rect
                width={bw}
                height={bh}
                rx="8"
                fill="#111926"
                stroke={block.kind === "role" ? "#f59e0b" : "#3a506b"}
                strokeWidth="1.4"
              />
              <text x="12" y="22" fill="#78e4c1" fontSize="10" fontWeight="700">
                {block.kind.toUpperCase()}
              </text>
              <text x="12" y="40" fill="#f8fafc" fontSize="13" fontWeight="700">
                {block.name}
              </text>
              <foreignObject x="12" y="46" width={bw - 24} height={bh - 52}>
                <div style={{ fontSize: "10.5px", lineHeight: 1.35, color: "#9fb0c3" }}>{block.does}</div>
              </foreignObject>
            </g>
          ))}
        </svg>
      </div>
    </div>
  );
}

export function TitleSlide({
  alt,
  area,
  title,
  subtitle,
  footer,
}: {
  alt?: string;
  area?: string;
  title: string;
  subtitle?: string;
  footer?: string;
}) {
  return (
    <section
      aria-label={alt || title}
      className="sd-title-slide"
      style={{
        padding: "20px",
        borderRadius: "10px",
        border: "1px solid var(--line, #d9cdba)",
        background: "var(--sand, #ece4d5)",
        color: "var(--ink, #2b2622)",
      }}
    >
      {area ? <div style={{ fontSize: "11px", color: "var(--rust, #9a4a22)", fontWeight: 700, marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.06em" }}>{area}</div> : null}
      <h3 style={{ margin: "0 0 8px", fontSize: "20px", color: "var(--espresso, #3a2e26)" }}>{title}</h3>
      {subtitle ? <p style={{ margin: "0 0 12px", fontSize: "13.5px", lineHeight: 1.55, color: "var(--muted, #5a5047)" }}>{subtitle}</p> : null}
      {footer ? <div style={{ fontSize: "11.5px", color: "var(--muted, #5a5047)" }}>{footer}</div> : null}
    </section>
  );
}

export function DoesNotShowSlide({
  alt,
  heading,
  points,
  status,
  note,
}: {
  alt?: string;
  heading: string;
  points: string[];
  status?: string;
  note?: string;
}) {
  return (
    <section
      aria-label={alt || heading}
      className="sd-does-not-show-slide"
      style={{
        padding: "16px 20px",
        borderRadius: "10px",
        border: "1px solid var(--line, #2a3441)",
        background: "rgba(245, 158, 11, 0.06)",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "8px", marginBottom: "8px" }}>
        <h4 style={{ margin: 0, fontSize: "15px" }}>{heading}</h4>
        {status ? <StatusTag kind={status}>{status}</StatusTag> : null}
      </div>
      <ul className="sd-list">
        {points.map((pt, i) => (
          <li key={i}>{pt}</li>
        ))}
      </ul>
      {note ? <div style={{ marginTop: "8px", fontSize: "12px", color: "var(--muted)" }}>{note}</div> : null}
    </section>
  );
}

const CHECKLIST_ITEMS = [
  "Plain-language Layer 1 answer has zero unanchored jargon.",
  "Analogy boundary (what_analogy_does_not_preserve) is explicitly stated.",
  "Verified source fingerprint and human sign-off status checked before external sharing.",
] as const;

export function ExportChecklist({
  alt,
  onAltChange,
  hand,
  onHandChange,
  onExport,
}: {
  alt: string;
  onAltChange: (value: string) => void;
  hand: [boolean, boolean, boolean];
  onHandChange: (next: [boolean, boolean, boolean]) => void;
  onExport: (format: "pdf" | "html", openChecks: number) => void;
}) {
  const openChecks = hand.filter((checked) => !checked).length;

  return (
    <div
      className="sd-export-checklist"
      style={{
        padding: "14px 16px",
        borderRadius: "8px",
        border: "1px solid var(--line, #2a3441)",
        display: "grid",
        gap: "10px",
      }}
    >
      <div style={{ fontWeight: 700, fontSize: "13px" }}>Pre-Export Verification Checklist</div>
      <label style={{ display: "grid", gap: "4px", fontSize: "12.5px" }}>
        <span>Figure alt text</span>
        <input
          type="text"
          className="palette-input"
          value={alt}
          onChange={(e) => onAltChange(e.target.value)}
        />
      </label>
      <div style={{ display: "grid", gap: "6px" }}>
        {CHECKLIST_ITEMS.map((item, idx) => (
          <label key={item} style={{ display: "flex", gap: "8px", alignItems: "center", fontSize: "12.5px", cursor: "pointer" }}>
            <input
              type="checkbox"
              checked={hand[idx]}
              onChange={(e) => {
                const next: [boolean, boolean, boolean] = [...hand] as [boolean, boolean, boolean];
                next[idx] = e.target.checked;
                onHandChange(next);
              }}
            />
            <span>{item}</span>
          </label>
        ))}
      </div>
      <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", alignItems: "center" }}>
        <button type="button" className="btn-inline" onClick={() => onExport("pdf", openChecks)}>
          Export Study Brief (PDF / Print)
        </button>
        <button type="button" className="btn-inline" onClick={() => onExport("html", openChecks)}>
          Export Standalone HTML
        </button>
        <span className="muted" style={{ fontSize: "12px" }}>
          {openChecks === 0 ? "All checks confirmed" : `${openChecks} open manual check${openChecks === 1 ? "" : "s"}`}
        </span>
      </div>
    </div>
  );
}

const SIX_LIMITS = [
  { id: "information", label: "Information", summary: "Missing, noisy, or aliased measurements cap identifiability." },
  { id: "waiting_or_movement", label: "Waiting or Movement", summary: "Memory wire speed, network hops, and queueing dominate runtime." },
  { id: "feedback_or_delay", label: "Feedback or Delay", summary: "Stale state and control lag destabilize closed-loop updates." },
  { id: "sample_support", label: "Sample Support", summary: "Sparse tail coverage causes silent out-of-distribution failure." },
  { id: "boundary_constraint", label: "Boundary Constraint", summary: "Conservation laws, geometry, and hard safety invariants restrict feasible moves." },
  { id: "incentive_or_proxy_gap", label: "Incentive or Proxy Gap", summary: "Agents optimize the proxy metric rather than the true objective." },
] as const;

export function XrLimitBoard() {
  return (
    <div className="sd-xrlimit-board">
      <h3 style={{ margin: "0 0 10px", fontSize: "15px" }}>Cross-Repo Fundamental Limit Map (XrLimit)</h3>
      <div className="sd-grid-3">
        {SIX_LIMITS.map((limit) => (
          <div
            key={limit.id}
            style={{
              padding: "12px",
              borderRadius: "8px",
              border: "1px solid var(--line, #2a3441)",
              background: "rgba(127, 127, 127, 0.05)",
            }}
          >
            <div style={{ fontWeight: 700, fontSize: "13px", color: "var(--teal, #78e4c1)", marginBottom: "4px" }}>
              {limit.label}
            </div>
            <div style={{ fontSize: "12.5px", lineHeight: 1.45 }}>{limit.summary}</div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function CnBeforeAfterBoard() {
  return (
    <div className="sd-before-after-board">
      <h3 style={{ margin: "0 0 10px", fontSize: "15px" }}>Before / After Causal Mechanism Board</h3>
      <div className="sd-grid-2">
        <div style={{ padding: "12px", borderRadius: "8px", border: "1px solid var(--line, #2a3441)" }}>
          <div style={{ fontWeight: 700, fontSize: "12px", color: "#f59e0b", marginBottom: "6px" }}>BEFORE (Unpinned Summary)</div>
          <p style={{ margin: 0, fontSize: "13px", lineHeight: 1.5 }}>
            Circular claims (&ldquo;more robust&rdquo;, &ldquo;better performance&rdquo;) with no pinned source hash, no disproof test, and hidden analogy breakdowns.
          </p>
        </div>
        <div style={{ padding: "12px", borderRadius: "8px", border: "1px solid var(--teal, #78e4c1)" }}>
          <div style={{ fontWeight: 700, fontSize: "12px", color: "var(--teal, #78e4c1)", marginBottom: "6px" }}>AFTER (5-Rung Why-Ladder + MML)</div>
          <p style={{ margin: 0, fontSize: "13px", lineHeight: 1.5 }}>
            Verified source fingerprint, everyday-words-first Layer 1 answer, explicit analogy boundary, fundamental physical limit, and falsifiable disproof test.
          </p>
        </div>
      </div>
    </div>
  );
}
