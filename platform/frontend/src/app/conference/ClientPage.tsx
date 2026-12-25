"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { BoundaryNote, OpeningBand, StatusTag } from "@mehtama1234/signal-desk-ui";
import { StateBanner } from "@mehtama1234/signal-desk-ui/finance";
import { DoesNotShowSlide, ExportChecklist, TitleSlide } from "@mehtama1234/signal-desk-ui/exports";
import { Storyboard } from "@mehtama1234/signal-desk-ui/story";
import { EvSealedBoard } from "../../components/signal-desk-ui/EvSealedBoard";
import { PanelBoundary } from "../../components/signal-desk-ui/PanelBoundary";
import { WhyLadderDiagram } from "../../components/WhyLadderDiagram";
import { IsometricTopicIllustration } from "../../components/conference/IsometricTopicIllustration";
import { ConferenceCharts } from "../../components/conference/ConferenceCharts";
import {
  buildConferenceRooflineHandoffUrl,
  buildConferenceSlides,
  buildTopicDeckSlides,
  formatLimitLabel,
  FUNDAMENTAL_LIMIT_ORDER,
  renderKeynoteMarkdown,
  renderTopicWhitepaperMarkdown,
  type ConferencePageData,
  type ConferenceTopic,
} from "../../components/conference/conferenceHelpers";

type ConferenceTab = "deck" | "whitepapers" | "visuals";

function downloadMarkdownFile(filename: string, content: string): void {
  if (typeof window === "undefined") return;
  const blob = new Blob([content], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

export default function ConferenceClientPage({ data }: { data: ConferencePageData }) {
  const [activeTab, setActiveTab] = useState<ConferenceTab>("deck");
  const [selectedDeckId, setSelectedDeckId] = useState<string>("keynote");
  const [slideIndex, setSlideIndex] = useState<number>(0);
  const [showSpeakerNotes, setShowSpeakerNotes] = useState<boolean>(true);
  const [exportAlt, setExportAlt] = useState<string>(
    "Frontier Signal Atlas conference deck figure with six-limit provenance.",
  );
  const [exportHand, setExportHand] = useState<[boolean, boolean, boolean]>([false, false, false]);
  const [exportReceipt, setExportReceipt] = useState<string>("");

  const [selectedTopicId, setSelectedTopicId] = useState<string>(data.topics[0]?.id ?? "");
  const [topicSearch, setTopicSearch] = useState<string>("");
  const [showStoryboard, setShowStoryboard] = useState<boolean>(false);

  // Support ?topic=<topic_id> on mount to pre-select that topic in both Deck Selector and Whitepaper Reader
  useEffect(() => {
    if (typeof window === "undefined") return;
    const params = new URLSearchParams(window.location.search);
    const topicParam = params.get("topic")?.trim();
    if (!topicParam) return;
    const matched = data.topics.find((t) => t.id === topicParam);
    if (matched) {
      setSelectedTopicId(matched.id);
      setSelectedDeckId(matched.id);
      setSlideIndex(0);
    }
  }, [data.topics]);

  const selectedDeckTopic: ConferenceTopic | null = useMemo(
    () =>
      selectedDeckId === "keynote"
        ? null
        : data.topics.find((t) => t.id === selectedDeckId) ?? null,
    [data.topics, selectedDeckId],
  );

  const slides = useMemo(
    () =>
      selectedDeckTopic
        ? buildTopicDeckSlides(selectedDeckTopic, data)
        : buildConferenceSlides(data),
    [data, selectedDeckTopic],
  );
  const currentSlide = slides[slideIndex] ?? slides[0];

  const filteredTopics = useMemo(() => {
    const q = topicSearch.trim().toLowerCase();
    if (!q) return data.topics;
    return data.topics.filter(
      (t) =>
        t.title.toLowerCase().includes(q) ||
        formatLimitLabel(t.primaryLimit).toLowerCase().includes(q) ||
        t.plainAnswer.toLowerCase().includes(q),
    );
  }, [data.topics, topicSearch]);

  const activeTopic: ConferenceTopic | null = useMemo(
    () =>
      data.topics.find((t) => t.id === selectedTopicId) ??
      filteredTopics[0] ??
      data.topics[0] ??
      null,
    [data.topics, selectedTopicId, filteredTopics],
  );

  const deckActionTopic: ConferenceTopic | null = selectedDeckTopic ?? activeTopic ?? data.topics[0] ?? null;
  const deckCourseBriefsHref = deckActionTopic?.anchorRepo
    ? `/studio?repo=${encodeURIComponent(deckActionTopic.anchorRepo)}`
    : "/studio";
  const deckRooflineHref = useMemo(
    () => (deckActionTopic ? buildConferenceRooflineHandoffUrl(deckActionTopic) : null),
    [deckActionTopic],
  );

  const activeTopicCourseBriefsHref = activeTopic?.anchorRepo
    ? `/studio?repo=${encodeURIComponent(activeTopic.anchorRepo)}`
    : "/studio";
  const activeTopicRooflineHref = useMemo(
    () => (activeTopic ? buildConferenceRooflineHandoffUrl(activeTopic) : null),
    [activeTopic],
  );

  const chartTopics = useMemo(
    () =>
      data.topics.map((t) => ({
        id: t.id,
        title: t.title,
        subtopicCount: t.subtopicCount,
      })),
    [data.topics],
  );

  useEffect(() => {
    if (activeTab !== "deck") return;
    const handleKeyDown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      const tag = target?.tagName?.toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select") return;
      if (event.key === "ArrowRight") {
        event.preventDefault();
        setSlideIndex((prev) => Math.min(slides.length - 1, prev + 1));
      } else if (event.key === "ArrowLeft") {
        event.preventDefault();
        setSlideIndex((prev) => Math.max(0, prev - 1));
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [activeTab, slides.length]);

  const handleDeckChange = (nextDeckId: string) => {
    setSelectedDeckId(nextDeckId);
    setSlideIndex(0);
    if (nextDeckId !== "keynote") {
      setSelectedTopicId(nextDeckId);
    }
  };

  const handleDownloadActiveDeck = () => {
    const deckTitle = selectedDeckTopic
      ? `${selectedDeckTopic.title} — Frontier Topic Conference Deck`
      : "Frontier Signal Atlas · Conference Keynote Deck";
    const filename = selectedDeckTopic
      ? `${selectedDeckTopic.id}-conference-deck.md`
      : "frontier-signal-atlas-keynote.md";
    const md = renderKeynoteMarkdown(data, slides, deckTitle);
    downloadMarkdownFile(filename, md);
  };

  const handleDownloadWhitepaper = (topic: ConferenceTopic) => {
    const md = renderTopicWhitepaperMarkdown(topic, data);
    downloadMarkdownFile(`${topic.id}-whitepaper.md`, md);
  };

  const handlePrintPdf = () => {
    if (typeof window !== "undefined") window.print();
  };

  const handleExportChecklist = (format: string, openChecks: number) => {
    setExportReceipt(
      `Prepared ${format.toUpperCase()} conference deck packet (${openChecks} open manual checks, claims_allowed: false). Opening print dialog.`,
    );
    if (typeof window !== "undefined") window.print();
  };

  return (
    <div className="courses-studio" data-testid="conference-studio-page">
      <OpeningBand
        kicker="Frontier Signal Atlas · Plain-Language Briefing Studio"
        title={
          <>
            Keynote Slides, 20 Plain-Language Briefs &amp; <em>Visual Limit Diagrams</em>
          </>
        }
        dek={`Turns ${data.constellationSummary.totalRepos} courses, ${data.constellationSummary.totalPackets} 5-step plain-language proofs (Why-Ladder), ${data.constellationSummary.totalLabs} laptop-ready labs (Zero-GPU), and ${data.landscapeSummary.totalTopics} topics (${data.landscapeSummary.totalSubtopics} subtopics) into clear slides.`}
      />

      <div style={{ margin: "14px 0" }}>
        <BoundaryNote>
          Every slide, report, and diagram stays a draft waiting for human approval (<code>claims_allowed: false</code>). Each item is locked to a source file fingerprint until a human checks its meaning.
        </BoundaryNote>
      </div>

      {/* Top Navigation Tabs */}
      <section className="panel" aria-label="Conference Studio workspace tabs" style={{ marginBottom: "16px" }}>
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            gap: "8px",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }} role="tablist" aria-label="Conference views">
            <button
              type="button"
              role="tab"
              aria-selected={activeTab === "deck"}
              data-testid="conference-tab-deck"
              className={`journey-step ${activeTab === "deck" ? "active" : ""}`}
              onClick={() => setActiveTab("deck")}
            >
              1. Slide Deck Presenter ({slides.length} Slides)
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={activeTab === "whitepapers"}
              data-testid="conference-tab-whitepapers"
              className={`journey-step ${activeTab === "whitepapers" ? "active" : ""}`}
              onClick={() => setActiveTab("whitepapers")}
            >
              2. 20-Topic Plain-Language Reports ({data.topics.length})
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={activeTab === "visuals"}
              data-testid="conference-tab-visuals"
              className={`journey-step ${activeTab === "visuals" ? "active" : ""}`}
              onClick={() => setActiveTab("visuals")}
            >
              3. Visual Diagrams, Charts &amp; Source Fingerprints
            </button>
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
            <StatusTag kind="reading">Draft waiting for human approval (claims_allowed: false)</StatusTag>
            <button
              type="button"
              className="btn-inline"
              data-testid="btn-print-conference-pdf"
              onClick={handlePrintPdf}
            >
              Print / Save PDF
            </button>
            <button
              type="button"
              className="btn-inline"
              data-testid="btn-download-keynote-md"
              onClick={handleDownloadActiveDeck}
            >
              Download Deck (.md)
            </button>
          </div>
        </div>
      </section>

      {/* TAB 1: KEYNOTE DECK PRESENTER */}
      {activeTab === "deck" && currentSlide && (
        <section className="panel" data-testid="conference-panel-deck" aria-label="Keynote Deck Presenter">
          {/* Deck Selector & Cross-App Launch Bar */}
          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              justifyContent: "space-between",
              alignItems: "center",
              gap: "10px",
              marginBottom: "12px",
              paddingBottom: "12px",
              borderBottom: "1px solid var(--line)",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: "8px", flexWrap: "wrap" }}>
              <label htmlFor="conference-deck-selector" className="eyebrow" style={{ color: "var(--teal)" }}>
                Active Deck
              </label>
              <select
                id="conference-deck-selector"
                data-testid="conference-deck-selector"
                className="palette-input"
                aria-label="Select conference deck"
                value={selectedDeckId}
                onChange={(e) => handleDeckChange(e.target.value)}
                style={{ minWidth: "280px", maxWidth: "460px" }}
              >
                <option value="keynote">00 · Big-Picture Keynote (keynote briefing)</option>
                {data.topics.map((topic, idx) => {
                  const slideCount = Math.max(1, topic.subtopics.length) + 3;
                  return (
                    <option key={topic.id} value={topic.id}>
                      {String(idx + 1).padStart(2, "0")} · {topic.title} ({slideCount} slides)
                    </option>
                  );
                })}
              </select>
            </div>

            <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
              <Link
                href={deckCourseBriefsHref}
                className="btn-inline"
                data-testid="btn-deck-open-course-briefs"
              >
                Open Course Briefs →
              </Link>
              {deckRooflineHref && (
                <a
                  href={deckRooflineHref}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="btn-inline"
                  data-testid="btn-conference-roofline-handoff"
                >
                  Test chip speed limit in RooflineOS ↗
                </a>
              )}
            </div>
          </div>

          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              justifyContent: "space-between",
              alignItems: "center",
              gap: "10px",
              marginBottom: "14px",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: "8px", flexWrap: "wrap" }}>
              <button
                type="button"
                className="btn-inline"
                data-testid="btn-slide-prev"
                disabled={slideIndex === 0}
                onClick={() => setSlideIndex((prev) => Math.max(0, prev - 1))}
              >
                ← Prev
              </button>
              <span className="palette-group" data-testid="slide-counter">
                Slide {slideIndex + 1} / {slides.length}
              </span>
              <button
                type="button"
                className="btn-inline"
                data-testid="btn-slide-next"
                disabled={slideIndex === slides.length - 1}
                onClick={() => setSlideIndex((prev) => Math.min(slides.length - 1, prev + 1))}
              >
                Next →
              </button>
              <span className="muted" style={{ fontSize: "12px" }}>
                Use ← / → arrow keys to step
              </span>
            </div>

            <button
              type="button"
              className="btn-inline"
              data-testid="btn-toggle-speaker-notes"
              onClick={() => setShowSpeakerNotes((v) => !v)}
            >
              {showSpeakerNotes ? "Hide Speaker Notes" : "Show Speaker Notes"}
            </button>
          </div>

          {/* Slide Jump Strip */}
          <div
            style={{ display: "flex", flexWrap: "wrap", gap: "6px", marginBottom: "16px" }}
            role="navigation"
            aria-label="Slide selector"
          >
            {slides.map((s, idx) => (
              <button
                key={s.id}
                type="button"
                className={`journey-step ${idx === slideIndex ? "active" : ""}`}
                data-testid={`slide-jump-${idx + 1}`}
                onClick={() => setSlideIndex(idx)}
                style={{ padding: "4px 10px", fontSize: "12px" }}
              >
                {idx + 1}. {s.kind === "limit" ? formatLimitLabel(s.limit) : s.kicker.split("·")[0].trim()}
              </button>
            ))}
          </div>

          {/* Active Slide Canvas */}
          <article
            data-testid={`active-slide-${currentSlide.id}`}
            style={{
              padding: "18px",
              borderRadius: "10px",
              border: "1px solid var(--line)",
              background: "rgba(128, 145, 168, 0.05)",
            }}
          >
            {currentSlide.kind === "title" && (
              <div style={{ display: "grid", gap: "16px" }}>
                <TitleSlide
                  alt={`Keynote title slide: ${currentSlide.title}`}
                  area={currentSlide.kicker}
                  title={currentSlide.title}
                  subtitle={currentSlide.plainSummary}
                  footer={`Draft waiting for human approval (${data.reviewStatus} · claims_allowed: false)`}
                />
                <ul style={{ margin: 0, paddingLeft: "20px", display: "grid", gap: "8px" }}>
                  {currentSlide.bullets.map((b) => (
                    <li key={b}>{b}</li>
                  ))}
                </ul>
              </div>
            )}

            {currentSlide.kind === "does-not-show" && (
              <div style={{ display: "grid", gap: "16px" }}>
                <DoesNotShowSlide
                  alt={`Honest boundaries slide: ${currentSlide.title}`}
                  heading={currentSlide.title}
                  points={currentSlide.doesNotShow ?? currentSlide.bullets}
                  status="reading"
                  note={`Draft waiting for human approval (claims_allowed: false · ${data.reviewStatus})`}
                />
                <ExportChecklist
                  alt={exportAlt}
                  onAltChange={setExportAlt}
                  hand={exportHand}
                  onHandChange={setExportHand}
                  onExport={handleExportChecklist}
                />
                {exportReceipt && (
                  <p role="status" style={{ margin: 0, color: "var(--teal)" }}>
                    {exportReceipt}
                  </p>
                )}
              </div>
            )}

            {(currentSlide.kind === "overview" ||
              currentSlide.kind === "limit" ||
              currentSlide.kind === "subtopic" ||
              currentSlide.kind === "three-lens") && (
              <div style={{ display: "grid", gap: "16px" }}>
                <div>
                  <div className="eyebrow" style={{ color: "var(--teal)" }}>
                    {currentSlide.kicker}
                  </div>
                  <h2 style={{ margin: "4px 0 8px" }}>{currentSlide.title}</h2>
                  <p style={{ margin: 0, fontSize: "15px", lineHeight: 1.6 }}>{currentSlide.plainSummary}</p>
                </div>

                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "repeat(auto-fit, minmax(290px, 1fr))",
                    gap: "16px",
                    alignItems: "start",
                  }}
                >
                  <PanelBoundary
                    title="Visual Limit Diagram"
                    stillWorks="Slide takeaways and speaker notes remain readable."
                  >
                    <IsometricTopicIllustration
                      limit={currentSlide.limit}
                      topicTitle={currentSlide.title}
                    />
                  </PanelBoundary>

                  <div style={{ display: "grid", gap: "12px" }}>
                    <ul style={{ margin: 0, paddingLeft: "18px", display: "grid", gap: "8px" }}>
                      {currentSlide.bullets.map((b) => (
                        <li key={b} style={{ lineHeight: 1.5 }}>
                          {b}
                        </li>
                      ))}
                    </ul>

                    {currentSlide.whyLadder && (
                      <div
                        style={{
                          display: "grid",
                          gap: "8px",
                          padding: "12px",
                          borderRadius: "8px",
                          border: "1px solid var(--line)",
                          background: "rgba(128, 145, 168, 0.06)",
                        }}
                      >
                        <div className="eyebrow" style={{ color: "var(--teal)" }}>
                          5-Step Plain-Language Proof (Why-Ladder)
                        </div>
                        <p style={{ margin: 0, fontSize: "13px" }}>
                          <strong>1. Why it is a problem:</strong> {currentSlide.whyLadder.whyProblem}
                        </p>
                        <p style={{ margin: 0, fontSize: "13px" }}>
                          <strong>2. Why it is hard:</strong> {currentSlide.whyLadder.whyHard}
                        </p>
                        <p style={{ margin: 0, fontSize: "13px" }}>
                          <strong>3. Why the fix works:</strong> {currentSlide.whyLadder.whyFixWorks}
                        </p>
                        <p style={{ margin: 0, fontSize: "13px" }}>
                          <strong>4. Real-World Limit:</strong> {currentSlide.whyLadder.fundamentalLimit}
                        </p>
                        <p style={{ margin: 0, fontSize: "13px" }}>
                          <strong>5. Test That Proves It Wrong:</strong> {currentSlide.whyLadder.disproofTest}
                        </p>
                      </div>
                    )}

                    {currentSlide.threeLenses && (
                      <div
                        style={{
                          display: "grid",
                          gap: "8px",
                          padding: "12px",
                          borderRadius: "8px",
                          border: "1px solid var(--line)",
                          background: "rgba(128, 145, 168, 0.06)",
                        }}
                      >
                        <div className="eyebrow" style={{ color: "var(--teal)" }}>
                          3-View Reality Check (Universities, Labs, Companies)
                        </div>
                        <p style={{ margin: 0, fontSize: "13px" }}>
                          <strong>University Theory:</strong> {currentSlide.threeLenses.academia_signal}
                        </p>
                        <p style={{ margin: 0, fontSize: "13px" }}>
                          <strong>Research Lab Recipe:</strong> {currentSlide.threeLenses.industrial_lab_signal}
                        </p>
                        <p style={{ margin: 0, fontSize: "13px" }}>
                          <strong>Real Company Reality:</strong> {currentSlide.threeLenses.industry_signal}
                        </p>
                        <p style={{ margin: 0, fontSize: "13px" }}>
                          <strong>Where Theory and Practice Clash:</strong> {currentSlide.threeLenses.gap_diagnosis}
                        </p>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )}

            <div style={{ marginTop: "16px" }}>
              <StateBanner
                tone="hold"
                label={data.reviewStatus}
                meaning="Draft waiting for human approval (claims_allowed: false)"
                head={`Slide ${slideIndex + 1} · Limit Focus: ${formatLimitLabel(currentSlide.limit)}`}
                line={`Grounded in ${data.constellationSummary.totalRepos} courses (${data.constellationSummary.totalPackets} briefs) and ${data.landscapeSummary.totalTopics} frontier topics.`}
              />
            </div>

            {showSpeakerNotes && (
              <div
                data-testid="speaker-notes-box"
                style={{
                  marginTop: "12px",
                  padding: "12px 14px",
                  borderRadius: "8px",
                  borderLeft: "3px solid var(--teal)",
                  background: "rgba(128, 145, 168, 0.08)",
                }}
              >
                <div className="eyebrow" style={{ color: "var(--teal)", marginBottom: "4px" }}>
                  Speaker Notes
                </div>
                <p style={{ margin: 0, fontSize: "13px", lineHeight: 1.55 }}>{currentSlide.speakerNotes}</p>
              </div>
            )}
          </article>
        </section>
      )}

      {/* TAB 2: 20-TOPIC WHITEPAPER READER */}
      {activeTab === "whitepapers" && (
        <div
          data-testid="conference-panel-whitepapers"
          style={{
            display: "grid",
            gridTemplateColumns: "minmax(250px, 310px) minmax(0, 1fr)",
            gap: "16px",
            alignItems: "start",
          }}
        >
          {/* Left Rail: Core AI Bottlenecks */}
          <aside className="panel" aria-label="Core AI Bottlenecks selector">
            <div className="eyebrow" style={{ color: "var(--teal)", marginBottom: "8px" }}>
              Core AI Bottlenecks ({filteredTopics.length})
            </div>
            <input
              type="search"
              className="palette-input"
              style={{ width: "100%", marginBottom: "10px" }}
              placeholder="Filter topics or limits…"
              aria-label="Filter frontier topics"
              value={topicSearch}
              onChange={(e) => setTopicSearch(e.target.value)}
            />
            <div style={{ display: "grid", gap: "6px", maxHeight: "680px", overflowY: "auto" }}>
              {filteredTopics.map((topic, index) => {
                const isActive = activeTopic?.id === topic.id;
                return (
                  <button
                    key={topic.id}
                    type="button"
                    data-testid={`whitepaper-topic-${topic.id}`}
                    className={`journey-step ${isActive ? "active" : ""}`}
                    onClick={() => setSelectedTopicId(topic.id)}
                    style={{
                      textAlign: "left",
                      display: "grid",
                      gap: "2px",
                      padding: "8px 10px",
                    }}
                  >
                    <span style={{ fontWeight: 600, fontSize: "13px" }}>
                      {index + 1}. {topic.title}
                    </span>
                    <span className="muted" style={{ fontSize: "11px" }}>
                      {formatLimitLabel(topic.primaryLimit)} · {topic.subtopicCount} subtopics · {topic.maturity}
                    </span>
                  </button>
                );
              })}
            </div>
          </aside>

          {/* Right Panel: Active Topic Whitepaper */}
          {activeTopic ? (
            <section className="panel" data-testid="whitepaper-detail-panel" aria-label="Topic Whitepaper">
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  justifyContent: "space-between",
                  alignItems: "flex-start",
                  gap: "10px",
                  marginBottom: "14px",
                }}
              >
                <div>
                  <div className="eyebrow" style={{ color: "var(--teal)" }}>
                    {formatLimitLabel(activeTopic.primaryLimit)} · {activeTopic.maturity} ·{" "}
                    {activeTopic.subtopicCount} subtopics
                  </div>
                  <h2 style={{ margin: "4px 0 6px" }}>{activeTopic.title}</h2>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", alignItems: "center" }}>
                    <StatusTag kind={activeTopic.claimsAllowed ? "company" : "reading"}>
                      {activeTopic.claimsAllowed
                        ? "Human approved (claims_allowed: true)"
                        : "Draft waiting for human approval (claims_allowed: false)"}
                    </StatusTag>
                    <span className="palette-group">{activeTopic.reviewStatus}</span>
                  </div>
                </div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
                  <Link
                    href={activeTopicCourseBriefsHref}
                    className="btn-inline"
                    data-testid="btn-whitepaper-open-course-briefs"
                  >
                    Open Course Briefs →
                  </Link>
                  {activeTopicRooflineHref && (
                    <a
                      href={activeTopicRooflineHref}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="btn-inline"
                      data-testid="btn-conference-roofline-handoff"
                    >
                      Test chip speed limit in RooflineOS ↗
                    </a>
                  )}
                  <button
                    type="button"
                    className="btn-inline"
                    onClick={() => setShowStoryboard((v) => !v)}
                  >
                    {showStoryboard ? "Hide 4-Frame Storyboard" : "Show 4-Frame Storyboard"}
                  </button>
                  <button
                    type="button"
                    className="btn-inline"
                    data-testid="btn-download-whitepaper-md"
                    onClick={() => handleDownloadWhitepaper(activeTopic)}
                  >
                    Download Topic Whitepaper (.md)
                  </button>
                </div>
              </div>

              {/* Plain-Language Big Picture + 2.5D Cutaway */}
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
                  gap: "16px",
                  marginBottom: "18px",
                  alignItems: "start",
                }}
              >
                <div style={{ display: "grid", gap: "10px" }}>
                  <h3 style={{ margin: 0 }}>Plain-Language Big Picture</h3>
                  <p style={{ margin: 0 }}>
                    <strong>Core Question:</strong> {activeTopic.researchProblem}
                  </p>
                  <p style={{ margin: 0, lineHeight: 1.6 }}>{activeTopic.plainAnswer}</p>
                  {activeTopic.answerChangingCondition && (
                    <BoundaryNote>
                      <strong>When the answer changes:</strong> {activeTopic.answerChangingCondition}
                    </BoundaryNote>
                  )}
                </div>

                <PanelBoundary
                  title="Visual Limit Diagram"
                  stillWorks="The written report and 5-step proof remain readable."
                >
                  <IsometricTopicIllustration
                    limit={activeTopic.primaryLimit}
                    topicTitle={activeTopic.title}
                  />
                </PanelBoundary>
              </div>

              {showStoryboard && (
                <div style={{ marginBottom: "18px" }}>
                  <Storyboard
                    title={`4-Frame Briefing: ${activeTopic.title}`}
                    scale="From everyday puzzle to falsifiable disproof test"
                    legend={
                      <StatusTag kind="reading">{formatLimitLabel(activeTopic.primaryLimit)}</StatusTag>
                    }
                    frames={[
                      {
                        caption: "1. Everyday Puzzle",
                        picture: <div style={{ padding: "10px", fontSize: "13px" }}>{activeTopic.researchProblem}</div>,
                      },
                      {
                        caption: "2. Plain Answer & Design Change",
                        picture: <div style={{ padding: "10px", fontSize: "13px" }}>{activeTopic.solutionApproach}</div>,
                      },
                      {
                        caption: "3. Why the Fix Works & Limit",
                        picture: <div style={{ padding: "10px", fontSize: "13px" }}>{activeTopic.mechanism}</div>,
                      },
                      {
                        caption: "4. Test That Proves It Wrong",
                        picture: <div style={{ padding: "10px", fontSize: "13px" }}>{activeTopic.disproofTest}</div>,
                      },
                    ]}
                  />
                </div>
              )}

              {/* Interactive Deep 5-Whys Breakdown */}
              <div style={{ marginBottom: "18px" }}>
                <h3 style={{ margin: "0 0 10px" }}>Interactive 5-Step Plain-Language Proof (Why-Ladder)</h3>
                <WhyLadderDiagram
                  fundamentalLimitLabel={formatLimitLabel(activeTopic.primaryLimit)}
                  whatChanged={activeTopic.solutionApproach}
                  whyItHelps={activeTopic.mechanism}
                  whyThatMatters={activeTopic.whyMatters}
                  simplePicture={activeTopic.simplePicture}
                  disproofTest={activeTopic.disproofTest}
                  audit={activeTopic.plainLanguageAudit}
                />
              </div>

              {/* 3-Lens Triangulation */}
              <div style={{ marginBottom: "18px" }}>
                <h3 style={{ margin: "0 0 10px" }}>3-View Reality Check (Universities, Labs, and Real Companies)</h3>
                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
                    gap: "10px",
                  }}
                >
                  <div className="panel" style={{ padding: "12px" }}>
                    <div className="eyebrow" style={{ color: "var(--teal)" }}>
                      University Theory (Academia)
                    </div>
                    <p style={{ margin: "6px 0 0", fontSize: "13px", lineHeight: 1.5 }}>
                      {activeTopic.threeLenses.academia_signal}
                    </p>
                  </div>
                  <div className="panel" style={{ padding: "12px" }}>
                    <div className="eyebrow" style={{ color: "var(--teal)" }}>
                      Research Lab Recipe (Industrial Lab)
                    </div>
                    <p style={{ margin: "6px 0 0", fontSize: "13px", lineHeight: 1.5 }}>
                      {activeTopic.threeLenses.industrial_lab_signal}
                    </p>
                  </div>
                  <div className="panel" style={{ padding: "12px" }}>
                    <div className="eyebrow" style={{ color: "var(--teal)" }}>
                      Real Company Reality (Industry)
                    </div>
                    <p style={{ margin: "6px 0 0", fontSize: "13px", lineHeight: 1.5 }}>
                      {activeTopic.threeLenses.industry_signal}
                    </p>
                  </div>
                  <div className="panel" style={{ padding: "12px" }}>
                    <div className="eyebrow" style={{ color: "var(--teal)" }}>
                      Where Theory and Practice Clash (Gap Diagnosis)
                    </div>
                    <p style={{ margin: "6px 0 0", fontSize: "13px", lineHeight: 1.5 }}>
                      {activeTopic.threeLenses.gap_diagnosis}
                    </p>
                  </div>
                </div>
              </div>

              {/* Subtopics in Cluster */}
              {activeTopic.subtopics.length > 0 && (
                <div style={{ marginBottom: "18px" }}>
                  <h3 style={{ margin: "0 0 8px" }}>
                    Subtopics Covered ({activeTopic.subtopics.length})
                  </h3>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
                    {activeTopic.subtopics.map((sub) => (
                      <span key={sub.slug} className="palette-group">
                        {sub.title} · {sub.maturity}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* SHA-256 Source Pin */}
              <StateBanner
                tone={activeTopic.claimsAllowed ? "calm" : "hold"}
                label={activeTopic.reviewStatus}
                meaning={
                  activeTopic.claimsAllowed
                    ? "Human approved (claims_allowed: true)"
                    : "Draft waiting for human approval (claims_allowed: false)"
                }
                head={`Pinned Source: ${activeTopic.anchorRepo}/${activeTopic.anchorPath}`}
                line={`File fingerprint (SHA-256): ${activeTopic.sourceSha256 || "not recorded"}`}
              />
            </section>
          ) : (
            <section className="panel">
              <p className="muted">No matching frontier topic found.</p>
            </section>
          )}
        </div>
      )}

      {/* TAB 3: 2.5D VISUALS, CHARTS & PROVENANCE BOARDS */}
      {activeTab === "visuals" && (
        <div data-testid="conference-panel-visuals" style={{ display: "grid", gap: "18px" }}>
          <section className="panel" aria-label="6 Fundamental Limits 2.5D Isometric Gallery">
            <div className="eyebrow" style={{ color: "var(--teal)" }}>
              Visual Limit Diagrams
            </div>
            <h2 style={{ margin: "4px 0 6px" }}>The Six Real-World Limits</h2>
            <p className="muted" style={{ margin: "0 0 12px" }}>
              Every AI and hardware bottleneck comes down to one of these six plain physical or data limits.
            </p>
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
                gap: "14px",
              }}
            >
              {FUNDAMENTAL_LIMIT_ORDER.map((limitKey) => {
                const courseCount = data.constellationSummary.limitCounts[limitKey] ?? 0;
                const frontierCount = data.landscapeSummary.limitCounts[limitKey] ?? 0;
                return (
                  <div
                    key={limitKey}
                    className="panel"
                    data-testid={`visual-limit-card-${limitKey}`}
                    style={{ padding: "12px", display: "grid", gap: "8px" }}
                  >
                    <div
                      style={{
                        display: "flex",
                        justifyContent: "space-between",
                        alignItems: "center",
                        gap: "8px",
                      }}
                    >
                      <strong>{formatLimitLabel(limitKey)}</strong>
                      <span className="palette-group">
                        {courseCount} course · {frontierCount} frontier
                      </span>
                    </div>
                    <IsometricTopicIllustration
                      limit={limitKey}
                      topicTitle={formatLimitLabel(limitKey)}
                      compact
                    />
                  </div>
                );
              })}
            </div>
          </section>

          <PanelBoundary
            title="Conference Analytics Charts"
            mode="board"
            stillWorks="The visual gallery and sealed evidence board remain available."
          >
            <section className="panel" aria-label="Conference distribution charts">
              <div className="eyebrow" style={{ color: "var(--teal)" }}>
                Atlas Counts at a Glance
              </div>
              <h2 style={{ margin: "4px 0 12px" }}>
                How Topics Split Across Limits and Readiness
              </h2>
              <ConferenceCharts
                courseLimitCounts={data.constellationSummary.limitCounts}
                frontierLimitCounts={data.landscapeSummary.limitCounts}
                maturityCounts={data.landscapeSummary.maturityCounts}
                topics={chartTopics}
              />
            </section>
          </PanelBoundary>

          <section className="panel" aria-label="Sealed Provenance Board">
            <div style={{ marginBottom: "10px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "8px" }}>
              <div>
                <div className="eyebrow" style={{ color: "var(--teal)" }}>
                  Source Fingerprints &amp; Human Review
                </div>
                <h2 style={{ margin: "4px 0 0" }}>Sealed Evidence Board (Drafts Waiting for Human Approval)</h2>
              </div>
              <StatusTag kind="reading">Draft waiting for human approval (claims_allowed: false)</StatusTag>
            </div>
            <EvSealedBoard />
          </section>
        </div>
      )}
    </div>
  );
}
