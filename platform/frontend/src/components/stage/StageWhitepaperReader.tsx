"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  BookOpen,
  Check,
  Copy,
  ExternalLink,
  FileText,
  Maximize2,
  Printer,
  ShieldAlert,
  Sparkles,
  X,
} from "lucide-react";
import { IsometricTopicIllustration } from "../conference/IsometricTopicIllustration";
import { StageMarkdown } from "./StageMarkdown";
import type { StageEdition, StageSection } from "./types";

type QuickFilterKey =
  | "all"
  | "zero"
  | "deep"
  | "horizon"
  | "commercial"
  | "boundaries";

const QUICK_FILTERS: { key: QuickFilterKey; label: string }[] = [
  { key: "all", label: "All Chapters" },
  { key: "zero", label: "Start From Zero" },
  { key: "deep", label: "Deep Analysis" },
  { key: "horizon", label: "Next 3–5 Years" },
  { key: "commercial", label: "Commercial Opportunities" },
  { key: "boundaries", label: "Boundaries & Pins" },
];

function matchesFilter(sec: StageSection, filter: QuickFilterKey): boolean {
  if (filter === "all") return true;
  const h = sec.heading.toLowerCase();
  if (filter === "zero") {
    return h.includes("start from zero") || h.startsWith("1.");
  }
  if (filter === "deep") {
    return (
      h.includes("deep") ||
      h.includes("analysis") ||
      h.includes("six hard") ||
      h.includes("pillar") ||
      h.startsWith("2.")
    );
  }
  if (filter === "horizon") {
    return sec.hasHorizon;
  }
  if (filter === "commercial") {
    return sec.hasCommercial;
  }
  if (filter === "boundaries") {
    return (
      h.includes("does not show") ||
      h.includes("boundar") ||
      h.includes("limit") ||
      h.includes("pin")
    );
  }
  return true;
}

export default function StageWhitepaperReader({
  editions,
  visualPlates,
}: {
  editions: StageEdition[];
  visualPlates?: Record<string, string>;
}) {
  const [selectedSlug, setSelectedSlug] = useState<string>(
    editions[0]?.slug ?? ""
  );
  const [activeFilter, setActiveFilter] = useState<QuickFilterKey>("all");
  const [readProgress, setReadProgress] = useState<number>(0);
  const [copied, setCopied] = useState<boolean>(false);
  const [lightboxOpen, setLightboxOpen] = useState<boolean>(false);

  // Sync from URL query param ?edition=<slug> on mount
  useEffect(() => {
    if (typeof window === "undefined") return;
    const params = new URLSearchParams(window.location.search);
    const qSlug = params.get("edition");
    if (qSlug && editions.some((e) => e.slug === qSlug)) {
      setSelectedSlug(qSlug);
    }
  }, [editions]);

  // Close lightbox on Escape key
  useEffect(() => {
    if (!lightboxOpen) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setLightboxOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [lightboxOpen]);

  // Top reading progress bar listener
  useEffect(() => {
    if (typeof window === "undefined") return;
    const onScroll = () => {
      const doc = document.documentElement;
      const max = Math.max(1, doc.scrollHeight - doc.clientHeight);
      setReadProgress(Math.min(100, Math.round((doc.scrollTop / max) * 100)));
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const active = useMemo(
    () => editions.find((e) => e.slug === selectedSlug) ?? editions[0],
    [editions, selectedSlug]
  );

  const visibleSections = useMemo(() => {
    if (!active) return [];
    const filtered = active.sections.filter((s) => matchesFilter(s, activeFilter));
    return filtered.length > 0 ? filtered : active.sections;
  }, [active, activeFilter]);

  if (!active) return null;

  const editionPlateSvg = active.visualPlateId
    ? visualPlates?.[active.visualPlateId]
    : undefined;

  const handleCopyShare = async () => {
    if (typeof window === "undefined") return;
    const url = new URL(window.location.href);
    url.searchParams.set("edition", active.slug);
    try {
      await navigator.clipboard.writeText(url.toString());
    } catch {
      // Clipboard may be unavailable in restricted contexts
    }
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1800);
  };

  const handleSelectEdition = (slug: string) => {
    setSelectedSlug(slug);
    setActiveFilter("all");
  };

  const handleQuickJump = (key: QuickFilterKey) => {
    setActiveFilter(key);
    if (key === "boundaries" && typeof document !== "undefined") {
      const el = document.getElementById("stage-evidence-pins");
      if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
      {/* Top sticky reading progress bar */}
      <div
        aria-label="Reading progress"
        style={{
          position: "fixed",
          top: 0,
          left: 0,
          right: 0,
          height: "3px",
          background: "rgba(148,163,184,0.14)",
          zIndex: 50,
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${readProgress}%`,
            background: "linear-gradient(90deg, #0ea5e9, #10b981)",
            transition: "width 120ms ease-out",
          }}
        />
      </div>

      {/* Top Editorial Action Bar */}
      <section
        className="panel"
        style={{
          padding: "14px 18px",
          background:
            "radial-gradient(circle at 90% 10%, rgba(14,165,233,0.14), transparent 45%), #0b1020",
          border: "1px solid rgba(148,163,184,0.24)",
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          justifyContent: "space-between",
          gap: "12px",
        }}
      >
        <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: "10px" }}>
          <span
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              fontSize: "11px",
              fontWeight: 700,
              letterSpacing: "0.08em",
              textTransform: "uppercase",
              color: "#38bdf8",
            }}
          >
            <BookOpen size={14} />
            Stage Whitepaper Edition ({editions.length} Fields)
          </span>
          <span
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              fontFamily: "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace",
              fontSize: "11px",
              padding: "3px 10px",
              borderRadius: "999px",
              background: "rgba(245,158,11,0.14)",
              border: "1px solid rgba(245,158,11,0.45)",
              color: "#fcd34d",
            }}
          >
            <ShieldAlert size={12} />
            claims_allowed: {String(active.claimsAllowed)} · {active.evidencePins.length} SHA-256 pins
          </span>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
          <a
            href={active.htmlUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="btn primary"
            style={{ fontSize: "12px", display: "inline-flex", alignItems: "center", gap: "6px" }}
          >
            <ExternalLink size={13} />
            Open Standalone HTML
          </a>
          {active.pdfUrl && (
            <a
              href={active.pdfUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="btn"
              style={{ fontSize: "12px", display: "inline-flex", alignItems: "center", gap: "6px" }}
            >
              <FileText size={13} />
              Download PDF
            </a>
          )}
          <button
            type="button"
            className="btn"
            onClick={() => window.print()}
            style={{ fontSize: "12px", display: "inline-flex", alignItems: "center", gap: "6px" }}
          >
            <Printer size={13} />
            Print / Save PDF
          </button>
          <button
            type="button"
            className="btn"
            onClick={handleCopyShare}
            style={{ fontSize: "12px", display: "inline-flex", alignItems: "center", gap: "6px" }}
          >
            {copied ? <Check size={13} /> : <Copy size={13} />}
            {copied ? "Copied Link" : "Copy Share Link"}
          </button>
        </div>
      </section>

      {/* Field Selector (Flagship + Topics 01-20) */}
      <section className="panel" style={{ padding: "14px 16px" }}>
        <div
          style={{
            fontSize: "11px",
            textTransform: "uppercase",
            letterSpacing: "0.08em",
            color: "var(--muted, #94a3b8)",
            fontWeight: 700,
            marginBottom: "8px",
          }}
        >
          Select Field Publication (Flagship + Topics 01–20)
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "7px" }}>
          {editions.map((ed) => {
            const isSelected = ed.slug === active.slug;
            const code = ed.topicNumber ? `T${ed.topicNumber}` : "FLAGSHIP";
            return (
              <button
                key={ed.slug}
                type="button"
                onClick={() => handleSelectEdition(ed.slug)}
                className={isSelected ? "btn primary" : "btn"}
                style={{ fontSize: "11.5px", padding: "5px 10px" }}
              >
                <strong>{code}</strong> · {ed.title.slice(0, 26)}
                {ed.title.length > 26 ? "…" : ""}
              </button>
            );
          })}
        </div>
      </section>

      {/* Quick-Filter / Jump Pills */}
      <section
        style={{
          display: "flex",
          flexWrap: "wrap",
          gap: "8px",
          alignItems: "center",
        }}
      >
        <span
          style={{
            fontSize: "11px",
            fontWeight: 700,
            textTransform: "uppercase",
            letterSpacing: "0.08em",
            color: "var(--muted, #94a3b8)",
            marginRight: "4px",
          }}
        >
          Jump / Filter:
        </span>
        {QUICK_FILTERS.map((f) => (
          <button
            key={f.key}
            type="button"
            onClick={() => handleQuickJump(f.key)}
            className={activeFilter === f.key ? "btn primary" : "btn"}
            style={{ fontSize: "12px", padding: "5px 12px", borderRadius: "999px" }}
          >
            {f.label}
          </button>
        ))}
      </section>

      {/* Main 2-Column Editorial Reader (Sticky Chapter Rail + Long-Form Publication) */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "minmax(210px, 240px) minmax(0, 1fr)",
          gap: "22px",
          alignItems: "start",
        }}
      >
        {/* Left Sticky Chapter Navigation Rail */}
        <aside
          className="panel"
          aria-label="Chapter navigation"
          style={{
            position: "sticky",
            top: "18px",
            padding: "16px",
            display: "flex",
            flexDirection: "column",
            gap: "12px",
          }}
        >
          <div
            style={{
              fontSize: "11px",
              textTransform: "uppercase",
              letterSpacing: "0.09em",
              color: "#38bdf8",
              fontWeight: 700,
            }}
          >
            Chapters ({active.sections.length})
          </div>
          <nav style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
            {active.sections.map((sec) => (
              <a
                key={sec.id}
                href={`#stage-sec-${sec.id}`}
                onClick={() => setActiveFilter("all")}
                style={{
                  fontSize: "12.5px",
                  lineHeight: 1.38,
                  color: "var(--ink, #e2e8f0)",
                  textDecoration: "none",
                  padding: "4px 6px",
                  borderRadius: "6px",
                  borderLeft: sec.hasHorizon
                    ? "2px solid #0ea5e9"
                    : sec.hasCommercial
                    ? "2px solid #10b981"
                    : "2px solid rgba(148,163,184,0.28)",
                }}
              >
                {sec.heading}
              </a>
            ))}
            {active.evidencePins.length > 0 && (
              <a
                href="#stage-evidence-pins"
                style={{
                  fontSize: "12px",
                  color: "#34d399",
                  textDecoration: "none",
                  padding: "4px 6px",
                  borderLeft: "2px solid #10b981",
                }}
              >
                SHA-256 Pin Ledger ({active.evidencePins.length})
              </a>
            )}
          </nav>

          <div
            style={{
              marginTop: "6px",
              paddingTop: "10px",
              borderTop: "1px solid var(--line, rgba(148,163,184,0.2))",
              fontFamily: "ui-monospace, monospace",
              fontSize: "11px",
              color: "var(--muted, #94a3b8)",
              display: "flex",
              flexDirection: "column",
              gap: "4px",
            }}
          >
            <span>Words: {active.wordCount.toLocaleString()}</span>
            <span>Limit: {active.primaryLimit.replace(/_/g, " ")}</span>
            <span>Source: {active.sourceFile}</span>
          </div>
        </aside>

        {/* Right Long-Form Whitepaper Body */}
        <article
          className="panel"
          style={{
            padding: "26px 30px",
            display: "flex",
            flexDirection: "column",
            gap: "22px",
          }}
        >
          <header
            style={{
              borderBottom: "1px solid var(--line, rgba(148,163,184,0.22))",
              paddingBottom: "18px",
            }}
          >
            <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", marginBottom: "10px" }}>
              <span
                style={{
                  fontFamily: "ui-monospace, monospace",
                  fontSize: "11px",
                  fontWeight: 700,
                  padding: "3px 9px",
                  borderRadius: "999px",
                  background: "rgba(14,165,233,0.16)",
                  color: "#7dd3fc",
                  border: "1px solid rgba(14,165,233,0.38)",
                }}
              >
                {active.topicNumber ? `TOPIC ${active.topicNumber}` : "FLAGSHIP EXECUTIVE EDITION"}
              </span>
              <span
                style={{
                  fontFamily: "ui-monospace, monospace",
                  fontSize: "11px",
                  fontWeight: 700,
                  padding: "3px 9px",
                  borderRadius: "999px",
                  background: "rgba(16,185,129,0.14)",
                  color: "#6ee7b7",
                  border: "1px solid rgba(16,185,129,0.38)",
                }}
              >
                PRIMARY LIMIT: {active.primaryLimit.replace(/_/g, " ").toUpperCase()}
              </span>
            </div>
            <h1 style={{ margin: "0 0 8px", fontSize: "28px", lineHeight: 1.18 }}>
              {active.title}
            </h1>
            <p className="muted" style={{ margin: 0, fontSize: "15.5px" }}>
              {active.subtitle}
            </p>
          </header>

          {/* Handcrafted SVG Visual Plate (when available) or 2.5D Isometric Fallback */}
          <div>
            {editionPlateSvg ? (
              <figure
                data-testid="whitepaper-visual-plate"
                style={{
                  margin: 0,
                  borderRadius: "12px",
                  overflow: "hidden",
                  background: "#060a14",
                  border: "1px solid rgba(56,189,248,0.34)",
                  boxShadow: "0 12px 30px rgba(0,0,0,0.28)",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: "10px",
                    padding: "9px 14px",
                    background: "rgba(15,23,42,0.92)",
                    borderBottom: "1px solid rgba(148,163,184,0.2)",
                  }}
                >
                  <span
                    style={{
                      fontFamily: "ui-monospace, monospace",
                      fontSize: "11px",
                      fontWeight: 700,
                      letterSpacing: "0.08em",
                      color: "#7dd3fc",
                      textTransform: "uppercase",
                    }}
                  >
                    VISUAL PLATE · {(active.visualPlateId ?? active.primaryLimit).replace(/[_-]+/g, " ")}
                  </span>
                  <button
                    type="button"
                    onClick={() => setLightboxOpen(true)}
                    className="btn"
                    style={{
                      fontSize: "11.5px",
                      padding: "4px 10px",
                      display: "inline-flex",
                      alignItems: "center",
                      gap: "5px",
                      borderColor: "rgba(56,189,248,0.45)",
                      color: "#bae6fd",
                    }}
                  >
                    <Maximize2 size={12} />
                    Expand Plate
                  </button>
                </div>
                <div
                  style={{
                    padding: "16px",
                    display: "flex",
                    justifyContent: "center",
                    alignItems: "center",
                  }}
                  dangerouslySetInnerHTML={{ __html: editionPlateSvg }}
                />
              </figure>
            ) : (
              <IsometricTopicIllustration
                limit={active.primaryLimit}
                topicTitle={active.title}
              />
            )}
          </div>

          {/* Sections */}
          {visibleSections.map((sec) => (
            <section
              key={sec.id}
              id={`stage-sec-${sec.id}`}
              style={{
                paddingTop: "14px",
                borderTop: "1px solid var(--line, rgba(148,163,184,0.18))",
              }}
            >
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  alignItems: "center",
                  justifyContent: "space-between",
                  gap: "8px",
                  marginBottom: "10px",
                }}
              >
                <h2 style={{ margin: 0, fontSize: "21px", lineHeight: 1.25 }}>
                  {sec.heading}
                </h2>
                <div style={{ display: "flex", gap: "6px" }}>
                  {sec.hasHorizon && (
                    <span
                      style={{
                        display: "inline-flex",
                        alignItems: "center",
                        gap: "4px",
                        fontSize: "11px",
                        fontFamily: "ui-monospace, monospace",
                        padding: "2px 8px",
                        borderRadius: "999px",
                        background: "rgba(14,165,233,0.14)",
                        color: "#7dd3fc",
                        border: "1px solid rgba(14,165,233,0.35)",
                      }}
                    >
                      <Sparkles size={11} /> Next 3–5 Years
                    </span>
                  )}
                  {sec.hasCommercial && (
                    <span
                      style={{
                        fontSize: "11px",
                        fontFamily: "ui-monospace, monospace",
                        padding: "2px 8px",
                        borderRadius: "999px",
                        background: "rgba(16,185,129,0.14)",
                        color: "#6ee7b7",
                        border: "1px solid rgba(16,185,129,0.35)",
                      }}
                    >
                      Commercial Opportunities
                    </span>
                  )}
                </div>
              </div>

              {sec.body && <StageMarkdown content={sec.body} />}

              {sec.subsections.map((sub) => (
                <div
                  key={sub.id}
                  id={`stage-sub-${sub.id}`}
                  style={{
                    marginTop: "16px",
                    padding: "14px 16px",
                    borderRadius: "10px",
                    background: "rgba(255,255,255,0.025)",
                    border: "1px solid rgba(148,163,184,0.16)",
                  }}
                >
                  <h3
                    style={{
                      margin: "0 0 8px",
                      fontSize: "16.5px",
                      color: "#7dd3fc",
                    }}
                  >
                    {sub.heading}
                  </h3>
                  <StageMarkdown content={sub.body} />
                </div>
              ))}
            </section>
          ))}

          {/* SHA-256 Evidence Pin Ledger */}
          {active.evidencePins.length > 0 && (
            <section
              id="stage-evidence-pins"
              style={{
                padding: "16px 18px",
                borderRadius: "10px",
                background: "rgba(16,185,129,0.06)",
                border: "1px solid rgba(16,185,129,0.3)",
              }}
            >
              <div
                style={{
                  fontSize: "11px",
                  fontFamily: "ui-monospace, monospace",
                  textTransform: "uppercase",
                  letterSpacing: "0.09em",
                  color: "#34d399",
                  fontWeight: 700,
                  marginBottom: "8px",
                }}
              >
                Pinned SHA-256 Evidence Ledger ({active.evidencePins.length} verified hashes)
              </div>
              <ul
                style={{
                  margin: 0,
                  padding: 0,
                  listStyle: "none",
                  display: "flex",
                  flexDirection: "column",
                  gap: "5px",
                  fontFamily: "ui-monospace, monospace",
                  fontSize: "12px",
                  color: "#a7f3d0",
                  wordBreak: "break-all",
                }}
              >
                {active.evidencePins.map((pin) => (
                  <li key={pin}>{pin}</li>
                ))}
              </ul>
            </section>
          )}
        </article>
      </div>

      {/* Expanded Visual Plate Lightbox Modal */}
      {lightboxOpen && editionPlateSvg && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={`Expanded visual plate for ${active.title}`}
          onClick={() => setLightboxOpen(false)}
          style={{
            position: "fixed",
            inset: 0,
            zIndex: 100,
            background: "rgba(2,6,23,0.88)",
            backdropFilter: "blur(6px)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            padding: "24px",
          }}
        >
          <div
            onClick={(e) => e.stopPropagation()}
            style={{
              width: "min(1140px, 95vw)",
              maxHeight: "90vh",
              display: "flex",
              flexDirection: "column",
              borderRadius: "14px",
              overflow: "hidden",
              background: "#070b17",
              border: "1px solid rgba(56,189,248,0.45)",
              boxShadow: "0 24px 64px rgba(0,0,0,0.65)",
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: "12px",
                padding: "12px 16px",
                background: "rgba(15,23,42,0.95)",
                borderBottom: "1px solid rgba(148,163,184,0.22)",
              }}
            >
              <div>
                <div
                  style={{
                    fontFamily: "ui-monospace, monospace",
                    fontSize: "11px",
                    fontWeight: 700,
                    letterSpacing: "0.08em",
                    color: "#38bdf8",
                    textTransform: "uppercase",
                  }}
                >
                  VISUAL PLATE · {(active.visualPlateId ?? active.primaryLimit).replace(/[_-]+/g, " ")}
                </div>
                <div style={{ fontSize: "14px", fontWeight: 600, color: "#f8fafc" }}>
                  {active.title}
                </div>
              </div>
              <button
                type="button"
                className="btn"
                onClick={() => setLightboxOpen(false)}
                aria-label="Close expanded plate"
                style={{
                  fontSize: "12px",
                  padding: "5px 10px",
                  display: "inline-flex",
                  alignItems: "center",
                  gap: "5px",
                }}
              >
                <X size={14} /> Close
              </button>
            </div>
            <div
              style={{
                padding: "20px",
                overflow: "auto",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
              dangerouslySetInnerHTML={{ __html: editionPlateSvg }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
