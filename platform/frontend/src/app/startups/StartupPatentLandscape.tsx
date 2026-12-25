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
  Sparkles,
  X,
} from "lucide-react";

const EDITORIAL_SERIF =
  '"Source Serif 4", "Iowan Old Style", Charter, Georgia, serif';
const EDITORIAL_SANS = 'Inter, "IBM Plex Sans", sans-serif';
const EDITORIAL_MONO = '"JetBrains Mono", ui-monospace, monospace';
const SHADOW_SHEET =
  "var(--shadow-sheet, 0 1px 0 rgba(42, 31, 25, 0.05), 0 24px 48px -26px rgba(42, 31, 25, 0.38))";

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
    label: "Crowding vs. White Space",
    subtitle: "Where incumbents pile up versus where open room sits across all 6 verticals",
  },
  {
    id: "patent_heatmap",
    label: "Patent Density & Open Room",
    subtitle: "Verified CPC patent thickets alongside open freedom-to-operate corridors",
  },
  {
    id: "unit_economics_waterfall",
    label: "Plain-Math Cost Drops",
    subtitle: "Measured unit-cost drops from first-principles hardware and verification labs",
  },
  {
    id: "horizon_roadmap",
    label: "2026–2031 Milestones",
    subtitle: "Staged 5-year deployment checkpoints and falsifiable disproof dates",
  },
  {
    id: "diagram_build_vs_buy_moat",
    label: "Build vs. Buy Value Stack",
    subtitle: "Where teams should buy off-the-shelf versus build a lasting edge",
  },
  {
    id: "six_limits_radar",
    label: "Six Hard Walls",
    subtitle: "The six physical, data, time, and incentive limits governing every frontier bet",
  },
];

const CROWDING_STYLES: Record<
  CrowdingLevel,
  { label: string; bg: string; border: string; color: string }
> = {
  low: {
    label: "Low Crowding",
    bg: "#2a1f19",
    border: "#211a16",
    color: "#dccfba",
  },
  medium: {
    label: "Medium Crowding",
    bg: "#ece3d3",
    border: "#dccfba",
    color: "#54493f",
  },
  high: {
    label: "High Crowding",
    bg: "#f6e9dc",
    border: "#9b4019",
    color: "#9b4019",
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

  const activeGalleryMeta =
    availableGalleryPlates.find((p) => p.id === activePlateId) ??
    availableGalleryPlates[0];
  const activeGallerySvg = activeGalleryMeta
    ? visualPlates?.[activeGalleryMeta.id]
    : undefined;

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
      {/* Executive Header & Export Bar */}
      <section
        className="panel"
        style={{
          padding: "24px 26px",
          background: "#2a1f19",
          border: "1px solid #211a16",
          borderRadius: "14px",
          boxShadow: SHADOW_SHEET,
          color: "#f4ede1",
          display: "flex",
          flexDirection: "column",
          gap: "14px",
        }}
      >
        <div style={{ maxWidth: "74ch" }}>
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              fontSize: "12px",
              fontWeight: 600,
              letterSpacing: "0.04em",
              color: "#dccfba",
              marginBottom: "10px",
            }}
          >
            <Compass size={13} />
            Industry &amp; Startup Outlook
          </div>
          <div
            aria-hidden="true"
            style={{
              width: "48px",
              height: "2px",
              background: "#9b4019",
              marginBottom: "10px",
            }}
          />
          <h1
            style={{
              margin: "0 0 8px",
              fontFamily: EDITORIAL_SERIF,
              fontWeight: 700,
              fontSize: "28px",
              lineHeight: 1.15,
              letterSpacing: "-0.02em",
              color: "#fbf8f2",
            }}
          >
            Where AI Breaks — And Where Real Companies Win
          </h1>
          <p
            style={{
              margin: 0,
              fontFamily: EDITORIAL_SERIF,
              fontSize: "15px",
              lineHeight: 1.58,
              color: "#f4ede1",
              maxWidth: "68ch",
            }}
          >
            A plain-English look at six industries: what works today, where startups are crowded,
            where open room remains, and what incumbents have already patented.
          </p>
        </div>

        {/* 1-Click Conference Deck & Executive Whitepaper Links */}
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            gap: "8px",
            paddingTop: "12px",
            borderTop: "1px solid #54493f",
          }}
        >
          <a
            href="/stage/decks/05-frontier-startup-whitespace-and-patent-deck.html"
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
              background: "#211a16",
              borderColor: "#6b5f54",
              color: "#dccfba",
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
              background: "#211a16",
              borderColor: "#6b5f54",
              color: "#f4ede1",
            }}
          >
            <BookOpen size={13} />
            Executive Whitepaper (HTML)
          </a>
        </div>
      </section>

      {/* Interactive Visual Intelligence Gallery (Up to 6 Plates) */}
      {availableGalleryPlates.length > 0 && activeGalleryMeta && activeGallerySvg && (
        <section
          className="panel"
          aria-label="Visual Intelligence Gallery"
          style={{
            padding: "20px 22px",
            background: "#fbf8f2",
            border: "1px solid #dccfba",
            borderRadius: "12px",
            boxShadow: SHADOW_SHEET,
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
                  color: "#6b5f54",
                }}
              >
                <Layers size={13} color="#9b4019" />
                Visual Intelligence Gallery ({availableGalleryPlates.length} Handcrafted SVG Plates)
              </div>
              <div style={{ fontSize: "12.5px", color: "#54493f", marginTop: "3px" }}>
                {activeGalleryMeta.subtitle}
              </div>
            </div>

            <div
              role="tablist"
              aria-label="Visual intelligence plates"
              style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}
            >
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
                    style={{
                      fontSize: "12px",
                      padding: "5px 11px",
                      background: isSelected ? "#9b4019" : "#ece3d3",
                      borderColor: isSelected ? "#9b4019" : "#dccfba",
                      color: isSelected ? "#fbf8f2" : "#211a16",
                    }}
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
              borderRadius: "10px",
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
                gap: "10px",
                padding: "9px 14px",
                background: "#fbf8f2",
                borderBottom: "1px solid #dccfba",
              }}
            >
              <span
                style={{
                  fontFamily: EDITORIAL_MONO,
                  fontSize: "11px",
                  fontWeight: 700,
                  color: "#6b5f54",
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
                padding: "18px",
                display: "flex",
                justifyContent: "center",
                alignItems: "center",
                overflowX: "auto",
                background: "#fbf8f2",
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
            background: "#f6e9dc",
            border: "1px solid #dccfba",
            borderLeft: "4px solid #9b4019",
            borderRadius: "10px",
            display: "flex",
            flexDirection: "column",
            gap: "6px",
            color: "#211a16",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: "8px", fontWeight: 700, fontSize: "14px", color: "#9b4019" }}>
            <AlertTriangle size={16} color="#9b4019" />
            Startup &amp; Patent Dataset Awaiting Local Sync
          </div>
          <p style={{ margin: 0, fontFamily: EDITORIAL_SERIF, fontSize: "13.5px", color: "#54493f", lineHeight: 1.55 }}>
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
            padding: "16px 18px",
            background: "#fbf8f2",
            border: "1px solid #dccfba",
            borderRadius: "12px",
            boxShadow: SHADOW_SHEET,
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
                color: "#6b5f54",
                marginRight: "4px",
              }}
            >
              Vertical:
            </span>
            <button
              type="button"
              onClick={() => setVerticalFilter("all")}
              className={verticalFilter === "all" ? "btn primary" : "btn"}
              style={{
                fontSize: "12px",
                padding: "5px 11px",
                borderRadius: "999px",
                background: verticalFilter === "all" ? "#2a1f19" : "#ece3d3",
                borderColor: verticalFilter === "all" ? "#2a1f19" : "#dccfba",
                color: verticalFilter === "all" ? "#fbf8f2" : "#211a16",
              }}
            >
              All Verticals ({verticals.length})
            </button>
            {verticals.map((v) => {
              const isSelected = verticalFilter === v.id;
              return (
                <button
                  key={v.id}
                  type="button"
                  onClick={() => setVerticalFilter(v.id)}
                  className={isSelected ? "btn primary" : "btn"}
                  style={{
                    fontSize: "12px",
                    padding: "5px 11px",
                    borderRadius: "999px",
                    background: isSelected ? "#2a1f19" : "#ece3d3",
                    borderColor: isSelected ? "#2a1f19" : "#dccfba",
                    color: isSelected ? "#fbf8f2" : "#211a16",
                  }}
                >
                  {v.name}
                </button>
              );
            })}
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: "7px" }}>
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
              Crowding:
            </span>
            {(["all", "low", "medium", "high"] as const).map((level) => {
              const isSelected = crowdingFilter === level;
              return (
                <button
                  key={level}
                  type="button"
                  onClick={() => setCrowdingFilter(level)}
                  className={isSelected ? "btn primary" : "btn"}
                  style={{
                    fontSize: "12px",
                    padding: "4px 11px",
                    borderRadius: "999px",
                    background: isSelected ? "#9b4019" : "#ece3d3",
                    borderColor: isSelected ? "#9b4019" : "#dccfba",
                    color: isSelected ? "#fbf8f2" : "#211a16",
                  }}
                >
                  {level === "all"
                    ? "All Crowding"
                    : level === "low"
                    ? "Low"
                    : level === "medium"
                    ? "Medium"
                    : "High"}
                </button>
              );
            })}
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
                padding: "22px 24px",
                background: "#fbf8f2",
                border: "1px solid #dccfba",
                borderTop: "3px solid #2a1f19",
                borderRadius: "12px",
                boxShadow: SHADOW_SHEET,
                display: "flex",
                flexDirection: "column",
                gap: "16px",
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
                  paddingBottom: "14px",
                  borderBottom: "1px solid #dccfba",
                }}
              >
                <div>
                  <h2
                    style={{
                      margin: "0 0 8px",
                      fontFamily: EDITORIAL_SERIF,
                      fontWeight: 700,
                      fontSize: "22px",
                      lineHeight: 1.2,
                      letterSpacing: "-0.015em",
                      color: "#211a16",
                    }}
                  >
                    {vertical.name}
                  </h2>
                  <div
                    aria-hidden="true"
                    style={{
                      width: "48px",
                      height: "2px",
                      background: "#9b4019",
                      marginBottom: "10px",
                    }}
                  />
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
                    <span
                      style={{
                        fontFamily: EDITORIAL_MONO,
                        fontSize: "11px",
                        fontWeight: 700,
                        padding: "3px 9px",
                        borderRadius: "999px",
                        background: "#ece3d3",
                        border: "1px solid #dccfba",
                        color: "#2a1f19",
                      }}
                    >
                      LIMIT: {vertical.fundamental_limit.replace(/_/g, " ").toUpperCase()}
                    </span>
                    <span
                      style={{
                        fontFamily: EDITORIAL_MONO,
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
                      background: "#ece3d3",
                      borderColor: "#dccfba",
                      color: "#2a1f19",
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
                    background: "#f4ede1",
                    border: "1px solid #dccfba",
                  }}
                >
                  <div
                    style={{
                      fontFamily: EDITORIAL_MONO,
                      fontSize: "11px",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      letterSpacing: "0.08em",
                      color: "#6b5f54",
                      marginBottom: "6px",
                    }}
                  >
                    Current Frontier (SOTA)
                  </div>
                  <p style={{ margin: 0, fontFamily: EDITORIAL_SERIF, fontSize: "14px", lineHeight: 1.58, color: "#211a16" }}>
                    {vertical.sota_summary}
                  </p>
                </div>

                <div
                  style={{
                    padding: "14px 16px",
                    borderRadius: "10px",
                    background: "#ece3d3",
                    border: "1px solid #dccfba",
                  }}
                >
                  <div
                    style={{
                      fontFamily: EDITORIAL_MONO,
                      fontSize: "11px",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      letterSpacing: "0.08em",
                      color: "#54493f",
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
                      fontFamily: EDITORIAL_SERIF,
                      fontSize: "14px",
                      lineHeight: 1.5,
                      color: "#211a16",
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
                    fontFamily: EDITORIAL_MONO,
                    fontSize: "11px",
                    fontWeight: 700,
                    textTransform: "uppercase",
                    letterSpacing: "0.08em",
                    color: "#6b5f54",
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
                          background: "#f4ede1",
                          border: "1px solid #dccfba",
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
                          <strong style={{ fontSize: "13.5px", lineHeight: 1.35, color: "#211a16" }}>
                            {arch.archetype}
                          </strong>
                          <span
                            style={{
                              fontFamily: EDITORIAL_MONO,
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
                        <p style={{ margin: 0, fontFamily: EDITORIAL_SERIF, fontSize: "13.5px", lineHeight: 1.5, color: "#54493f" }}>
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
                  background: "#ece3d3",
                  border: "1px solid #dccfba",
                  borderLeft: "3px solid #2a1f19",
                }}
              >
                <div
                  style={{
                    display: "inline-flex",
                    alignItems: "center",
                    gap: "6px",
                    fontFamily: EDITORIAL_MONO,
                    fontSize: "11px",
                    fontWeight: 700,
                    textTransform: "uppercase",
                    letterSpacing: "0.08em",
                    color: "#2a1f19",
                    marginBottom: "8px",
                  }}
                >
                  <Sparkles size={13} color="#9b4019" />
                  Underserved White Spaces &amp; Plain Unit Economics
                </div>
                <ul
                  style={{
                    margin: 0,
                    paddingLeft: "18px",
                    display: "flex",
                    flexDirection: "column",
                    gap: "6px",
                    fontFamily: EDITORIAL_SERIF,
                    fontSize: "14px",
                    lineHeight: 1.55,
                    color: "#211a16",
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
                  background: "#f4ede1",
                  border: "1px solid #dccfba",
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
                      fontFamily: EDITORIAL_MONO,
                      fontSize: "11px",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      letterSpacing: "0.08em",
                      color: "#2a1f19",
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
                          fontFamily: EDITORIAL_MONO,
                          fontSize: "11px",
                          fontWeight: 700,
                          padding: "2px 8px",
                          borderRadius: "6px",
                          background: "#2a1f19",
                          border: "1px solid #211a16",
                          color: "#dccfba",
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
                      background: "#f6e9dc",
                      border: "1px solid #9b4019",
                    }}
                  >
                    <div
                      style={{
                        fontFamily: EDITORIAL_MONO,
                        fontSize: "10.5px",
                        fontWeight: 700,
                        textTransform: "uppercase",
                        color: "#9b4019",
                        marginBottom: "4px",
                      }}
                    >
                      Incumbent Patent Thicket
                    </div>
                    <p style={{ margin: 0, fontFamily: EDITORIAL_SERIF, fontSize: "13.5px", lineHeight: 1.52, color: "#211a16" }}>
                      {vertical.patent_landscape?.incumbent_thicket}
                    </p>
                  </div>

                  <div
                    style={{
                      padding: "10px 12px",
                      borderRadius: "8px",
                      background: "#fbf8f2",
                      border: "1px solid #dccfba",
                    }}
                  >
                    <div
                      style={{
                        fontFamily: EDITORIAL_MONO,
                        fontSize: "10.5px",
                        fontWeight: 700,
                        textTransform: "uppercase",
                        color: "#2a1f19",
                        marginBottom: "4px",
                      }}
                    >
                      Open IP White Space
                    </div>
                    <p style={{ margin: 0, fontFamily: EDITORIAL_SERIF, fontSize: "13.5px", lineHeight: 1.52, color: "#211a16" }}>
                      {vertical.patent_landscape?.open_ip_whitespace}
                    </p>
                  </div>
                </div>

                {(vertical.patent_landscape?.verified_references?.length ?? 0) > 0 && (
                  <div style={{ fontSize: "12px", color: "#54493f" }}>
                    <div
                      style={{
                        fontFamily: EDITORIAL_MONO,
                        fontSize: "10.5px",
                        fontWeight: 700,
                        textTransform: "uppercase",
                        color: "#6b5f54",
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
                        fontFamily: EDITORIAL_MONO,
                        fontSize: "11.5px",
                        color: "#54493f",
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
                    background: "#ece3d3",
                    border: "1px solid #dccfba",
                  }}
                >
                  <div
                    style={{
                      fontFamily: EDITORIAL_MONO,
                      fontSize: "10.5px",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      color: "#2a1f19",
                      marginBottom: "5px",
                    }}
                  >
                    Next 3–5 Year Horizon (2027–2031)
                  </div>
                  <p style={{ margin: 0, fontFamily: EDITORIAL_SERIF, fontSize: "13.5px", lineHeight: 1.54, color: "#211a16" }}>
                    {vertical.horizon_3_to_5_years}
                  </p>
                </div>

                <div
                  style={{
                    padding: "12px 14px",
                    borderRadius: "10px",
                    background: "#f6e9dc",
                    border: "1px solid #9b4019",
                  }}
                >
                  <div
                    style={{
                      display: "inline-flex",
                      alignItems: "center",
                      gap: "5px",
                      fontFamily: EDITORIAL_MONO,
                      fontSize: "10.5px",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      color: "#9b4019",
                      marginBottom: "5px",
                    }}
                  >
                    <FlaskConical size={12} />
                    Falsifiable Disproof Test
                  </div>
                  <p style={{ margin: 0, fontFamily: EDITORIAL_SERIF, fontSize: "13.5px", lineHeight: 1.54, color: "#211a16" }}>
                    {vertical.disproof_test}
                  </p>
                </div>
              </div>
            </article>
          );
        })}
      </div>

      {/* Quiet Draft Footer */}
      <footer
        data-testid="provenance-footer"
        style={{
          padding: "12px 16px",
          borderTop: "1px solid #dccfba",
          fontFamily: EDITORIAL_MONO,
          fontSize: "11px",
          color: "#6b5f54",
        }}
      >
        {data.claims_allowed
          ? "Human reviewed and approved"
          : "Draft — awaiting human review · Draft only (awaiting human sign-off)"}
      </footer>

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
                  VISUAL PLATE · {lightboxPlate.plateId.replace(/[_-]+/g, " ")}
                </div>
                <div
                  style={{
                    fontFamily: EDITORIAL_SERIF,
                    fontSize: "16px",
                    fontWeight: 700,
                    color: "#211a16",
                  }}
                >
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
