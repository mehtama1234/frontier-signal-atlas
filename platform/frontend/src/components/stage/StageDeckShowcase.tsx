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
  ShieldAlert,
  X,
} from "lucide-react";
import { renderInlineMarkdown } from "./StageMarkdown";
import type { StageEdition } from "./types";

function getDeckBadge(ed: StageEdition): string {
  if (ed.topicNumber) return `T${ed.topicNumber}`;
  if (ed.slug.startsWith("01-")) return "KEYNOTE 01";
  if (ed.slug.startsWith("03-")) return "KEYNOTE 03";
  if (ed.slug.startsWith("04-")) return "PITCH DECK 04";
  if (ed.slug.startsWith("05-")) return "STARTUP & PATENT 05";
  return "STAGE DECK";
}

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
    <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
      {/* Deck Selector: Flagships + 20 Topic Keynotes */}
      <section className="panel" style={{ padding: "14px 16px", display: "flex", flexDirection: "column", gap: "10px" }}>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: "8px" }}>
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
            <Presentation size={14} />
            Flagship Keynotes &amp; Investor Pitch Deck ({flagshipDecks.length}) + Topic Keynotes ({topicDecks.length})
          </span>
          <span
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              fontFamily: "ui-monospace, monospace",
              fontSize: "11px",
              padding: "3px 9px",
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

        {/* Flagship Decks Row */}
        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
          {flagshipDecks.map((ed) => (
            <button
              key={ed.slug}
              type="button"
              onClick={() => setSelectedSlug(ed.slug)}
              className={ed.slug === active.slug ? "btn primary" : "btn"}
              style={{ fontSize: "12px", padding: "6px 12px" }}
            >
              <strong>{getDeckBadge(ed)}</strong> · {ed.title.slice(0, 34)}
              {ed.title.length > 34 ? "…" : ""} ({ed.slides.length}s)
            </button>
          ))}
        </div>

        {/* 20 Topic Keynotes Row */}
        <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
          {topicDecks.map((ed) => (
            <button
              key={ed.slug}
              type="button"
              onClick={() => setSelectedSlug(ed.slug)}
              className={ed.slug === active.slug ? "btn primary" : "btn"}
              style={{ fontSize: "11px", padding: "4px 9px" }}
            >
              <strong>T{ed.topicNumber}</strong> · {ed.title.slice(0, 22)}
              {ed.title.length > 22 ? "…" : ""}
            </button>
          ))}
        </div>
      </section>

      {/* Distributable Export Bar */}
      <section
        className="panel"
        style={{
          padding: "12px 16px",
          background: "#0b1020",
          border: "1px solid rgba(148,163,184,0.24)",
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          justifyContent: "space-between",
          gap: "10px",
        }}
      >
        <div>
          <div style={{ fontSize: "14px", fontWeight: 700, color: "#f8fafc" }}>
            {active.title}
          </div>
          <div style={{ fontSize: "12px", color: "#94a3b8" }}>
            {active.subtitle} · {slides.length} slides · Source: <code>{active.sourceFile}</code>
          </div>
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
                borderColor: "rgba(16,185,129,0.5)",
                color: "#6ee7b7",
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
              style={{ fontSize: "12px", display: "inline-flex", alignItems: "center", gap: "6px" }}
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
              style={{ fontSize: "12px", display: "inline-flex", alignItems: "center", gap: "6px" }}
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
            style={{ fontSize: "12px", display: "inline-flex", alignItems: "center", gap: "6px" }}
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
          background:
            "radial-gradient(circle at 86% 14%, rgba(14,165,233,0.18), transparent 46%), radial-gradient(circle at 12% 88%, rgba(16,185,129,0.10), transparent 42%), #0b1020",
          border: "1px solid rgba(148,163,184,0.28)",
          color: "#f8fafc",
          padding: "24px 34px 20px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          boxShadow: "0 20px 50px rgba(0,0,0,0.45)",
        }}
      >
        {/* Top Progress Bar inside stage */}
        <div
          style={{
            position: "absolute",
            top: 0,
            left: 0,
            right: 0,
            height: "3px",
            background: "rgba(148,163,184,0.18)",
          }}
        >
          <div
            style={{
              height: "100%",
              width: `${progressPct}%`,
              background: "linear-gradient(90deg, #0ea5e9, #10b981)",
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
            borderBottom: "1px solid rgba(148,163,184,0.2)",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <span
              style={{
                fontFamily: "ui-monospace, monospace",
                fontSize: "11px",
                fontWeight: 700,
                letterSpacing: "0.1em",
                color: "#38bdf8",
                textTransform: "uppercase",
              }}
            >
              {getDeckBadge(active)} · FRONTIER SIGNAL ATLAS
            </span>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <button
              type="button"
              className="btn"
              onClick={() => setSlideIdx((i) => Math.max(0, i - 1))}
              disabled={safeIdx === 0}
              style={{ fontSize: "12px", padding: "4px 10px" }}
            >
              <ChevronLeft size={14} /> Prev
            </button>
            <span
              style={{
                fontFamily: "ui-monospace, monospace",
                fontSize: "12px",
                color: "#cbd5e1",
                minWidth: "52px",
                textAlign: "center",
              }}
            >
              {safeIdx + 1} / {slides.length}
            </span>
            <button
              type="button"
              className="btn"
              onClick={() => setSlideIdx((i) => Math.min(slides.length - 1, i + 1))}
              disabled={safeIdx >= slides.length - 1}
              style={{ fontSize: "12px", padding: "4px 10px" }}
            >
              Next <ChevronRight size={14} />
            </button>
            <button
              type="button"
              className={showNotes ? "btn primary" : "btn"}
              onClick={() => setShowNotes((v) => !v)}
              style={{ fontSize: "12px", padding: "4px 10px", display: "inline-flex", alignItems: "center", gap: "5px" }}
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
                fontSize: slidePlateSvg
                  ? safeIdx === 0
                    ? "26px"
                    : "22px"
                  : safeIdx === 0
                  ? "32px"
                  : "26px",
                lineHeight: 1.16,
                letterSpacing: "-0.02em",
                color: "#f8fafc",
              }}
            >
              {slide.title}
            </h2>
            {slide.subtitle && (
              <p
                style={{
                  margin: 0,
                  fontSize: slidePlateSvg ? "14.5px" : "16px",
                  color: "#38bdf8",
                  fontWeight: 500,
                }}
              >
                {slide.subtitle}
              </p>
            )}

            {slide.bullets.length > 0 && (
              <ul
                style={{
                  margin: "4px 0 0",
                  paddingLeft: "20px",
                  display: "flex",
                  flexDirection: "column",
                  gap: slidePlateSvg ? "6px" : "8px",
                  fontSize: slidePlateSvg ? "14px" : "15.5px",
                  lineHeight: 1.46,
                  color: "#e2e8f0",
                }}
              >
                {slide.bullets.map((b, i) => (
                  <li key={i}>{renderInlineMarkdown(b)}</li>
                ))}
              </ul>
            )}

            {slide.table && slide.table.length > 1 && (
              <div style={{ overflowX: "auto", marginTop: "6px" }}>
                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "12.5px" }}>
                  <thead>
                    <tr>
                      {slide.table[0].map((h, i) => (
                        <th
                          key={i}
                          style={{
                            textAlign: "left",
                            padding: "6px 8px",
                            borderBottom: "1px solid rgba(148,163,184,0.28)",
                            color: "#38bdf8",
                            fontSize: "11px",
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
                              borderBottom: "1px solid rgba(148,163,184,0.14)",
                              color: "#e2e8f0",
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

            {/* Visual Cue Callout (shown when no SVG plate overrides it, or as compact caption) */}
            {slide.visualCue && !slidePlateSvg && (
              <div
                style={{
                  marginTop: "6px",
                  padding: "9px 13px",
                  borderRadius: "8px",
                  background: "rgba(16,185,129,0.12)",
                  border: "1px solid rgba(16,185,129,0.38)",
                  display: "flex",
                  alignItems: "center",
                  gap: "10px",
                  fontSize: "12.5px",
                  color: "#d1fae5",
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
                    background: "rgba(16,185,129,0.24)",
                    color: "#34d399",
                    whiteSpace: "nowrap",
                  }}
                >
                  <Layers size={11} /> 2.5D VISUAL CUE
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
                background: "#060a14",
                border: "1px solid rgba(56,189,248,0.34)",
                boxShadow: "inset 0 0 0 1px rgba(148,163,184,0.1), 0 10px 28px rgba(0,0,0,0.4)",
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
                  padding: "7px 11px",
                  background: "rgba(15,23,42,0.88)",
                  borderBottom: "1px solid rgba(148,163,184,0.18)",
                }}
              >
                <span
                  style={{
                    fontFamily: "ui-monospace, monospace",
                    fontSize: "10px",
                    fontWeight: 700,
                    letterSpacing: "0.08em",
                    color: "#7dd3fc",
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
                    borderColor: "rgba(56,189,248,0.45)",
                    color: "#bae6fd",
                  }}
                >
                  <Maximize2 size={11} />
                  Expand Plate
                </button>
              </div>
              <div
                style={{
                  padding: "10px",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  minHeight: "220px",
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
            fontSize: "11px",
            color: "#94a3b8",
            paddingTop: "8px",
            borderTop: "1px solid rgba(148,163,184,0.2)",
          }}
        >
          <span>Keyboard: ← / → navigate · N toggle notes</span>
          <span style={{ color: "#fcd34d" }}>
            claims_allowed: {String(active.claimsAllowed)} · {active.reviewStatus}
          </span>
        </div>
      </section>

      {/* Speaker Notes Drawer */}
      {showNotes && (
        <section
          className="panel"
          style={{
            padding: "14px 18px",
            borderLeft: "3px solid #0ea5e9",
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
            Speaker Notes — Slide {safeIdx + 1}
          </div>
          <p style={{ margin: 0, fontSize: "13.5px", lineHeight: 1.6 }}>
            {slide.speakerNotes || "No speaker notes recorded for this slide."}
          </p>
        </section>
      )}

      {/* Slide Thumbnails Strip */}
      <section className="panel" style={{ padding: "12px 14px" }}>
        <div
          style={{
            fontSize: "11px",
            fontWeight: 700,
            textTransform: "uppercase",
            letterSpacing: "0.08em",
            color: "var(--muted, #94a3b8)",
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
                  background: isActive ? "rgba(14,165,233,0.16)" : "rgba(255,255,255,0.025)",
                  border: isActive
                    ? "1px solid #0ea5e9"
                    : "1px solid rgba(148,163,184,0.2)",
                  color: "var(--ink, #f8fafc)",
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
                    color: isActive ? "#38bdf8" : "#94a3b8",
                    fontWeight: 700,
                  }}
                >
                  SLIDE {String(idx + 1).padStart(2, "0")}
                </span>
                <span style={{ fontSize: "12px", fontWeight: 600, lineHeight: 1.3 }}>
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
                  }}
                >
                  VISUAL PLATE · {formatPlateLabel(slide.visualPlateId ?? "visual")}
                </div>
                <div style={{ fontSize: "14px", fontWeight: 600, color: "#f8fafc" }}>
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
              dangerouslySetInnerHTML={{ __html: slidePlateSvg }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
