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

const EDITORIAL_SERIF = "'Iowan Old Style', 'Palatino Linotype', Georgia, serif";
const EDITORIAL_SANS =
  "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif";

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
        color: "#241C17",
        fontFamily: EDITORIAL_SANS,
        fontVariantNumeric: "tabular-nums",
      }}
    >
      {/* Deck Selector: Flagships + 20 Topic Keynotes */}
      <section
        className="panel"
        style={{
          padding: "16px 18px",
          background: "#FBF8F2",
          border: "1px solid #DCCFBA",
          borderRadius: "12px",
          boxShadow: "0 10px 28px rgba(36, 28, 23, 0.08)",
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
              color: "#7A6352",
            }}
          >
            <Presentation size={14} color="#9B4019" />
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
                  background: isSelected ? "#9B4019" : "#EFE6D7",
                  borderColor: isSelected ? "#9B4019" : "#DCCFBA",
                  color: isSelected ? "#FBF8F2" : "#241C17",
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
                  background: isSelected ? "#3A2E26" : "#F4EDE1",
                  borderColor: isSelected ? "#3A2E26" : "#DCCFBA",
                  color: isSelected ? "#FBF8F2" : "#241C17",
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
          background: "#3A2E26",
          border: "1px solid #241C17",
          borderRadius: "12px",
          boxShadow: "0 10px 28px rgba(36, 28, 23, 0.08)",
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
              color: "#FBF8F2",
            }}
          >
            {active.title}
          </div>
          <div style={{ fontSize: "12.5px", color: "#E3B98F", marginTop: "3px" }}>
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
              background: "#9B4019",
              borderColor: "#9B4019",
              color: "#FBF8F2",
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
                background: "#241C17",
                borderColor: "#7A6352",
                color: "#E3B98F",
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
                background: "#241C17",
                borderColor: "#7A6352",
                color: "#F4EDE1",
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
                background: "#241C17",
                borderColor: "#7A6352",
                color: "#F4EDE1",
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
              background: "#241C17",
              borderColor: "#7A6352",
              color: "#F4EDE1",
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
          background: isTitleSlide ? "#3A2E26" : "#FBF8F2",
          border: isTitleSlide ? "1px solid #241C17" : "1px solid #DCCFBA",
          color: isTitleSlide ? "#F4EDE1" : "#241C17",
          padding: "24px 34px 20px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          boxShadow: "0 18px 42px rgba(36, 28, 23, 0.16)",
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
            background: isTitleSlide ? "#241C17" : "#E6DAC6",
          }}
        >
          <div
            style={{
              height: "100%",
              width: `${progressPct}%`,
              background: "#9B4019",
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
            borderBottom: isTitleSlide ? "1px solid #5E5045" : "1px solid #DCCFBA",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: "8px", minWidth: 0 }}>
            <span
              style={{
                fontSize: "12.5px",
                fontWeight: 600,
                color: isTitleSlide ? "#E3B98F" : "#7A6352",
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
                background: isTitleSlide ? "#241C17" : "#EFE6D7",
                borderColor: isTitleSlide ? "#7A6352" : "#DCCFBA",
                color: isTitleSlide ? "#F4EDE1" : "#241C17",
              }}
            >
              <ChevronLeft size={14} /> Prev
            </button>
            <span
              style={{
                fontFamily: "ui-monospace, monospace",
                fontSize: "12px",
                color: isTitleSlide ? "#E3B98F" : "#5E5045",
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
                background: isTitleSlide ? "#241C17" : "#EFE6D7",
                borderColor: isTitleSlide ? "#7A6352" : "#DCCFBA",
                color: isTitleSlide ? "#F4EDE1" : "#241C17",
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
                  ? "#9B4019"
                  : isTitleSlide
                  ? "#241C17"
                  : "#EFE6D7",
                borderColor: showNotes
                  ? "#9B4019"
                  : isTitleSlide
                  ? "#7A6352"
                  : "#DCCFBA",
                color: showNotes
                  ? "#FBF8F2"
                  : isTitleSlide
                  ? "#F4EDE1"
                  : "#241C17",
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
                color: isTitleSlide ? "#FBF8F2" : "#241C17",
              }}
            >
              {slide.title}
            </h2>
            <div
              aria-hidden="true"
              style={{
                width: "48px",
                height: "2px",
                background: "#9B4019",
                margin: "2px 0 4px",
                flexShrink: 0,
              }}
            />
            {slide.subtitle && (
              <p
                style={{
                  margin: 0,
                  fontSize: slidePlateSvg ? "14.5px" : "16px",
                  color: isTitleSlide ? "#E3B98F" : "#5E5045",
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
                  fontSize: slidePlateSvg ? "13.5px" : "15px",
                  lineHeight: 1.5,
                  color: isTitleSlide ? "#F4EDE1" : "#241C17",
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
                          ? "1px solid rgba(227, 185, 143, 0.24)"
                          : "1px solid #E6DAC6",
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
                        background: isTitleSlide ? "#E3B98F" : "#9B4019",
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
                    <tr style={{ background: isTitleSlide ? "#241C17" : "#EFE6D7" }}>
                      {slide.table[0].map((h, i) => (
                        <th
                          key={i}
                          style={{
                            textAlign: "left",
                            padding: "6px 8px",
                            borderBottom: isTitleSlide
                              ? "1px solid #7A6352"
                              : "1px solid #DCCFBA",
                            color: isTitleSlide ? "#E3B98F" : "#3A2E26",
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
                                ? "1px solid #5E5045"
                                : "1px solid #E6DAC6",
                              color: isTitleSlide ? "#F4EDE1" : "#241C17",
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
                  background: isTitleSlide ? "#241C17" : "#EFE6D7",
                  border: isTitleSlide ? "1px solid #7A6352" : "1px solid #DCCFBA",
                  display: "flex",
                  alignItems: "center",
                  gap: "10px",
                  fontSize: "12.5px",
                  color: isTitleSlide ? "#F4EDE1" : "#241C17",
                }}
              >
                <span
                  style={{
                    display: "inline-flex",
                    alignItems: "center",
                    gap: "4px",
                    fontFamily: "ui-monospace, monospace",
                    fontSize: "10px",
                    fontWeight: 700,
                    padding: "2px 7px",
                    borderRadius: "4px",
                    background: isTitleSlide ? "#3A2E26" : "#F6E6DE",
                    color: isTitleSlide ? "#E3B98F" : "#9B4019",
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
                background: "#FBF8F2",
                border: "1px solid #DCCFBA",
                boxShadow: "0 10px 28px rgba(36, 28, 23, 0.08)",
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
                  background: "#FBF8F2",
                  borderBottom: "1px solid #E6DAC6",
                }}
              >
                <span
                  style={{
                    fontFamily: "ui-monospace, monospace",
                    fontSize: "10px",
                    fontWeight: 700,
                    letterSpacing: "0.08em",
                    color: "#7A6352",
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
                    background: "#EFE6D7",
                    borderColor: "#DCCFBA",
                    color: "#3A2E26",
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
                  background: "#FBF8F2",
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
            fontFamily: "ui-monospace, monospace",
            fontSize: "10.5px",
            color: isTitleSlide ? "#D9BA94" : "#7A6352",
            paddingTop: "8px",
            borderTop: isTitleSlide ? "1px solid #5E5045" : "1px solid #DCCFBA",
          }}
        >
          <span>Keyboard: ← / → navigate · N toggle notes</span>
          <span>
            {active.claimsAllowed
              ? "Reviewed · claims_allowed: true"
              : "Draft awaiting human review · claims_allowed: false"}
          </span>
        </div>
      </section>

      {/* Speaker Notes Drawer */}
      {showNotes && (
        <section
          className="panel"
          style={{
            padding: "16px 20px",
            background: "#FBF8F2",
            border: "1px solid #DCCFBA",
            borderLeft: "3px solid #9B4019",
            borderRadius: "10px",
            boxShadow: "0 10px 28px rgba(36, 28, 23, 0.08)",
          }}
        >
          <div
            style={{
              fontFamily: "ui-monospace, monospace",
              fontSize: "11px",
              fontWeight: 700,
              textTransform: "uppercase",
              letterSpacing: "0.08em",
              color: "#9B4019",
              marginBottom: "6px",
            }}
          >
            Speaker Notes — Slide {safeIdx + 1}
          </div>
          <p style={{ margin: 0, fontSize: "13.5px", lineHeight: 1.62, color: "#241C17", maxWidth: "68ch" }}>
            {slide.speakerNotes || "No speaker notes recorded for this slide."}
          </p>
        </section>
      )}

      {/* Slide Thumbnails Strip */}
      <section
        className="panel"
        style={{
          padding: "16px 18px",
          background: "#FBF8F2",
          border: "1px solid #DCCFBA",
          borderRadius: "12px",
          boxShadow: "0 10px 28px rgba(36, 28, 23, 0.08)",
        }}
      >
        <div
          style={{
            fontSize: "11px",
            fontWeight: 700,
            textTransform: "uppercase",
            letterSpacing: "0.08em",
            color: "#7A6352",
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
                  background: isActive ? "#F6E6DE" : "#EFE6D7",
                  border: isActive ? "1px solid #9B4019" : "1px solid #DCCFBA",
                  color: "#241C17",
                  cursor: "pointer",
                  display: "flex",
                  flexDirection: "column",
                  gap: "4px",
                }}
              >
                <span
                  style={{
                    fontFamily: "ui-monospace, monospace",
                    fontSize: "10px",
                    color: isActive ? "#9B4019" : "#7A6352",
                    fontWeight: 700,
                  }}
                >
                  SLIDE {String(idx + 1).padStart(2, "0")}
                </span>
                <span style={{ fontSize: "12px", fontWeight: 600, lineHeight: 1.3, color: "#241C17" }}>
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
            background: "rgba(36, 28, 23, 0.82)",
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
              background: "#FBF8F2",
              border: "1px solid #DCCFBA",
              boxShadow: "0 24px 64px rgba(36, 28, 23, 0.45)",
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: "12px",
                padding: "12px 16px",
                background: "#EFE6D7",
                borderBottom: "1px solid #DCCFBA",
              }}
            >
              <div>
                <div
                  style={{
                    fontFamily: "ui-monospace, monospace",
                    fontSize: "11px",
                    fontWeight: 700,
                    letterSpacing: "0.08em",
                    color: "#9B4019",
                  }}
                >
                  VISUAL PLATE · {formatPlateLabel(slide.visualPlateId ?? "visual")}
                </div>
                <div
                  style={{
                    fontFamily: EDITORIAL_SERIF,
                    fontSize: "16px",
                    fontWeight: 700,
                    color: "#241C17",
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
                  background: "#FBF8F2",
                  borderColor: "#DCCFBA",
                  color: "#241C17",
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
                background: "#FBF8F2",
              }}
              dangerouslySetInnerHTML={{ __html: slidePlateSvg }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
