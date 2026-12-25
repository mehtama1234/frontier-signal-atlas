"use client";

import { useState } from "react";

interface WhyLadderDiagramProps {
  fundamentalLimitLabel: string;
  whatChanged: string;
  whyItHelps: string;
  whyThatMatters: string;
  simplePicture: string;
  disproofTest: string;
  audit?: {
    cliche_count: number;
    circular_why_count: number;
    avg_sentence_words: number;
    has_sha256: boolean;
    has_disproof_test: boolean;
  };
}

export function WhyLadderDiagram({
  fundamentalLimitLabel,
  whatChanged,
  whyItHelps,
  whyThatMatters,
  simplePicture,
  disproofTest,
  audit,
}: WhyLadderDiagramProps) {
  const [focusedRung, setFocusedRung] = useState<number | null>(null);

  const rungs = [
    {
      num: 1,
      question: "What exact method or design changed?",
      tag: "Rung 1 · Design Change",
      answer: whatChanged || "Not recorded in this packet.",
    },
    {
      num: 2,
      question: "Why does that change help (causal mechanism, zero circular words)?",
      tag: "Rung 2 · Immediate Mechanism",
      answer: whyItHelps || "Not recorded in this packet.",
    },
    {
      num: 3,
      question: `Why does that matter physically? (${fundamentalLimitLabel})`,
      tag: `Rung 3 · Fundamental Limit (${fundamentalLimitLabel})`,
      answer: whyThatMatters || "Not recorded in this packet.",
    },
    {
      num: 4,
      question: "What concrete everyday picture makes this obvious?",
      tag: "Rung 4 · Everyday Physical Picture",
      answer: simplePicture || "Not recorded in this packet.",
    },
    {
      num: 5,
      question: "What exact test or condition would prove this explanation wrong?",
      tag: "Rung 5 · Disproof Test",
      answer: disproofTest || "Not recorded in this packet.",
    },
  ];

  return (
    <div className="why-ladder-visual" data-testid="why-ladder-diagram">
      {audit && (
        <div className="plain-audit-strip" data-testid="plain-language-audit-strip" role="status">
          <span className="palette-group">
            Plain-Language Gate: {audit.cliche_count === 0 ? "0 clichés" : `${audit.cliche_count} clichés`}
          </span>
          <span className="palette-group">
            Causal Why Gate: {audit.circular_why_count === 0 ? "0 circular words" : `${audit.circular_why_count} circular`}
          </span>
          <span className="palette-group">Avg sentence: {audit.avg_sentence_words} words</span>
          <span className="palette-group">{audit.has_sha256 ? "Verified source fingerprint pinned" : "Verified source fingerprint missing"}</span>
        </div>
      )}

      <div className="why-rungs">
        {rungs.map((rung, idx) => {
          const isFocused = focusedRung === rung.num;
          return (
            <div key={rung.num} className="why-rung-wrap">
              <button
                type="button"
                className={`why-rung-card ${isFocused ? "focused" : ""}`}
                data-testid={`why-rung-${rung.num}`}
                onClick={() => setFocusedRung((prev) => (prev === rung.num ? null : rung.num))}
              >
                <div className="why-rung-meta">
                  <span className="journey-num">{rung.num}</span>
                  <span className="eyebrow" style={{ color: "var(--teal)" }}>
                    {rung.tag}
                  </span>
                </div>
                <div className="why-rung-q">{rung.question}</div>
                <p className="why-rung-a">{rung.answer}</p>
              </button>
              {idx < rungs.length - 1 && (
                <div className="why-rung-connector" aria-hidden="true">
                  ↓ Why?
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
