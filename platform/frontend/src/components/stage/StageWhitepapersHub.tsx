"use client";

import React, { useState } from "react";
import Link from "next/link";
import { BookOpen, Layers, Presentation } from "lucide-react";
import StageWhitepaperReader from "./StageWhitepaperReader";
import type { StageEdition } from "./types";
import WhitepapersClientPage, {
  type WhitepaperRecord,
} from "../../app/whitepapers/ClientPage";

export default function StageWhitepapersHub({
  stageWhitepapers,
  legacyWhitepapers,
  limitCounts,
  visualPlates,
}: {
  stageWhitepapers: StageEdition[];
  legacyWhitepapers: WhitepaperRecord[];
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
            <BookOpen size={14} />
            Zero-Background Stage Whitepapers ({stageWhitepapers.length})
          </button>
          <button
            type="button"
            className={view === "legacy" ? "btn primary" : "btn"}
            onClick={() => setView("legacy")}
            style={{ fontSize: "12.5px", display: "inline-flex", alignItems: "center", gap: "6px" }}
          >
            <Layers size={14} />
            5-Whys Pillar Compendium ({legacyWhitepapers.length})
          </button>
        </div>

        <Link
          href="/decks"
          className="btn"
          style={{ fontSize: "12px", display: "inline-flex", alignItems: "center", gap: "6px" }}
        >
          <Presentation size={14} />
          Open Stage Decks &amp; PPTX Hub
        </Link>
      </div>

      {view === "stage" ? (
        <StageWhitepaperReader editions={stageWhitepapers} visualPlates={visualPlates} />
      ) : (
        <WhitepapersClientPage
          whitepapers={legacyWhitepapers}
          limitCounts={limitCounts}
        />
      )}
    </div>
  );
}
