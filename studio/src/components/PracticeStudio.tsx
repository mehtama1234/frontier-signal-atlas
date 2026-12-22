import { useMemo, useState } from "react";
import { ClaimMark } from "../sd-ui/finance";
import { FUNDAMENTAL_LIMITS } from "../types";
import type { ConceptRecord, FundamentalLimit, MasteryGrade } from "../types";

type Props = {
  concepts: ConceptRecord[];
  initialUid: string | null;
  mastery: Record<string, MasteryGrade>;
  onGrade: (uid: string, grade: MasteryGrade) => void;
  onOpenReader: (uid: string) => void;
};

export function PracticeStudio({
  concepts,
  initialUid,
  mastery,
  onGrade,
  onOpenReader,
}: Props) {
  const [limitFilter, setLimitFilter] = useState<FundamentalLimit | "all">("all");
  const [index, setIndex] = useState(0);
  const [answer, setAnswer] = useState("");
  const [revealed, setRevealed] = useState(false);

  const deck = useMemo(() => {
    return concepts.filter((c) => {
      const hasTransfer = Boolean(c.layer_2.transfer_scenario || c.layer_2.transfer_question);
      if (!hasTransfer) return false;
      if (limitFilter !== "all" && c.fundamental_limit !== limitFilter) return false;
      return true;
    });
  }, [concepts, limitFilter]);

  const current = useMemo(() => {
    if (!deck.length) return null;
    if (initialUid && index === 0) {
      const hit = deck.find((c) => c.uid === initialUid);
      if (hit) return hit;
    }
    return deck[index % deck.length];
  }, [deck, initialUid, index]);

  const gradedCount = Object.keys(mastery).length;
  const strongCount = Object.values(mastery).filter((g) => g === "strong").length;

  function step(delta: number) {
    if (!deck.length) return;
    setIndex((prev) => (prev + delta + deck.length) % deck.length);
    setAnswer("");
    setRevealed(false);
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
      <section className="sd-os-panel">
        <div className="sd-os-head">
          <div>
            <p className="sd-os-eyebrow">Active recall · Transfer practice studio</p>
            <h2 className="sd-os-h2">
              {deck.length} unfamiliar transfer puzzles · {strongCount} strong / {gradedCount} graded
            </h2>
          </div>
          <div className="sd-os-filters">
            <button
              type="button"
              className="sd-os-pill"
              aria-pressed={limitFilter === "all"}
              onClick={() => {
                setLimitFilter("all");
                setIndex(0);
                setRevealed(false);
              }}
            >
              All limits
            </button>
            {FUNDAMENTAL_LIMITS.map((l) => (
              <button
                key={l.id}
                type="button"
                className="sd-os-pill"
                aria-pressed={limitFilter === l.id}
                onClick={() => {
                  setLimitFilter(l.id);
                  setIndex(0);
                  setRevealed(false);
                }}
              >
                {l.short}
              </button>
            ))}
          </div>
        </div>
      </section>

      {current ? (
        <section className="sd-os-panel sd-os-panel--accent" aria-live="polite">
          <div className="sd-os-head">
            <div>
              <p className="sd-os-eyebrow">
                {current.repo_title} · {current.fundamental_limit}
              </p>
              <h2 className="sd-os-h1" style={{ fontSize: "1.45rem" }}>
                {current.title}
              </h2>
            </div>
            <div style={{ display: "flex", gap: "8px", alignItems: "center" }}>
              {mastery[current.uid] && (
                <ClaimMark
                  claim={
                    mastery[current.uid] === "strong"
                      ? "VERIFIED"
                      : mastery[current.uid] === "partial"
                        ? "OBSERVED"
                        : "CONFLICTING"
                  }
                >
                  Self-grade: {mastery[current.uid]}
                </ClaimMark>
              )}
              <button
                type="button"
                className="sd-os-pill"
                onClick={() => onOpenReader(current.uid)}
              >
                Open full brief ↗
              </button>
            </div>
          </div>

          <div className="sd-os-lens-card">
            <span className="sd-os-eyebrow">Transfer scenario</span>
            <p style={{ margin: "6px 0", fontSize: "16px" }}>
              {current.layer_2.transfer_scenario}
            </p>
            {current.layer_2.transfer_question && (
              <p style={{ margin: "6px 0 0", fontWeight: 600, fontStyle: "italic" }}>
                {current.layer_2.transfer_question}
              </p>
            )}
          </div>

          <label style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
            <span className="sd-os-eyebrow">Write your plain-language answer before revealing</span>
            <textarea
              className="sd-os-textarea"
              placeholder="Explain which fundamental limit governs this unfamiliar scenario and what breaks..."
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
            />
          </label>

          <div className="sd-os-filters">
            <button
              type="button"
              className="sd-os-pill"
              aria-pressed={revealed}
              onClick={() => setRevealed((v) => !v)}
            >
              {revealed ? "Hide rubric" : "Reveal Strong / Partial / Misconception rubric"}
            </button>
            <button type="button" className="sd-os-pill" onClick={() => step(-1)}>
              ← Previous puzzle
            </button>
            <button type="button" className="sd-os-pill" onClick={() => step(1)}>
              Next puzzle →
            </button>
          </div>

          {revealed && (
            <>
              <div className="sd-os-rubric-grid">
                <div className="sd-os-rubric-card sd-os-rubric-card--strong">
                  <strong>Strong mastery</strong>
                  <p style={{ margin: "6px 0 0" }}>{current.layer_2.rubric.strong || "—"}</p>
                </div>
                <div className="sd-os-rubric-card sd-os-rubric-card--partial">
                  <strong>Partial understanding</strong>
                  <p style={{ margin: "6px 0 0" }}>{current.layer_2.rubric.partial || "—"}</p>
                </div>
                <div className="sd-os-rubric-card sd-os-rubric-card--misconception">
                  <strong>Common misconception</strong>
                  <p style={{ margin: "6px 0 0" }}>{current.layer_2.rubric.misconception || "—"}</p>
                </div>
              </div>

              <div className="sd-os-filters">
                <span className="sd-os-muted">Record local self-grade:</span>
                {(["strong", "partial", "review"] as MasteryGrade[]).map((g) => (
                  <button
                    key={g}
                    type="button"
                    className="sd-os-pill"
                    aria-pressed={mastery[current.uid] === g}
                    onClick={() => onGrade(current.uid, g)}
                  >
                    {g === "strong" ? "Strong" : g === "partial" ? "Partial" : "Review again"}
                  </button>
                ))}
              </div>
            </>
          )}
        </section>
      ) : (
        <section className="sd-os-panel">
          <p className="sd-os-muted">No transfer puzzles match this filter.</p>
        </section>
      )}
    </div>
  );
}
