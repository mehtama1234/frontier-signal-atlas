"use client";

import { useMemo } from "react";
import { buildEvidenceRegister, type FloorPageData } from "./floorData";

interface EvidenceRegisterSheetProps {
  data: FloorPageData;
}

export function EvidenceRegisterSheet({ data }: EvidenceRegisterSheetProps) {
  const evidenceRegister = useMemo(() => buildEvidenceRegister(data), [data]);

  return (
    <section className="guide-sheet panel" data-testid="guide-sheet-02" style={{ marginTop: "18px" }}>
      <div className="eyebrow" style={{ color: "var(--teal)" }}>
        Sheet 03 · Live Evidence Register
      </div>
      <h2 style={{ margin: "4px 0 10px" }}>Every platform number names its file and gate</h2>
      <div className="guide-table-scroll">
        <table className="guide-matrix-table" data-testid="guide-evidence-register">
          <thead>
            <tr>
              <th>ID</th>
              <th>Platform Figure / Capability</th>
              <th>Source File &amp; Verification</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {evidenceRegister.map((ev) => (
              <tr key={ev.id}>
                <td className="mono">{ev.id}</td>
                <td>{ev.claim}</td>
                <td className="mono" style={{ fontSize: "11.5px" }}>{ev.source}</td>
                <td>
                  <span className={ev.status.includes("Open") ? "guide-ghost-cell" : "palette-group"}>
                    {ev.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="guide-title-block">
        <span>FIG. 4 — Contract-to-code register. Static drawing-set prototype also lives at site/guide/index.html.</span>
        <span className="mono">FSA-003 EVIDENCE REGISTER · DRAFT · REV B</span>
      </div>
    </section>
  );
}
