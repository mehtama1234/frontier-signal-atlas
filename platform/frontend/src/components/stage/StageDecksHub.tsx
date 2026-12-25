"use client";

import React, { useState } from "react";
import Link from "next/link";
import { BookOpen, Layers, Presentation } from "lucide-react";
import StageDeckShowcase from "./StageDeckShowcase";
import type { StageEdition } from "./types";
import DecksClientPage, { type DeckRecord } from "../../app/decks/ClientPage";

export default function StageDecksHub({
  stageDecks,
  legacyDecks,
  limitCounts,
  visualPlates,
}: {
  stageDecks: StageEdition[];
  legacyDecks: DeckRecord[];
  limitCounts: Record<string, number>;
  visualPlates?: Record<string, string>;
}) {
  const [view, setView] = useState<"stage" | "legacy">("stage");

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
      <div
        className="panel"
        style={{
          padding: "10px 14px",
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          justifyContent: "space-between",
          gap: "10px",
        }}
      >
        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
          <button
            type="button"
            className={view === "stage" ? "btn primary" : "btn"}
            onClick={() => setView("stage")}
            style={{ fontSize: "12.5px", display: "inline-flex", alignItems: "center", gap: "6px" }}
          >
            <Presentation size={14} />
            Distributable Stage Keynotes &amp; Pitch Deck ({stageDecks.length})
          </button>
          <button
            type="button"
            className={view === "legacy" ? "btn primary" : "btn"}
            onClick={() => setView("legacy")}
            style={{ fontSize: "12.5px", display: "inline-flex", alignItems: "center", gap: "6px" }}
          >
            <Layers size={14} />
            Conference Platform Tracks ({legacyDecks.length})
          </button>
        </div>

        <Link
          href="/whitepapers"
          className="btn"
          style={{ fontSize: "12px", display: "inline-flex", alignItems: "center", gap: "6px" }}
        >
          <BookOpen size={14} />
          Read Stage Whitepapers
        </Link>
      </div>

      {view === "stage" ? (
        <StageDeckShowcase editions={stageDecks} visualPlates={visualPlates} />
      ) : (
        <DecksClientPage decks={legacyDecks} limitCounts={limitCounts} />
      )}
    </div>
  );
}
