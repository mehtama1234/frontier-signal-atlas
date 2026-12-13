"use client";

import type { CoursePacket } from "./studioHelpers";
import { getCompareCandidates } from "./studioHelpers";

export interface StudioComparePanelProps {
  activePacket: CoursePacket;
  allPackets: CoursePacket[];
  compareId: string;
  comparePacket: CoursePacket | null;
  onChangeCompareId: (nextId: string) => void;
}

export function StudioComparePanel({
  activePacket,
  allPackets,
  compareId,
  comparePacket,
  onChangeCompareId,
}: StudioComparePanelProps) {
  const candidates = getCompareCandidates(allPackets, activePacket.id, 60);

  return (
    <>
      <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center", marginBottom: "12px" }}>
        <label htmlFor="studio-compare-select" style={{ fontSize: "12px", color: "var(--muted)" }}>
          Compare side-by-side:
        </label>
        <select
          id="studio-compare-select"
          data-testid="studio-compare-select"
          className="palette-input"
          style={{ maxWidth: "360px", padding: "5px 8px", fontSize: "12px" }}
          value={compareId}
          onChange={(e) => onChangeCompareId(e.target.value)}
        >
          <option value="">None (single concept reader)</option>
          {candidates.map((p) => (
            <option key={p.id} value={p.id}>
              {p.repo_label} — {p.title}
            </option>
          ))}
        </select>
        {comparePacket && (
          <button type="button" className="btn-inline" onClick={() => onChangeCompareId("")}>
            Clear comparison
          </button>
        )}
      </div>

      {comparePacket && (
        <div className="drift-banner" data-testid="studio-compare-panel" style={{ marginBottom: "14px" }}>
          <div style={{ fontWeight: 700, marginBottom: "8px" }}>
            Cross-Course Collision Compare: {activePacket.repo_label} vs {comparePacket.repo_label}
          </div>
          <div style={{ overflowX: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "12px" }}>
              <thead>
                <tr>
                  <th style={{ textAlign: "left", padding: "6px" }}>Dimension</th>
                  <th style={{ textAlign: "left", padding: "6px" }}>{activePacket.title}</th>
                  <th style={{ textAlign: "left", padding: "6px" }}>{comparePacket.title}</th>
                </tr>
              </thead>
              <tbody>
                <tr style={{ borderTop: "1px solid var(--line)" }}>
                  <td style={{ padding: "6px", fontWeight: 600 }}>Fundamental Limit</td>
                  <td style={{ padding: "6px" }}><code>{activePacket.fundamental_limit}</code></td>
                  <td style={{ padding: "6px" }}><code>{comparePacket.fundamental_limit}</code></td>
                </tr>
                <tr style={{ borderTop: "1px solid var(--line)" }}>
                  <td style={{ padding: "6px", fontWeight: 600 }}>What Changed</td>
                  <td style={{ padding: "6px" }}>{activePacket.why_ladder.what_changed}</td>
                  <td style={{ padding: "6px" }}>{comparePacket.why_ladder.what_changed}</td>
                </tr>
                <tr style={{ borderTop: "1px solid var(--line)" }}>
                  <td style={{ padding: "6px", fontWeight: 600 }}>Analogy Limit</td>
                  <td style={{ padding: "6px" }}>{activePacket.mml.what_analogy_does_not_preserve}</td>
                  <td style={{ padding: "6px" }}>{comparePacket.mml.what_analogy_does_not_preserve}</td>
                </tr>
                <tr style={{ borderTop: "1px solid var(--line)" }}>
                  <td style={{ padding: "6px", fontWeight: 600 }}>Disproof Test</td>
                  <td style={{ padding: "6px" }}>{activePacket.why_ladder.disproof_test}</td>
                  <td style={{ padding: "6px" }}>{comparePacket.why_ladder.disproof_test}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}
    </>
  );
}
