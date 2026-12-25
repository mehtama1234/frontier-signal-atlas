"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  Check,
  ChevronLeft,
  ChevronRight,
  Copy,
  Download,
  ExternalLink,
  Layers,
  Maximize2,
  MessageSquareText,
  Presentation,
  Printer,
  X,
} from "lucide-react";
import { renderInlineMarkdown } from "./StageMarkdown";
import type { StageEdition } from "./types";

const EDITORIAL_SERIF =
  '"Source Serif 4", "Iowan Old Style", Charter, Georgia, serif';
const EDITORIAL_SANS = 'Inter, "IBM Plex Sans", sans-serif';
const EDITORIAL_MONO = '"JetBrains Mono", ui-monospace, monospace';
const SHADOW_SHEET =
  "var(--shadow-sheet, 0 1px 0 rgba(42, 31, 25, 0.05), 0 24px 48px -26px rgba(42, 31, 25, 0.38))";

function formatPlateLabel(plateId: string): string {
  return plateId.replace(/[_-]+/g, " ").toUpperCase();
}

export default function StageDeckShowcase({
  editions,
  visualPlates,
}: {
  editions: StageEdition[];
  visualPlates?: Record<string, string>;
}) {
  const [selectedSlug, setSelectedSlug] = useState<string>(
    editions[0]?.slug ?? ""
  );
  const [slideIdx, setSlideIdx] = useState<number>(0);
  const [showNotes, setShowNotes] = useState<boolean>(true);
  const [copied, setCopied] = useState<boolean>(false);
  const [lightboxOpen, setLightboxOpen] = useState<boolean>(false);

  // Sync from URL query param ?deck=<slug> on mount
  useEffect(() => {
    if (typeof window === "undefined") return;
    const params = new URLSearchParams(window.location.search);
    const qSlug = params.get("deck");
    if (qSlug && editions.some((e) => e.slug === qSlug)) {
      setSelectedSlug(qSlug);
    }
  }, [editions]);

  const active = useMemo(
    () => editions.find((e) => e.slug === selectedSlug) ?? editions[0],
    [editions, selectedSlug]
  );

  const slides = active?.slides ?? [];
  const safeIdx = Math.min(slideIdx, Math.max(0, slides.length - 1));
  const slide = slides[safeIdx];
  const slidePlateSvg = slide?.visualPlateId
    ? visualPlates?.[slide.visualPlateId]
    : undefined;
  const isTitleSlide = safeIdx === 0;

  useEffect(() => {
    setSlideIdx(0);
    setLightboxOpen(false);
  }, [selectedSlug]);

  useEffect(() => {
    setLightboxOpen(false);
  }, [safeIdx]);

  // Keyboard navigation: Left/Right arrows + N for notes + Escape for lightbox
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setLightboxOpen(false);
        return;
      }
      if (
        e.target instanceof HTMLInputElement ||
        e.target instanceof HTMLTextAreaElement
      ) {
        return;
      }
      if (e.key === "ArrowRight") {
        setSlideIdx((i) => Math.min(slides.length - 1, i + 1));
      } else if (e.key === "ArrowLeft") {
        setSlideIdx((i) => Math.max(0, i - 1));
      } else if (e.key.toLowerCase() === "n") {
        setShowNotes((v) => !v);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [slides.length]);

  if (!active || !slide) return null;

  const flagshipDecks = editions.filter((e) => !e.topicNumber);
  const topicDecks = editions.filter((e) => Boolean(e.topicNumber));
  const progressPct = Math.round(((safeIdx + 1) / Math.max(1, slides.length)) * 100);

  const handleCopyShare = async () => {
    if (typeof window === "undefined") return;
    const url = new URL(window.location.href);
    url.searchParams.set("deck", active.slug);
    try {
      await navigator.clipboard.writeText(url.toString());
    } catch {
      // Clipboard may be unavailable
    }
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1800);
  };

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
      {/* Deck Selector: Flagships + 20 Topic Keynotes */}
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
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: "8px" }}>
          <span
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              fontSize: "12px",
              fontWeight: 700,
              letterSpacing: "0.04em",
              color: "#6b5f54",
            }}
          >
            <Presentation size={14} color="#9b4019" />
            Slide Decks
          </span>
        </div>

        {/* Flagship Decks Row */}
        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
          {flagshipDecks.map((ed) => {
            const isSelected = ed.slug === active.slug;
            return (
              <button
                key={ed.slug}
                type="button"
                onClick={() => setSelectedSlug(ed.slug)}
                className={isSelected ? "btn primary" : "btn"}
                style={{
                  fontSize: "12px",
                  padding: "6px 12px",
                  background: isSelected ? "#9b4019" : "#ece3d3",
                  borderColor: isSelected ? "#9b4019" : "#dccfba",
                  color: isSelected ? "#fbf8f2" : "#211a16",
                }}
              >
                {ed.title.slice(0, 40)}
                {ed.title.length > 40 ? "…" : ""}
              </button>
            );
          })}
        </div>

        {/* Topic Decks Row */}
        <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
          {topicDecks.map((ed) => {
            const isSelected = ed.slug === active.slug;
            return (
              <button
                key={ed.slug}
                type="button"
                onClick={() => setSelectedSlug(ed.slug)}
                className={isSelected ? "btn primary" : "btn"}
                style={{
                  fontSize: "11px",
                  padding: "4px 9px",
                  background: isSelected ? "#2a1f19" : "#f4ede1",
                  borderColor: isSelected ? "#2a1f19" : "#dccfba",
                  color: isSelected ? "#fbf8f2" : "#211a16",
                }}
              >
                {ed.title.slice(0, 28)}
                {ed.title.length > 28 ? "…" : ""}
              </button>
            );
          })}
        </div>
      </section>

      {/* Distributable Export Bar */}
      <section
        className="panel"
        style={{
          padding: "16px 20px",
          background: "#2a1f19",
          border: "1px solid #211a16",
          borderRadius: "12px",
          boxShadow: SHADOW_SHEET,
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          justifyContent: "space-between",
          gap: "12px",
        }}
      >
        <div>
          <div
            style={{
              fontFamily: EDITORIAL_SERIF,
              fontSize: "17px",
              fontWeight: 700,
              letterSpacing: "-0.015em",
              color: "#fbf8f2",
            }}
          >
            {active.title}
          </div>
          <div style={{ fontSize: "12.5px", color: "#dccfba", marginTop: "3px" }}>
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
            Open 16:9 HTML Deck
          </a>
          {active.pptxUrl && (
            <a
              href={active.pptxUrl}
              download={`${active.slug}.pptx`}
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
              Download Editable .pptx
            </a>
          )}
          {active.pdfUrl ? (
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
                color: "#f4ede1",
              }}
            >
              <Printer size={13} />
              Print 16:9 PDF
            </a>
          ) : (
            <a
              href={active.htmlUrl}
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
              title="Open standalone 16:9 HTML deck and click Print 16:9 PDF"
            >
              <Printer size={13} />
              Print 16:9 PDF
            </a>
          )}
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
            {copied ? "Copied Link" : "Copy Share Link"}
          </button>
        </div>
      </section>

      {/* Interactive 16:9 Slide Stage */}
      <section
        aria-label="Interactive 16:9 slide stage"
        style={{
          position: "relative",
          width: "100%",
          aspectRatio: "16 / 9",
          minHeight: "430px",
          borderRadius: "14px",
          overflow: "hidden",
          background: isTitleSlide ? "#2a1f19" : "#fbf8f2",
          border: isTitleSlide ? "1px solid #211a16" : "1px solid #dccfba",
          color: isTitleSlide ? "#f4ede1" : "#211a16",
          padding: "24px 34px 20px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          boxShadow: SHADOW_SHEET,
        }}
      >
        {/* Top Progress Bar inside stage */}
        <div
          style={{
            position: "absolute",
            top: 0,
            left: 0,
            right: 0,
            height: "4px",
            background: isTitleSlide ? "#211a16" : "#dccfba",
          }}
        >
          <div
            style={{
              height: "100%",
              width: `${progressPct}%`,
              background: "#9b4019",
              transition: "width 180ms ease",
            }}
          />
        </div>

        {/* Slide Header */}
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "space-between",
            alignItems: "center",
            gap: "10px",
            paddingBottom: "10px",
            borderBottom: isTitleSlide ? "1px solid #54493f" : "1px solid #dccfba",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: "8px", minWidth: 0 }}>
            <span
              style={{
                fontSize: "12.5px",
                fontWeight: 600,
                color: isTitleSlide ? "#dccfba" : "#6b5f54",
                overflow: "hidden",
                textOverflow: "ellipsis",
                whiteSpace: "nowrap",
              }}
            >
              {active.title}
            </span>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <button
              type="button"
              className="btn"
              onClick={() => setSlideIdx((i) => Math.max(0, i - 1))}
              disabled={safeIdx === 0}
              style={{
                fontSize: "12px",
                padding: "4px 10px",
                background: isTitleSlide ? "#211a16" : "#ece3d3",
                borderColor: isTitleSlide ? "#6b5f54" : "#dccfba",
                color: isTitleSlide ? "#f4ede1" : "#211a16",
              }}
            >
              <ChevronLeft size={14} /> Prev
            </button>
            <span
              style={{
                fontFamily: EDITORIAL_MONO,
                fontSize: "12px",
                color: isTitleSlide ? "#dccfba" : "#54493f",
                minWidth: "78px",
                textAlign: "center",
                fontWeight: 600,
              }}
            >
              Slide {safeIdx + 1} / {slides.length}
            </span>
            <button
              type="button"
              className="btn"
              onClick={() => setSlideIdx((i) => Math.min(slides.length - 1, i + 1))}
              disabled={safeIdx >= slides.length - 1}
              style={{
                fontSize: "12px",
                padding: "4px 10px",
                background: isTitleSlide ? "#211a16" : "#ece3d3",
                borderColor: isTitleSlide ? "#6b5f54" : "#dccfba",
                color: isTitleSlide ? "#f4ede1" : "#211a16",
              }}
            >
              Next <ChevronRight size={14} />
            </button>
            <button
              type="button"
              className={showNotes ? "btn primary" : "btn"}
              onClick={() => setShowNotes((v) => !v)}
              style={{
                fontSize: "12px",
                padding: "4px 10px",
                display: "inline-flex",
                alignItems: "center",
                gap: "5px",
                background: showNotes
                  ? "#9b4019"
                  : isTitleSlide
                  ? "#211a16"
                  : "#ece3d3",
                borderColor: showNotes
                  ? "#9b4019"
                  : isTitleSlide
                  ? "#6b5f54"
                  : "#dccfba",
                color: showNotes
                  ? "#fbf8f2"
                  : isTitleSlide
                  ? "#f4ede1"
                  : "#211a16",
              }}
            >
              <MessageSquareText size={13} /> Notes
            </button>
          </div>
        </div>

        {/* Slide Body */}
        <div
          style={{
            flex: 1,
            display: slidePlateSvg ? "grid" : "flex",
            gridTemplateColumns: slidePlateSvg
              ? "minmax(0, 1.05fr) minmax(0, 0.95fr)"
              : undefined,
            flexDirection: slidePlateSvg ? undefined : "column",
            alignItems: slidePlateSvg ? "center" : undefined,
            justifyContent: slidePlateSvg ? undefined : "center",
            gap: slidePlateSvg ? "20px" : "12px",
            padding: "14px 0",
            overflowY: "auto",
          }}
        >
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              justifyContent: "center",
              gap: "11px",
              minWidth: 0,
            }}
          >
            <h2
              style={{
                margin: 0,
                paddingTop: "6px",
                fontFamily: EDITORIAL_SERIF,
                fontWeight: 700,
                fontSize: slidePlateSvg
                  ? isTitleSlide
                    ? "28px"
                    : "24px"
                  : isTitleSlide
                  ? "34px"
                  : "28px",
                lineHeight: 1.15,
                letterSpacing: "-0.02em",
                color: isTitleSlide ? "#fbf8f2" : "#211a16",
              }}
            >
              {slide.title}
            </h2>
            <div
              aria-hidden="true"
              style={{
                width: "48px",
                height: "2px",
                background: "#9b4019",
                margin: "2px 0 4px",
                flexShrink: 0,
              }}
            />
            {slide.subtitle && (
              <p
                style={{
                  margin: 0,
                  fontFamily: EDITORIAL_SERIF,
                  fontSize: slidePlateSvg ? "14.5px" : "16px",
                  color: isTitleSlide ? "#dccfba" : "#54493f",
                  fontWeight: 500,
                  lineHeight: 1.44,
                }}
              >
                {slide.subtitle}
              </p>
            )}

            {slide.bullets.length > 0 && (
              <ul
                style={{
                  margin: "4px 0 0",
                  padding: 0,
                  listStyle: "none",
                  display: "flex",
                  flexDirection: "column",
                  gap: 0,
                  fontFamily: EDITORIAL_SERIF,
                  fontSize: slidePlateSvg ? "13.5px" : "15px",
                  lineHeight: 1.5,
                  color: isTitleSlide ? "#f4ede1" : "#211a16",
                }}
              >
                {slide.bullets.map((b, i) => (
                  <li
                    key={i}
                    style={{
                      position: "relative",
                      padding: "8px 4px 9px 16px",
                      borderBottom:
                        i === slide.bullets.length - 1
                          ? "none"
                          : isTitleSlide
                          ? "1px solid rgba(220, 207, 186, 0.28)"
                          : "1px solid #dccfba",
                    }}
                  >
                    <span
                      aria-hidden="true"
                      style={{
                        position: "absolute",
                        left: 0,
                        top: "15px",
                        width: "5px",
                        height: "5px",
                        borderRadius: "1px",
                        background: isTitleSlide ? "#dccfba" : "#9b4019",
                      }}
                    />
                    {renderInlineMarkdown(b, isTitleSlide)}
                  </li>
                ))}
              </ul>
            )}

            {slide.table && slide.table.length > 1 && (
              <div style={{ overflowX: "auto", marginTop: "6px" }}>
                <table
                  style={{
                    width: "100%",
                    borderCollapse: "collapse",
                    fontSize: "12.5px",
                    fontVariantNumeric: "tabular-nums",
                  }}
                >
                  <thead>
                    <tr style={{ background: isTitleSlide ? "#211a16" : "#ece3d3" }}>
                      {slide.table[0].map((h, i) => (
                        <th
                          key={i}
                          style={{
                            textAlign: "left",
                            padding: "6px 8px",
                            borderBottom: isTitleSlide
                              ? "1px solid #6b5f54"
                              : "1px solid #dccfba",
                            color: isTitleSlide ? "#dccfba" : "#2a1f19",
                            fontSize: "11px",
                            fontWeight: 700,
                            textTransform: "uppercase",
                          }}
                        >
                          {h}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {slide.table.slice(1).map((row, rIdx) => (
                      <tr key={rIdx}>
                        {row.map((cell, cIdx) => (
                          <td
                            key={cIdx}
                            style={{
                              padding: "6px 8px",
                              borderBottom: isTitleSlide
                                ? "1px solid #54493f"
                                : "1px solid #dccfba",
                              color: isTitleSlide ? "#f4ede1" : "#211a16",
                            }}
                          >
                            {cell}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* Visual Cue Callout (shown when no SVG plate overrides it) */}
            {slide.visualCue && !slidePlateSvg && (
              <div
                style={{
                  marginTop: "6px",
                  padding: "9px 13px",
                  borderRadius: "8px",
                  background: isTitleSlide ? "#211a16" : "#ece3d3",
                  border: isTitleSlide ? "1px solid #6b5f54" : "1px solid #dccfba",
                  display: "flex",
                  alignItems: "center",
                  gap: "10px",
                  fontSize: "12.5px",
                  color: isTitleSlide ? "#f4ede1" : "#211a16",
                }}
              >
                <span
                  style={{
                    display: "inline-flex",
                    alignItems: "center",
                    gap: "4px",
                    fontFamily: EDITORIAL_MONO,
                    fontSize: "10px",
                    fontWeight: 700,
                    padding: "2px 7px",
                    borderRadius: "4px",
                    background: isTitleSlide ? "#2a1f19" : "#f6e9dc",
                    color: isTitleSlide ? "#dccfba" : "#9b4019",
                    whiteSpace: "nowrap",
                  }}
                >
                  <Layers size={11} /> VISUAL CUE
                </span>
                <span>{slide.visualCue}</span>
              </div>
            )}
          </div>

          {slidePlateSvg && (
            <div
              data-testid="stage-slide-visual-plate"
              style={{
                display: "flex",
                flexDirection: "column",
                borderRadius: "10px",
                background: "#fbf8f2",
                border: "1px solid #dccfba",
                boxShadow: SHADOW_SHEET,
                overflow: "hidden",
                minWidth: 0,
              }}
            >
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                  gap: "8px",
                  padding: "8px 12px",
                  background: "#fbf8f2",
                  borderBottom: "1px solid #dccfba",
                }}
              >
                <span
                  style={{
                    fontFamily: EDITORIAL_MONO,
                    fontSize: "10px",
                    fontWeight: 700,
                    letterSpacing: "0.08em",
                    color: "#6b5f54",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                    whiteSpace: "nowrap",
                  }}
                >
                  PLATE · {formatPlateLabel(slide.visualPlateId ?? "visual")}
                </span>
                <button
                  type="button"
                  onClick={() => setLightboxOpen(true)}
                  className="btn"
                  style={{
                    fontSize: "11px",
                    padding: "3px 8px",
                    display: "inline-flex",
                    alignItems: "center",
                    gap: "5px",
                    background: "#ece3d3",
                    borderColor: "#dccfba",
                    color: "#2a1f19",
                  }}
                >
                  <Maximize2 size={11} />
                  Expand Plate
                </button>
              </div>
              <div
                style={{
                  padding: "12px",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  minHeight: "220px",
                  background: "#fbf8f2",
                }}
                dangerouslySetInnerHTML={{ __html: slidePlateSvg }}
              />
            </div>
          )}
        </div>

        {/* Slide Footer */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            fontFamily: EDITORIAL_MONO,
            fontSize: "10.5px",
            color: isTitleSlide ? "#dccfba" : "#6b5f54",
            paddingTop: "8px",
            borderTop: isTitleSlide ? "1px solid #54493f" : "1px solid #dccfba",
          }}
        >
          <span>Keyboard: ← / → navigate · N toggle notes</span>
          <span>
            {active.claimsAllowed
              ? "Reviewed · claims_allowed: true"
              : "Draft — awaiting human review · Draft only (awaiting human sign-off)"}
          </span>
        </div>
      </section>

      {/* Speaker Notes Drawer */}
      {showNotes && (
        <section
          className="panel"
          style={{
            padding: "16px 20px",
            background: "#fbf8f2",
            border: "1px solid #dccfba",
            borderLeft: "3px solid #9b4019",
            borderRadius: "10px",
            boxShadow: SHADOW_SHEET,
          }}
        >
          <div
            style={{
              fontFamily: EDITORIAL_MONO,
              fontSize: "11px",
              fontWeight: 700,
              textTransform: "uppercase",
              letterSpacing: "0.08em",
              color: "#9b4019",
              marginBottom: "6px",
            }}
          >
            Speaker Notes — Slide {safeIdx + 1}
          </div>
          <p
            style={{
              margin: 0,
              fontFamily: EDITORIAL_SERIF,
              fontSize: "14px",
              lineHeight: 1.62,
              color: "#211a16",
              maxWidth: "68ch",
            }}
          >
            {slide.speakerNotes || "No speaker notes recorded for this slide."}
          </p>
        </section>
      )}

      {/* Slide Thumbnails Strip */}
      <section
        className="panel"
        style={{
          padding: "16px 18px",
          background: "#fbf8f2",
          border: "1px solid #dccfba",
          borderRadius: "12px",
          boxShadow: SHADOW_SHEET,
        }}
      >
        <div
          style={{
            fontSize: "11px",
            fontWeight: 700,
            textTransform: "uppercase",
            letterSpacing: "0.08em",
            color: "#6b5f54",
            marginBottom: "8px",
          }}
        >
          Slide Thumbnails ({slides.length})
        </div>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fill, minmax(175px, 1fr))",
            gap: "8px",
          }}
        >
          {slides.map((sl, idx) => {
            const isActive = idx === safeIdx;
            return (
              <button
                key={sl.index}
                type="button"
                onClick={() => setSlideIdx(idx)}
                style={{
                  textAlign: "left",
                  padding: "9px 11px",
                  borderRadius: "8px",
                  background: isActive ? "#f6e9dc" : "#ece3d3",
                  border: isActive ? "1px solid #9b4019" : "1px solid #dccfba",
                  color: "#211a16",
                  cursor: "pointer",
                  display: "flex",
                  flexDirection: "column",
                  gap: "4px",
                }}
              >
                <span
                  style={{
                    fontFamily: EDITORIAL_MONO,
                    fontSize: "10px",
                    color: isActive ? "#9b4019" : "#6b5f54",
                    fontWeight: 700,
                  }}
                >
                  SLIDE {String(idx + 1).padStart(2, "0")}
                </span>
                <span style={{ fontSize: "12px", fontWeight: 600, lineHeight: 1.3, color: "#211a16" }}>
                  {sl.title.slice(0, 44)}
                  {sl.title.length > 44 ? "…" : ""}
                </span>
              </button>
            );
          })}
        </div>
      </section>

      {/* Expanded Visual Plate Lightbox Modal */}
      {lightboxOpen && slidePlateSvg && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={`Expanded visual plate for ${slide.title}`}
          onClick={() => setLightboxOpen(false)}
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
                  }}
                >
                  VISUAL PLATE · {formatPlateLabel(slide.visualPlateId ?? "visual")}
                </div>
                <div
                  style={{
                    fontFamily: EDITORIAL_SERIF,
                    fontSize: "16px",
                    fontWeight: 700,
                    color: "#211a16",
                  }}
                >
                  {slide.title}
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
              dangerouslySetInnerHTML={{ __html: slidePlateSvg }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
