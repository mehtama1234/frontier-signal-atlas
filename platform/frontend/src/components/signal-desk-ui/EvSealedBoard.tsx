"use client";

import React from "react";

export function EvSealedBoard() {
  const rows = [
    { id: "EXP-V2", label: "Extraction span v2", sealed: "Verified source fingerprint", status: "rejected" },
    { id: "EXP-V3", label: "Factorial 480-call", sealed: "Verified source fingerprint", status: "rejected" },
    { id: "EXP-V4", label: "Verified Cascade v4", sealed: "59/60 · 62.3% CPU saved", status: "ready for blind timing" },
  ];
  return (
    <section className="sd-board" aria-label="Sealed predictions reference board">
      <div className="sd-board-head">
        <div>
          <div className="eyebrow">EvSealed · Sealed predictions</div>
          <strong>Immutable blind-review evidence packets</strong>
        </div>
        <span className="tag">Blinded · Verified source fingerprint</span>
      </div>
      <div className="sd-board-rooms" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))" }}>
        {rows.map((row) => (
          <div className="sd-board-room" key={row.id}>
            <span className="sd-board-room-meta">{row.id} · {row.sealed}</span>
            <span className="sd-board-room-title">{row.label}</span>
            <span className="sd-board-room-stat">{row.status}</span>
          </div>
        ))}
      </div>
    </section>
  );
}
