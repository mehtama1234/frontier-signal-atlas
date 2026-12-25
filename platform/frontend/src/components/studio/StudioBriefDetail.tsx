"use client";

import Link from "next/link";
import { BoundaryNote, StatusTag } from "@mehtama1234/signal-desk-ui";
import { StateBanner } from "@mehtama1234/signal-desk-ui/finance";
import { DoesNotShowSlide, ExportChecklist, TitleSlide } from "@mehtama1234/signal-desk-ui/exports";
import { Storyboard } from "@mehtama1234/signal-desk-ui/story";
import { ConceptIllustration } from "../ConceptIllustration";
import { WhyLadderDiagram } from "../WhyLadderDiagram";
import { StudioComparePanel } from "./StudioComparePanel";
import {
  buildRooflineHandoffUrl,
  buildStudioConferenceHref,
  getLimitLabel,
  READER_TABS,
  type CoursePacket,
  type ReaderTab,
} from "./studioHelpers";

export interface StudioBriefDetailProps {
  activePacket: CoursePacket | null;
  allPackets: CoursePacket[];
  compareId: string;
  comparePacket: CoursePacket | null;
  onChangeCompareId: (nextId: string) => void;
  readerTab: ReaderTab;
  onSelectTab: (tab: ReaderTab) => void;
  isPinned: boolean;
  onTogglePin: (id: string) => void;
  onExportJson: (pkt: CoursePacket) => void;
  puzzleDraft: string;
  onChangePuzzleDraft: (value: string) => void;
  showRubric: boolean;
  onToggleRubric: () => void;
  exportAlt: string;
  onChangeExportAlt: (value: string) => void;
  exportHand: [boolean, boolean, boolean];
  onChangeExportHand: (hand: [boolean, boolean, boolean]) => void;
  exportReceipt: string;
  onExportDeck: (format: string, openChecks: number) => void;
  personalNote: string;
  onChangePersonalNote: (id: string, value: string) => void;
}

export function StudioBriefDetail({
  activePacket,
  allPackets,
  compareId,
  comparePacket,
  onChangeCompareId,
  readerTab,
  onSelectTab,
  isPinned,
  onTogglePin,
  onExportJson,
  puzzleDraft,
  onChangePuzzleDraft,
  showRubric,
  onToggleRubric,
  exportAlt,
  onChangeExportAlt,
  exportHand,
  onChangeExportHand,
  exportReceipt,
  onExportDeck,
  personalNote,
  onChangePersonalNote,
}: StudioBriefDetailProps) {
  if (!activePacket) {
    return (
      <section className="courses-reader panel" data-testid="course-mml-reader" aria-label="Interactive course concept reader">
        <p className="muted">Select a concept from the left column to open the interactive reader.</p>
      </section>
    );
  }

  const limitLabel = getLimitLabel(activePacket.fundamental_limit);

  return (
    <section className="courses-reader panel" data-testid="course-mml-reader" aria-label="Interactive course concept reader">
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-start", gap: "10px", marginBottom: "12px" }}>
        <div>
          <div className="eyebrow" style={{ color: "var(--teal)" }}>
            {activePacket.repo_label} · {limitLabel}
          </div>
          <h2 style={{ margin: "4px 0 6px" }}>{activePacket.title}</h2>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", alignItems: "center" }}>
            <StatusTag kind={activePacket.claims_allowed ? "company" : "reading"}>
              {activePacket.claims_allowed ? "Human approved" : "Draft only (awaiting human sign-off)"}
            </StatusTag>
            <span className="palette-group">{activePacket.review_status}</span>
            <span className="palette-group">{activePacket.provenance.inspection_scope}</span>
          </div>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
          <button
            type="button"
            className="btn-inline"
            data-testid="btn-pin-study-queue"
            onClick={() => onTogglePin(activePacket.id)}
          >
            {isPinned ? "★ Pinned in Study Queue" : "☆ Pin to Study Queue"}
          </button>
          <button
            type="button"
            className="btn-inline"
            onClick={() => onExportJson(activePacket)}
          >
            Export JSON
          </button>
          <Link
            href={buildStudioConferenceHref(activePacket.fundamental_limit)}
            className="btn-inline"
            data-testid="btn-studio-open-conference"
          >
            Conference Whitepaper &amp; Deck →
          </Link>
          <a
            href={buildRooflineHandoffUrl(activePacket)}
            target="_blank"
            rel="noopener noreferrer"
            className="journey-switch"
            data-testid="btn-compile-course-in-rooflineos"
          >
            Compile in RooflineOS →
          </a>
        </div>
      </div>

      {/* Side-by-Side Cross-Course Collision Selector */}
      <StudioComparePanel
        activePacket={activePacket}
        allPackets={allPackets}
        compareId={compareId}
        comparePacket={comparePacket}
        onChangeCompareId={onChangeCompareId}
      />

      {/* Visual Mental Model Illustration */}
      <ConceptIllustration
        title={activePacket.title}
        limit={activePacket.fundamental_limit}
        simplePicture={activePacket.why_ladder.simple_picture}
        whatChanged={activePacket.why_ladder.what_changed}
      />

      {/* Reader Layer Tabs */}
      <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", marginBottom: "14px" }} role="tablist" aria-label="Reading layers">
        {READER_TABS.map(([id, label]) => (
          <button
            key={id}
            type="button"
            role="tab"
            aria-selected={readerTab === id}
            data-testid={`reader-tab-${id}`}
            className={`journey-step ${readerTab === id ? "active" : ""}`}
            onClick={() => onSelectTab(id)}
          >
            {label}
          </button>
        ))}
      </div>

      {readerTab === "layer1" && (
        <div data-testid="reader-panel-layer1">
          <h3>Everyday Question</h3>
          <p>{activePacket.mml.question_and_purpose || "Not recorded in source packet."}</p>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", margin: "10px 0 14px" }}>
            {activePacket.mml.everyday_words.map((w) => (
              <span key={w} className="palette-group">
                {w}
              </span>
            ))}
          </div>
          <h3>Plain-Language Answer</h3>
          <p>{activePacket.mml.layer_1_plain_answer || "Not recorded in source packet."}</p>
          {activePacket.mml.answer_changing_condition && (
            <div style={{ marginTop: "12px" }}>
              <BoundaryNote>
                <strong>Answer-changing condition:</strong> {activePacket.mml.answer_changing_condition}
              </BoundaryNote>
            </div>
          )}
        </div>
      )}

      {readerTab === "layer2" && (
        <div data-testid="reader-panel-layer2">
          <h3>Familiar Everyday Picture</h3>
          <p>{activePacket.mml.familiar_situation || activePacket.why_ladder.simple_picture || "Not recorded."}</p>
          {activePacket.mml.what_analogy_does_not_preserve && (
            <div style={{ margin: "12px 0" }}>
              <BoundaryNote>
                <strong>What the analogy does NOT preserve:</strong> {activePacket.mml.what_analogy_does_not_preserve}
              </BoundaryNote>
            </div>
          )}
          <h3>Transfer Puzzle (Self-Check)</h3>
          <p>{activePacket.mml.transfer_scenario}</p>
          {activePacket.mml.transfer_question && (
            <p>
              <strong>Question:</strong> {activePacket.mml.transfer_question}
            </p>
          )}
          <textarea
            rows={3}
            className="palette-input"
            style={{ width: "100%", marginTop: "6px" }}
            placeholder="Write your own answer before checking the rubric…"
            value={puzzleDraft}
            onChange={(e) => onChangePuzzleDraft(e.target.value)}
          />
          <div style={{ marginTop: "8px" }}>
            <button
              type="button"
              className="btn-inline"
              data-testid="btn-reveal-rubric"
              onClick={onToggleRubric}
            >
              {showRubric ? "Hide Grading Rubric" : "Reveal Strong / Partial / Misconception Rubric"}
            </button>
          </div>
          {showRubric && (
            <div className="drift-banner" data-testid="transfer-rubric-box" style={{ marginTop: "10px" }}>
              <p><strong>Strong:</strong> {activePacket.mml.rubric.strong || "—"}</p>
              <p><strong>Partial:</strong> {activePacket.mml.rubric.partial || "—"}</p>
              <p><strong>Misconception:</strong> {activePacket.mml.rubric.misconception || "—"}</p>
            </div>
          )}
        </div>
      )}

      {readerTab === "layer3" && (
        <div data-testid="reader-panel-layer3">
          <h3>Precise Terms Anchored to Plain Meanings</h3>
          {activePacket.mml.precise_terms.length > 0 ? (
            <dl className="terms-list">
              {activePacket.mml.precise_terms.map((t) => (
                <div key={t.term} style={{ marginBottom: "8px" }}>
                  <dt><code>{t.term}</code></dt>
                  <dd style={{ margin: "2px 0 0 0", color: "var(--muted)" }}>{t.plain_meaning}</dd>
                </div>
              ))}
            </dl>
          ) : (
            <p className="muted">No formal terms listed in this packet.</p>
          )}
          <StateBanner
            tone={activePacket.claims_allowed ? "calm" : "hold"}
            label={activePacket.review_status}
            meaning={activePacket.claims_allowed ? "Human approved" : "Draft only (awaiting human sign-off)"}
            head={`Pinned Source: ${activePacket.provenance.source}`}
            line={`Verified source fingerprint: ${activePacket.provenance.sha256 || "not recorded"} · Scope: ${activePacket.provenance.inspection_scope}`}
          />
        </div>
      )}

      {readerTab === "ladder" && (
        <div data-testid="reader-panel-ladder">
          <WhyLadderDiagram
            fundamentalLimitLabel={limitLabel}
            whatChanged={activePacket.why_ladder.what_changed}
            whyItHelps={activePacket.why_ladder.why_it_helps}
            whyThatMatters={activePacket.why_ladder.why_that_matters}
            simplePicture={activePacket.why_ladder.simple_picture}
            disproofTest={activePacket.why_ladder.disproof_test}
            audit={activePacket.plain_language_audit}
          />
        </div>
      )}

      {readerTab === "deep" && (
        <div data-testid="reader-panel-deep">
          <h3>Detailed Conceptual Writeup &amp; Verified Labs</h3>
          {activePacket.deep_survey_md ? (
            <pre
              style={{
                whiteSpace: "pre-wrap",
                fontFamily: "var(--font-body, Georgia, serif)",
                fontSize: "14px",
                lineHeight: 1.65,
                padding: "14px 16px",
                borderRadius: "8px",
                border: "1px solid var(--line)",
                background: "rgba(128, 145, 168, 0.06)",
                maxHeight: "480px",
                overflowY: "auto",
              }}
            >
              {activePacket.deep_survey_md}
            </pre>
          ) : (
            <div style={{ display: "grid", gap: "10px" }}>
              <p><strong>Core Puzzle:</strong> {activePacket.mml.question_and_purpose}</p>
              <p><strong>Plain Explanation:</strong> {activePacket.mml.layer_1_plain_answer}</p>
              <p><strong>Causal Mechanism:</strong> {activePacket.why_ladder.why_it_helps}</p>
              <p><strong>Physical Limit ({limitLabel}):</strong> {activePacket.why_ladder.why_that_matters}</p>
              <p><strong>Disproof Test:</strong> {activePacket.why_ladder.disproof_test}</p>
            </div>
          )}
          {activePacket.verified_labs && activePacket.verified_labs.length > 0 && (
            <div style={{ marginTop: "14px" }}>
              <h4>Verified Interactive Labs ({activePacket.repo_label})</h4>
              <ul style={{ margin: "6px 0 0", paddingLeft: "18px", display: "grid", gap: "6px" }}>
                {activePacket.verified_labs.map((lab) => (
                  <li key={lab.lab_id}>
                    <code>{lab.lab_id}</code> ({lab.passed ? "PASS" : "FAIL"}) — {lab.takeaway}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {readerTab === "story" && (
        <div data-testid="reader-panel-story">
          <Storyboard
            title={`Guided Walkthrough: ${activePacket.title}`}
            scale="4 progressive frames from everyday puzzle to disproof test"
            legend={
              <StatusTag kind={activePacket.claims_allowed ? "company" : "reading"}>
                {activePacket.repo_label} · {limitLabel}
              </StatusTag>
            }
            frames={[
              {
                caption: `1. Everyday Puzzle: ${activePacket.mml.question_and_purpose || activePacket.title}`,
                picture: (
                  <div style={{ padding: "12px", fontSize: "13px" }}>
                    {activePacket.mml.layer_1_plain_answer}
                  </div>
                ),
              },
              {
                caption: "2. What Changed & Causal Mechanism",
                picture: (
                  <div style={{ padding: "12px", fontSize: "13px" }}>
                    <strong>Changed:</strong> {activePacket.why_ladder.what_changed}
                    <br />
                    <strong>Mechanism:</strong> {activePacket.why_ladder.why_it_helps}
                  </div>
                ),
              },
              {
                caption: `3. Fundamental Limit (${limitLabel})`,
                picture: (
                  <div style={{ padding: "12px", fontSize: "13px" }}>
                    {activePacket.why_ladder.why_that_matters}
                  </div>
                ),
              },
              {
                caption: `4. Disproof Test & Governance Status (claims_allowed: ${String(activePacket.claims_allowed)})`,
                picture: (
                  <div style={{ padding: "12px", fontSize: "13px" }}>
                    {activePacket.why_ladder.disproof_test}
                  </div>
                ),
              },
            ]}
          />
        </div>
      )}

      {readerTab === "deck" && (
        <div data-testid="reader-panel-deck">
          <div style={{ display: "grid", gap: "14px", marginBottom: "14px" }}>
            <TitleSlide
              alt={`Title slide for ${activePacket.title} from ${activePacket.repo_label}`}
              area={`${activePacket.repo_label} · ${limitLabel}`}
              title={activePacket.title}
              subtitle={activePacket.mml.layer_1_plain_answer.slice(0, 180)}
              footer={`Verified source fingerprint: ${(activePacket.provenance.sha256 || "unhashed").slice(0, 16)} · ${activePacket.review_status}`}
            />
            <DoesNotShowSlide
              alt={`Limits and disproof test for ${activePacket.title}`}
              heading="What this brief does not prove yet"
              points={[
                activePacket.mml.what_analogy_does_not_preserve || "Analogy boundaries must be verified against formal derivations.",
                activePacket.why_ladder.disproof_test || "Requires running the explicit disproof test on target hardware.",
              ]}
              status={activePacket.claims_allowed ? "company" : "reading"}
              note={`${activePacket.claims_allowed ? "Human approved" : "Draft only (awaiting human sign-off)"} · ${activePacket.provenance.inspection_scope}`}
            />
          </div>
          <ExportChecklist
            alt={exportAlt}
            onAltChange={onChangeExportAlt}
            hand={exportHand}
            onHandChange={onChangeExportHand}
            onExport={onExportDeck}
          />
          {exportReceipt && (
            <p role="status" style={{ marginTop: "8px", color: "var(--teal)" }}>
              {exportReceipt}
            </p>
          )}
        </div>
      )}

      {/* Personal Local Study Notes */}
      <div style={{ marginTop: "18px", paddingTop: "14px", borderTop: "1px solid var(--line)" }}>
        <label htmlFor="course-personal-note" style={{ display: "block", fontSize: "12px", fontWeight: 600, marginBottom: "6px" }}>
          Personal Study Note (stored locally in your browser)
        </label>
        <textarea
          id="course-personal-note"
          rows={2}
          className="palette-input"
          style={{ width: "100%" }}
          placeholder="Jot down questions, counterexamples, or links to follow up…"
          value={personalNote}
          onChange={(e) => onChangePersonalNote(activePacket.id, e.target.value)}
        />
      </div>
    </section>
  );
}
