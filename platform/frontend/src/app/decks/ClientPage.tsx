"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { ChevronLeft, ChevronRight, Grid, MessageSquareText, Printer, BookOpen } from "lucide-react";
import { Iso25DIllustration, LimitDistributionChart } from "../../components/Iso25DIllustration";
import { LandscapeSlideVisual } from "../../components/LandscapeVisualCharts";
import {
  Badge,
  BoundaryNote,
  CnBeforeAfterBoard,
  DoesNotShowSlide,
  ExportChecklist,
  OpeningBand,
  TitleSlide,
  XrLimitBoard,
} from "../../components/signal-desk-ui/StudioPrimitives";

export interface DeckSlide {
  number: number;
  layout: string;
  kicker: string;
  title: string;
  subtitle: string;
  bullets: string[];
  visual: { kind: string; key: string };
  timing_min: number;
  speaker_notes: string;
}

export interface DeckRecord {
  id: string;
  code: string;
  slug: string;
  north_star_id: string;
  pillar_slug?: string;
  title: string;
  subtitle: string;
  audience: string;
  duration_min: number;
  slide_count: number;
  fundamental_limit: string;
  review_status: string;
  claims_allowed: boolean;
  slides: DeckSlide[];
}

export default function DecksClientPage({
  decks,
  limitCounts,
}: {
  decks: DeckRecord[];
  limitCounts: Record<string, number>;
}) {
  const [selectedSlug, setSelectedSlug] = useState<string>(decks[0]?.slug ?? "");
  const [slideIdx, setSlideIdx] = useState(0);
  const [showNotes, setShowNotes] = useState(true);
  const [showGrid, setShowGrid] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [exportAlt, setExportAlt] = useState("Conference and investor slide deck with 2.5D plain-language diagrams");
  const [exportHand, setExportHand] = useState<[boolean, boolean, boolean]>([true, true, false]);

  const deck = useMemo(() => decks.find((d) => d.slug === selectedSlug) ?? decks[0], [decks, selectedSlug]);
  const slides = deck?.slides ?? [];
  const slide = slides[Math.min(slideIdx, Math.max(0, slides.length - 1))];

  useEffect(() => {
    setSlideIdx(0);
    setShowGrid(false);
  }, [selectedSlug]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;
      if (e.key === "ArrowRight") setSlideIdx((i) => Math.min(slides.length - 1, i + 1));
      else if (e.key === "ArrowLeft") setSlideIdx((i) => Math.max(0, i - 1));
      else if (e.key.toLowerCase() === "n") setShowNotes((v) => !v);
      else if (e.key.toLowerCase() === "g") setShowGrid((v) => !v);
      else if (e.key.toLowerCase() === "f") setIsFullscreen((v) => !v);
      else if (e.key === "Escape") setIsFullscreen(false);
      else if (e.key.toLowerCase() === "p") window.print();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [slides.length]);

  if (!deck || !slide) return null;

  const shortLabel = (code: string, title: string) => {
    const map: Record<string, string> = {
      "DECK-00": "Where AI Breaks",
      "DECK-01": "Exact Checkers",
      "DECK-02": "Chips & Memory",
      "DECK-03": "Checked Code & Safety",
      "DECK-04": "Robots & Contact",
      "DECK-05": "Physics & Labs",
      "DECK-06": "Enterprise Value",
      "DECK-07": "Patents & Startups",
    };
    return map[code] ?? title.split(":")[0];
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
      <OpeningBand
        kicker="Visual Briefings · Cause, Proof & Real Limits"
        title="Why Modern AI Stalls in the Real World — And What Actually Fixes It"
        dek="Each briefing traces one real-world breakdown — idle chips, gamed scorecards, unsafe tools, jamming robots, or failed lab runs — down to the exact physical or logical limit behind it."
      />

      <BoundaryNote>
        <strong>How to Navigate:</strong> Use <code>←</code> / <code>→</code> to move between slides, <code>F</code> for full-screen presenting, <code>N</code> for speaker notes, <code>G</code> for the slide overview, and <code>P</code> to print PDF. Working drafts awaiting final human review.
      </BoundaryNote>

      <section className="panel" style={{ padding: "12px 16px" }}>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
            {decks.map((d) => (
              <button
                key={d.slug}
                type="button"
                onClick={() => setSelectedSlug(d.slug)}
                className={d.slug === deck.slug ? "btn primary" : "btn"}
                style={{ fontSize: "12px", padding: "6px 11px" }}
              >
                {shortLabel(d.code, d.title)}
              </button>
            ))}
          </div>
          <Link href="/whitepapers" className="btn" style={{ fontSize: "12px" }}>
            <BookOpen size={14} style={{ marginRight: "5px", verticalAlign: "-2px" }} />
            Read Deep Guides
          </Link>
        </div>
      </section>

      <section
        className="panel"
        style={{
          padding: isFullscreen ? "32px 44px" : "22px 24px",
          background: "linear-gradient(155deg, #fffdf9 0%, #faf6f0 60%, #f3eadc 100%)",
          color: "#261e1a",
          border: isFullscreen ? "none" : "1px solid #d5c7b4",
          display: "flex",
          flexDirection: "column",
          gap: "16px",
          minHeight: isFullscreen ? "100vh" : "520px",
          ...(isFullscreen
            ? { position: "fixed", inset: 0, zIndex: 1000, borderRadius: 0, overflowY: "auto" }
            : {}),
        }}
      >
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: "10px" }}>
          <div style={{ display: "flex", gap: "8px", alignItems: "center" }}>
            <Badge kind="count">{deck.code}</Badge>
            <span style={{ fontSize: "11px", textTransform: "uppercase", letterSpacing: "0.08em", color: "#a64b2a", fontWeight: 700 }}>
              {slide.kicker}
            </span>
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", alignItems: "center" }}>
            <button type="button" className="btn" onClick={() => setSlideIdx((i) => Math.max(0, i - 1))} disabled={slideIdx === 0}>
              <ChevronLeft size={14} /> Prev
            </button>
            <span style={{ fontFamily: "ui-monospace,monospace", fontSize: "12px", padding: "0 6px", color: "#66584f" }}>
              {slide.number} / {deck.slide_count} (~{slide.timing_min}m)
            </span>
            <button type="button" className="btn" onClick={() => setSlideIdx((i) => Math.min(slides.length - 1, i + 1))} disabled={slideIdx >= slides.length - 1}>
              Next <ChevronRight size={14} />
            </button>
            <button type="button" className="btn" onClick={() => setShowNotes((v) => !v)}>
              <MessageSquareText size={14} /> Notes
            </button>
            <button type="button" className="btn" onClick={() => setShowGrid((v) => !v)}>
              <Grid size={14} /> Grid
            </button>
            <button type="button" className={isFullscreen ? "btn primary" : "btn"} onClick={() => setIsFullscreen((v) => !v)}>
              {isFullscreen ? "Exit Present" : "Present (F)"}
            </button>
            <button type="button" className="btn" onClick={() => window.print()}>
              <Printer size={14} /> PDF
            </button>
          </div>
        </div>

        <div style={{ height: "4px", background: "#e6dac9", borderRadius: "999px", overflow: "hidden" }}>
          <div
            style={{
              height: "100%",
              width: `${((slideIdx + 1) / deck.slide_count) * 100}%`,
              background: "#a64b2a",
              transition: "width 0.2s ease",
            }}
          />
        </div>

        {showGrid ? (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))", gap: "8px" }}>
            {slides.map((s, idx) => (
              <button
                key={s.number}
                type="button"
                onClick={() => {
                  setSlideIdx(idx);
                  setShowGrid(false);
                }}
                style={{
                  textAlign: "left",
                  padding: "10px 12px",
                  borderRadius: "8px",
                  border: idx === slideIdx ? "1px solid #a64b2a" : "1px solid #d5c7b4",
                  background: "#fffdf9",
                  color: "#261e1a",
                  cursor: "pointer",
                  fontSize: "12.5px",
                }}
              >
                <strong style={{ color: "#a64b2a" }}>{s.number}.</strong> {s.title}
              </button>
            ))}
          </div>
        ) : (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: "20px", alignItems: "center", flex: 1 }}>
            <div>
              {slide.layout === "title" ? (
                <TitleSlide title={slide.title} subtitle={slide.subtitle} area={slide.kicker} />
              ) : (
                <>
                  <h2 style={{ margin: "0 0 8px", fontSize: "26px", lineHeight: 1.2, color: "#2c221e", fontFamily: 'Georgia, "Iowan Old Style", serif' }}>{slide.title}</h2>
                  <p style={{ margin: "0 0 14px", color: "#66584f", lineHeight: 1.5 }}>{slide.subtitle}</p>
                </>
              )}
              <ul style={{ margin: "12px 0 0", paddingLeft: "20px", display: "flex", flexDirection: "column", gap: "10px", lineHeight: 1.55, color: "#261e1a" }}>
                {slide.bullets.map((b, i) => (
                  <li key={i}>{b}</li>
                ))}
              </ul>
            </div>

            <div>
              {["wipo_patents", "capital_rotation", "whitespace_quadrant", "horizon_timeline", "moat_matrix", "energy_sensing_scene", "diligence_flow"].includes(slide.visual.kind) ? (
                <LandscapeSlideVisual kind={slide.visual.kind} />
              ) : slide.visual.kind === "limit_chart" ? (
                <LimitDistributionChart limitCounts={limitCounts} />
              ) : slide.visual.kind === "iso25d_limit" ? (
                <Iso25DIllustration mode="limit" topicKey={slide.visual.key} />
              ) : slide.visual.kind === "does_not_show" ? (
                <DoesNotShowSlide
                  heading="Honest Scope & Review Gate"
                  points={[
                    "Zero-GPU labs verify causal mechanisms, not full cluster wall-clock benchmarks.",
                    "All drafts stay at claims_allowed: false until Human Meaning Review.",
                    "Every thesis ships with an explicit disproof test.",
                  ]}
                  status="draft_awaiting_meaning_review"
                />
              ) : slide.visual.kind === "before_after" ? (
                <CnBeforeAfterBoard />
              ) : (
                <Iso25DIllustration
                  mode="pillar"
                  topicKey={slide.visual.key === "master" ? "verifiable-reasoning-and-data-flywheels" : slide.visual.key}
                />
              )}
            </div>
          </div>
        )}

        {showNotes ? (
          <aside
            style={{
              padding: "12px 14px",
              borderRadius: "8px",
              borderLeft: "3px solid #a64b2a",
              background: "#efe7dc",
              fontSize: "13.5px",
              lineHeight: 1.55,
              color: "#261e1a",
            }}
          >
            <strong>Speaker Notes (~{slide.timing_min} min):</strong> {slide.speaker_notes}
          </aside>
        ) : null}
      </section>

      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(290px, 1fr))", gap: "12px" }}>
        <XrLimitBoard />
        <ExportChecklist
          alt={exportAlt}
          onAltChange={setExportAlt}
          hand={exportHand}
          onHandChange={setExportHand}
          onExport={() => window.print()}
        />
      </section>
    </div>
  );
}
