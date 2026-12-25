"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  BookOpen,
  Compass,
  Download,
  ExternalLink,
  FileText,
  FlaskConical,
  Layers,
  Maximize2,
  Presentation,
  Scale,
  ShieldAlert,
  Sparkles,
  X,
} from "lucide-react";

export type CrowdingLevel = "low" | "medium" | "high";

export interface StartupArchetype {
  archetype: string;
  unique_value_proposition: string;
  crowding: CrowdingLevel;
}

export interface PatentLandscapeInfo {
  cpc_classes: string[];
  incumbent_thicket: string;
  open_ip_whitespace: string;
  verified_references: string[];
}

export interface StartupVertical {
  id: string;
  name: string;
  visual_plate?: string;
  fundamental_limit: string;
  sota_summary: string;
  problems_solved: string[];
  startup_archetypes: StartupArchetype[];
  white_spaces: string[];
  patent_landscape: PatentLandscapeInfo;
  horizon_3_to_5_years: string;
  disproof_test: string;
}

export interface StartupLandscapeData {
  review_status: string;
  claims_allowed: boolean;
  generated_date?: string;
  verticals: StartupVertical[];
}

export interface StartupPatentLandscapeProps {
  data: StartupLandscapeData;
  visualPlates?: Record<string, string>;
  dataSynced?: boolean;
}

const GALLERY_PLATES: { id: string; label: string; subtitle: string }[] = [
  {
    id: "whitespace_matrix",
    label: "White-Space Matrix",
    subtitle: "Incumbent crowding vs. underserved technical & commercial whitespace across 6 verticals",
  },
  {
    id: "patent_heatmap",
    label: "Patent & CPC Heatmap",
    subtitle: "Verified CPC patent thicket density vs. open freedom-to-operate IP corridors",
  },
  {
    id: "unit_economics_waterfall",
    label: "Unit Economics Waterfall",
    subtitle: "Measured cost-reduction levers from first-principles hardware & verification labs",
  },
  {
    id: "horizon_roadmap",
    label: "3–5 Year Horizon Roadmap",
    subtitle: "Staged 2027–2031 deployment milestones and falsifiable disproof checkpoints",
  },
];

const CROWDING_STYLES: Record<
  CrowdingLevel,
  { label: string; bg: string; border: string; color: string }
> = {
  low: {
    label: "Low Crowding",
    bg: "rgba(16,185,129,0.16)",
    border: "rgba(16,185,129,0.48)",
    color: "#6ee7b7",
  },
  medium: {
    label: "Medium Crowding",
    bg: "rgba(14,165,233,0.16)",
    border: "rgba(14,165,233,0.48)",
    color: "#7dd3fc",
  },
  high: {
    label: "High Crowding",
    bg: "rgba(245,158,11,0.16)",
    border: "rgba(245,158,11,0.48)",
    color: "#fcd34d",
  },
};

function normalizeCrowding(value: string): CrowdingLevel {
  const lower = value.toLowerCase();
  if (lower === "low" || lower === "medium" || lower === "high") return lower;
  return "medium";
}

function getDominantCrowding(archetypes: StartupArchetype[]): CrowdingLevel {
  if (archetypes.some((a) => normalizeCrowding(a.crowding) === "low")) {
    return "low";
  }
  if (archetypes.some((a) => normalizeCrowding(a.crowding) === "medium")) {
    return "medium";
  }
  return "high";
}

export default function StartupPatentLandscape({
  data,
  visualPlates,
  dataSynced = true,
}: StartupPatentLandscapeProps) {
  const availableGalleryPlates = useMemo(
    () => GALLERY_PLATES.filter((p) => Boolean(visualPlates?.[p.id])),
    [visualPlates]
  );

  const [activePlateId, setActivePlateId] = useState<string>(
    availableGalleryPlates[0]?.id ?? ""
  );
  const [verticalFilter, setVerticalFilter] = useState<string>("all");
  const [crowdingFilter, setCrowdingFilter] = useState<"all" | CrowdingLevel>("all");
  const [lightboxPlate, setLightboxPlate] = useState<{
    title: string;
    plateId: string;
    svg: string;
  } | null>(null);

  useEffect(() => {
    if (
      availableGalleryPlates.length > 0 &&
      !availableGalleryPlates.some((p) => p.id === activePlateId)
    ) {
      setActivePlateId(availableGalleryPlates[0].id);
    }
  }, [availableGalleryPlates, activePlateId]);

  useEffect(() => {
    if (!lightboxPlate) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setLightboxPlate(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [lightboxPlate]);

  const verticals = data.verticals ?? [];

  const filteredVerticals = useMemo(() => {
    return verticals.filter((v) => {
      if (verticalFilter !== "all" && v.id !== verticalFilter) return false;
      if (crowdingFilter !== "all") {
        const hasMatch = v.startup_archetypes.some(
          (a) => normalizeCrowding(a.crowding) === crowdingFilter
        );
        if (!hasMatch) return false;
      }
      return true;
    });
  }, [verticals, verticalFilter, crowdingFilter]);

  const totalArchetypes = verticals.reduce(
    (acc, v) => acc + v.startup_archetypes.length,
    0
  );
  const totalCpcCodes = useMemo(() => {
    const set = new Set<string>();
    for (const v of verticals) {
      for (const c of v.patent_landscape?.cpc_classes ?? []) {
        set.add(c);
      }
    }
    return set.size;
  }, [verticals]);

  const activeGalleryMeta =
    availableGalleryPlates.find((p) => p.id === activePlateId) ??
    availableGalleryPlates[0];
  const activeGallerySvg = activeGalleryMeta
    ? visualPlates?.[activeGalleryMeta.id]
    : undefined;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
      {/* Executive Header & Export Bar */}
      <section
        className="panel"
        style={{
          padding: "20px 22px",
          background:
            "radial-gradient(circle at 88% 12%, rgba(14,165,233,0.18), transparent 45%), radial-gradient(circle at 10% 90%, rgba(16,185,129,0.12), transparent 42%), #0b1020",
          border: "1px solid rgba(148,163,184,0.26)",
          color: "#f8fafc",
          display: "flex",
          flexDirection: "column",
          gap: "14px",
        }}
      >
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "space-between",
            alignItems: "flex-start",
            gap: "12px",
          }}
        >
          <div style={{ maxWidth: "74ch" }}>
            <div
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: "6px",
                fontSize: "11px",
                fontWeight: 700,
                letterSpacing: "0.09em",
                textTransform: "uppercase",
                color: "#38bdf8",
                marginBottom: "6px",
              }}
            >
              <Compass size={13} />
              Signal-Desk OS · Investor, Founder &amp; Enterprise Intelligence
            </div>
            <h1 style={{ margin: "0 0 6px", fontSize: "26px", lineHeight: 1.18, color: "#f8fafc" }}>
              Startup Landscape, White Spaces &amp; Patent Map
            </h1>
            <p style={{ margin: 0, fontSize: "14.5px", lineHeight: 1.55, color: "#cbd5e1" }}>
              Six frontier verticals mapped from hard physical limits down to startup archetypes,
              crowding levels, plain-language unit economics, verified CPC patent thickets vs. open
              IP corridors, and falsifiable 3–5 year disproof tests.
            </p>
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
            <span
              data-testid="provenance-pill"
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: "6px",
                fontFamily: "ui-monospace, monospace",
                fontSize: "11px",
                padding: "4px 10px",
                borderRadius: "999px",
                background: "rgba(245,158,11,0.14)",
                border: "1px solid rgba(245,158,11,0.45)",
                color: "#fcd34d",
              }}
            >
              <ShieldAlert size={12} />
              claims_allowed: {String(data.claims_allowed)} · {data.review_status}
            </span>
            <span
              style={{
                fontFamily: "ui-monospace, monospace",
                fontSize: "11px",
                padding: "4px 10px",
                borderRadius: "999px",
                background: "rgba(14,165,233,0.14)",
                border: "1px solid rgba(14,165,233,0.38)",
                color: "#7dd3fc",
              }}
            >
              {verticals.length} Verticals · {totalArchetypes} Archetypes · {totalCpcCodes} CPC Classes
            </span>
          </div>
        </div>

        {/* 1-Click Conference Deck & Executive Whitepaper Links */}
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            gap: "8px",
            paddingTop: "10px",
            borderTop: "1px solid rgba(148,163,184,0.2)",
          }}
        >
          <a
            href="/stage/decks/05-frontier-startup-whitespace-and-patent-deck.html"
            target="_blank"
            rel="noopener noreferrer"
            className="btn primary"
            style={{ fontSize: "12px", display: "inline-flex", alignItems: "center", gap: "6px" }}
          >
            <Presentation size={13} />
            Master Conference Deck (HTML)
            <ExternalLink size={12} />
          </a>
          <a
            href="/stage/pptx/05-frontier-startup-whitespace-and-patent-deck.pptx"
            download="05-frontier-startup-whitespace-and-patent-deck.pptx"
            className="btn"
            style={{
              fontSize: "12px",
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              borderColor: "rgba(16,185,129,0.5)",
              color: "#6ee7b7",
            }}
          >
            <Download size={13} />
            Download Deck (.pptx)
          </a>
          <a
            href="/stage/pdf/05-frontier-startup-whitespace-and-patent-deck.pdf"
            target="_blank"
            rel="noopener noreferrer"
            className="btn"
            style={{ fontSize: "12px", display: "inline-flex", alignItems: "center", gap: "6px" }}
          >
            <FileText size={13} />
            Conference Deck (PDF)
          </a>
          <a
            href="/stage/whitepapers/05-startup-landscape-whitespace-and-patent-whitepaper.html"
            target="_blank"
            rel="noopener noreferrer"
            className="btn"
            style={{
              fontSize: "12px",
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              borderColor: "rgba(56,189,248,0.45)",
              color: "#bae6fd",
            }}
          >
            <BookOpen size={13} />
            Executive Whitepaper (HTML)
          </a>
        </div>
      </section>

      {/* Interactive Visual Intelligence Gallery */}
      {availableGalleryPlates.length > 0 && activeGalleryMeta && activeGallerySvg && (
        <section
          className="panel"
          aria-label="Visual Intelligence Gallery"
          style={{
            padding: "16px 18px",
            display: "flex",
            flexDirection: "column",
            gap: "12px",
          }}
        >
          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              justifyContent: "space-between",
              alignItems: "center",
              gap: "10px",
            }}
          >
            <div>
              <div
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
                <Layers size={13} />
                Visual Intelligence Gallery ({availableGalleryPlates.length} Handcrafted SVG Plates)
              </div>
              <div style={{ fontSize: "12.5px", color: "var(--muted, #94a3b8)", marginTop: "2px" }}>
                {activeGalleryMeta.subtitle}
              </div>
            </div>

            <div role="tablist" aria-label="Visual intelligence plates" style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
              {availableGalleryPlates.map((plate) => {
                const isSelected = plate.id === activeGalleryMeta.id;
                return (
                  <button
                    key={plate.id}
                    type="button"
                    role="tab"
                    aria-selected={isSelected}
                    onClick={() => setActivePlateId(plate.id)}
                    className={isSelected ? "btn primary" : "btn"}
                    style={{ fontSize: "12px", padding: "5px 11px" }}
                  >
                    {plate.label}
                  </button>
                );
              })}
            </div>
          </div>

          <div
            data-testid={`gallery-plate-${activeGalleryMeta.id}`}
            style={{
              borderRadius: "12px",
              overflow: "hidden",
              background: "#060a14",
              border: "1px solid rgba(56,189,248,0.32)",
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: "10px",
                padding: "8px 14px",
                background: "rgba(15,23,42,0.92)",
                borderBottom: "1px solid rgba(148,163,184,0.18)",
              }}
            >
              <span
                style={{
                  fontFamily: "ui-monospace, monospace",
                  fontSize: "11px",
                  fontWeight: 700,
                  color: "#7dd3fc",
                  letterSpacing: "0.07em",
                  textTransform: "uppercase",
                }}
              >
                PLATE · {activeGalleryMeta.id.replace(/_/g, " ")}
              </span>
              <button
                type="button"
                className="btn"
                onClick={() =>
                  setLightboxPlate({
                    title: activeGalleryMeta.label,
                    plateId: activeGalleryMeta.id,
                    svg: activeGallerySvg,
                  })
                }
                style={{
                  fontSize: "11.5px",
                  padding: "3px 9px",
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
                overflowX: "auto",
              }}
              dangerouslySetInnerHTML={{ __html: activeGallerySvg }}
            />
          </div>
        </section>
      )}

      {/* Graceful Fallback Notice if startup-patent-landscape.json is not synced yet */}
      {(!dataSynced || verticals.length === 0) && (
        <section
          className="panel"
          data-testid="startup-landscape-fallback"
          style={{
            padding: "16px 18px",
            borderLeft: "4px solid #f59e0b",
            display: "flex",
            flexDirection: "column",
            gap: "6px",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: "8px", fontWeight: 700, fontSize: "14px" }}>
            <AlertTriangle size={16} color="#f59e0b" />
            Startup &amp; Patent Dataset Awaiting Local Sync
          </div>
          <p style={{ margin: 0, fontSize: "13px", opacity: 0.88 }}>
            <code>platform/frontend/src/data/startup-patent-landscape.json</code> has not been synced
            into this build yet. Run <code>python3 scripts/sync_studio_data.py</code> to populate all
            6 interactive verticals, CPC patent maps, and unit-economics models.
          </p>
        </section>
      )}

      {/* Interactive 6-Vertical Explorer Controls */}
      {verticals.length > 0 && (
        <section
          className="panel"
          style={{
            padding: "14px 16px",
            display: "flex",
            flexDirection: "column",
            gap: "12px",
          }}
        >
          <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: "7px" }}>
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
              Vertical:
            </span>
            <button
              type="button"
              onClick={() => setVerticalFilter("all")}
              className={verticalFilter === "all" ? "btn primary" : "btn"}
              style={{ fontSize: "12px", padding: "5px 11px", borderRadius: "999px" }}
            >
              All Verticals ({verticals.length})
            </button>
            {verticals.map((v) => (
              <button
                key={v.id}
                type="button"
                onClick={() => setVerticalFilter(v.id)}
                className={verticalFilter === v.id ? "btn primary" : "btn"}
                style={{ fontSize: "12px", padding: "5px 11px", borderRadius: "999px" }}
              >
                {v.name}
              </button>
            ))}
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: "7px" }}>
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
              Crowding:
            </span>
            {(["all", "low", "medium", "high"] as const).map((level) => (
              <button
                key={level}
                type="button"
                onClick={() => setCrowdingFilter(level)}
                className={crowdingFilter === level ? "btn primary" : "btn"}
                style={{ fontSize: "12px", padding: "4px 11px", borderRadius: "999px" }}
              >
                {level === "all"
                  ? "All Crowding"
                  : level === "low"
                  ? "Low"
                  : level === "medium"
                  ? "Medium"
                  : "High"}
              </button>
            ))}
          </div>
        </section>
      )}

      {/* Vertical Cards */}
      <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
        {filteredVerticals.map((vertical) => {
          const visibleArchetypes =
            crowdingFilter === "all"
              ? vertical.startup_archetypes
              : vertical.startup_archetypes.filter(
                  (a) => normalizeCrowding(a.crowding) === crowdingFilter
                );
          const dominantCrowding = getDominantCrowding(visibleArchetypes);
          const dominantStyle = CROWDING_STYLES[dominantCrowding];
          const verticalSvg = vertical.visual_plate
            ? visualPlates?.[vertical.visual_plate]
            : undefined;

          return (
            <article
              key={vertical.id}
              data-testid={`vertical-card-${vertical.id}`}
              className="panel"
              style={{
                padding: "20px 22px",
                display: "flex",
                flexDirection: "column",
                gap: "16px",
                borderTop: "3px solid #0ea5e9",
              }}
            >
              {/* Card Header */}
              <header
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  justifyContent: "space-between",
                  alignItems: "flex-start",
                  gap: "10px",
                  paddingBottom: "12px",
                  borderBottom: "1px solid var(--line, rgba(148,163,184,0.2))",
                }}
              >
                <div>
                  <h2 style={{ margin: "0 0 6px", fontSize: "20px", lineHeight: 1.25 }}>
                    {vertical.name}
                  </h2>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
                    <span
                      style={{
                        fontFamily: "ui-monospace, monospace",
                        fontSize: "11px",
                        fontWeight: 700,
                        padding: "3px 9px",
                        borderRadius: "999px",
                        background: "rgba(14,165,233,0.14)",
                        border: "1px solid rgba(14,165,233,0.38)",
                        color: "#7dd3fc",
                      }}
                    >
                      LIMIT: {vertical.fundamental_limit.replace(/_/g, " ").toUpperCase()}
                    </span>
                    <span
                      style={{
                        fontFamily: "ui-monospace, monospace",
                        fontSize: "11px",
                        fontWeight: 700,
                        padding: "3px 9px",
                        borderRadius: "999px",
                        background: dominantStyle.bg,
                        border: `1px solid ${dominantStyle.border}`,
                        color: dominantStyle.color,
                      }}
                    >
                      OPENING: {dominantStyle.label.toUpperCase()}
                    </span>
                  </div>
                </div>

                {verticalSvg && vertical.visual_plate && (
                  <button
                    type="button"
                    className="btn"
                    onClick={() =>
                      setLightboxPlate({
                        title: vertical.name,
                        plateId: vertical.visual_plate!,
                        svg: verticalSvg,
                      })
                    }
                    style={{
                      fontSize: "12px",
                      display: "inline-flex",
                      alignItems: "center",
                      gap: "6px",
                      borderColor: "rgba(56,189,248,0.45)",
                    }}
                  >
                    <Maximize2 size={13} />
                    Inspect Vertical SVG Plate
                  </button>
                )}
              </header>

              {/* Current Frontier (SOTA) & Customer Problems */}
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(290px, 1fr))",
                  gap: "14px",
                }}
              >
                <div
                  style={{
                    padding: "14px 16px",
                    borderRadius: "10px",
                    background: "rgba(14,165,233,0.06)",
                    border: "1px solid rgba(14,165,233,0.22)",
                  }}
                >
                  <div
                    style={{
                      fontFamily: "ui-monospace, monospace",
                      fontSize: "11px",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      letterSpacing: "0.08em",
                      color: "#38bdf8",
                      marginBottom: "6px",
                    }}
                  >
                    Current Frontier (SOTA)
                  </div>
                  <p style={{ margin: 0, fontSize: "13.5px", lineHeight: 1.58 }}>
                    {vertical.sota_summary}
                  </p>
                </div>

                <div
                  style={{
                    padding: "14px 16px",
                    borderRadius: "10px",
                    background: "rgba(255,255,255,0.025)",
                    border: "1px solid rgba(148,163,184,0.2)",
                  }}
                >
                  <div
                    style={{
                      fontFamily: "ui-monospace, monospace",
                      fontSize: "11px",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      letterSpacing: "0.08em",
                      color: "#94a3b8",
                      marginBottom: "6px",
                    }}
                  >
                    Customer &amp; Operator Problems Solved
                  </div>
                  <ul
                    style={{
                      margin: 0,
                      paddingLeft: "18px",
                      display: "flex",
                      flexDirection: "column",
                      gap: "6px",
                      fontSize: "13.5px",
                      lineHeight: 1.5,
                    }}
                  >
                    {vertical.problems_solved.map((prob, i) => (
                      <li key={i}>{prob}</li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* Startup Archetypes & Unique Value Propositions */}
              <div>
                <div
                  style={{
                    fontFamily: "ui-monospace, monospace",
                    fontSize: "11px",
                    fontWeight: 700,
                    textTransform: "uppercase",
                    letterSpacing: "0.08em",
                    color: "#38bdf8",
                    marginBottom: "8px",
                  }}
                >
                  Startup Archetypes &amp; Unique Value Propositions ({visibleArchetypes.length})
                </div>
                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))",
                    gap: "10px",
                  }}
                >
                  {visibleArchetypes.map((arch, idx) => {
                    const level = normalizeCrowding(arch.crowding);
                    const badge = CROWDING_STYLES[level];
                    return (
                      <div
                        key={idx}
                        style={{
                          padding: "12px 14px",
                          borderRadius: "10px",
                          background: "rgba(15,23,42,0.55)",
                          border: "1px solid rgba(148,163,184,0.22)",
                          display: "flex",
                          flexDirection: "column",
                          gap: "7px",
                        }}
                      >
                        <div
                          style={{
                            display: "flex",
                            justifyContent: "space-between",
                            alignItems: "flex-start",
                            gap: "8px",
                          }}
                        >
                          <strong style={{ fontSize: "13.5px", lineHeight: 1.35 }}>
                            {arch.archetype}
                          </strong>
                          <span
                            style={{
                              fontFamily: "ui-monospace, monospace",
                              fontSize: "10.5px",
                              fontWeight: 700,
                              padding: "2px 8px",
                              borderRadius: "999px",
                              whiteSpace: "nowrap",
                              background: badge.bg,
                              border: `1px solid ${badge.border}`,
                              color: badge.color,
                            }}
                          >
                            {level.toUpperCase()}
                          </span>
                        </div>
                        <p style={{ margin: 0, fontSize: "13px", lineHeight: 1.5, opacity: 0.9 }}>
                          {arch.unique_value_proposition}
                        </p>
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Underserved White Spaces & Plain Unit Economics */}
              <div
                style={{
                  padding: "14px 16px",
                  borderRadius: "10px",
                  background: "rgba(16,185,129,0.08)",
                  border: "1px solid rgba(16,185,129,0.32)",
                }}
              >
                <div
                  style={{
                    display: "inline-flex",
                    alignItems: "center",
                    gap: "6px",
                    fontFamily: "ui-monospace, monospace",
                    fontSize: "11px",
                    fontWeight: 700,
                    textTransform: "uppercase",
                    letterSpacing: "0.08em",
                    color: "#34d399",
                    marginBottom: "8px",
                  }}
                >
                  <Sparkles size={13} />
                  Underserved White Spaces &amp; Plain Unit Economics
                </div>
                <ul
                  style={{
                    margin: 0,
                    paddingLeft: "18px",
                    display: "flex",
                    flexDirection: "column",
                    gap: "6px",
                    fontSize: "13.5px",
                    lineHeight: 1.55,
                  }}
                >
                  {vertical.white_spaces.map((ws, i) => (
                    <li key={i}>{ws}</li>
                  ))}
                </ul>
              </div>

              {/* Verified Patent & CPC Map */}
              <div
                style={{
                  padding: "14px 16px",
                  borderRadius: "10px",
                  background: "rgba(15,23,42,0.42)",
                  border: "1px solid rgba(148,163,184,0.24)",
                  display: "flex",
                  flexDirection: "column",
                  gap: "12px",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    flexWrap: "wrap",
                    justifyContent: "space-between",
                    alignItems: "center",
                    gap: "8px",
                  }}
                >
                  <span
                    style={{
                      display: "inline-flex",
                      alignItems: "center",
                      gap: "6px",
                      fontFamily: "ui-monospace, monospace",
                      fontSize: "11px",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      letterSpacing: "0.08em",
                      color: "#38bdf8",
                    }}
                  >
                    <Scale size={13} />
                    Verified Patent &amp; CPC Map
                  </span>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
                    {(vertical.patent_landscape?.cpc_classes ?? []).map((cpc) => (
                      <span
                        key={cpc}
                        style={{
                          fontFamily: "ui-monospace, monospace",
                          fontSize: "11px",
                          fontWeight: 700,
                          padding: "2px 8px",
                          borderRadius: "6px",
                          background: "rgba(56,189,248,0.14)",
                          border: "1px solid rgba(56,189,248,0.4)",
                          color: "#bae6fd",
                        }}
                      >
                        CPC {cpc}
                      </span>
                    ))}
                  </div>
                </div>

                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
                    gap: "12px",
                  }}
                >
                  <div
                    style={{
                      padding: "10px 12px",
                      borderRadius: "8px",
                      background: "rgba(245,158,11,0.08)",
                      border: "1px solid rgba(245,158,11,0.28)",
                    }}
                  >
                    <div
                      style={{
                        fontFamily: "ui-monospace, monospace",
                        fontSize: "10.5px",
                        fontWeight: 700,
                        textTransform: "uppercase",
                        color: "#fcd34d",
                        marginBottom: "4px",
                      }}
                    >
                      Incumbent Patent Thicket
                    </div>
                    <p style={{ margin: 0, fontSize: "13px", lineHeight: 1.52 }}>
                      {vertical.patent_landscape?.incumbent_thicket}
                    </p>
                  </div>

                  <div
                    style={{
                      padding: "10px 12px",
                      borderRadius: "8px",
                      background: "rgba(16,185,129,0.08)",
                      border: "1px solid rgba(16,185,129,0.28)",
                    }}
                  >
                    <div
                      style={{
                        fontFamily: "ui-monospace, monospace",
                        fontSize: "10.5px",
                        fontWeight: 700,
                        textTransform: "uppercase",
                        color: "#6ee7b7",
                        marginBottom: "4px",
                      }}
                    >
                      Open IP White Space
                    </div>
                    <p style={{ margin: 0, fontSize: "13px", lineHeight: 1.52 }}>
                      {vertical.patent_landscape?.open_ip_whitespace}
                    </p>
                  </div>
                </div>

                {(vertical.patent_landscape?.verified_references?.length ?? 0) > 0 && (
                  <div style={{ fontSize: "12px", opacity: 0.9 }}>
                    <div
                      style={{
                        fontFamily: "ui-monospace, monospace",
                        fontSize: "10.5px",
                        fontWeight: 700,
                        textTransform: "uppercase",
                        color: "#94a3b8",
                        marginBottom: "4px",
                      }}
                    >
                      Verified Patent &amp; Industry References
                    </div>
                    <ul
                      style={{
                        margin: 0,
                        paddingLeft: "18px",
                        display: "flex",
                        flexDirection: "column",
                        gap: "3px",
                        fontFamily: "ui-monospace, monospace",
                        fontSize: "11.5px",
                      }}
                    >
                      {vertical.patent_landscape.verified_references.map((ref, idx) => (
                        <li key={idx}>{ref}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

              {/* Next 3–5 Year Horizon + Falsifiable Disproof Test */}
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
                  gap: "12px",
                }}
              >
                <div
                  style={{
                    padding: "12px 14px",
                    borderRadius: "10px",
                    background: "rgba(14,165,233,0.06)",
                    border: "1px solid rgba(14,165,233,0.24)",
                  }}
                >
                  <div
                    style={{
                      fontFamily: "ui-monospace, monospace",
                      fontSize: "10.5px",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      color: "#7dd3fc",
                      marginBottom: "5px",
                    }}
                  >
                    Next 3–5 Year Horizon (2027–2031)
                  </div>
                  <p style={{ margin: 0, fontSize: "13px", lineHeight: 1.54 }}>
                    {vertical.horizon_3_to_5_years}
                  </p>
                </div>

                <div
                  style={{
                    padding: "12px 14px",
                    borderRadius: "10px",
                    background: "rgba(244,63,94,0.07)",
                    border: "1px solid rgba(244,63,94,0.28)",
                  }}
                >
                  <div
                    style={{
                      display: "inline-flex",
                      alignItems: "center",
                      gap: "5px",
                      fontFamily: "ui-monospace, monospace",
                      fontSize: "10.5px",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      color: "#fda4af",
                      marginBottom: "5px",
                    }}
                  >
                    <FlaskConical size={12} />
                    Falsifiable Disproof Test
                  </div>
                  <p style={{ margin: 0, fontSize: "13px", lineHeight: 1.54 }}>
                    {vertical.disproof_test}
                  </p>
                </div>
              </div>
            </article>
          );
        })}
      </div>

      {/* Lightbox Modal for Expanded SVG Plates */}
      {lightboxPlate && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={`Expanded visual plate: ${lightboxPlate.title}`}
          onClick={() => setLightboxPlate(null)}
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
                  VISUAL PLATE · {lightboxPlate.plateId.replace(/[_-]+/g, " ")}
                </div>
                <div style={{ fontSize: "14px", fontWeight: 600, color: "#f8fafc" }}>
                  {lightboxPlate.title}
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
              dangerouslySetInnerHTML={{ __html: lightboxPlate.svg }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
