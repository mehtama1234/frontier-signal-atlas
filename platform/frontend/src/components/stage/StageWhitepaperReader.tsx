"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  Check,
  Copy,
  ExternalLink,
  FileText,
  Maximize2,
  Printer,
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

const EDITORIAL_SERIF =
  '"Source Serif 4", "Iowan Old Style", Charter, Georgia, serif';
const EDITORIAL_SANS = 'Inter, "IBM Plex Sans", sans-serif';
const EDITORIAL_MONO = '"JetBrains Mono", ui-monospace, monospace';
const SHADOW_SHEET =
  "var(--shadow-sheet, 0 1px 0 rgba(42, 31, 25, 0.05), 0 24px 48px -26px rgba(42, 31, 25, 0.38))";

function formatPlateLabel(plateId: string): string {
  return plateId.replace(/[_-]+/g, " ").toUpperCase();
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
  const [lightboxPlate, setLightboxPlate] = useState<{
    plateId: string;
    svg: string;
  } | null>(null);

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
    if (!lightboxPlate) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setLightboxPlate(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [lightboxPlate]);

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

  // Multi-figure visual plates: plate 0 in hero, plate 1 before section 2/3, plate 2 before Horizon/Commercial
  const availableSectionPlates = (active.sectionPlates ?? []).filter((id) =>
    Boolean(visualPlates?.[id])
  );
  const heroPlateId =
    availableSectionPlates[0] ??
    (active.visualPlateId && visualPlates?.[active.visualPlateId]
      ? active.visualPlateId
      : undefined);
  const heroPlateSvg = heroPlateId ? visualPlates?.[heroPlateId] : undefined;

  const inlinePlate1Id = availableSectionPlates[1];
  const inlinePlate2Id = availableSectionPlates[2];

  const inlinePlateBySectionIndex = new Map<number, string>();
  if (inlinePlate1Id && visibleSections.length >= 2) {
    const midIdx = visibleSections.length >= 3 ? 2 : 1;
    inlinePlateBySectionIndex.set(midIdx, inlinePlate1Id);
  }
  if (inlinePlate2Id && visibleSections.length >= 2) {
    const horizonOrCommercialIdx = visibleSections.findIndex(
      (sec, idx) =>
        idx > 0 &&
        !inlinePlateBySectionIndex.has(idx) &&
        (sec.hasHorizon || sec.hasCommercial)
    );
    const targetIdx =
      horizonOrCommercialIdx !== -1
        ? horizonOrCommercialIdx
        : !inlinePlateBySectionIndex.has(visibleSections.length - 1)
        ? visibleSections.length - 1
        : -1;
    if (targetIdx !== -1) {
      inlinePlateBySectionIndex.set(targetIdx, inlinePlate2Id);
    }
  }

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
    setLightboxPlate(null);
  };

  const handleQuickJump = (key: QuickFilterKey) => {
    setActiveFilter(key);
    if (key === "boundaries" && typeof document !== "undefined") {
      const el = document.getElementById("stage-evidence-pins");
      if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  };

  const renderPlateFigure = (
    plateId: string,
    svg: string,
    testId: string,
    figureLabel: string,
    figureNum: number
  ) => (
    <figure
      data-testid={testId}
      style={{
        margin: "8px 0 24px",
        borderRadius: "10px",
        overflow: "hidden",
        background: "#fbf8f2",
        border: "1px solid #dccfba",
        borderTop: "2px solid #9b4019",
        boxShadow: SHADOW_SHEET,
      }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: "10px",
          padding: "10px 16px",
          background: "#fbf8f2",
          borderBottom: "1px solid #dccfba",
        }}
      >
        <span
          style={{
            fontFamily: EDITORIAL_MONO,
            fontSize: "10.5px",
            fontWeight: 700,
            letterSpacing: "0.09em",
            color: "#6b5f54",
            textTransform: "uppercase",
          }}
        >
          {figureLabel} · {formatPlateLabel(plateId)}
        </span>
        <button
          type="button"
          onClick={() => setLightboxPlate({ plateId, svg })}
          className="btn"
          style={{
            fontSize: "11.5px",
            padding: "4px 10px",
            display: "inline-flex",
            alignItems: "center",
            gap: "5px",
            background: "#ece3d3",
            borderColor: "#dccfba",
            color: "#2a1f19",
          }}
        >
          <Maximize2 size={12} />
          Expand Plate
        </button>
      </div>
      <div
        style={{
          padding: "18px 20px",
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          background: "#fbf8f2",
        }}
        dangerouslySetInnerHTML={{ __html: svg }}
      />
      <figcaption
        style={{
          padding: "10px 18px 13px",
          borderTop: "1px solid #dccfba",
          fontFamily: EDITORIAL_SERIF,
          fontSize: "13px",
          fontStyle: "italic",
          color: "#54493f",
          lineHeight: 1.48,
        }}
      >
        Figure {figureNum} — {formatPlateLabel(plateId)}
      </figcaption>
    </figure>
  );

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        gap: "18px",
        color: "#211a16",
        fontFamily: EDITORIAL_SANS,
        fontVariantNumeric: "tabular-nums",
      }}
    >
      {/* Top sticky reading progress bar */}
      <div
        aria-label="Reading progress"
        style={{
          position: "fixed",
          top: 0,
          left: 0,
          right: 0,
          height: "3px",
          background: "#dccfba",
          zIndex: 50,
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${readProgress}%`,
            background: "#9b4019",
            transition: "width 120ms ease-out",
          }}
        />
      </div>

      {/* Top Editorial Action Bar */}
      <section
        className="panel"
        style={{
          padding: "18px 22px",
          background: "#2a1f19",
          border: "1px solid #211a16",
          borderRadius: "12px",
          boxShadow: SHADOW_SHEET,
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          justifyContent: "space-between",
          gap: "14px",
        }}
      >
        <div style={{ maxWidth: "68ch" }}>
          <div
            style={{
              fontFamily: EDITORIAL_SERIF,
              fontSize: "19px",
              fontWeight: 700,
              letterSpacing: "-0.015em",
              color: "#fbf8f2",
              lineHeight: 1.24,
            }}
          >
            {active.title}
          </div>
          <div style={{ fontSize: "13px", color: "#dccfba", marginTop: "4px", lineHeight: 1.48 }}>
            {active.subtitle}
          </div>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
          <a
            href={active.htmlUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="btn primary"
            style={{
              fontSize: "12px",
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              background: "#9b4019",
              borderColor: "#9b4019",
              color: "#fbf8f2",
            }}
          >
            <ExternalLink size={13} />
            Open HTML
          </a>
          {active.pdfUrl && (
            <a
              href={active.pdfUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="btn"
              style={{
                fontSize: "12px",
                display: "inline-flex",
                alignItems: "center",
                gap: "6px",
                background: "#211a16",
                borderColor: "#6b5f54",
                color: "#dccfba",
              }}
            >
              <FileText size={13} />
              Download PDF
            </a>
          )}
          <button
            type="button"
            className="btn"
            onClick={() => window.print()}
            style={{
              fontSize: "12px",
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              background: "#211a16",
              borderColor: "#6b5f54",
              color: "#f4ede1",
            }}
          >
            <Printer size={13} />
            Print / PDF
          </button>
          <button
            type="button"
            className="btn"
            onClick={handleCopyShare}
            style={{
              fontSize: "12px",
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              background: "#211a16",
              borderColor: "#6b5f54",
              color: "#f4ede1",
            }}
          >
            {copied ? <Check size={13} /> : <Copy size={13} />}
            {copied ? "Copied Link" : "Copy Link"}
          </button>
        </div>
      </section>

      {/* Report Selector */}
      <section
        className="panel"
        style={{
          padding: "14px 16px",
          background: "#fbf8f2",
          border: "1px solid #dccfba",
          borderRadius: "12px",
        }}
      >
        <div
          style={{
            fontSize: "12px",
            letterSpacing: "0.04em",
            color: "#6b5f54",
            fontWeight: 700,
            marginBottom: "8px",
          }}
        >
          Reports
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "7px" }}>
          {editions.map((ed) => {
            const isSelected = ed.slug === active.slug;
            return (
              <button
                key={ed.slug}
                type="button"
                onClick={() => handleSelectEdition(ed.slug)}
                className={isSelected ? "btn primary" : "btn"}
                style={{
                  fontSize: "11.5px",
                  padding: "5px 10px",
                  background: isSelected ? "#2a1f19" : "#ece3d3",
                  borderColor: isSelected ? "#2a1f19" : "#dccfba",
                  color: isSelected ? "#fbf8f2" : "#211a16",
                }}
              >
                {ed.title.slice(0, 32)}
                {ed.title.length > 32 ? "…" : ""}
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
            color: "#6b5f54",
            marginRight: "4px",
          }}
        >
          Jump / Filter:
        </span>
        {QUICK_FILTERS.map((f) => {
          const isSelected = activeFilter === f.key;
          return (
            <button
              key={f.key}
              type="button"
              onClick={() => handleQuickJump(f.key)}
              className={isSelected ? "btn primary" : "btn"}
              style={{
                fontSize: "12px",
                padding: "5px 12px",
                borderRadius: "999px",
                background: isSelected ? "#9b4019" : "#ece3d3",
                borderColor: isSelected ? "#9b4019" : "#dccfba",
                color: isSelected ? "#fbf8f2" : "#211a16",
              }}
            >
              {f.label}
            </button>
          );
        })}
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
            padding: "18px",
            background: "#fbf8f2",
            border: "1px solid #dccfba",
            borderRadius: "12px",
            boxShadow: SHADOW_SHEET,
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
              color: "#6b5f54",
              fontWeight: 700,
              paddingBottom: "8px",
              borderBottom: "1px solid #dccfba",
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
                  color: "#211a16",
                  textDecoration: "none",
                  padding: "4px 8px",
                  borderRadius: "6px",
                  background: sec.hasHorizon ? "#f6e9dc" : "transparent",
                  borderLeft: sec.hasHorizon
                    ? "2px solid #9b4019"
                    : sec.hasCommercial
                    ? "2px solid #2a1f19"
                    : "2px solid #dccfba",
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
                  color: "#2a1f19",
                  fontWeight: 600,
                  textDecoration: "none",
                  padding: "4px 8px",
                  borderLeft: "2px solid #6b5f54",
                }}
              >
                Verified Source Fingerprint Ledger ({active.evidencePins.length})
              </a>
            )}
          </nav>

          <div
            style={{
              marginTop: "6px",
              paddingTop: "10px",
              borderTop: "1px solid #dccfba",
              fontFamily: EDITORIAL_MONO,
              fontSize: "11px",
              color: "#54493f",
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
            padding: "30px 34px",
            background: "#fbf8f2",
            border: "1px solid #dccfba",
            borderRadius: "12px",
            boxShadow: SHADOW_SHEET,
            display: "flex",
            flexDirection: "column",
            gap: "24px",
          }}
        >
          <header
            style={{
              borderBottom: "1px solid #dccfba",
              paddingBottom: "20px",
            }}
          >
            <div
              aria-hidden="true"
              style={{
                width: "48px",
                height: "2px",
                background: "#9b4019",
                marginBottom: "12px",
              }}
            />
            <h1
              style={{
                margin: "0 0 10px",
                fontFamily: EDITORIAL_SERIF,
                fontWeight: 700,
                fontSize: "30px",
                lineHeight: 1.15,
                letterSpacing: "-0.02em",
                color: "#211a16",
              }}
            >
              {active.title}
            </h1>
            <p
              style={{
                margin: 0,
                fontFamily: EDITORIAL_SERIF,
                fontSize: "16px",
                color: "#54493f",
                lineHeight: 1.56,
                maxWidth: "68ch",
              }}
            >
              {active.subtitle}
            </p>
          </header>

          {/* Hero Visual Plate (plate 0 or visualPlateId) or 2.5D Isometric Fallback */}
          <div>
            {heroPlateId && heroPlateSvg ? (
              renderPlateFigure(
                heroPlateId,
                heroPlateSvg,
                "whitepaper-visual-plate",
                "FIGURE 01 · VISUAL PLATE",
                1
              )
            ) : (
              <IsometricTopicIllustration
                limit={active.primaryLimit}
                topicTitle={active.title}
              />
            )}
          </div>

          {/* Sections with Inline Multi-Figure Visual Storytelling */}
          {visibleSections.map((sec, secIdx) => {
            const inlinePlateId = inlinePlateBySectionIndex.get(secIdx);
            const inlinePlateSvg = inlinePlateId
              ? visualPlates?.[inlinePlateId]
              : undefined;
            const figureNum = inlinePlateId === inlinePlate1Id ? 2 : 3;
            const figureNumber =
              inlinePlateId === inlinePlate1Id ? "FIGURE 02" : "FIGURE 03";

            return (
              <React.Fragment key={sec.id}>
                {inlinePlateId && inlinePlateSvg && (
                  <div>
                    {renderPlateFigure(
                      inlinePlateId,
                      inlinePlateSvg,
                      `whitepaper-inline-plate-${inlinePlateId}`,
                      `${figureNumber} · INLINE PLATE`,
                      figureNum
                    )}
                  </div>
                )}

                <section
                  id={`stage-sec-${sec.id}`}
                  style={{
                    paddingTop: "18px",
                    borderTop: "1px solid #dccfba",
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      flexWrap: "wrap",
                      alignItems: "center",
                      justifyContent: "space-between",
                      gap: "8px",
                      marginBottom: "12px",
                    }}
                  >
                    <h2
                      style={{
                        margin: 0,
                        fontFamily: EDITORIAL_SERIF,
                        fontWeight: 700,
                        fontSize: "23px",
                        lineHeight: 1.22,
                        letterSpacing: "-0.015em",
                        color: "#211a16",
                      }}
                    >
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
                            fontFamily: EDITORIAL_MONO,
                            fontWeight: 700,
                            padding: "2px 8px",
                            borderRadius: "999px",
                            background: "#f6e9dc",
                            color: "#9b4019",
                            border: "1px solid #9b4019",
                          }}
                        >
                          <Sparkles size={11} /> Next 3–5 Years
                        </span>
                      )}
                      {sec.hasCommercial && (
                        <span
                          style={{
                            fontSize: "11px",
                            fontFamily: EDITORIAL_MONO,
                            fontWeight: 700,
                            padding: "2px 8px",
                            borderRadius: "999px",
                            background: "#ece3d3",
                            color: "#2a1f19",
                            border: "1px solid #dccfba",
                          }}
                        >
                          Commercial Opportunities
                        </span>
                      )}
                    </div>
                  </div>

                  {sec.body && (
                    <div style={{ maxWidth: "68ch" }}>
                      <StageMarkdown content={sec.body} />
                    </div>
                  )}

                  {sec.subsections.map((sub) => (
                    <div
                      key={sub.id}
                      id={`stage-sub-${sub.id}`}
                      style={{
                        marginTop: "18px",
                        padding: "16px 18px",
                        borderRadius: "10px",
                        background: "#f4ede1",
                        border: "1px solid #dccfba",
                      }}
                    >
                      <h3
                        style={{
                          margin: "0 0 8px",
                          fontFamily: EDITORIAL_SERIF,
                          fontWeight: 700,
                          fontSize: "18px",
                          lineHeight: 1.28,
                          color: "#2a1f19",
                        }}
                      >
                        {sub.heading}
                      </h3>
                      <div style={{ maxWidth: "68ch" }}>
                        <StageMarkdown content={sub.body} />
                      </div>
                    </div>
                  ))}
                </section>
              </React.Fragment>
            );
          })}

          {/* SHA-256 Evidence Pin Ledger */}
          {active.evidencePins.length > 0 && (
            <section
              id="stage-evidence-pins"
              style={{
                padding: "16px 18px",
                borderRadius: "10px",
                background: "#ece3d3",
                border: "1px solid #dccfba",
              }}
            >
              <div
                style={{
                  fontSize: "11px",
                  fontFamily: EDITORIAL_MONO,
                  textTransform: "uppercase",
                  letterSpacing: "0.09em",
                  color: "#2a1f19",
                  fontWeight: 700,
                  marginBottom: "8px",
                }}
              >
                Verified Source Fingerprint Ledger ({active.evidencePins.length} verified fingerprints)
              </div>
              <ul
                style={{
                  margin: 0,
                  padding: 0,
                  listStyle: "none",
                  display: "flex",
                  flexDirection: "column",
                  gap: "5px",
                  fontFamily: EDITORIAL_MONO,
                  fontSize: "12px",
                  color: "#54493f",
                  wordBreak: "break-all",
                }}
              >
                {active.evidencePins.map((pin) => (
                  <li key={pin}>{pin}</li>
                ))}
              </ul>
            </section>
          )}

          <footer
            style={{
              paddingTop: "14px",
              borderTop: "1px solid #dccfba",
              fontFamily: EDITORIAL_MONO,
              fontSize: "11px",
              color: "#6b5f54",
            }}
          >
            {active.claimsAllowed
              ? "Reviewed · claims_allowed: true"
              : "Draft — awaiting human review · Draft only (awaiting human sign-off)"}
          </footer>
        </article>
      </div>

      {/* Expanded Visual Plate Lightbox Modal */}
      {lightboxPlate && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={`Expanded visual plate for ${active.title}`}
          onClick={() => setLightboxPlate(null)}
          style={{
            position: "fixed",
            inset: 0,
            zIndex: 100,
            background: "rgba(42, 31, 25, 0.82)",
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
              background: "#fbf8f2",
              border: "1px solid #dccfba",
              boxShadow: SHADOW_SHEET,
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: "12px",
                padding: "12px 16px",
                background: "#ece3d3",
                borderBottom: "1px solid #dccfba",
              }}
            >
              <div>
                <div
                  style={{
                    fontFamily: EDITORIAL_MONO,
                    fontSize: "11px",
                    fontWeight: 700,
                    letterSpacing: "0.08em",
                    color: "#9b4019",
                    textTransform: "uppercase",
                  }}
                >
                  VISUAL PLATE · {formatPlateLabel(lightboxPlate.plateId)}
                </div>
                <div
                  style={{
                    fontFamily: EDITORIAL_SERIF,
                    fontSize: "16px",
                    fontWeight: 700,
                    color: "#211a16",
                  }}
                >
                  {active.title}
                </div>
              </div>
              <button
                type="button"
                className="btn"
                onClick={() => setLightboxPlate(null)}
                aria-label="Close expanded plate"
                style={{
                  fontSize: "12px",
                  padding: "5px 10px",
                  display: "inline-flex",
                  alignItems: "center",
                  gap: "5px",
                  background: "#fbf8f2",
                  borderColor: "#dccfba",
                  color: "#211a16",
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
                background: "#fbf8f2",
              }}
              dangerouslySetInnerHTML={{ __html: lightboxPlate.svg }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
